"""poc_ppr_recall.py: POC Huong 2 - Personalized PageRank (kieu HippoRAG).

Muc tieu DUY NHAT: do recall that cua PPR so voi dense-only, tra loi
"graph co THUC SU giup khong?" tren 2 bo cau hoi.

Pipeline moi cau:
  1. dense entries (find_entry_points) -> SEED cho PPR.
  2. nx.pagerank(G, personalization={seed:w}, alpha=0.85).
  3. xep node theo diem PPR, top-10 -> recall.

Do, KHONG sua app/retrieval/*. Khong generation, khong reranker.

CACH DUNG: python -m scripts.poc_ppr_recall
"""
from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("RERANK_ENABLED", "false")

import networkx as nx

from app.graph_store.neo4j_client import Neo4jClient
from app.retrieval.entry_point import find_entry_points

TOP_K = 10
FETCH_K = 15
ALPHA = 0.85

MULTIHOP_FILE = "data/eval/_multihop_raw.json"
MULTI7_FILE = "data/eval/_multi7.json"


# ---------------------------------------------------------------- graph
def build_graph(client: Neo4jClient):
    """Keo full node + canh REFERENCES/DEFINES, dung UNDIRECTED (bidirectional)
    de sua luon loi directionality: citation 1 chieu trong Neo4j duoc coi la
    2 chieu khi lan truyen PPR."""
    nodes = client.run("MATCH (a:Article) RETURN a.article_id AS id")
    edges = client.run(
        "MATCH (a:Article)-[r:REFERENCES|DEFINES]->(b:Article) "
        "RETURN a.article_id AS src, b.article_id AS dst"
    )
    g = nx.Graph()
    g.add_nodes_from(n["id"] for n in nodes)
    g.add_edges_from((e["src"], e["dst"]) for e in edges)
    return g, len(edges)


# ---------------------------------------------------------------- retrieval
def dense_entries(question: str) -> list[str]:
    eps = find_entry_points(question, top_k=FETCH_K)
    return [e.article_id for e in eps]


def dense_only(question: str) -> list[str]:
    return dense_entries(question)[:TOP_K]


def ppr(question: str, g: nx.Graph, *, decay: bool, blend: bool) -> list[str]:
    """PPR tren graph voi dense entries lam seed.

    decay=False -> seed deu nhau; decay=True -> trong so giam dan theo hang dense.
    blend=False -> xep thuan theo diem PPR.
    blend=True  -> cong them tin hieu dense rank (dense van la nguon manh nhat):
                   score = ppr_norm + dense_bonus (bonus giam dan theo hang).
    """
    entries = dense_entries(question)
    if not entries:
        return []

    for a in entries:
        if a not in g:
            g.add_node(a)

    seen: set[str] = set()
    uniq = [a for a in entries if not (a in seen or seen.add(a))]
    if decay:
        pers = {a: 1.0 / (i + 1) for i, a in enumerate(uniq)}
    else:
        pers = {a: 1.0 for a in uniq}

    scores = nx.pagerank(g, alpha=ALPHA, personalization=pers)

    if not blend:
        return sorted(scores, key=lambda n: scores[n], reverse=True)[:TOP_K]

    mx = max(scores.values()) or 1.0
    dense_bonus = {a: (len(uniq) - i) / len(uniq) for i, a in enumerate(uniq)}
    combined = {n: scores[n] / mx + dense_bonus.get(n, 0.0) for n in scores}
    return sorted(combined, key=lambda n: combined[n], reverse=True)[:TOP_K]


# ---------------------------------------------------------------- data
def load_31() -> list[dict]:
    data = json.loads(Path(MULTIHOP_FILE).read_text(encoding="utf-8"))
    return [
        {"q": q["question"], "gold": q["gold_article_ids"], "label": q.get("label", "?")}
        for q in data["questions"]
        if q.get("gold_article_ids") and q.get("question")
    ]


def load_7() -> list[dict]:
    data = json.loads(Path(MULTI7_FILE).read_text(encoding="utf-8"))
    return [{"q": r["q"], "gold": r["gold"]} for r in data]


