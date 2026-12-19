"""Tra thang Dieu/van ban duoc NEU TEN trong cau hoi (exact-citation lookup).

Bai toan: duong vector bo sot khi nguoi dung hoi dich danh mot Dieu/van ban
("Dieu 64 Luat BHXH", "theo Nghi dinh 158/2025"). O day bat cac trich dan hien
va ghim thang Dieu/van ban do len dau ngu canh truoc reranker.

Logic THUAN (parse/resolve/build) tach khoi glue infra (Chroma/Neo4j o api.py)
de test offline. Bat bang co EXACT_LOOKUP_ENABLED; tat -> api.py khong goi.

Nguyen tac:
- So hieu HIEN (day du "41/2024/QH15" hoac dang "Nghi dinh 158/2025"): ghim
  DUNG van ban do, ke ca da het hieu luc (ton trong viec nguoi dung neu dich
  danh; lop canh bao hieu luc san se bao "het hieu luc").
- Ten goi ("Luat BHXH", "Bo luat Lao dong"): chon phien ban theo ngay ap dung.
- "Dieu N" khong kem van ban -> BO (mo ho: moi luat deu co Dieu N).
"""
from __future__ import annotations

import collections
import re
import unicodedata
from dataclasses import dataclass

from scripts.check_change_catalog import norm_so_hieu

OPEN_END = 99991231

# Ten goi -> so hieu CA HO van ban (du phien ban). CHI nhan khi co tien to
# "luat"/"bo luat" (tranh "co quan BHXH", "dong BHXH" bi coi la trich dan luat).
# Ten lay tu slug chinh thuc vbpl.vn trong corpus_manifest.json.
NAME_ALIASES: dict[str, tuple[str, ...]] = {
    "luat bao hiem xa hoi": ("58/2014/QH13", "41/2024/QH15"),
    "luat bhxh": ("58/2014/QH13", "41/2024/QH15"),
    "bo luat lao dong": ("10/2012/QH13", "45/2019/QH14"),
    "luat viec lam": ("38/2013/QH13", "74/2025/QH15"),
    "luat an toan ve sinh lao dong": ("84/2015/QH13",),
    "luat bao hiem y te": ("25/2008/QH12",),
    "luat bhyt": ("25/2008/QH12",),
    "luat cong doan": ("50/2024/QH15",),
    "luat thue thu nhap ca nhan": ("109/2025/QH15",),
}

# segment 3 co ca chu lan so ("QH15") va gach ("NĐ-CP", "TT-BLDTBXH"); phai bat dau bang chu
_SO_HIEU_RE = re.compile(r"\d{1,4}/\d{4}/[A-Za-zĐđ][A-Za-zĐđ0-9-]+")
_PARTIAL_RE = re.compile(
    r"(?:nghị định|thông tư|luật|bộ luật|quyết định)\s+(?:số\s+)?(\d{1,4})/(\d{4})(?!/)",
    re.IGNORECASE,
)
_DIEU_RE = re.compile(r"(?:điều)\s+(\d{1,4}[a-zđ]?)", re.IGNORECASE)


