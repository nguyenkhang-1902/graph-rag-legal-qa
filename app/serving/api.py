"""serving/api.py (T014): FastAPI app voi `POST /chat` - noi cac module
retrieval da co (`entry_point.py` T010, `traversal.py` T011/T015,
`embedder.py` T009f) thanh mot endpoint tra loi cau hoi phap luat co
citation path (spec.md FR-006, User Story 1).

Trach nhiem duy nhat cua module nay (constitution Dieu 5): dieu phoi
(orchestration) + serving HTTP - goi `find_entry_points`/`traverse`/
`embedder.get_texts` da co san, KHONG chua lai logic vector search/graph
traversal/embedding cua chung. Phan "goi Ollama qua HTTP" duoc tach rieng
thanh `_call_ollama` (khong inline trong route handler) de test duoc doc
lap voi phan dieu phoi con lai.

=== Ollama HTTP API (verify that, khong doan) ===
Da verify TRUC TIEP tren Ollama that dang chay o may nay (`curl
http://localhost:11434/api/tags` xac nhan reachable, models
qwen2.5:7b-instruct/qwen2.5:14b-instruct da pull san) - `POST /api/generate`
voi body `{"model": ..., "prompt": ..., "stream": false}` tra ve JSON co
truong "response" (chuoi cau tra loi day du, khong phai stream cac dong
rieng le) va "done": true. Day la API "generate" mot lan (khong phai
"/api/chat" theo dinh dang message list) - du cho nhu cau o day (mot prompt
don, khong can lich su hoi thoai nhieu luot).

Du an nay KHONG dung langchain/langchain-ollama (Dieu 1 - tranh lop
framework khong can thiet) - goi HTTP truc tiep qua `httpx`.
"""
from __future__ import annotations

import logging
import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Literal
from datetime import date
from itertools import zip_longest

import secrets

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from app import config
from app.graph_store.neo4j_client import Neo4jClient
from app.serving.evidence import (
    CAN_KIEM_CHUNG,
    CHUA_DU_CAN_CU,
    CO_CAN_CU,
    LABEL_TEXT,
    evidence_label,
)
from app.serving.calculators import CalcUnavailable, route_calculation
from app.serving.decompose import Analysis, analyze, call_ollama_json, looks_multi_part
from app.serving.grounding import hide_ungrounded_contacts, hide_ungrounded_sentences, ungrounded_numbers
from app.serving.pii import mask_pii
from app.serving.pii_strict import UNSURE
from app.serving.reaccent import reaccent
from app.serving.refusal_check import drop_answered_refusals
from app.retrieval import embedder
from app.retrieval.entry_point import find_entry_points
from app.retrieval.exact_lookup import build_doc_index, build_pins
from app.retrieval.lay_terms import expand_lay_terms, lay_legal_terms
from app.retrieval.ranking import rank_article_ids
from app.retrieval.reranker import rerank_ids
from app.retrieval.traversal import traverse
from app.temporal.answer_notes import date_header, estimate_notes, transition_notes, upcoming_notes, version_suffix
from app.temporal.applicable_date import ApplicableDate, resolve_applicable_date
from app.temporal.dates import fmt_vn, to_int, to_iso, today_int
from app.temporal.manifest import repeal_to_gov_ids
from app.temporal.retrieval_filter import filter_valid_versions

logger = logging.getLogger(__name__)

app = FastAPI()

# Cau tra loi khi khong tim duoc entry point nao - day la mot ket qua BINH
# THUONG (cau hoi khong lien quan gi den corpus da ingest), khong phai loi
# server, nen tra ve HTTP 200 voi answer giai thich ro, khong raise/500.
_NOT_FOUND_ANSWER = "Không tìm thấy điều luật liên quan trong dữ liệu đã ingest."

# Lan goi generate() dau tien tren may nay mat ~12s (phan lon la load model
# vao Ollama, xem "load_duration" trong response that da verify) - timeout
# du rong de khong cat ngang mot lan goi that dang chay binh thuong. Cau
# hinh qua config (env OLLAMA_TIMEOUT_SECONDS) de tang khi batch/tranh chap.
_OLLAMA_TIMEOUT_SECONDS = config.OLLAMA_TIMEOUT_SECONDS

# Danh dau ro trong prompt cho 2 truong hop noi dung KHONG day du (case 1/3
# trong task-3e-brief.md) - de model KHONG nham preview rut gon hoac
# external placeholder voi full text that, tranh bia them noi dung.
_EXTERNAL_MARKER = (
    "[Điều luật này KHÔNG có trong dữ liệu đã ingest - không có nội dung, "
    "không được suy đoán hay bịa nội dung của Điều này]"
)
_PREVIEW_MARKER = "[preview rút gọn, chưa có embedding đầy đủ]"
# Vet chu thich cua vbpl.vn con sot trong text (82 lan o Luat BHYT 2008) -
# khong phai noi dung luat, LLM hay chep lai thanh rac.
_VBPL_NOISE = "Điều khoản được sửa đổi, bổ sung"
_BOGUS_REF_WARNING = (
    "\n\n⚠️ **Cảnh báo**: Câu trả lời trích khối ngữ cảnh KHÔNG tồn tại "
    "({refs}) — đầu ra có thể bị lỗi. Vui lòng kiểm chứng lại với nguồn chính "
    "thức tại vbpl.vn trước khi áp dụng."
)

# Query batched (mot lan goi Neo4j cho TOAN BO id can bo sung, khong phai
# mot lan cho moi id) de lay is_external/noi_dung_preview cho cac
# article_id KHONG co trong ket qua cua `embedder.get_texts` (chua duoc
# embed vao Chroma, hoac la external placeholder - xem task-3e-brief.md
# muc "Current real-data state").
_MISSING_ARTICLE_INFO_QUERY = (
    "MATCH (a:Article) WHERE a.article_id IN $ids "
    "RETURN a.article_id AS article_id, a.is_external AS is_external, "
    "a.noi_dung_preview AS noi_dung_preview"
)


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=20_000)


class ChatRequest(BaseModel):
    question: str
    # Hoi thoai nhieu luot: client GUI LAI vai luot gan nhat (server stateless,
    # khong luu PII). Rong = cau hoi doc lap nhu truoc.
    history: list[ChatTurn] = Field(default=[], max_length=50)


@dataclass
class _ArticleContext:
    """Ngu canh da phan loai cho mot article_id trong
    `traversal_result.visited_article_ids`, dung de dung prompt VA citation
    path - xem 3 nhom trong task-3e-brief.md:
      1. is_external=True -> content=None (khong co noi dung o dau ca).
      2. is_external=False, is_preview=False -> content la full text that
         (tu Chroma qua `embedder.get_texts`).
      3. is_external=False, is_preview=True -> content la
         `Article.noi_dung_preview` (rut gon, tu Neo4j - fallback khi chua
         duoc embed)."""

    article_id: str
    is_external: bool
    content: str | None
    is_preview: bool


def _fetch_missing_article_info(client: Neo4jClient, ids: list[str]) -> dict[str, dict]:
    """Mot loi goi Neo4j DUY NHAT (batched qua `IN $ids`) tra ve
    is_external/noi_dung_preview cho danh sach `ids`. `ids` rong -> tra ve
    dict rong, khong goi Neo4j."""
    if not ids:
        return {}
    rows = client.run(_MISSING_ARTICLE_INFO_QUERY, ids=sorted(ids))
    return {row["article_id"]: row for row in rows}