# ---------------------------------------------------------------- metrics
def recall_single(qs: list[dict], retrieve):
    hit = 0
    detail = []
    for q in qs:
        gold = set(q["gold"])
        ranked = retrieve(q["q"])
        ok = any(a in gold for a in ranked)
        hit += ok
        detail.append({"q": q["q"], "gold": q["gold"], "label": q.get("label"),
                       "ok": ok, "ranked": ranked})
    return hit, detail


def recall_multi(qs: list[dict], retrieve):
    complete = 0
    af = 0
    at = 0
    detail = []
    for q in qs:
        gold = set(q["gold"])
        ranked = set(retrieve(q["q"]))
        found = gold & ranked
        af += len(found)
        at += len(gold)
        done = len(found) == len(gold)
        complete += done
        detail.append({"q": q["q"], "gold": q["gold"],
                       "found": sorted(found), "complete": done})
    return complete, af, at, detail


# ---------------------------------------------------------------- main
def main() -> None:
    qs31 = load_31()
    qs7 = load_7()
    print(f"Bo 31: {len(qs31)} cau single-gold | Bo 7: {len(qs7)} cau multi-gold\n")

    with Neo4jClient() as client:
        g, n_edges = build_graph(client)
    print(f"GRAPH: {g.number_of_nodes()} node, {n_edges} canh co huong "
          f"-> {g.number_of_edges()} canh undirected (networkx Graph, bidirectional)\n")

    configs = {
        "dense-only": dense_only,
        "PPR uniform": lambda q: ppr(q, g, decay=False, blend=False),
        "PPR decay": lambda q: ppr(q, g, decay=True, blend=False),
        "PPR uniform+blend": lambda q: ppr(q, g, decay=False, blend=True),
        "PPR decay+blend": lambda q: ppr(q, g, decay=True, blend=True),
    }

    print("=" * 70)
    print("BO 31 (single-gold) - recall@10")
    print("=" * 70)
    details31 = {}
    for name, fn in configs.items():
        hit, det = recall_single(qs31, fn)
        details31[name] = det
        print(f"  {name:22} {hit}/{len(qs31)}  ({hit/len(qs31):.1%})")

    print("\n" + "=" * 70)
    print("BO 7 (multi-gold) - complete-set & so dieu")
    print("=" * 70)
    details7 = {}
    for name, fn in configs.items():
        comp, af, at, det = recall_multi(qs7, fn)
        details7[name] = det
        print(f"  {name:22} {comp}/{len(qs7)} du; {af}/{at} dieu ({af/at:.0%})")

    print("\nCHI TIET bo 7 (dense vs PPR uniform+blend):")
    dd7 = {d["q"]: d for d in details7["dense-only"]}
    for d in details7["PPR uniform+blend"]:
        base = dd7[d["q"]]
        tag = "CUU" if (len(d["found"]) > len(base["found"])) else ""
        print(f"   [{tag:3}] gold={d['gold']}")
        print(f"         dense found={base['found']} -> PPR+blend found={d['found']}")

    print("\n" + "=" * 70)
    print("CHI TIET bo 31: PPR cuu / lam mat so voi dense")
    print("=" * 70)
    dense_det = {d["q"]: d for d in details31["dense-only"]}
    for name in configs:
        if name == "dense-only":
            continue
        rescued = [d for d in details31[name] if not dense_det[d["q"]]["ok"] and d["ok"]]
        lost = [d for d in details31[name] if dense_det[d["q"]]["ok"] and not d["ok"]]
        print(f"\n[{name}] cuu {len(rescued)}, mat {len(lost)}")
        for d in rescued:
            pos = next((i + 1 for i, a in enumerate(d["ranked"]) if a in set(d["gold"])), None)
            print(f"   + CUU gold={d['gold']} label={d['label']} (hang {pos})")
        for d in lost:
            print(f"   - MAT gold={d['gold']} label={d['label']}")

    print("\nCau dense-only TRUOT:")
    for d in details31["dense-only"]:
        if not d["ok"]:
            print(f"   gold={d['gold']} label={d['label']} | {d['q'][:60]}")


if __name__ == "__main__":
    main()
