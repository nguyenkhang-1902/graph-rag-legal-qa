# -*- coding: utf-8 -*-
"""judge_refusals.py: hoi dong LLM cham cau tu choi "Chưa tìm thấy ... về <ý>".

Cau hoi cho moi muc: phan tra loi PHIA TRUOC cau tu choi da tra loi <ý> chua?
  - answered     -> cau tu choi tu mau thuan (nen bo)
  - not_answered -> cau tu choi dung (PHAI giu: y thieu cua cau hoi nhieu y)
Roi do NLI (app/serving/refusal_check.py) khop voi DA SO hoi dong bao nhieu ->
quyet dinh co bat REFUSAL_NLI_ENABLED khong.

Card 6GB chi chua 1 model: chay TUAN TU theo MODEL (model 1 cham het -> go ra ->
model 2...), khong theo cau -> ca run chi doi model vai lan. Judge khac ho voi
model sinh (qwen) de giam thien vi tu cham minh (self-preference bias).

CACH DUNG:
    python -m scripts.judge_refusals --results r1.json r2.json
    python -m scripts.judge_refusals --results r1.json --judges gemma3:4b,llama3.1:8b
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

import httpx

from app import config
from app.serving.refusal_check import TOPICAL_REFUSAL_RE, hypothesis, premise_sentences

_CONVS = "data/eval/long_conversations.json"
_CACHE = Path("scripts/.judge_refusals.cache.jsonl")
_OUT = Path("scripts/.judge_refusals.json")
_DEFAULT_JUDGES = ("gemma3:4b,llama3.1:8b,qwen2.5:7b-instruct,"
                   "hf.co/mradermacher/Vi-Qwen2-7B-RAG-GGUF:Q4_K_M,nxphi47/seallm-7b-v2:q4_0")
_LABELS = "data/eval/refusal_judge_labels.json"
# v2: KHONG nhac cau tu choi trong de (v1 bi "moi" -> judge dong tinh voi tu choi, 29/31
# "chua tra loi"); bat trich cau bang chung TRUOC roi moi phan (evidence-first).
_PROMPT_VERSION = "v2"
_SCHEMA = {
    "type": "object",
    "properties": {"bang_chung": {"type": "string"}, "verdict": {"type": "string", "enum": ["answered", "not_answered"]}},
    "required": ["bang_chung", "verdict"],
}
_PROMPT = """Bạn là người chấm. Dưới đây là CÂU HỎI của người lao động và PHẦN TRẢ LỜI của trợ lý pháp luật.

CÂU HỎI: {question}

PHẦN TRẢ LỜI:
{above}