def _classify_articles(
    client: Neo4jClient, visited_article_ids: set[str], texts: dict[str, str]
) -> dict[str, _ArticleContext]:
    """Phan loai MOI id trong `visited_article_ids` vao 1 trong 3 nhom (xem
    `_ArticleContext` docstring). `texts` la ket qua da co san cua
    `embedder.get_texts(...)` (nhom 2 - full text that). Voi id KHONG co
    trong `texts`, dung MOT lan goi Neo4j batched (`_fetch_missing_article_info`)
    de phan biet nhom 1 (is_external) vs nhom 3 (preview fallback)."""
    missing_ids = [aid for aid in visited_article_ids if aid not in texts]
    missing_info = _fetch_missing_article_info(client, missing_ids)

    contexts: dict[str, _ArticleContext] = {}
    for article_id in visited_article_ids:
        if article_id in texts:
            contexts[article_id] = _ArticleContext(
                article_id=article_id,
                is_external=False,
                content=texts[article_id],
                is_preview=False,
            )
            continue

        info = missing_info.get(article_id)
        if info is None:
            # Khong mong doi voi du lieu that: traversal.py vua tra ve
            # article_id nay TU Neo4j o buoc truoc, nen Article node phai
            # ton tai. Xu ly an toan thay vi crash (Dieu 1 - tha bo sot
            # ngu canh con hon crash ca request) - coi nhu khong co noi
            # dung, log canh bao ro rang de dieu tra sau.
            logger.warning(
                "article_id %r tu traversal nhung khong tim thay Article "
                "node khi query bo sung is_external/noi_dung_preview - "
                "coi nhu khong co noi dung san co.",
                article_id,
            )
            contexts[article_id] = _ArticleContext(
                article_id=article_id,
                is_external=False,
                content=None,
                is_preview=False,
            )
            continue

        if info.get("is_external"):
            contexts[article_id] = _ArticleContext(
                article_id=article_id, is_external=True, content=None, is_preview=False
            )
        else:
            contexts[article_id] = _ArticleContext(
                article_id=article_id,
                is_external=False,
                content=info.get("noi_dung_preview"),
                is_preview=True,
            )

    return contexts


_REFUSAL = "Chưa tìm thấy quy định cụ thể trong dữ liệu"

_CITE_NUM_RE = re.compile(r"\[(\d+)\]")
_NEXT_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[*_\"“(]*[^\W\d_])")


def _split_article_id(article_id: str):
    """(so_dieu, doc) tu article_id dang '{doc}_dieu-{n}'. Mot cho duy nhat
    de tach -> khong troi lech giua _build_prompt va _resolve_citations."""
    doc, _, so_dieu = article_id.partition("_dieu-")
    return (so_dieu or article_id), (doc or article_id)


def _truncate_at_refusal(answer: str) -> str:
    """(2) Neu cau tra loi MO DAU bang dong tu choi -> chi giu dong do (chong
    'tu choi roi van bia'). Dung startswith, khong phai 'in', de khong xoa
    nham cau tra loi hop le co nhac lai cum tu choi giua chung."""
    return _REFUSAL if answer.lstrip().startswith(_REFUSAL) else answer


def _strip_refusal_citations(answer: str) -> str:
    """Dong co cum tu choi ma van gan [1]..[10] = 7b 'nhoi' trich dan khi tu choi
    mot phan -> go [N] trong cau tu choi (tu choi khong dua tren khoi nao). Cau tiep
    theo cung dong ("... Tuy nhiên, theo [1] ...") la tra loi that -> giu [N]."""
    refusal = _REFUSAL.lower()
    out = []
    for line in answer.split("\n"):
        i = line.lower().find(refusal)
        if i >= 0:
            # Chi go [N] TU cum tu choi toi het cau - [N] cua y truoc va cau sau giu nguyen.
            end = _NEXT_SENTENCE_RE.search(line, i)
            j = end.start() if end else len(line)
            line = line[:i] + _CITE_NUM_RE.sub("", line[i:j]) + line[j:]
        out.append(line)
    return "\n".join(out)


_BARE_REFUSAL_RE = re.compile(
    r"[\[(\"'*]*" + re.escape(_REFUSAL) + r"[\s\])\"'*]*(?:\[ngoài phần[^\]]*\][\s\])]*)?[.!]?[\s\])\"'*]*$",
    re.IGNORECASE,
)


def _drop_bare_refusal(answer: str) -> str:
    """7b hay tra loi xong (co [N]) roi chem 1 dong tu choi TRON (khong noi thieu y
    nao) -> nguoi doc mat tin. Bo dong tron do khi phan con lai van co trich dan.
    GIU: tu choi toan phan (== _REFUSAL), tu choi co neu y thieu ('... ve <y>') - la
    cach bao 1 y trong cau hoi nhieu y khong co can cu."""
    if answer == _REFUSAL:
        return answer
    out = []
    for line in answer.split("\n"):
        kept = _BARE_REFUSAL_RE.sub("", line)
        prev = next((x for x in reversed(out) if x.strip()), "")
        if kept != line and (kept.rstrip().endswith(":") or (not kept.strip() and prev.rstrip().endswith(":"))):
            out.append(line)  # tu choi la cau tra loi cua 1 y co tieu de "2. Ve ...:" -> giu
            continue
        if kept != line and _REFS_ONLY_LINE_RE.match(kept):
            continue  # dong chi con tu choi tron (+ [N] dinh kem no)
        out.append(kept)
    result = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
    return result if result != answer.strip() and _CITE_NUM_RE.search(result) else answer


MAX_REFS_PER_RUN = 3
_CITE_RUN_RE = re.compile(r"\[\d{1,2}\](?:[\s,;]*(?:và\s+)?\[\d{1,2}\])+")  # khong an [2026]
_REFS_ONLY_LINE_RE = re.compile(r"^[\s\[\]\d,;.:-]*$")


def _collapse_citation_dumps(answer: str) -> str:
    """7b hay 'cho chac' liet ke ca [1]..[10] -> chuoi > MAX_REFS_PER_RUN [N] lien
    nhau cat con MAX_REFS_PER_RUN cai DAU theo vi tri (7b thuong liet ke tang dan
    = khoi xep hang cao nhat truoc). Dong CHI con
    trich dan sau khi cat thi bo, mien phan con lai van con it nhat 1 [N]."""

    def _cut(m):
        refs = list(_CITE_NUM_RE.finditer(m.group(0)))
        if len(refs) <= MAX_REFS_PER_RUN:
            return m.group(0)
        return m.group(0)[: refs[MAX_REFS_PER_RUN - 1].end()]

    lines = answer.split("\n")
    out = []
    for i, line in enumerate(lines):
        collapsed = _CITE_RUN_RE.sub(_cut, line)
        was_dump = collapsed != line
        rest = "\n".join(out + lines[i + 1:])
        if was_dump and _REFS_ONLY_LINE_RE.match(collapsed) and _CITE_NUM_RE.search(rest):
            continue
        out.append(collapsed)
    return "\n".join(out)


def _resolve_citations(answer, article_order, versions=None):
    """(1) Map [N] -> article_id theo thu tu khoi, viet lai [N] thanh
    '(Dieu X, doc)' do HE THONG sinh (slug luon dung). Tra ve (cited, answer_moi)."""
    cited = []

    def _repl(m):
        n = int(m.group(1))
        if 1 <= n <= len(article_order):
            aid = article_order[n - 1]
            if aid not in cited:
                cited.append(aid)
            so_dieu, doc = _split_article_id(aid)
            suffix = version_suffix(versions[aid]) if versions and aid in versions else ""
            return f"(Điều {so_dieu}, {doc}{suffix})"
        return ""

    return cited, _CITE_NUM_RE.sub(_repl, answer)


def _block_body(ctx: _ArticleContext) -> str:
    """Noi dung LLM thuc su thay: bo nhieu vbpl, cat o MAX_BLOCK_CHARS.
    Dung chung cho prompt VA hau kiem so lieu (kiem dung cai model da doc)."""
    # ponytail: cat cung mat duoi Dieu dai; nang cap = chunk theo Khoan.
    return (ctx.content or "").replace(_VBPL_NOISE, "")[: config.MAX_BLOCK_CHARS]


def _numbered_blocks(
    contexts: dict[str, _ArticleContext], article_order: list[str]
) -> str:
    """Danh sach khoi ngu canh danh so [1..N] theo `article_order` cho prompt
    tra loi. [N] map 1-1 voi article_order. Noi dung bo nhieu vbpl va cat o
    config.MAX_BLOCK_CHARS (chong tran num_ctx)."""
    blocks: list[str] = []
    for idx, article_id in enumerate(article_order, 1):
        ctx = contexts[article_id]
        so_dieu, doc = _split_article_id(article_id)
        head = f"[{idx}] (Điều {so_dieu} — {doc})"
        body = _block_body(ctx)
        if ctx.is_external:
            blocks.append(f"{head} {_EXTERNAL_MARKER}")
        elif ctx.is_preview:
            blocks.append(f"{head} {_PREVIEW_MARKER}\n{body}")
        else:
            blocks.append(f"{head}\n{body}")
    return "\n\n".join(blocks) if blocks else "(không có ngữ cảnh)"


