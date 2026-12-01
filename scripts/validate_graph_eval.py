"""validate_graph_eval.py: KIEM TRA + GAN NHAN bo eval graph-focused.

Hai viec:
  1. VERIFY: moi gold_article_ids co ton tai that trong Neo4j khong (khong doan).
  2. LABEL: chay dense-only vs dense+graph tren tung cau, gan nhan ket qua:
       - dense_hit     : gold da nam trong top-k dense (graph khong can thiet).
       - graph_rescued : gold KHONG trong dense top-k nhung CO trong dense+graph
                         top-k -> day la cau graph THUC SU them gia tri.
       - miss          : gold khong trong ca hai -> dense tim khong ra entry
                         point dan toi gold (graph cung bo tay).

Dung de loc bo eval: giu cau `multi_hop` co nhan `graph_rescued`; cau
`term_definition` ky vong `dense_hit` + graph KHONG doi (chung minh DEFINES
bi ranking bo qua - xem ranking.py).

CACH DUNG:
  python -m scripts.validate_graph_eval                      # file mac dinh
  python -m scripts.validate_graph_eval data/eval/x.json     # file khac
  python -m scripts.validate_graph_eval --write              # ghi label vao file
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from app.graph_store.neo4j_client import Neo4jClient
from app.retrieval.entry_point import find_entry_points
from app.retrieval.ranking import rank_article_ids
from app.retrieval.traversal import traverse

DEFAULT_FILE = "data/eval/bhxh_graph_set.json"
TOP_K = 10
FETCH_K = 15


def _dense(question: str) -> list[str]:
    eps = find_entry_points(question, top_k=FETCH_K)
    return [e.article_id for e in eps][:TOP_K]


def _dense_graph(question: str, client: Neo4jClient) -> list[str]:
    eps = find_entry_points(question, top_k=FETCH_K)
    if not eps:
        return []
    entry_ids = [e.article_id for e in eps]
    tr = traverse(client, sorted(set(entry_ids)))
    return rank_article_ids(entry_ids, tr, limit=TOP_K)


def _exists(client: Neo4jClient, article_id: str) -> bool:
    rows = client.run(
        "MATCH (a:Article {article_id: $aid}) RETURN count(a) AS n", aid=article_id
    )
    return bool(rows and rows[0]["n"] > 0)


def _first_rank(ranked: list[str], gold: set[str]) -> int | None:
    return next((i + 1 for i, a in enumerate(ranked) if a in gold), None)


def _decide_label(rank_dense: int | None, rank_graph: int | None) -> str:
    """dense_hit neu dense da co gold; graph_rescued neu chi dense+graph co;
    miss neu khong ca hai. Thuan tuy (de test khong can retrieval)."""
    if rank_dense is not None:
        return "dense_hit"
    if rank_graph is not None:
        return "graph_rescued"
    return "miss"


def _label(question: str, gold: set[str], client: Neo4jClient) -> dict:
    rd = _first_rank(_dense(question), gold)
    rg = _first_rank(_dense_graph(question, client), gold)
    return {"label": _decide_label(rd, rg), "rank_dense": rd, "rank_graph": rg}


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--write"]
    write = "--write" in sys.argv[1:]
    path = args[0] if args else DEFAULT_FILE
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    questions = doc["questions"]
    print(f"File: {path}  ({len(questions)} cau){' [--write]' if write else ''}\n")

    bad_gold: list[tuple[str, str]] = []
    counts: dict[str, int] = {}

    with Neo4jClient() as client:
        for q in questions:
            gold_ids = q.get("gold_article_ids") or []
            loai = q.get("loai", "?")
            # 1) verify gold ton tai
            missing = [gid for gid in gold_ids if not _exists(client, gid)]
            for gid in missing:
                bad_gold.append((q["question"], gid))

            # 2) label (chi khi co gold hop le)
            if gold_ids and not missing:
                res = _label(q["question"], set(gold_ids), client)
            else:
                res = {"label": "INVALID_GOLD", "rank_dense": None, "rank_graph": None}

            # ghi nhan nhan vao chinh cau hoi (de --write luu lai)
            q["label"] = res["label"]
            q["rank_dense"] = res["rank_dense"]
            q["rank_graph"] = res["rank_graph"]

            key = f"{loai}/{res['label']}"
            counts[key] = counts.get(key, 0) + 1
            print(
                f"[{loai:16}] {res['label']:14} "
                f"d={res['rank_dense']} g={res['rank_graph']}  {q['question'][:60]}"
            )

    if write:
        Path(path).write_text(
            json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"\n[--write] Da ghi label/rank vao {path}.")

    print("\n=== TONG HOP theo loai/nhan ===")
    for key in sorted(counts):
        print(f"  {key:32} {counts[key]}")

    if bad_gold:
        print(f"\n!!! {len(bad_gold)} gold_article_ids KHONG ton tai trong Neo4j:")
        for question, gid in bad_gold:
            print(f"  - {gid}  (cau: {question[:50]})")
        return 1

    print("\nOK: moi gold_article_ids deu ton tai trong Neo4j.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