Nhiệm vụ: xét riêng ý "{topic}".
1. bang_chung: chép NGUYÊN VĂN câu trong PHẦN TRẢ LỜI có nêu nội dung trả lời cho ý đó (quy định, con số, mức, điều kiện, thời hạn, ai chịu...). Nếu không có câu nào như vậy, hoặc PHẦN TRẢ LỜI chỉ nói luật không quy định/không đề cập ý đó, để chuỗi rỗng "".
2. verdict: "answered" nếu bang_chung có nội dung trả lời; "not_answered" nếu bang_chung rỗng.
Trả về JSON gồm bang_chung và verdict."""


def load_items(result_paths: list[str], convs_path: str = _CONVS) -> list[dict]:
    """Moi cau tu choi co neu y + co phan tra loi phia truoc = 1 muc (khu trung theo id+y)."""
    convs = json.loads(Path(convs_path).read_text(encoding="utf-8"))["conversations"]
    users = {f"{c['id']}#{i}": t["user"] for c in convs for i, t in enumerate(c["luot"], 1)}
    items, seen = [], set()
    for p in result_paths:
        for rows in json.loads(Path(p).read_text(encoding="utf-8")).values():
            for d in rows:
                answer = d.get("answer", "")
                for m in TOPICAL_REFUSAL_RE.finditer(answer):
                    above, topic = answer[: m.start()].strip(), m.group("topic").strip()
                    key = f"{d.get('id')}|{topic}"
                    if not premise_sentences(above) or key in seen:
                        continue
                    seen.add(key)
                    items.append({"key": key, "question": users.get(d.get("id"), d.get("q", "")),
                                  "above": above, "topic": topic})
    return items


def _ollama(payload: dict) -> dict:
    r = httpx.post(f"{config.OLLAMA_BASE_URL}/api/generate", json=payload, timeout=600)
    r.raise_for_status()
    return r.json()


def _unload_all() -> None:
    for m in httpx.get(f"{config.OLLAMA_BASE_URL}/api/ps", timeout=30).json().get("models", []):
        _ollama({"model": m["name"], "keep_alive": 0})


def ask_judge(model: str, item: dict) -> str:
    res = _ollama({"model": model, "prompt": _PROMPT.format(**item), "format": _SCHEMA, "stream": False,
                   "options": {"temperature": 0, "num_ctx": 4096}, "keep_alive": "10m"})
    out = json.loads(res["response"])
    # judge noi "answered" ma khong dua duoc bang chung -> khong tin
    return out["verdict"] if out.get("bang_chung", "").strip() else "not_answered"


def run_panel(items: list[dict], judges: list[str], ask=ask_judge, unload=_unload_all) -> dict[str, dict]:
    """{key: {judge: verdict}}. Tuan tu theo model; ket qua tung muc ghi cache -> chay lai khong cham lai."""
    cache: dict[str, dict] = {}
    if _CACHE.exists():
        for line in _CACHE.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            judge, _, ver = row["judge"].partition("|")
            if ver == _PROMPT_VERSION:
                cache.setdefault(row["key"], {})[judge] = row["verdict"]
    for judge in judges:
        todo = [it for it in items if judge not in cache.get(it["key"], {})]
        if not todo:
            continue
        unload()  # chi 1 model tren card tai 1 thoi diem
        print(f"⚖️  {judge}: chấm {len(todo)} mục")
        for it in todo:
            try:
                verdict = ask(judge, it)
            except Exception as e:  # loi 1 muc khong lam hong ca run; khong cache -> lan sau cham lai
                print(f"  ❌ {judge} {it['key'][:50]}: {str(e)[:80]}")
                continue
            cache.setdefault(it["key"], {})[judge] = verdict
            with _CACHE.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"key": it["key"], "judge": f"{judge}|{_PROMPT_VERSION}", "verdict": verdict},
                                   ensure_ascii=False) + "\n")
    unload()
    return cache


def majority(votes: dict[str, str]) -> str | None:
    """Da so phieu; hoa (vd 1-1 khi 1 judge loi) -> None (khong tinh vao so sanh)."""
    top = Counter(votes.values()).most_common()
    return top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else None


def cohen_kappa(a: list[str], b: list[str]) -> float:
    n = len(a)
    if not n:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = set(a) | set(b)
    pe = sum((a.count(lb) / n) * (b.count(lb) / n) for lb in labels)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def nli_vs_panel(nli: dict[str, float], gold: dict[str, str], thresholds=(0.3, 0.5, 0.7, 0.9)) -> list[dict]:
    """NLI 'bo cau tu choi' khi p >= nguong. FP = bo nham tu choi DUNG (nguy hiem: giau y thieu)."""
    rows = []
    for t in thresholds:
        drop = {k for k, p in nli.items() if p >= t and k in gold}
        tp = sum(gold[k] == "answered" for k in drop)
        fp = len(drop) - tp
        fn = sum(v == "answered" and k not in drop for k, v in gold.items())
        rows.append({"threshold": t, "tp": tp, "fp": fp, "fn": fn,
                     "precision": tp / len(drop) if drop else None,
                     "recall": tp / (tp + fn) if tp + fn else None})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", nargs="+", required=True, help="file ket qua eval_answer_quality (.json)")
    ap.add_argument("--judges", default=_DEFAULT_JUDGES)
    ap.add_argument("--labels", default=_LABELS, help="nhan tham chieu (answered/not_answered/unclear)")
    args = ap.parse_args()
    judges = [j.strip() for j in args.judges.split(",") if j.strip()]

    items = load_items(args.results)
    print(f"{len(items)} câu từ chối có nêu ý + có phần trả lời phía trước")
    votes = run_panel(items, judges)

    from app.serving.refusal_check import entailment_prob  # NLI CPU, nap sau khi da go LLM
    nli = {it["key"]: entailment_prob(premise_sentences(it["above"]), hypothesis(it["topic"])) for it in items}

    gold = {k: m for k, m in ((it["key"], majority(votes.get(it["key"], {}))) for it in items) if m}
    print(f"\nĐa số hội đồng: {Counter(gold.values())}  (hoà/thiếu phiếu: {len(items) - len(gold)})")
    for a, b in combinations(judges, 2):
        keys = [it["key"] for it in items if a in votes.get(it["key"], {}) and b in votes.get(it["key"], {})]
        va, vb = [votes[k][a] for k in keys], [votes[k][b] for k in keys]
        agree = sum(x == y for x, y in zip(va, vb))
        print(f"  {a} × {b}: đồng ý {agree}/{len(keys)}, kappa {cohen_kappa(va, vb):.2f}")
    if Path(args.labels).exists():
        ref = {lb["key"]: lb["label"] for lb in json.loads(Path(args.labels).read_text(encoding="utf-8"))["labels"]
               if lb["label"] != "unclear"}
        print(f"\nKhớp NHÃN THAM CHIẾU ({len(ref)} câu rõ):")
        for j in judges:
            hit = [votes[k][j] == v for k, v in ref.items() if j in votes.get(k, {})]
            print(f"  {j}: {sum(hit)}/{len(hit)}")
        hit = [gold[k] == v for k, v in ref.items() if k in gold]
        print(f"  ĐA SỐ hội đồng: {sum(hit)}/{len(hit)}")
    print("\nNLI so với đa số hội đồng (FP = bỏ nhầm câu từ chối ĐÚNG):")
    table = nli_vs_panel(nli, gold)
    for r in table:
        pr = "n/a" if r["precision"] is None else f"{r['precision']:.0%}"
        rc = "n/a" if r["recall"] is None else f"{r['recall']:.0%}"
        print(f"  ngưỡng {r['threshold']}: bỏ đúng {r['tp']}, bỏ NHẦM {r['fp']}, sót {r['fn']} | precision {pr}, recall {rc}")

    detail = [{**it, "votes": votes.get(it["key"], {}), "majority": gold.get(it["key"]), "nli": round(nli[it["key"]], 3)}
              for it in items]
    _OUT.write_text(json.dumps({"detail": detail, "nli_vs_panel": table}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nChi tiết -> {_OUT}")


if __name__ == "__main__":
    main()
