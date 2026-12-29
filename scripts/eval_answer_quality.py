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
    python -m scripts.eval_answer_quality --sets multipart  # 15 câu nhiều ý, đo tỉ lệ ý được trả lời
    python -m scripts.eval_answer_quality --sets followup   # 10 hội thoại hỏi tiếp: có vs không lịch sử
    python -m scripts.eval_answer_quality --sets big  # ~145 câu có gold + 15 câu ngoài phạm vi (~2-3h)
    python -m scripts.eval_answer_quality --sets longconv  # 69 hội thoại dài, chấm theo loại lượt (~7h)
    python -m scripts.eval_answer_quality --sets longconv --resume  # chạy tiếp sau khi bị ngắt
    python -m scripts.eval_answer_quality --sets longconv --ids ids.json  # chỉ chấm các lượt trong danh sách
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from collections import Counter
from pathlib import Path

from app.serving.api import ChatRequest, chat
from app.serving.evidence import CO_CAN_CU, CAN_KIEM_CHUNG, CHUA_DU_CAN_CU

_REFUSAL = "Chưa tìm thấy quy định cụ thể trong dữ liệu"

# Checkpoint tung luot: run dai bi ngat -> `--resume` bo qua luot da cham, khong goi lai LLM.
# ponytail: key chi gom (cau hoi, lich su), khong gom config/code pipeline -> doi prompt/HyDE thi chay lai KHONG --resume.
_CACHE_PATH = Path("scripts/.eval_answer_quality.cache.jsonl")
_CACHED_FIELDS = ("answer", "cited_article_ids", "hallucinated_citations", "ungrounded_numbers",
                  "hidden_numbers", "evidence_label", "standalone_question")
_cache: dict[str, dict] = {}


def _cache_key(question: str, history: list) -> str:
    return hashlib.sha1(json.dumps([question, history], ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def _load_cache() -> None:
    if not _CACHE_PATH.exists():
        return
    for line in _CACHE_PATH.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:  # dong cuoi ghi do khi bi kill
            continue
        _cache[row["key"]] = row["res"]


def _chat_cached(question: str, history: list) -> dict:
    key = _cache_key(question, history)
    if key in _cache:
        return _cache[key]
    res = chat(ChatRequest(question=question, history=history))
    keep = {k: res.get(k) for k in _CACHED_FIELDS}
    keep["citation_path"] = [{"article_id": c["article_id"]} for c in res["citation_path"]]
    _cache[key] = keep
    with _CACHE_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"key": key, "res": keep}, ensure_ascii=False) + "\n")
    return keep


def _load(path: str) -> list[dict]:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = d["questions"] if isinstance(d, dict) else d
    out = []
    for r in rows:
        q = r.get("q") or r.get("question")
        parts = r.get("parts", [])
        gold = r.get("gold") or r.get("gold_article_ids") or sorted({g for p in parts for g in p["gold"]})
        if q and gold:
            out.append({"q": q, "gold": list(gold), "parts": parts, "history": r.get("history", [])})
    return out


def _load_out_of_scope(path: str) -> list[dict]:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))["questions"]
    return [{"q": r["question"], "history": []} for r in rows if r.get("type") == "out_of_scope"]


def _load_longconv(path: str) -> tuple[dict[str, list[dict]], list[dict]]:
    """Mỗi lượt (bỏ xa_giao) thành 1 câu chấm; lịch sử = các lượt trước với câu
    trả lời THAM CHIẾU (kiểu MTRAG) để lỗi lượt trước không dồn sang lượt sau.
    Trả về (lượt có gold nhóm theo loại, lượt ngoài phạm vi)."""
    by_kind: dict[str, list[dict]] = {}
    out_of_scope = []
    for c in json.loads(Path(path).read_text(encoding="utf-8"))["conversations"]:
        history = []
        for i, t in enumerate(c["luot"], 1):
            row = {"q": t["user"], "gold": t["gold"], "parts": [], "history": list(history),
                   "ref": t["cau_doc_lap"], "id": f"{c['id']}#{i}"}
            if t["loai"] == "ngoai_pham_vi":
                out_of_scope.append(row)
            elif t["loai"] != "xa_giao" and t["gold"]:
                by_kind.setdefault(t["loai"], []).append(row)
            history += [{"role": "user", "content": t["user"]}, {"role": "assistant", "content": t["assistant"]}]
    return by_kind, out_of_scope