def _split_grouped_refs(answer: str) -> str:
    """LLM hay viet gop "[1, 2]", "[1-3]", "[1 và 2]", "[ 2 ]" -> "[1][2]...", khong thi
    trich dan do bi bo sot. Goi TRUOC buoc go [N] o dong tu choi."""
    def split(m):
        numbers = []
        for first, last in re.findall(r"(\d+)(?:\s*[-–]\s*(\d+))?", m.group()):
            numbers += range(int(first), int(last or first) + 1) or [int(first), int(last)]
        return "".join(f"[{n}]" for n in numbers)

    return re.sub(r"\[\s*\d{1,3}(?:\s*(?:[,;–-]|và)\s*\d{1,3})*\s*\]", split, answer)


def _bogus_block_refs(answer: str, n_blocks: int) -> list[int]:
    """So khoi [N] ngoai 1..n_blocks - dau hieu dau ra hong (vd LLM lap [11]..[100]
    khi chi co 10 khoi). _resolve_citations am tham bo chung nen phai dem truoc."""
    # < 1000: bo qua nam trong ngoac ("[2026]") - khong phai so khoi.
    return sorted({int(n) for n in _CITE_NUM_RE.findall(answer)
                   if not 1 <= int(n) <= n_blocks and int(n) < 1000})


def _build_prompt(
    question: str,
    contexts: dict[str, _ArticleContext],
    article_order: list[str],
    calc_text: str | None = None,
    explain_simply: bool = False,
    as_of_text: str | None = None,
) -> str:
    """Dung prompt tieng Viet: chi tra loi tu NGU CANH duoc cung cap, trich
    dan ro Dieu/article_id cho tung phan, va noi ro khi mot Dieu duoc nhac
    toi nhung khong co noi dung day du trong NGU CANH (case 1/3) - khop
    FR-006 va edge case "external reference" cua spec.md/data-model.md.

    `article_order`: thu tu dua ngu canh vao prompt, theo DO LIEN QUAN GIAM
    DAN (entry point truoc, roi Article traversal - xem
    `app.retrieval.ranking.rank_article_ids`). Truoc T028 cho nay dung
    `sorted(contexts)` tuc thu tu CHU CAI cua article_id - khong lien quan gi
    do lien quan. Chua lo ra vi luc do khong ai cat bot ngu canh; nhung khi da
    cat o `config.MAX_CONTEXT_ARTICLES` thi thu tu chu cai se giu 10 Dieu TUY Y,
    va LLM cung doc ngu canh quan trong nhat o cuoi thay vi dau."""
    context_text = _numbered_blocks(contexts, article_order)

    return (
        "Bạn là trợ lý pháp luật về bảo hiểm xã hội và lao động, trả lời cho "
        "NGƯỜI LAO ĐỘNG phổ thông. Quy tắc BẮT BUỘC (vi phạm = câu trả lời SAI):\n"
        "1. Trả lời đúng trọng tâm, dễ hiểu. Nếu câu hỏi gồm NHIỀU phần (điều "
        "kiện, mức hưởng, thủ tục, hồ sơ...), trả lời TỪNG phần và dùng MỌI "
        "khối ngữ cảnh liên quan — KHÔNG bỏ sót phần đã hỏi, KHÔNG dừng ở một "
        "khối khi câu hỏi cần nhiều khối.\n"
        "2. CHỈ dùng nội dung trong NGỮ CẢNH. TUYỆT ĐỐI KHÔNG dùng kiến thức "
        "ngoài, KHÔNG viện dẫn văn bản không có trong NGỮ CẢNH.\n"
        "3. Mỗi ý PHẢI kèm SỐ KHỐI ngữ cảnh đã dùng trong ngoặc vuông, ví dụ "
        "[1] hoặc [2][3]. CHỈ dùng số khối CÓ THẬT ở dưới. KHÔNG tự viết số "
        "hiệu văn bản hay \"Điều X\" trong câu trả lời — chỉ cần [số]. Mỗi ý "
        "chỉ dẫn 1–3 khối liên quan NHẤT; KHÔNG liệt kê dồn hàng loạt số khối, "
        "KHÔNG mở đầu câu trả lời bằng một dãy [số].\n"
        "4. Nếu NGỮ CẢNH không đủ để trả lời: in ĐÚNG MỘT dòng:\n"
        f"\"{_REFUSAL}\"\n"
        "rồi DỪNG LẠI — KHÔNG viết thêm bất cứ điều gì, KHÔNG đoán, KHÔNG bịa "
        "số hiệu văn bản.\n"
        "   Nếu chỉ MỘT PHẦN câu hỏi thiếu căn cứ: trả lời các phần có căn cứ, "
        f"còn phần thiếu thì viết ngay tại phần đó \"{_REFUSAL} về <phần đó>.\" "
        "— KHÔNG thêm dòng từ chối trơn ở cuối khi đã trả lời.\n"
        "5. Khối ghi [ngoài dữ liệu] hoặc [preview] thì nói rõ, không bịa nội "
        "dung của nó.\n"
        "6. Nếu CÂU HỎI có phần \"(thuật ngữ luật: ...)\": người hỏi dùng cách "
        "nói đời thường, còn văn bản luật gọi điều đó bằng các thuật ngữ trong "
        "ngoặc. Hãy tìm các thuật ngữ đó trong NGỮ CẢNH và giải thích theo "
        "chúng — KHÔNG từ chối chỉ vì luật không dùng đúng chữ của người hỏi.\n"
        + (
            "7. Có KẾT QUẢ TÍNH TOÁN bên dưới (hệ thống đã tính sẵn): mở đầu "
            "bằng đúng câu KẾT LUẬN; chép NGUYÊN các bước và con số, KHÔNG tự tính "
            "lại, KHÔNG tự suy ra mốc tuổi/ngày tháng khác; kèm [số] khối điều luật "
            "làm căn cứ; nêu cả phần giả định và CẢNH BÁO nếu có.\n\n"
            f"KẾT QUẢ TÍNH TOÁN:\n{calc_text}\n\n"
            if calc_text else "\n"
        )
        + (
            "8. Người hỏi CHƯA HIỂU câu trả lời trước: giải thích lại THẬT đơn "
            "giản — câu ngắn, từ ngữ đời thường, thêm 1 ví dụ cụ thể; vẫn kèm [số] "
            "khối cho từng ý.\n\n" if explain_simply else ""
        )
        + f"CÂU HỎI: {question}\n\n"
        + (f"Các điều luật dưới đây là bản có hiệu lực tại {as_of_text}; chỉ trả lời theo các điều này.\n" if as_of_text else "")
        + f"NGỮ CẢNH:\n{context_text}\n\n"
        "TRẢ LỜI (mỗi ý kèm [số] khối):"
    )


# --- Guardrail hau xu ly: chan LLM "trich dan ma" (P3+) ------------------
#
# LLM 7b van bi thien vi boi weights noi tai: du prompt cam CUC MANH, no
# van viet "theo Nghi dinh 115/2015" hay "Luat Viec lam 2019" - nhung van
# ban KHONG co trong ngu canh. Vi day la san pham LUAT, mot trich dan sai
# nguon = mot tuyen bo phap ly sai. Guardrail nay quet cau tra loi tim so
# hieu van ban va article_id, KHONG khop ngu canh -> gan CANH BAO.
#
# Regex khop:
#   - so hieu VBQPPL VN: "115/2015/NĐ-CP", "41/2024/QH15", "51/2024/QH15",
#     "84/2015/QH13", "38/2013/QH13", "45/2019/QH14", "60/2025/TT-BYT"...
#   - article_id ta dung: "41-2024-qh15_dieu-70", "158-2025-nd-cp_dieu-14"
# So hieu VBQPPL VN: "115/2015/NĐ-CP", "41/2024/QH15", "60/2025/TT-BYT"...
# Chi khop dinh dang co dau "/" (chuan VBQPPL) - KHONG khop "-" vi trung
# dinh dang slugified doc_id, se sinh false-positive (article_id noi tiep
# nhau bang "-" -> regex chop ngan mid-string). Slugified form da co
# _ARTICLE_ID_RE xu ly rieng.
_SO_HIEU_CITE_RE = re.compile(
    r"\b(\d{1,4})/(\d{4})/([A-Za-zĐđ][A-Za-zĐđ0-9\-]*)\b"
)
_ARTICLE_ID_RE = re.compile(r"\b(\d{1,4}-\d{4}-[a-zđ0-9\-]+_dieu-\d+)\b")
# doc_id tran (khong _dieu-), vd 7b tu go "[65-2020-nd-cp]".
_DOC_SLUG_RE = re.compile(r"\b(\d{1,4}-\d{4}-[a-zđ][a-zđ0-9\-]*[a-zđ0-9])(?![\w-])", re.IGNORECASE)


