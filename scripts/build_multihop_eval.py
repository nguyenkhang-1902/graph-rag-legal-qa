"""build_multihop_eval.py: trich NGUYEN LIEU soan cau hoi multi-hop "lam kho dense".

Y tuong (research.md ADR-001/ADR-003): dap an nam o Dieu B, nhung cau hoi dien
dat theo Dieu A (A -REFERENCES-> B, cross-doc). Dense bge-m3 khop tu ngu se keo
A, bo sot B -> chi graph traversal moi toi B. Day la bo "lam kho dense".

Script nay KHONG tu soan cau (do nguoi/LLM lam o buoc sau, ADR-003) - no chi
keo cac cap A->B cross-doc kem NOI DUNG ca hai, uu tien B nhieu in-degree, ghi
ra file lam viec de soan cau dua tren du lieu THAT (khong bia).

CACH DUNG:
    python -m scripts.build_multihop_eval            # top 20 B, moi B toi 4 A
    python -m scripts.build_multihop_eval --top 30 --citers 6
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.graph_store.neo4j_client import Neo4jClient

OUT_FILE = "data/eval/_multihop_candidates.json"


def _doc(article_id: str) -> str:
    """Phan van ban cua article_id (truoc dau '_') de loc cross-doc."""
    return article_id.split("_")[0]


def fetch_candidates(client: Neo4jClient, top_b: int, max_citers: int) -> list[dict]:
    # B noi bo, co noi dung, duoc A o VAN BAN KHAC dan chieu (cross-doc).
    bs = client.run(
        "MATCH (a:Article)-[:REFERENCES]->(b:Article) "
        "WHERE coalesce(b.is_external,false)=false AND b.noi_dung_preview IS NOT NULL "
        "AND split(a.article_id,'_')[0] <> split(b.article_id,'_')[0] "
        "WITH b, count(DISTINCT a) AS indeg "
        "RETURN b.article_id AS bid, b.noi_dung_preview AS b_text, indeg "
        "ORDER BY indeg DESC LIMIT $top",
        top=top_b,
    )
    out: list[dict] = []
    for b in bs:
        citers = client.run(
            "MATCH (a:Article)-[:REFERENCES]->(b:Article {article_id: $bid}) "
            "WHERE split(a.article_id,'_')[0] <> split(b.article_id,'_')[0] "
            "AND a.noi_dung_preview IS NOT NULL "
            "RETURN a.article_id AS aid, a.noi_dung_preview AS a_text LIMIT $lim",
            bid=b["bid"], lim=max_citers,
        )
        out.append({
            "gold_b": b["bid"],
            "b_indeg_crossdoc": b["indeg"],
            "b_text": (b["b_text"] or "")[:400],
            "citers_a": [{"aid": c["aid"], "a_text": (c["a_text"] or "")[:300]} for c in citers],
        })
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Trich nguyen lieu cap A->B cross-doc.")
    ap.add_argument("--top", type=int, default=20, help="So Dieu B lay (theo in-degree).")
    ap.add_argument("--citers", type=int, default=4, help="So Dieu A dan chieu moi B.")
    args = ap.parse_args()

    with Neo4jClient() as client:
        cands = fetch_candidates(client, args.top, args.citers)

    Path(OUT_FILE).write_text(
        json.dumps({"_note": "Nguyen lieu soan cau multi-hop; dap an=gold_b, dien dat theo 1 citer A.",
                    "candidates": cands}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    pairs = sum(len(c["citers_a"]) for c in cands)
    print(f"Ghi {len(cands)} Dieu B ({pairs} cap A->B) -> {OUT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
