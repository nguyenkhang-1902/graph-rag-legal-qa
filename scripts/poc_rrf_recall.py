"""poc_rrf_recall.py: POC Huong 1 - RRF hybrid (dense + BM25) do recall@10.

KHONG commit, KHONG sua app/retrieval. Script doc lap, chi DO retrieval recall
(khong goi LLM, khong rerank mac dinh).

Nguon text BM25: Chroma `documents` (full text, 984 Dieu article-level) - day la
nguon DAY DU duy nhat; Neo4j `noi_dung_preview` bi cat 200 ky tu nen khong dung.
Ca 2 arm (dense + BM25) cung tim tren dung 984 Dieu nay -> so sanh cong bang.

Dense arm = find_entry_points (ChromaDB bge-m3, dung het thuat toan production).
BM25 arm = rank_bm25.BM25Okapi tren 984 full-text doc, tokenize don gian
(lower + tach non-word, phu hop BM25 tieng Viet muc syllable).
Fusion = Reciprocal Rank Fusion, k=60.

CACH DUNG: python -m scripts.poc_rrf_recall
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from rank_bm25 import BM25Okapi

from app.retrieval.embedder import get_chroma_collection
from app.retrieval.entry_point import find_entry_points

EVAL_FILE = "data/eval/_multihop_raw.json"
TOP_K = 10            # recall@TOP_K
DENSE_BASELINE_FETCH = 15   # khop eval_bhxh_ablation._dense (FETCH_K=15 -> [:10])
POOL = 50             # so ung vien lay tu moi arm truoc khi fuse
RRF_K = 60


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", (text or "").lower(), flags=re.UNICODE)


def _load_corpus() -> tuple[list[str], list[list[str]]]:
    """Tra ve (article_ids, tokenized_docs) cho MOI Dieu article-level trong
    Chroma (bo id cap Khoan '...#khoan-N')."""
    col = get_chroma_collection()
    raw = col.get(include=["documents"])
    ids, docs = [], []
    for i, d in zip(raw["ids"], raw["documents"]):
        if "#" in i:
            continue
        ids.append(i)
        docs.append(_tokenize(d))
    return ids, docs


def _dense_baseline(q: str) -> list[str]:
    """Khop chinh xac eval_bhxh_ablation._dense: FETCH_K=15 -> [:TOP_K]."""
    eps = find_entry_points(q, top_k=DENSE_BASELINE_FETCH)
    return [e.article_id for e in eps][:TOP_K]


def _dense_pool(q: str) -> list[str]:
    """Danh sach dense ranked rong hon (POOL Dieu) cho RRF."""
    eps = find_entry_points(q, top_k=POOL)
    return [e.article_id for e in eps]


def _bm25_pool(q: str, bm25: BM25Okapi, ids: list[str]) -> list[str]:
    scores = bm25.get_scores(_tokenize(q))
    order = sorted(range(len(ids)), key=lambda i: scores[i], reverse=True)
    return [ids[i] for i in order[:POOL]]


def _rrf(lists: list[list[str]], k: int = RRF_K) -> list[str]:
    score: dict[str, float] = {}
    for lst in lists:
        for rank, aid in enumerate(lst, start=1):
            score[aid] = score.get(aid, 0.0) + 1.0 / (k + rank)
    return sorted(score, key=lambda a: score[a], reverse=True)


def main() -> None:
    questions = json.loads(Path(EVAL_FILE).read_text(encoding="utf-8"))["questions"]
    print(f"Bo cau hoi: {len(questions)} cau (tat ca single-gold, loai=multi_hop).")

    t0 = time.perf_counter()
    ids, docs = _load_corpus()
    bm25 = BM25Okapi(docs)
    print(f"BM25 index: {len(ids)} Dieu (nguon = Chroma full text), "
          f"dung {time.perf_counter() - t0:.1f}s de build.\n")

    dense_hit = rrf_hit = bm25_hit = 0
    rescued, lost, dense_lat, rrf_lat = [], [], [], []

    for q in questions:
        gold = set(q["gold_article_ids"])
        question = q["question"]

        td = time.perf_counter()
        d_base = _dense_baseline(question)
        dense_lat.append(time.perf_counter() - td)

        tr = time.perf_counter()
        d_pool = _dense_pool(question)
        b_pool = _bm25_pool(question, bm25, ids)
        fused = _rrf([d_pool, b_pool])[:TOP_K]
        rrf_lat.append(time.perf_counter() - tr)

        b_top = b_pool[:TOP_K]

        d_ok = bool(gold & set(d_base))
        r_ok = bool(gold & set(fused))
        b_ok = bool(gold & set(b_top))
        dense_hit += d_ok
        rrf_hit += r_ok
        bm25_hit += b_ok

        if r_ok and not d_ok:
            rescued.append((question, sorted(gold)))
        if d_ok and not r_ok:
            lost.append((question, sorted(gold)))

    n = len(questions)
    print("=== recall@10 (single-gold: gold xuat hien trong top-10) ===")
    print(f"  dense-only (baseline)   {dense_hit}/{n} = {dense_hit/n:.1%}")
    print(f"  BM25-only               {bm25_hit}/{n} = {bm25_hit/n:.1%}")
    print(f"  RRF (dense + BM25)      {rrf_hit}/{n} = {rrf_hit/n:.1%}")
    print(f"\n  RRF cuu (dense truot, RRF trung): {len(rescued)}")
    for qn, g in rescued:
        print(f"    + gold={g} :: {qn[:70]}")
    print(f"  RRF lam mat (dense trung, RRF truot): {len(lost)}")
    for qn, g in lost:
        print(f"    - gold={g} :: {qn[:70]}")

    print(f"\n  latency/cau: dense={sum(dense_lat)/n*1000:.0f}ms  "
          f"RRF(dense_pool+bm25)={sum(rrf_lat)/n*1000:.0f}ms")


if __name__ == "__main__":
    main()