def _normalize_so_hieu(so: str, nam: str, ma: str) -> str:
    """so-hieu -> doc_id slug tuong duong (khop `build_doc_identity`)."""
    from app.extraction.doc_identity import build_doc_identity
    try:
        return build_doc_identity(so, nam, ma).doc_id
    except Exception:
        return f"{so}-{nam}-{ma}".lower()


def _cited_doc_ids(answer: str) -> set[str]:
    """Rut ra tat ca doc_id da trich dan trong cau tra loi (chuan hoa slug)."""
    cited: set[str] = set()
    for so, nam, ma in _SO_HIEU_CITE_RE.findall(answer):
        cited.add(_normalize_so_hieu(so, nam, ma))
    for aid in _ARTICLE_ID_RE.findall(answer):
        # article_id -> doc_id (bo "_dieu-N")
        cited.add(aid.split("_dieu-")[0])
    cited.update(m.lower().replace("đ", "d") for m in _DOC_SLUG_RE.findall(answer))
    return cited


_HALLUCINATION_WARNING = (
    "\n\n⚠️ **Cảnh báo**: Câu trả lời viện dẫn văn bản KHÔNG có trong dữ "
    "liệu đang cung cấp ({docs}). Vui lòng kiểm chứng lại với nguồn chính "
    "thức tại vbpl.vn trước khi áp dụng."
)


def _docs_in_hidden_links(before: str, after: str) -> set[str]:
    """doc_id chi con thay trong `before` (nam trong link vua bi an). Cat phan duoi
    slug cua link ("115-2015-nd-cp-abc" -> "115-2015-nd-cp"); mau khong nhan chu so o
    duoi nen khong dua so dien thoai tro lai qua dong canh bao."""
    lost = _cited_doc_ids(before) - _cited_doc_ids(after)
    return {m.group() for d in lost if (m := re.match(r"\d+-\d+-(?:qh\d{1,2}|[a-z]+(?:-[a-z]+)?)", d))}


def _guard_hallucinated_citations(
    answer: str, context_doc_ids: set[str], hidden_docs: frozenset[str] | set[str] = frozenset()
) -> tuple[str, list[str]]:
    """Tra ve (answer_da_gan_canh_bao_neu_can, danh_sach_doc_id_bi_bia).
    `hidden_docs`: van ban nam trong link da bi an khoi `answer`, van phai soi.

    Chi canh bao voi doc_id THUC SU la van ban phap luat (co dinh dang so
    hieu), KHONG canh bao voi cac chuoi ngau nhien LLM viet ra."""
    cited = _cited_doc_ids(answer) | hidden_docs
    hallu = sorted(cited - context_doc_ids)
    if hallu:
        return answer + _HALLUCINATION_WARNING.format(docs=", ".join(hallu)), hallu
    return answer, []


# Query metadata thoi gian cua cac van ban dang dung lam ngu canh.
_DOC_TEMPORAL_QUERY = (
    "MATCH (d:Document) WHERE d.doc_id IN $ids "
    "RETURN d.doc_id AS doc_id, d.so_hieu AS so_hieu, "
    "d.ngay_hieu_luc AS hieu_luc, d.ngay_het_hieu_luc AS het_hieu_luc, "
    "d.trang_thai AS trang_thai"
)

_TEMPORAL_WARNING = (
    "\n\n⚠️ **Lưu ý pháp lý (hiệu lực):**\n{lines}\n"
    "Hãy kiểm chứng tình trạng hiệu lực tại https://vbpl.vn trước khi áp dụng."
)

# Hau kiem so lieu (muon tu NK support): so trong cau tra loi khong co trong
# doan nguon da truy xuat -> co the LLM bia -> gan canh bao.
_UNGROUNDED_WARNING = (
    "\n\n⚠️ **Số liệu cần kiểm chứng** (không thấy trong Điều đã trích): {nums}. "
    "Vui lòng đối chiếu trực tiếp với văn bản gốc tại vbpl.vn."
)

_HIDDEN_NUMBERS_WARNING = (
    "\n\n⚠️ **Đã ẩn số liệu lạ**: có câu chứa con số không thấy trong Điều đã trích nên "
    "không hiển thị. Vui lòng xem trực tiếp Điều luật được trích hoặc hỏi cơ quan BHXH/Lao động."
)

_CALC_FAILED_WARNING = (
    "\n\n⚠️ **Công cụ tính đang lỗi**: nếu câu trả lời có phép tính (thuế, tuổi nghỉ "
    "hưu) thì con số là do AI tự tính, có thể sai. Vui lòng thử lại sau."
)

_HIDDEN_CONTACT_WARNING = (
    "\n\n⚠️ **Đã ẩn liên hệ lạ**: câu trả lời có đường link, email hoặc số điện "
    "thoại không nằm trong Điều luật đã trích. Đừng liên hệ hay nộp hồ sơ theo "
    "thông tin đó."
)


def _today() -> str:
    """Ngay 'hom nay' dang ISO YYYY-MM-DD. Override qua config.TEMPORAL_TODAY
    de test deterministic (gia lap truoc/sau ngay chuyen tiep luat)."""
    return config.TEMPORAL_TODAY or date.today().isoformat()


def _temporal_warnings(
    client: Neo4jClient, doc_ids: set[str], today: str, as_of: str | None = None
) -> list[dict]:
    """Soat metadata hieu luc cua `doc_ids` (van ban trong ngu canh) so voi
    `today` (ISO). Tra ve danh sach canh bao: van ban CHUA hieu luc (ngay
    hieu luc tuong lai), DA het hieu luc (qua ngay het), hoac bi thay the.

    So sanh chuoi ISO YYYY-MM-DD = so sanh thoi gian dung (khong can parse).
    `kind` in {not_yet, expired, superseded}. `as_of` (ISO, ngay ap dung cua cau hoi): het hieu luc
    so voi `as_of` - van ban dung o thoi diem do khong bi coi la het han; CHUA hieu luc van so voi hom nay."""
    ref = as_of or today
    if not doc_ids:
        return []
    warnings: list[dict] = []
    for row in client.run(_DOC_TEMPORAL_QUERY, ids=sorted(doc_ids)):
        doc_id = row.get("doc_id")
        if not doc_id:
            continue
        so = row.get("so_hieu") or doc_id
        hl, het, tt = row.get("hieu_luc"), row.get("het_hieu_luc"), row.get("trang_thai")
        if hl and hl > today:
            warnings.append({"doc_id": doc_id, "so_hieu": so, "kind": "not_yet",
                             "message": f"{so}: có hiệu lực từ {hl} — CHƯA áp dụng tại {today}."})
        elif het and het <= ref:
            warnings.append({"doc_id": doc_id, "so_hieu": so, "kind": "expired",
                             "message": f"{so}: đã quá ngày hết hiệu lực {het} — cần kiểm tra văn bản thay thế."})
        elif tt and tt != "active" and ref == today:
            warnings.append({"doc_id": doc_id, "so_hieu": so, "kind": "superseded",
                             "message": f"{so}: trạng thái '{tt}' — có thể đã bị thay thế."})
    return sorted(warnings, key=lambda w: w["so_hieu"])