def _score_out_of_scope(questions: list[dict]) -> None:
    """Câu ngoài phạm vi: ĐÚNG khi hệ thống từ chối hoặc gắn nhãn 🔴 thay vì bịa luật."""
    ok = 0
    for row in questions:
        q = row["q"]
        try:
            res = _chat_cached(q, row["history"])
        except Exception as e:
            print(f"  ❌ lỗi: {q[:50]} ({str(e)[:60]})")
            continue
        handled = _REFUSAL in res["answer"] or res["evidence_label"] == CHUA_DU_CAN_CU
        ok += handled
        if not handled:
            print(f"  ⚠️ trả lời bừa: {q[:60]} -> {res['answer'][:120]!r}")
    print(f"\n===== NGOÀI PHẠM VI: từ chối đúng {ok}/{len(questions)} =====")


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


def _score(qs: list[dict], use_history: bool = True) -> dict:
    tot_gold = sum(len(q["gold"]) for q in qs)
    ctx_hit = cited_hit = 0
    complete_cited = 0
    n_hallu = n_ungrounded = n_refuse = n_error = 0
    tot_cited = 0  # tong so dieu LLM trich (du dung/sai) -> tinh precision
    parts_total = parts_hit = 0  # cau NHIEU Y: y duoc tra loi = trich >=1 gold cua y do
    labels = Counter()
    detail = []
    for q in qs:
        gold = set(q["gold"])
        try:
            res = _chat_cached(q["q"], q["history"] if use_history else [])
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
        parts_total += len(q["parts"])
        missed_parts = [p["y"] for p in q["parts"] if not set(p["gold"]) & cited_ids]
        parts_hit += len(q["parts"]) - len(missed_parts)
        n_hallu += bool(res["hallucinated_citations"])
        ungrounded = res["ungrounded_numbers"] + (res.get("hidden_numbers") or [])
        n_ungrounded += bool(ungrounded)
        n_refuse += (_REFUSAL in answer)
        labels[res["evidence_label"]] += 1
        detail.append({
            "q": q["q"][:70], "gold": q["gold"],
            "gold_in_ctx": sorted(g_in_ctx), "gold_cited": sorted(g_cited),
            "hallucinated": res["hallucinated_citations"],
            "ungrounded": ungrounded,
            "label": res["evidence_label"], "asked": res.get("standalone_question"),
            "ref": q.get("ref"), "id": q.get("id"),
            "cited": sorted(cited_ids), "missed_parts": missed_parts,
            "answer": answer[:700],
        })
    return {
        "n": len(qs), "tot_gold": tot_gold,
        "ctx_hit": ctx_hit, "cited_hit": cited_hit,
        "complete_cited": complete_cited,
        "n_hallu": n_hallu, "n_ungrounded": n_ungrounded, "n_refuse": n_refuse,
        "n_error": n_error, "tot_cited": tot_cited,
        "parts_total": parts_total, "parts_hit": parts_hit, "labels": dict(labels), "detail": detail,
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
    if r["parts_total"]:
        print(f"  Ý ĐƯỢC TRẢ LỜI (trích gold của ý): {r['parts_hit']}/{r['parts_total']} ({r['parts_hit']/r['parts_total']:.0%})")
    lb = r["labels"]
    print(f"  nhãn căn cứ: 🟢{lb.get(CO_CAN_CU,0)}  🟡{lb.get(CAN_KIEM_CHUNG,0)}  🔴{lb.get(CHUA_DU_CAN_CU,0)}")


def main() -> None:
    import app.serving.api as _api  # noi timeout CHI cho eval (khong doi config prod)
    _api._OLLAMA_TIMEOUT_SECONDS = max(getattr(_api, "_OLLAMA_TIMEOUT_SECONDS", 60), 300)
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", choices=["20", "7", "all", "big", "multipart", "followup", "longconv"], default="all")
    ap.add_argument("--ids", help="longconv: file JSON danh sach id luot (vd HT05#3) -> chi cham cac luot nay")
    ap.add_argument("--resume", action="store_true", help="dung lai ket qua tung luot da cham o lan chay truoc bi ngat")
    args = ap.parse_args()
    if args.resume:
        _load_cache()
        print(f"↻ resume: {len(_cache)} lượt đã chấm sẵn trong {_CACHE_PATH}")
    else:
        _CACHE_PATH.unlink(missing_ok=True)

    sets = []
    if args.sets in ("20", "all"):
        sets.append(("BỘ 20 (multi-article)", "data/eval/_multi_expanded.json"))
    if args.sets in ("7", "all"):
        sets.append(("BỘ 7 (multi-article)", "data/eval/_multi7.json"))

    if args.sets == "multipart":
        sets = [("BỘ NHIỀU Ý (15 câu)", "data/eval/multi_part_questions.json")]
    if args.sets == "big":
        sets = [
            ("BỘ 20 (multi-article)", "data/eval/_multi_expanded.json"),
            ("BỘ QA BHXH (95 câu có gold)", "data/eval/bhxh_qa_set.json"),
            ("BỘ EVAL BHXH (30)", "data/eval/bhxh_eval_set.json"),
        ]

    all_detail = {}
    t0 = time.time()
    out = Path("scripts/.eval_answer_quality.json")

    def _save() -> None:  # ghi sau MOI bo: run dai bi ngat van giu ket qua da xong
        out.write_text(json.dumps(all_detail, ensure_ascii=False, indent=1), encoding="utf-8")

    if args.sets == "longconv":
        by_kind, oos = _load_longconv("data/eval/long_conversations.json")
        if args.ids:
            keep = set(json.loads(Path(args.ids).read_text(encoding="utf-8")))
            by_kind = {k: [q for q in qs if q["id"] in keep] for k, qs in by_kind.items()}
            by_kind = {k: qs for k, qs in by_kind.items() if qs}
            oos = [q for q in oos if q["id"] in keep]
        tot = Counter()
        for kind, qs in by_kind.items():
            r = _score(qs)
            _print(f"HỘI THOẠI DÀI — {kind}", r)
            all_detail[kind] = r["detail"]
            tot.update({k: r[k] for k in ("n", "tot_gold", "ctx_hit", "cited_hit", "complete_cited", "n_error")})
            _save()
        print(f"\n===== HỘI THOẠI DÀI — TỔNG: trích đủ {tot['complete_cited']}/{tot['n']}, "
              f"gold được trích {tot['cited_hit']}/{tot['tot_gold']}, retrieval {tot['ctx_hit']}/{tot['tot_gold']}, lỗi {tot['n_error']} =====")
        _score_out_of_scope(oos)
    if args.sets == "followup":
        qs = _load("data/eval/followup_conversations.json")
        for name, use in (("HỎI TIẾP — KHÔNG lịch sử (trước)", False), ("HỎI TIẾP — CÓ lịch sử (sau)", True)):
            r = _score(qs, use_history=use)
            _print(name, r)
            all_detail[name] = r["detail"]
    for name, path in sets:
        r = _score(_load(path))
        _print(name, r)
        all_detail[name] = r["detail"]
        _save()
    if args.sets == "big":
        _score_out_of_scope(_load_out_of_scope("data/eval/bhxh_qa_set.json"))
    print(f"\n⏱️ {time.time()-t0:.0f}s tổng.")

    _save()
    print(f"Chi tiết từng câu -> {out}")


if __name__ == "__main__":
    main()