def _fold(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


@dataclass(frozen=True)
class _Mention:
    start: int
    kind: str          # "so_hieu" | "partial" | "alias"
    value: object      # so_hieu str | (so, nam) | alias key


def _doc_mentions(question: str) -> list[_Mention]:
    """Moi lan nhac toi mot van ban, kem vi tri (de gan Dieu gan nhat)."""
    out: list[_Mention] = []
    spans: list[tuple[int, int]] = []
    for m in _SO_HIEU_RE.finditer(question):
        out.append(_Mention(m.start(), "so_hieu", m.group(0)))
        spans.append((m.start(), m.end()))
    for m in _PARTIAL_RE.finditer(question):
        # bo neu nam trong mot so hieu day du da bat (vd "...158/2025/ND-CP")
        if any(a <= m.start(1) < b for a, b in spans):
            continue
        out.append(_Mention(m.start(), "partial", (m.group(1), m.group(2))))
    folded = _fold(question)
    for alias in NAME_ALIASES:
        i = folded.find(alias)
        while i != -1:
            # "Luat BHXH 58/2014/QH13": so hieu ngay sau ten goi se dinh ro phien
            # ban -> bo alias, giu so hieu (tranh chon lech phien ban theo ngay).
            after = i + len(alias)
            if not any(0 <= s.start - after <= 6 for s in out if s.kind in ("so_hieu", "partial")):
                out.append(_Mention(i, "alias", alias))
            i = folded.find(alias, i + 1)
    return out


def _pick_by_date(doc_ids: list[str], ranges: dict[str, tuple[int, int]], ref: int) -> str | None:
    """Chon van ban co hieu luc tai `ref`; khong co thi lay ban moi nhat (max den)."""
    if not doc_ids:
        return None
    for d in doc_ids:
        tu, den = ranges.get(d, (0, OPEN_END))
        if tu <= ref < den:
            return d
    return max(doc_ids, key=lambda d: ranges.get(d, (0, OPEN_END))[1])


def _resolve(mention: _Mention, doc_index: dict, ref: int) -> str | None:
    so_hieu_to_doc = doc_index["so_hieu_to_doc"]
    if mention.kind == "so_hieu":
        # Nguoi dung neu dich danh van ban -> ghim dung no, khong chon theo ngay.
        return so_hieu_to_doc.get(norm_so_hieu(mention.value))
    if mention.kind == "partial":
        so, nam = mention.value
        docs = doc_index["partial_to_docs"].get((str(int(so)), nam), [])
        if len(docs) == 1:
            return docs[0]  # dich danh, 1 ket qua -> ghim nguyen
        return _pick_by_date(docs, doc_index["ranges"], ref) if docs else None
    # alias: chon phien ban theo ngay ap dung
    docs = [d for sh in NAME_ALIASES[mention.value]
            if (d := so_hieu_to_doc.get(norm_so_hieu(sh)))]
    return _pick_by_date(docs, doc_index["ranges"], ref)


def build_pins(question: str, doc_index: dict, ref: int) -> tuple[list[str], list[str]]:
    """(article_id duoc ghim, doc_id quet-ca-van-ban). THUAN theo `doc_index`.

    - Moi "Dieu N" gan vao van ban nhac GAN NHAT; khong co van ban nao -> bo.
    - Van ban co >=1 Dieu gan -> ghim cac Dieu do (neu Dieu ton tai).
    - Van ban khong Dieu nao gan -> quet ca van ban (tim vector trong rieng no).
    `ref`: ngay ap dung (YYYYMMDD int) de chon phien ban cho ten goi.
    """
    mentions = _doc_mentions(question)
    if not mentions:
        return [], []
    # Gop theo doc_id da phan giai (mot van ban nhac nhieu lan = 1 quyet dinh).
    doc_of = {m: _resolve(m, doc_index, ref) for m in mentions}
    order: list[str] = []
    attached: dict[str, list[str]] = {}
    for m in mentions:
        d = doc_of[m]
        if d is not None and d not in attached:
            attached[d] = []
            order.append(d)
    if not order:
        return [], []
    for mm in _DIEU_RE.finditer(question):
        pos, num = mm.start(1), mm.group(1)
        nearest = min((m for m in mentions if doc_of[m] is not None), key=lambda m: abs(m.start - pos))
        attached[doc_of[nearest]].append(num)
    articles = doc_index["articles"]
    pins: list[str] = []
    sweep: list[str] = []
    for doc_id in order:
        nums = attached[doc_id]
        if nums:
            for n in nums:
                aid = f"{doc_id}_dieu-{n}"
                if aid in articles and aid not in pins:
                    pins.append(aid)
        else:
            sweep.append(doc_id)
    return pins, sweep


def build_doc_index(entries) -> dict:
    """Dung doc_index tu (article_id_khong_version, so_hieu, tu:int, den:int).

    Goi mot lan tu metadata Chroma (api.py). article_id da chuan hoa doc_id.
    """
    entries = list(entries)
    articles = {aid for aid, *_ in entries}
    counts = collections.Counter(aid.split("_dieu-")[0] for aid in articles)
    so_hieu_docs: dict[str, set[str]] = {}
    partial_to_docs: dict[tuple[str, str], list[str]] = {}
    ranges: dict[str, tuple[int, int]] = {}
    for aid, so_hieu, tu, den in entries:
        doc_id = aid.split("_dieu-")[0]
        so_hieu_docs.setdefault(norm_so_hieu(so_hieu), set()).add(doc_id)
        parts = so_hieu.split("/")  # so hieu goc con dau "/" de lay (so, nam)
        if len(parts) >= 2 and parts[0].strip().isdigit():
            key = (str(int(parts[0])), parts[1].strip())
            docs = partial_to_docs.setdefault(key, [])
            if doc_id not in docs:
                docs.append(doc_id)
        tu, den = int(tu), int(den)
        lo, hi = ranges.get(doc_id, (tu, den))
        ranges[doc_id] = (min(lo, tu), max(hi, den))
    # So hieu trung nhieu doc_id (vd ban hop nhat mang cung so hieu) -> giu ban
    # co NHIEU Dieu nhat (luat that, khong phai stub/kiem-cho).
    so_hieu_to_doc = {sh: max(ds, key=lambda d: counts[d]) for sh, ds in so_hieu_docs.items()}
    return {"so_hieu_to_doc": so_hieu_to_doc, "partial_to_docs": partial_to_docs,
            "ranges": ranges, "articles": articles}