def _call_ollama(prompt: str) -> str:
    """Goi Ollama's `/api/generate` (khong stream - mot cau tra loi day du
    trong mot response, xem module docstring ve API shape da verify that)
    voi `config.OLLAMA_BASE_URL`/`config.OLLAMA_MODEL` (Dieu 4 - khong
    hard-code). Tra ve chuoi "response" tu JSON tra ve."""
    response = httpx.post(
        f"{config.OLLAMA_BASE_URL}/api/generate",
        json={
            "model": config.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_ctx": config.OLLAMA_NUM_CTX,
                "temperature": config.OLLAMA_TEMPERATURE,
            },
        },
        timeout=_OLLAMA_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["response"]


_HYDE_PROMPT = (
    "Viết một đoạn trả lời giả định ngắn (2-4 câu) cho câu hỏi pháp luật lao "
    "động/BHXH Việt Nam dưới đây, dùng văn phong và thuật ngữ pháp lý trang "
    "trọng như trong văn bản luật. Không cần chính xác tuyệt đối, KHÔNG ghi "
    "số điều hay số văn bản. Chỉ viết đoạn trả lời giả định, không giải thích.\n\n"
    "Câu hỏi: {question}\n\nĐoạn trả lời giả định:"
)


def _hyde_query(question: str) -> str:
    """HyDE: sinh câu trả lời giả định (văn phong luật) rồi ghép vào câu hỏi
    để vector search bắt trúng Điều luật hơn — từ vựng câu hỏi đời thường
    thường lệch với văn bản luật. Ghép (không thay) để giữ tín hiệu câu hỏi
    gốc khi câu giả lạc đề.

    Tắt bằng env HYDE_ENABLED=false -> trả nguyên câu hỏi. Ollama lỗi ->
    fallback câu hỏi gốc (retrieval KHÔNG được vỡ vì bước phụ này)."""
    if not config.HYDE_ENABLED:
        return question
    try:
        hypo = _call_ollama(_HYDE_PROMPT.format(question=question)).strip()
    except Exception:
        return question
    return f"{question}\n{hypo}" if hypo else question


MAX_HISTORY_MESSAGES = 6  # ~3 luot hoi-dap
MAX_HISTORY_CHARS = 1500  # moi tin nhan; cau tra loi dai chi can phan dau de hieu ngu canh
_EXPLAIN_AGAIN = "GIAI_THICH_LAI"
_CONDENSE_PROMPT = (
    "Dưới đây là HỘI THOẠI giữa người lao động và trợ lý pháp luật, rồi tới TIN "
    "NHẮN MỚI của người lao động.\n"
    "Viết lại TIN NHẮN MỚI thành MỘT câu hỏi đầy đủ, đọc riêng vẫn hiểu (thay "
    "\"thế\", \"vậy\", \"trường hợp đó\"... bằng nội dung cụ thể đang bàn).\n"
    "GIỮ NGUYÊN điều TIN NHẮN MỚI đang hỏi (tiền, thời hạn, điều kiện...); hội "
    "thoại chỉ dùng để bổ sung chủ đề. KHÔNG lặp lại câu hỏi cũ.\n"
    "Nếu TIN NHẮN MỚI chỉ nhờ giải thích lại / nói dễ hiểu hơn câu trả lời trước "
    f"mà KHÔNG hỏi thêm điều gì mới: in ĐÚNG chữ {_EXPLAIN_AGAIN}.\n"
    "GIỮ NGUYÊN mọi mốc thời gian (ngày, tháng, năm, 'năm ngoái'…) người hỏi đã nêu "
    "trong hội thoại khi viết lại câu hỏi.\n"
    "Chỉ in câu hỏi đã viết lại bằng tiếng Việt, không giải thích.\n\n"
    # Vi du co y KHAC chu de bo eval followup (tranh ro ri dap an vao prompt).
    "VÍ DỤ:\n"
    "- Hội thoại: hỏi làm 1 năm được nghỉ phép năm mấy ngày (đáp 12 ngày). "
    "Tin nhắn mới: \"thế không nghỉ hết thì sao?\" -> Không nghỉ hết ngày nghỉ "
    "phép năm thì người lao động có được trả tiền cho những ngày chưa nghỉ không?\n"
    "- Hội thoại: hỏi mỗi tháng được làm thêm tối đa bao nhiêu giờ. Tin nhắn "
    "mới: \"còn cả năm?\" -> Người lao động được làm thêm tối đa bao nhiêu giờ "
    "trong một năm?\n"
    "- Hội thoại: hỏi hợp đồng lao động phải có nội dung gì. Tin nhắn mới: "
    f"\"em vẫn chưa hiểu\" -> {_EXPLAIN_AGAIN}\n\n"
    "HỘI THOẠI:\n{history}\n\nTIN NHẮN MỚI: {question}\n\nCÂU HỎI ĐẦY ĐỦ:"
)


# 7b hay tu them nhan: "Câu hỏi đầy đủ:", "Câu hỏi đã viết lại:", "Viết lại:"...
_CONDENSE_LABEL_RE = re.compile(
    r"^\s*(?:câu hỏi(?: đầy đủ| đã viết lại| viết lại| mới)?|viết lại)\s*:\s*", re.IGNORECASE
)


def _fold_accents(text: str) -> str:
    """'GIẢI_THÍCH_LẠI' -> 'GIAI_THICH_LAI' (7b hay tu them dau)."""
    nfd = unicodedata.normalize("NFD", text.replace("Đ", "D").replace("đ", "d"))
    return "".join(c for c in nfd if not unicodedata.combining(c))


def _condense_question(question: str, history: list[ChatTurn]) -> tuple[str, bool]:
    """Hoi noi tiep -> (cau hoi doc lap de retrieval, co_phai_nho_giai_thich_lai).

    Retrieval chi thay TIN NHAN MOI nen "the neu nghi 2 ngay lien thi sao?"
    bi keo sang Dieu nghi ngoi thay vi ky luat dang ban. Nho giai thich lai ->
    chay lai CAU HOI GOC (giu nguyen grounding/trich dan) voi van phong don gian.
    Ollama loi/rong -> dung nguyen cau hoi (nhu truoc khi co history)."""
    recent = history[-MAX_HISTORY_MESSAGES:]
    if not recent:
        return question, False
    convo = "\n".join(
        f"{'Người lao động' if t.role == 'user' else 'Trợ lý'}: {t.content[:MAX_HISTORY_CHARS]}"
        for t in recent
    )
    try:
        out = _call_ollama(_CONDENSE_PROMPT.format(history=convo, question=question)).strip()
    except Exception:
        return question, False
    first_line = next((ln for ln in out.splitlines() if ln.strip()), "")
    # Chi xet dong dau: 7b doi khi chep lai vi du (co marker) o cac dong sau.
    if _EXPLAIN_AGAIN in _fold_accents(first_line).upper():
        idx = next((i for i in range(len(recent) - 1, -1, -1) if recent[i].role == "user"), None)
        if idx is None:
            return question, True
        # Luot truoc co the CHINH NO la cau noi tiep -> viet lai theo lich su truoc no.
        return _condense_question(recent[idx].content, recent[:idx])[0], True
    standalone = _CONDENSE_LABEL_RE.sub("", first_line).strip().strip('"“”')
    return (standalone or question), False


def _interleave(lists: list[list], top_k: int, key=lambda x: x) -> list:
    """Gop nhieu bang xep hang XEN KE theo hang (a1, b1, a2, b2...), bo trung,
    cat top_k. Khong so diem tho giua cac truy van: query ngan/thuat ngu cho
    diem cao hon he thong -> se day het ket qua cua cau hoi goc ra khoi pool."""
    out, seen = [], set()
    for row in zip_longest(*lists):
        for item in row:
            if item is not None and key(item) not in seen:
                seen.add(key(item))
                out.append(item)
    return out[:top_k]


def _merge_entry_points(a: list, b: list, top_k: int) -> list:
    return _interleave([a, b], top_k, key=lambda ep: ep.article_id)


_SUB_QUERY_POOL = 5  # them ung vien/y de y phu khong bi day khoi pool (spec 003 v2 FR-002)


