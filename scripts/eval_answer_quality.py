# -*- coding: utf-8 -*-
"""eval_answer_quality.py: đo CHẤT LƯỢNG CÂU TRẢ LỜI (không chỉ retrieval).

Cả quá trình trước chỉ đo recall của retrieval. Script này chạy FULL pipeline
`app.serving.api.chat()` trên bộ câu đa-điều rồi chấm bằng tín hiệu khách quan
(tái dùng output pipeline + parse citation trong câu trả lời) để làm BASELINE
trước khi tối ưu prompt/hậu kiểm.

Chấm mỗi câu:
  - gold vào ngữ cảnh (retrieval đưa được bao nhiêu gold vào citation_path)
  - gold ĐƯỢC TRÍCH trong câu trả lời (LLM có thực sự dẫn Điều gold không)
  - bịa trích dẫn (hallucinated_citations), số liệu không căn cứ (ungrounded)
  - nhãn căn cứ xanh/vàng/đỏ, tỉ lệ từ chối "Chưa tìm thấy..."

CHỈ ĐO — không ghi gì vào Chroma/Neo4j. Ollama được gọi để sinh câu trả lời.

CÁCH DÙNG:
    python -m scripts.eval_answer_quality
    python -m scripts.eval_answer_quality --sets 20   # chỉ bộ 20
"""
from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter
from pathlib import Path

from app.serving.api import ChatRequest, chat
from app.serving.evidence import CO_CAN_CU, CAN_KIEM_CHUNG, CHUA_DU_CAN_CU

_REFUSAL = "Chưa tìm thấy quy định cụ thể trong dữ liệu"


def _load(path: str) -> list[dict]:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = d["questions"] if isinstance(d, dict) else d
    out = []
    for r in rows:
        q = r.get("q") or r.get("question")
        gold = r.get("gold") or r.get("gold_article_ids") or []
        if q and gold:
            out.append({"q": q, "gold": list(gold)})
    return out


def _cited_in_answer(answer: str, article_id: str) -> bool:
    """gold `{doc}_dieu-{n}` được coi là ĐƯỢC TRÍCH nếu câu trả lời chứa CẢ
    phần doc (vd '41-2024-qh15') LẪN 'Điều {n}' (biên từ, để 'Điều 7' không
    khớp 'Điều 70'). Heuristic baseline, có thể false-positive khi cùng doc
    nhiều điều — đủ dùng làm mốc so sánh trước/sau."""
    m = re.match(r"(.+)_dieu-(\d+)$", article_id)
    if not m:
        return article_id in answer
    doc, n = m.group(1), m.group(2)
    has_doc = doc.lower() in answer.lower()
    has_dieu = re.search(rf"điều\s*0*{n}\b", answer, re.IGNORECASE) is not None
    return has_doc and has_dieu


def _score(qs: list[dict]) -> dict:
    tot_gold = sum(len(q["gold"]) for q in qs)
    ctx_hit = cited_hit = 0
    complete_cited = 0
    n_hallu = n_ungrounded = n_refuse = n_error = 0
    tot_cited = 0  # tong so dieu LLM trich (du dung/sai) -> tinh precision
    labels = Counter()
    detail = []
    for q in qs:
        gold = set(q["gold"])
        try:
            res = chat(ChatRequest(question=q["q"]))
        except Exception as e:  # Ollama timeout/loi mang -> ghi nhan, khong crash ca run
            n_error += 1
            detail.append({"q": q["q"][:70], "gold": q["gold"], "error": str(e)[:80]})
            continue
        answer = res["answer"]
        ctx_ids = {c["article_id"] for c in res["citation_path"]}
        g_in_ctx = gold & ctx_ids
        cited_ids = set(res.get("cited_article_ids", []))
        g_cited = gold & cited_ids
        tot_cited += len(cited_ids)
        ctx_hit += len(g_in_ctx)
        cited_hit += len(g_cited)
        complete_cited += (len(g_cited) == len(gold))
        n_hallu += bool(res["hallucinated_citations"])
        n_ungrounded += bool(res["ungrounded_numbers"])
        n_refuse += (_REFUSAL in answer)
        labels[res["evidence_label"]] += 1
        detail.append({
            "q": q["q"][:70], "gold": q["gold"],
            "gold_in_ctx": sorted(g_in_ctx), "gold_cited": sorted(g_cited),
            "hallucinated": res["hallucinated_citations"],
            "ungrounded": res["ungrounded_numbers"],
            "label": res["evidence_label"],
            "cited": sorted(cited_ids),
            "answer": answer[:700],
        })
    return {
        "n": len(qs), "tot_gold": tot_gold,
        "ctx_hit": ctx_hit, "cited_hit": cited_hit,
        "complete_cited": complete_cited,
        "n_hallu": n_hallu, "n_ungrounded": n_ungrounded, "n_refuse": n_refuse,
        "n_error": n_error, "tot_cited": tot_cited, "labels": dict(labels), "detail": detail,
    }


def _print(name: str, r: dict) -> None:
    n, tg = r["n"], r["tot_gold"]
    print(f"\n===== {name} ({n} câu, {tg} gold) =====")
    print(f"  gold vào ngữ cảnh (retrieval): {r['ctx_hit']}/{tg} ({r['ctx_hit']/tg:.0%})")
    print(f"  gold ĐƯỢC TRÍCH trong trả lời: {r['cited_hit']}/{tg} ({r['cited_hit']/tg:.0%})")
    tc = r.get("tot_cited", 0)
    print(f"  độ chính xác trích (đúng/tổng trích): {r['cited_hit']}/{tc}" + (f" ({r['cited_hit']/tc:.0%})" if tc else " (n/a)"))
    print(f"  câu trích ĐỦ gold:             {r['complete_cited']}/{n} ({r['complete_cited']/n:.0%})")
    print(f"  câu bịa trích dẫn:             {r['n_hallu']}/{n}")
    print(f"  câu có số liệu không căn cứ:   {r['n_ungrounded']}/{n}")
    print(f"  câu từ chối ('chưa tìm thấy'): {r['n_refuse']}/{n}")
    print(f"  câu lỗi (Ollama timeout...):   {r.get('n_error',0)}/{n}")
    lb = r["labels"]
    print(f"  nhãn căn cứ: 🟢{lb.get(CO_CAN_CU,0)}  🟡{lb.get(CAN_KIEM_CHUNG,0)}  🔴{lb.get(CHUA_DU_CAN_CU,0)}")


def main() -> None:
    import app.serving.api as _api  # noi timeout CHI cho eval (khong doi config prod)
    _api._OLLAMA_TIMEOUT_SECONDS = max(getattr(_api, "_OLLAMA_TIMEOUT_SECONDS", 60), 300)
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", choices=["20", "7", "all"], default="all")
    args = ap.parse_args()

    sets = []
    if args.sets in ("20", "all"):
        sets.append(("BỘ 20 (multi-article)", "data/eval/_multi_expanded.json"))
    if args.sets in ("7", "all"):
        sets.append(("BỘ 7 (multi-article)", "data/eval/_multi7.json"))

    all_detail = {}
    t0 = time.time()
    for name, path in sets:
        r = _score(_load(path))
        _print(name, r)
        all_detail[name] = r["detail"]
    print(f"\n⏱️ {time.time()-t0:.0f}s tổng.")

    out = Path("scripts/.eval_answer_quality.json")
    out.write_text(json.dumps(all_detail, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Chi tiết từng câu -> {out}")


if __name__ == "__main__":
    main()
