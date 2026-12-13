"""Đo bộ phân luồng câu nhiều ý (specs/003 SC-005) trên các lượt longconv.

Nhãn thật: lượt `loai == "nhieu_y"` là nhiều ý, còn lại 1 ý. Chạy trên
`cau_doc_lap` (câu đã độc lập — đúng đầu vào của bước tách sau condense).
Chỉ gọi bước phân tích (~3s/lượt có liên từ), không chạy retrieval/sinh.

    python -m scripts.eval_router                 # ~20-30 phút
    python -m scripts.eval_router --limit 40      # thử nhanh
"""
import argparse
import json
import time
from collections import Counter
from pathlib import Path

from app import config
from app.serving.decompose import analyze, call_ollama_json, looks_multi_part

_OUT = Path("scripts/.eval_router.json")


def route(question: str, call_json) -> str:
    if not looks_multi_part(question):
        return "don"
    analysis = analyze(question, call_json, config.DECOMPOSE_MAX_PARTS)
    return analysis.kind if analysis else "loi"


def summarize(rows: list[dict]) -> dict:
    multi = [r for r in rows if r["gold_multi"]]
    single = [r for r in rows if not r["gold_multi"]]
    predicted_multi = lambda r: r["route"] in ("doc_lap", "noi_tiep")  # noqa: E731
    correct = sum(predicted_multi(r) == r["gold_multi"] for r in rows)
    return {
        "n": len(rows),
        "accuracy": correct / len(rows) if rows else 0.0,
        "multi_recall": sum(map(predicted_multi, multi)) / len(multi) if multi else 0.0,
        "single_misrouted": sum(map(predicted_multi, single)) / len(single) if single else 0.0,
        "routes": dict(Counter(r["route"] for r in rows)),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    convs = json.loads(Path("data/eval/long_conversations.json").read_text(encoding="utf-8"))["conversations"]
    turns = [
        (f"{c['id']}#{i}", t) for c in convs for i, t in enumerate(c["luot"], 1) if t.get("cau_doc_lap")
    ]
    if args.limit:
        turns = turns[: args.limit]
    rows = []
    started = time.time()
    for n, (turn_id, t) in enumerate(turns, 1):
        q = t["cau_doc_lap"]
        rows.append({"id": turn_id, "q": q, "gold_multi": t["loai"] == "nhieu_y", "route": route(q, call_ollama_json)})
        if n % 25 == 0:
            print(f"{n}/{len(turns)} ({time.time() - started:.0f}s)", flush=True)
    summary = summarize(rows)
    _OUT.write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print("Nhiều ý bị coi là 1 ý:")
    for r in rows:
        if r["gold_multi"] and r["route"] not in ("doc_lap", "noi_tiep"):
            print(f"  {r['id']} [{r['route']}] {r['q'][:120]}")
    print("1 ý bị đẩy sang nhiều ý:")
    for r in rows:
        if not r["gold_multi"] and r["route"] in ("doc_lap", "noi_tiep"):
            print(f"  {r['id']} [{r['route']}] {r['q'][:120]}")


if __name__ == "__main__":
    main()