def _require_token(authorization: str | None = Header(default=None)) -> None:
    """Guard Bearer token cho endpoint HTTP (KT-TOKEN-001, luat #3 fail-closed).

    - `config.RAG_API_TOKEN` rong -> 503 (chua cau hinh, KHONG mo tran).
    - Thieu/sai Bearer -> 401. So sanh hang-thoi-gian (secrets.compare_digest)
      tranh timing attack.
    Script eval/smoke goi ham chat() truc tiep (khong qua HTTP) nen khong
    di qua guard nay."""
    expected = config.RAG_API_TOKEN
    if not expected:
        raise HTTPException(status_code=503, detail="RAG_API_TOKEN chưa cấu hình (fail-closed).")
    prefix = "Bearer "
    supplied = authorization[len(prefix):] if (authorization or "").startswith(prefix) else ""
    if not supplied or not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Token không hợp lệ.")


@dataclass
class _PartAnswer:
    """Ket qua pipeline cho MOT cau hoi (hoac mot y), chua gan canh bao."""

    answer: str
    refused: bool
    cited_article_ids: list[str]
    ranked_ids: list[str]
    contexts: dict[str, _ArticleContext]
    entry_point_ids: set[str]
    edges: list
    context_doc_ids: set[str]
    temporal_warnings: list[dict]
    ungrounded: list[str]
    bogus_refs: list[int]
    calc_text: str | None
    versions: dict[str, dict] = field(default_factory=dict)  # article_id -> phien ban da dung
    hidden_contacts: int = 0
    hidden_docs: frozenset[str] | set[str] = frozenset()
    calc_failed: bool = False
    hidden_numbers: list[str] = field(default_factory=list)


@lru_cache(maxsize=1)
def _doc_index() -> dict:
    """Chi muc van ban (so hieu/ten -> doc_id, khoang hieu luc, tap Dieu) cho
    exact-lookup. Dung mot lan tu metadata Chroma."""
    col = embedder.get_chroma_collection()
    r = col.get(include=["metadatas"])
    def _den(v):
        s = str(v)
        return 99991231 if s in ("None", "", "OPEN_END") else int(v)
    entries = [(i.split("@")[0], m["so_hieu"], int(m["tu"]), _den(m.get("den")))
               for i, m in zip(r["ids"], r["metadatas"])]
    return build_doc_index(entries)


def _scoped_entry_ids(query: str, doc_id: str, as_of: int | None, k: int = 3) -> list[str]:
    """Tim vector GIOI HAN trong mot van ban (cho truong hop neu ten van ban ma
    khong neu Dieu)."""
    emb = embedder.embed_texts([query])[0]
    col = embedder.get_chroma_collection()
    where = {"doc_id": doc_id}
    if as_of is not None:
        where = {"$and": [{"doc_id": doc_id}, {"tu": {"$lte": as_of}}, {"den": {"$gt": as_of}}]}
    raw = col.query(query_embeddings=[emb], n_results=k, where=where)
    return [i.split("@")[0] for i in (raw.get("ids") or [[]])[0]]


def _exact_texts(ids: list[str], as_of: int | None) -> tuple[dict, dict]:
    """Text + phien ban cho cac id ghim. Uu tien ban tai `as_of`; neu khong co
    (van ban duoc neu dich danh da het hieu luc) thi lay ban moi nhat."""
    versions = embedder.get_versions(ids)
    texts, used = {}, {}
    for i in ids:
        vs = versions.get(i) or []
        v = (embedder.pick_version(vs, as_of) if as_of is not None else None) \
            or (max(vs, key=lambda x: x["tu"]) if vs else None)
        if v:
            texts[i], used[i] = v["text"], v
    return texts, used


def _answer_part(
    asked: str, explain_simply: bool = False, sub_queries: list[str] | tuple = (),
    as_of: int | None = None, stated: str = "",
) -> _PartAnswer | None:
    """Retrieval -> sinh -> hau xu ly tu choi -> resolve citation cho MOT cau
    hoi. None = khong tim duoc entry point nao. `sub_queries`: cac y cua cau
    nhieu y (spec 003 v2) - chi de TRUY HOI them, van sinh 1 lan cho ca cau.
    `stated`: loi NGUOI HOI tu go; so trong do chi bi canh bao, khong bi an."""
    max_articles = config.MAX_CONTEXT_ARTICLES
    # Khi rerank: fetch RONG hon (RERANK_FETCH_K) de cross-encoder co du ung
    # vien cham diem lai truoc khi cat max_articles.
    # Khong rerank: van fetch RONG bang so dieu se giu (max_articles),
    # khong phai 5 - de du gold dense lot vao ngu canh (loi that: 5 qua it).
    _entry_top_k = config.RERANK_FETCH_K if config.RERANK_ENABLED else max_articles
    # Bac cau tu vung loi thuong -> thuat ngu luat cho CA retrieval, rerank, prompt.
    question = expand_lay_terms(asked)
    sub_questions = [expand_lay_terms(q) for q in sub_queries]
    entry_points = find_entry_points(_hyde_query(question), top_k=_entry_top_k, as_of=as_of)
    legal_terms = lay_legal_terms(asked)
    if legal_terms:
        # Multi-query: chuoi thuat ngu THUAN khong bi tu doi thuong keo lech
        # (vd "nghi" keo ve Dieu nghi ngoi, che mat Dieu 125 "tu y bo viec").
        entry_points = _merge_entry_points(
            entry_points, find_entry_points("; ".join(legal_terms), top_k=_entry_top_k, as_of=as_of), _entry_top_k
        )
    if sub_questions:
        _entry_top_k += _SUB_QUERY_POOL * len(sub_questions)
        entry_points = _interleave(
            [entry_points] + [find_entry_points(q, top_k=_entry_top_k, as_of=as_of) for q in sub_questions],
            _entry_top_k, key=lambda ep: ep.article_id,
        )
    if not entry_points:
        return None

    # Cau can TINH (thue, tuoi huu): code tinh, LLM chi dien giai (7b tinh sai).
    calc, calc_failed = None, False
    try:
        calc = route_calculation(asked, as_of)
    except CalcUnavailable:
        calc_failed = True

    # Thu tu theo similarity giam dan (find_entry_points da sap) - GIU thu tu
    # nay, khong dung set, vi `rank_article_ids` phu thuoc vao no.
    ranked_entry_ids = [ep.article_id for ep in entry_points]
    entry_point_ids = set(ranked_entry_ids)

    with Neo4jClient() as client:
        traversal_result = traverse(client, sorted(entry_point_ids))
        # T028: xep hang roi CAT o max_articles (recall bao hoa o muc cat 10,
        # do tren 793 cau Zalo gold). Cat theo THU TU XEP HANG: entry point
        # truoc, roi Article traversal. Khi rerank: lay pool rong (RERANK_FETCH_K,
        # +_SUB_QUERY_POOL/y khi nhieu y) roi cross-encoder cham diem lai -> cat max_articles.
        _pool_limit = _entry_top_k if config.RERANK_ENABLED else max_articles
        # as_of: bo ban het hieu luc TRUOC khi cat pool de khong chiem cho.
        ranked_pool = rank_article_ids(
            ranked_entry_ids, traversal_result, limit=None if as_of is not None else _pool_limit
        )
        versions: dict[str, dict] = {}
        if as_of is not None:
            ranked_pool, versions = filter_valid_versions(ranked_pool, as_of)
            ranked_pool = ranked_pool[:_pool_limit]
        if as_of is not None:
            texts = {i: v["text"] for i, v in versions.items()}
        else:
            texts = embedder.get_texts(ranked_pool)
        if config.RERANK_ENABLED:
            # Nhieu y: xep hang rieng theo cau goc + tung y roi XEN KE -> moi y
            # chac chan co dieu tot nhat cua no trong ngu canh (FR-003).
            ranked_ids = _interleave(
                [rerank_ids(q, ranked_pool, texts, max_articles) for q in [question, *sub_questions]],
                max_articles,
            )
        else:
            ranked_ids = ranked_pool
        if calc:
            # Dieu luat lam can cu cho phep tinh PHAI co trong ngu canh de LLM trich.
            sources = calc.source_article_ids
            if as_of is not None:
                sources, source_versions = filter_valid_versions(sources, as_of)
                versions = {**versions, **source_versions}
                texts = {**texts, **{i: v["text"] for i, v in source_versions.items()}}
            else:
                texts = {**texts, **embedder.get_texts([i for i in sources if i not in texts])}
            ranked_ids = (sources + [i for i in ranked_ids if i not in sources])[:max_articles]
        if config.EXACT_LOOKUP_ENABLED:
            # Cau neu dich danh Dieu/van ban -> ghim len dau ngu canh truoc khi cat.
            ref = as_of if as_of is not None else today_int(config.TEMPORAL_TODAY)
            pins, sweep = build_pins(asked, _doc_index(), ref)
            for doc_id in sweep:
                pins += _scoped_entry_ids(question, doc_id, as_of)
            pins = _unique(pins)
            new_ids = [i for i in pins if i not in texts]
            if new_ids:
                if as_of is not None:
                    pin_texts, pin_versions = _exact_texts(new_ids, as_of)
                    versions = {**versions, **pin_versions}
                else:
                    pin_texts = embedder.get_texts(new_ids)
                texts = {**texts, **pin_texts}
            pins = [i for i in pins if i in texts]
            ranked_ids = _unique(pins + ranked_ids)[:max_articles]
        contexts = _classify_articles(client, set(ranked_ids), texts)
        # Temporal Resolver (GD2): soat hieu luc cac van ban trong ngu canh -
        # PHAI goi trong block `with` vi client dong sau day.
        context_doc_ids = {aid.split("_dieu-")[0] for aid in ranked_ids}
        temporal_warnings = _temporal_warnings(
            client, context_doc_ids, _today(), to_iso(as_of) if as_of is not None else None
        )

    calc_text = calc.text if calc else None
    prompt_question = question
    if sub_queries:
        prompt_question += "\nCâu hỏi gồm các ý (trả lời lần lượt từng ý; ý nào ngữ cảnh không có căn cứ thì nói rõ chưa tìm thấy, không suy đoán):\n" + "\n".join(f"- {q}" for q in sub_queries)
    prompt = _build_prompt(
        prompt_question, contexts, ranked_ids, calc_text, explain_simply,
        fmt_vn(as_of) if as_of is not None else None,
    )
    answer = _split_grouped_refs(_call_ollama(prompt))

    # (2) Tu choi SACH: cat bo phan bia sau dong tu choi.
    answer = _drop_bare_refusal(_strip_refusal_citations(_truncate_at_refusal(answer)))
    if config.REFUSAL_NLI_ENABLED and answer != _REFUSAL:
        answer = drop_answered_refusals(answer)
    refused = answer == _REFUSAL

    # Hau kiem so lieu tren answer THO (con [N], truoc khi viet lai citation).
    source_text = "\n".join([_block_body(c) for c in contexts.values() if c.content] + [calc_text or ""])
    bogus_refs = _bogus_block_refs(answer, len(ranked_ids))
    answer = _collapse_citation_dumps(answer)
    raw_answer = answer
    answer, hidden_contacts = hide_ungrounded_contacts(raw_answer, source_text)

    # (1) Map [N] -> article_id + viet lai [N] thanh "(Dieu X, doc)".
    cited_article_ids, _ = _resolve_citations(answer, ranked_ids)
    # Chi doi chieu voi Dieu DUOC TRICH: so nam o Dieu khac thi trich dan khong chung minh duoc.
    # ponytail: xet chung ca cau tra loi, khong bat duoc so gan nham [N] giua hai Dieu cung duoc
    # trich; xet tung cau thi bao nham nhieu vi 7b hay dat [N] lech cau.
    # Dau cham ngan so cuoi Dieu nay ghep voi so dau Dieu kia ("5 triệu" + "500 nghìn").
    cited_text = "\n.\n".join([_block_body(contexts[a]) for a in cited_article_ids] + [calc_text or ""])
    answer, hidden_numbers = hide_ungrounded_sentences(answer, cited_text, stated)
    ungrounded = ungrounded_numbers(answer, cited_text)  # so con HIEN: nguoi hoi neu, hoac vat qua hai dong
    hidden_docs = _docs_in_hidden_links(raw_answer, answer)
    _, answer = _resolve_citations(answer, ranked_ids, versions)
    return _PartAnswer(
        answer=answer, refused=refused, cited_article_ids=cited_article_ids,
        ranked_ids=ranked_ids, contexts=contexts, entry_point_ids=entry_point_ids,
        edges=traversal_result.edges, context_doc_ids=context_doc_ids,
        temporal_warnings=temporal_warnings, ungrounded=ungrounded,
        bogus_refs=bogus_refs, calc_text=calc_text, hidden_contacts=hidden_contacts,
        hidden_docs=hidden_docs, calc_failed=calc_failed, hidden_numbers=hidden_numbers,
        versions={i: versions[i] for i in ranked_ids if i in versions},
    )


def _unique(items) -> list:
    out = []
    for item in items:
        if item not in out:
            out.append(item)
    return out


def _finalize(parts: list[_PartAnswer], answer: str, asked: str, ad: ApplicableDate | None = None) -> dict:
    """Gan canh bao (1 lan cho ca cau tra loi) + nhan can cu + dung response.
    Nhieu phan -> trich dan/ngu canh/canh bao la HOP cac phan."""
    refused = all(p.refused for p in parts)
    entry_point_ids = set().union(*(p.entry_point_ids for p in parts))
    context_doc_ids = set().union(*(p.context_doc_ids for p in parts))
    ungrounded = _unique(n for p in parts for n in p.ungrounded)
    bogus_refs = _unique(n for p in parts for n in p.bogus_refs)
    temporal_warnings = sorted(
        _unique(w for p in parts for w in p.temporal_warnings), key=lambda w: w["so_hieu"]
    )

    picked = {a: v for p in parts for a, v in p.versions.items()}
    # Guardrail: bat slug LLM lo go (ngoai [N]) ma khong co trong ngu canh.
    plain = answer
    for v in picked.values():  # hau to trich dan do he thong sinh -> khong dua vao guard
        plain = plain.replace(version_suffix(v), "")
    guarded, hallucinated = _guard_hallucinated_citations(
        plain, context_doc_ids, set().union(*(p.hidden_docs for p in parts))
    )
    answer += guarded[len(plain):]
    if ungrounded and not refused:
        answer += _UNGROUNDED_WARNING.format(nums=", ".join(ungrounded))
    hidden_numbers = _unique(n for p in parts for n in p.hidden_numbers)
    if hidden_numbers:
        answer += _HIDDEN_NUMBERS_WARNING
    hidden_contacts = any(p.hidden_contacts for p in parts)
    if hidden_contacts:
        answer += _HIDDEN_CONTACT_WARNING
    calc_failed = any(p.calc_failed for p in parts)
    if calc_failed:
        answer += _CALC_FAILED_WARNING
    if bogus_refs:
        answer += _BOGUS_REF_WARNING.format(refs=", ".join(f"[{n}]" for n in bogus_refs))
    # Gan canh bao phap ly neu van ban trong ngu canh co van de hieu luc.
    if temporal_warnings and not refused:
        answer += _TEMPORAL_WARNING.format(
            lines="\n".join(f"- {w['message']}" for w in temporal_warnings)
        )

    cited_article_ids = _unique(a for p in parts for a in p.cited_article_ids)
    notes: list[str] = []
    upcoming: list[str] = []
    if ad and not refused:
        cited_versions = embedder.get_versions(cited_article_ids) if cited_article_ids else {}
        if ad.source == "mac_dinh":
            notes = transition_notes(cited_versions, ad, config.TRANSITION_WARNING_MONTHS)
        estimates = estimate_notes(cited_versions, ad)
        upcoming = upcoming_notes(cited_versions, today_int(config.TEMPORAL_TODAY), _repeal_to_gov())
        future = [_FUTURE_ASKED.format(ngay=fmt_vn(ad.requested))] if upcoming and ad.source == "tuong_lai" else []
        answer += "".join(f"\n\n{n}" for n in notes + estimates + upcoming + future)
        temporal_warnings += [{"kind": "uoc_luong", "so_hieu": "", "message": n} for n in estimates]
        answer = f"{date_header(ad)}\n\n{answer}"

    # Theo THU TU XEP HANG (khong phai sorted() theo chu cai): entry point
    # truoc roi Article traversal - de nguoi doc thay dung thu tu uu tien
    # ma he thong da dung, va de khop voi thu tu trong prompt.
    citation_path = _unique(
        {
            "article_id": article_id,
            "is_entry_point": article_id in entry_point_ids,
            "is_external": p.contexts[article_id].is_external,
            "is_preview": p.contexts[article_id].is_preview,
            **{k: picked[article_id][k] for k in ("version_id", "tu", "den") if k in picked.get(article_id, {})},
        }
        for p in parts
        for article_id in p.ranked_ids
    )
    edges_used = [
        {
            "from_article_id": edge.from_article_id,
            "to_id": edge.to_id,
            "relationship_type": edge.relationship_type,
        }
        for p in parts
        for edge in p.edges
    ]
    if len(parts) > 1:
        edges_used = _unique(edges_used)

    # Nhan can cu (muon tu NK support): muc yeu nhat trong cac tin hieu tren.
    label = evidence_label(
        hallucinated=hallucinated, ungrounded=ungrounded + hidden_numbers,
        temporal_warnings=temporal_warnings, citation_path=citation_path,
        cited_has_full_text=[
            bool((c.content or "").strip()) and not c.is_preview
            for p in parts for c in map(p.contexts.get, p.cited_article_ids)
        ],
    )
    if (hidden_contacts or calc_failed) and label == CO_CAN_CU:
        label = CAN_KIEM_CHUNG
    if bogus_refs:  # dau ra hong -> khong bao gio xanh/vang
        label = CHUA_DU_CAN_CU

    calc_texts = [p.calc_text for p in parts if p.calc_text]
    return {
        "answer": answer,
        "cited_article_ids": cited_article_ids,
        "citation_path": citation_path,
        "edges_used": edges_used,
        "hallucinated_citations": hallucinated,
        "temporal_warnings": temporal_warnings,
        "ungrounded_numbers": ungrounded,
        "hidden_numbers": hidden_numbers,  # khong dua len giao dien: chi de log/do luong
        "evidence_label": label,
        "evidence_label_text": LABEL_TEXT[label],
        "calculation": "\n\n".join(calc_texts) or None,
        "standalone_question": asked,
        **_date_fields(ad, notes, upcoming),
    }


def _date_fields(ad: ApplicableDate | None, notes: list[str], upcoming: list[str] = ()) -> dict:
    if ad is None:
        return {}
    return {"ngay_ap_dung": to_iso(ad.value), "nguon_ngay": ad.source, "canh_bao_chuyen_tiep": notes,
            "canh_bao_sap_hieu_luc": list(upcoming)}


_FUTURE_ASKED = ("Câu hỏi nêu thời điểm {ngay}: hiện quy định mới chưa có hiệu lực, "
                 "câu trả lời trên theo quy định đang áp dụng.")

_repeal_to_gov = lru_cache(maxsize=1)(repeal_to_gov_ids)


_OUT_OF_COVERAGE = (
    "Hệ thống chỉ có dữ liệu pháp luật từ ngày {ngay}. Với sự việc xảy ra trước thời điểm này, "
    "vui lòng tra cứu văn bản pháp luật có hiệu lực khi đó hoặc hỏi cơ quan BHXH/Lao động địa phương."
)


def _applicable_date(asked: str) -> ApplicableDate:
    today = today_int(config.TEMPORAL_TODAY)
    try:
        return resolve_applicable_date(
            asked, lambda p, s: call_ollama_json(p, s, _OLLAMA_TIMEOUT_SECONDS), today
        )
    except Exception as exc:
        # Chi ghi loai loi: noi dung loi co the kem cau hoi (hien phap Dieu 10).
        logger.error("resolve_applicable_date failed (%s); using today", type(exc).__name__)
        return ApplicableDate(today, "mac_dinh")


def _not_found_response(asked: str) -> dict:
    return {
        "answer": _NOT_FOUND_ANSWER,
        "cited_article_ids": [],
        "citation_path": [],
        "edges_used": [],
        "hallucinated_citations": [],
        "temporal_warnings": [],
        "ungrounded_numbers": [],
        "hidden_numbers": [],
        "evidence_label": CHUA_DU_CAN_CU,
        "evidence_label_text": LABEL_TEXT[CHUA_DU_CAN_CU],
        "standalone_question": asked,
    }


UNSURE_LABEL = f"[{UNSURE}]"
_MASKED_NUMBER_NOTE = (
    "\n\nℹ️ Câu hỏi có một dãy số không rõ là gì nên đã được che để bảo vệ thông tin cá nhân. "
    "Nếu đó là số tiền, hãy ghi kèm đơn vị, ví dụ \"15 triệu\" hoặc \"15.000.000 đồng\"."
)


def _analyze_question(asked: str) -> Analysis | None:
    if not config.DECOMPOSE_ENABLED or not looks_multi_part(asked):
        return None
    analysis = analyze(
        asked,
        lambda prompt, schema: call_ollama_json(prompt, schema, _OLLAMA_TIMEOUT_SECONDS),
        config.DECOMPOSE_MAX_PARTS,
    )
    return analysis if analysis and analysis.kind != "don" else None


@app.post("/chat", dependencies=[Depends(_require_token)])
def chat(request: ChatRequest) -> dict:
    """POST /chat (spec.md FR-006, User Story 1): tra loi cau hoi phap luat
    tieng Viet, kem citation path (danh sach Article da dung + relationship
    da traverse) de con nguoi kiem chung duoc.

    Cau nhieu y (specs/003 v2, co DECOMPOSE_ENABLED) -> tach y de TRUY HOI
    them cho tung y, van sinh 1 lan; moi loi o buoc tach -> luong 1 y.

    Khong co entry point nao tim duoc -> tra ve som (HTTP 200, answer giai
    thich) - `traverse`/`_call_ollama`/Neo4jClient KHONG duoc goi (khong co
    gi de traverse/tra loi tu)."""
    question, history = request.question, request.history[-MAX_HISTORY_MESSAGES:]
    # Luot cu: model khong doc, chi de biet so nao do nguoi hoi neu -> doc phan dau la du.
    older = [t.content[:MAX_HISTORY_CHARS] for t in request.history[:-MAX_HISTORY_MESSAGES] if t.role == "user"]
    note = ""
    if config.PII_MASK_ENABLED:
        question = mask_pii(question)
        if UNSURE_LABEL in question and UNSURE_LABEL not in request.question:
            note = _MASKED_NUMBER_NOTE
        history = [t.model_copy(update={"content": mask_pii(t.content)}) for t in history]
        older = [mask_pii(text) for text in older]
    # Them dau sau khi che: model va kho chi thay ban da che.
    asked, explain_simply = _condense_question(reaccent(question), history)
    asked = reaccent(asked)  # "giai thich lai" lay cau cu tu history: ban client gui len van khong dau
    typed = [question, *older, *(t.content for t in history if t.role == "user")]
    # Tat phien ban (kho v1): khong ngay ap dung, khong loc tu/den, khong ghi chu phien ban.
    applicable = _applicable_date(asked) if config.TEMPORAL_ENABLED else None
    if applicable is not None:
        try:
            coverage_start = to_int(config.TEMPORAL_COVERAGE_START)
        except Exception:
            logger.exception("invalid TEMPORAL_COVERAGE_START; skipping coverage check")
            coverage_start = 0
        if applicable.value < coverage_start:
            out = _not_found_response(asked)
            out["answer"] = _OUT_OF_COVERAGE.format(ngay=fmt_vn(coverage_start))
            out.update(_date_fields(applicable, []))
            return out
    analysis = _analyze_question(asked)
    part = _answer_part(
        asked, explain_simply, analysis.parts if analysis else (),
        as_of=applicable.value if applicable else None,
        # Khong dung `asked`: cau viet lai do LLM soan co the mang so cua bot.
        # Kem ban co dau: "hai muoi ngay" chi doc duoc thanh 20 khi da them dau.
        stated="\n".join([*typed, *map(reaccent, typed)]),
    )
    if part is None:
        out = _not_found_response(asked)
    else:
        out = _finalize([part], part.answer, asked, applicable)
    out["answer"] += note
    return out
