"""export_replay_trace.py: chay cau hoi that qua pipeline chat() (embed ->
entry_points -> traverse -> rerank -> answer -> guardrails) va GHI LAI tung
buoc thanh file ReplayTrace JSON (schema_version 1) de portfolio PHAT LAI
(replay) - khong goi LLM live tren web cong khai.

KHONG viet lai logic pipeline: tai dung nguyen cac ham retrieval/serving da
co, chi BOC timer + nan ket qua ve shape ReplayTrace (xem portfolio
CONTENT.md). Mot cho DUY NHAT phai lam lai la cham diem rerank, vi
`rerank_ids` chi tra ve list id khong kem score ma ReplayTrace can score.

CACH DUNG (can Neo4j + Chroma corpus BHXH + Ollama + reranker dang chay):
    python -m scripts.export_replay_trace \
        --spec scripts/replay_traces_spec.json \
        --out-dir out/replays \
        --hardware "RTX 3050 6GB / 32GB RAM"
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

from app import config
from app.graph_store.neo4j_client import Neo4jClient
from app.retrieval import embedder, reranker
from app.retrieval.entry_point import find_entry_points
from app.retrieval.ranking import rank_article_ids
from app.retrieval.traversal import traverse
from app.serving import api

_EXCERPT_CHARS = 280
_REQUIRED_STEP_KEYS = {"embed", "entry_points", "traversal", "rerank", "answer", "guardrails"}


def _ms(t0: float) -> float:
    return round((time.perf_counter() - t0) * 1000, 1)


def _git_head() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=Path(__file__).resolve().parent.parent,
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except Exception:
        return "unknown"


def _rerank_with_scores(question, pool, texts):
    """Sao y `reranker.rerank_ids` NHUNG giu lai score cross-encoder (ham goc
    chi tra list id). Tra ve (ranked_ids, after_items) voi after_items =
    [{article_id, score}] theo diem giam dan, da cat MAX_CONTEXT_ARTICLES.
    ponytail: reproduce rerank_ids scoring vi no khong expose score."""
    scoreable = [(cid, texts[cid]) for cid in pool if texts.get(cid)]
    if not scoreable:
        return list(pool)[: config.MAX_CONTEXT_ARTICLES], []
    model = reranker._get_model()
    scores = model.predict([(question, text) for _cid, text in scoreable])
    by_score = sorted(zip([c for c, _ in scoreable], scores), key=lambda p: p[1], reverse=True)
    ranked = [cid for cid, _s in by_score]
    tail = [cid for cid in pool if cid not in {c for c, _ in scoreable}]
    ranked_ids = (ranked + tail)[: config.MAX_CONTEXT_ARTICLES]
    after = [
        {"article_id": cid, "score": round(float(s), 4)}
        for cid, s in by_score
    ][: config.MAX_CONTEXT_ARTICLES]
    return ranked_ids, after


def _build_articles(client, ids, texts):
    """{article_id: {title, excerpt, url, is_external}} cho moi article id xuat
    hien trong trace. title = so_hieu van ban + so Dieu (Article node khong co
    title rieng); excerpt = full text (neu da embed) hoac noi_dung_preview."""
    ids = sorted(ids)
    if not ids:
        return {}
    rows = client.run(
        "MATCH (a:Article) WHERE a.article_id IN $ids "
        "RETURN a.article_id AS id, a.so_dieu AS so_dieu, "
        "a.noi_dung_preview AS preview, a.is_external AS is_external",
        ids=ids,
    )
    meta = {r["id"]: r for r in rows}
    doc_ids = sorted({i.split("_dieu-")[0] for i in ids})
    doc_rows = client.run(
        "MATCH (d:Document) WHERE d.doc_id IN $ids "
        "RETURN d.doc_id AS id, d.so_hieu AS so_hieu, d.title AS title",
        ids=doc_ids,
    )
    docs = {r["id"]: r for r in doc_rows}

    articles = {}
    for aid in ids:
        m = meta.get(aid, {})
        doc = docs.get(aid.split("_dieu-")[0], {})
        label = doc.get("so_hieu") or doc.get("title") or aid.split("_dieu-")[0]
        so_dieu = m.get("so_dieu")
        title = f"{label} — Điều {so_dieu}" if so_dieu else label
        excerpt = (texts.get(aid) or m.get("preview") or "").strip()
        articles[aid] = {
            "title": title,
            "excerpt": excerpt[:_EXCERPT_CHARS],
            "url": None,
            "is_external": bool(m.get("is_external")),
        }
    return articles


def assemble_trace(spec, run_meta, *, embed_ms, entry_ms, entry_items,
                   traversal, rerank, answer_ms, raw_answer, guardrails,
                   articles):
    """Nan cac gia tri da tinh thanh dict ReplayTrace + validate shape. Tach
    rieng (thuan, khong dung service) de test offline."""
    trace = {
        "schema_version": 1,
        "id": spec["id"],
        "kind": spec["kind"],
        "fixture": bool(spec.get("fixture", False)),
        "question": spec["question"],
        "run": run_meta,
        "steps": {
            "embed": {"ms": embed_ms},
            "entry_points": {"ms": entry_ms, "items": entry_items},
            "traversal": traversal,
            "rerank": rerank,
            "answer": {
                "ms": answer_ms,
                "text_vi": raw_answer,
                "summary_en": spec.get("summary_en", ""),
            },
            "guardrails": guardrails,
        },
        "articles": articles,
    }
    _validate_shape(trace)
    return trace


def _validate_shape(trace):
    assert trace["schema_version"] == 1, "schema_version phai = 1"
    for k in ("id", "kind", "question", "run", "steps", "articles"):
        assert k in trace, f"thieu key top-level: {k}"
    assert set(trace["steps"]) == _REQUIRED_STEP_KEYS, (
        f"steps phai dung {_REQUIRED_STEP_KEYS}, co {set(trace['steps'])}"
    )
    ep = trace["steps"]["entry_points"]
    assert "items" in ep and isinstance(ep["items"], list), "entry_points.items phai la list"
    ans = trace["steps"]["answer"]
    assert ans.get("text_vi"), "answer.text_vi rong"
    g = trace["steps"]["guardrails"]
    assert "hallucinated_citations" in g and "temporal_warnings" in g, "guardrails thieu key"
    for aid, a in trace["articles"].items():
        assert {"title", "excerpt", "url", "is_external"} <= set(a), f"article {aid} thieu field"


def run_trace(client, spec, hardware):
    """Chay 1 cau hoi that qua pipeline, tra ve dict ReplayTrace."""
    question = spec["question"]["vi"]
    fetch_k = config.RERANK_FETCH_K if config.RERANK_ENABLED else config.MAX_CONTEXT_ARTICLES

    # 1. embed (do rieng de lay embed.ms)
    t = time.perf_counter()
    embedder.embed_texts([question])
    embed_ms = _ms(t)

    # 2. entry_points (find_entry_points tu embed lai ben trong; tru embed_ms ra)
    t = time.perf_counter()
    eps = find_entry_points(question, top_k=fetch_k)
    entry_ms = round(max(0.0, _ms(t) - embed_ms), 1)
    entry_ids = [e.article_id for e in eps]
    entry_items = [{"article_id": e.article_id, "score": round(e.similarity, 4)} for e in eps]

    run_meta = {
        "date": date.today().isoformat(),
        "source_commit": _git_head(),
        "embedder": config.EMBEDDING_MODEL,
        "reranker": config.RERANKER_MODEL if config.RERANK_ENABLED else None,
        "model": config.OLLAMA_MODEL,
        "hardware": hardware,
    }

    # Khong co entry point -> giong chat(): tra loi "khong tim thay", dung som.
    if not eps:
        return assemble_trace(
            spec, run_meta, embed_ms=embed_ms, entry_ms=entry_ms, entry_items=[],
            traversal=None, rerank=None, answer_ms=0.0,
            raw_answer=api._NOT_FOUND_ANSWER,
            guardrails={"hallucinated_citations": [], "temporal_warnings": []},
            articles={},
        )

    # 3. traversal
    t = time.perf_counter()
    tr = traverse(client, sorted(set(entry_ids)))
    trav_ms = _ms(t)
    added_ids = sorted(tr.visited_article_ids - set(entry_ids))
    edges = [
        {"from_article_id": e.from_article_id, "to_id": e.to_id,
         "relationship_type": e.relationship_type}
        for e in tr.edges
    ]
    traversal = {"ms": trav_ms, "edges": edges, "added_ids": added_ids} if (edges or added_ids) else None

    # 4. rank pool + lay text
    pool = rank_article_ids(entry_ids, tr, limit=fetch_k)
    texts = embedder.get_texts(pool)

    # 5. rerank (giu score)
    if config.RERANK_ENABLED:
        t = time.perf_counter()
        ranked_ids, after = _rerank_with_scores(question, pool, texts)
        rerank = {"ms": _ms(t), "before": list(pool), "after": after}
    else:
        ranked_ids = pool[: config.MAX_CONTEXT_ARTICLES]
        rerank = None

    # 6. classify + prompt + answer (THO, truoc khi noi canh bao)
    contexts = api._classify_articles(client, set(ranked_ids), texts)
    prompt = api._build_prompt(question, contexts, ranked_ids)
    t = time.perf_counter()
    raw_answer = api._call_ollama(prompt)
    answer_ms = _ms(t)

    # 7. guardrails
    context_doc_ids = {aid.split("_dieu-")[0] for aid in ranked_ids}
    _, hallu = api._guard_hallucinated_citations(raw_answer, context_doc_ids)
    today = spec.get("temporal_today") or api._today()
    temporal = api._temporal_warnings(client, context_doc_ids, today)
    guardrails = {
        "hallucinated_citations": hallu,
        "temporal_warnings": [{"so_hieu": w["so_hieu"], "message": w["message"]} for w in temporal],
    }

    # 8. articles{}: moi article id xuat hien o bat ky buoc nao (bo to_id DEFINES = term)
    article_ids = set(entry_ids) | set(added_ids) | set(ranked_ids)
    article_ids |= {e["from_article_id"] for e in edges}
    article_ids |= {e["to_id"] for e in edges if e["relationship_type"] == "REFERENCES"}
    articles = _build_articles(client, article_ids, texts)

    return assemble_trace(
        spec, run_meta, embed_ms=embed_ms, entry_ms=entry_ms, entry_items=entry_items,
        traversal=traversal, rerank=rerank, answer_ms=answer_ms,
        raw_answer=raw_answer, guardrails=guardrails, articles=articles,
    )


def main():
    p = argparse.ArgumentParser(description="Xuat ReplayTrace that tu pipeline Graph RAG.")
    p.add_argument("--spec", default="scripts/replay_traces_spec.json")
    p.add_argument("--out-dir", default="out/replays")
    p.add_argument("--hardware", default="RTX 3050 6GB / 32GB RAM")
    args = p.parse_args()

    specs = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"rerank={config.RERANK_ENABLED} model={config.OLLAMA_MODEL} -> {out_dir}", file=sys.stderr)
    with Neo4jClient() as client:
        for spec in specs:
            print(f"  [{spec['kind']}] {spec['id']} ...", file=sys.stderr, flush=True)
            trace = run_trace(client, spec, args.hardware)
            out = out_dir / f"{spec['id']}.json"
            out.write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
            g = trace["steps"]["guardrails"]
            print(f"      ok -> {out.name} | entry={len(trace['steps']['entry_points']['items'])} "
                  f"edges={len(trace['steps']['traversal']['edges']) if trace['steps']['traversal'] else 0} "
                  f"temporal={len(g['temporal_warnings'])} hallu={len(g['hallucinated_citations'])}",
                  file=sys.stderr, flush=True)
    print("done", file=sys.stderr)


if __name__ == "__main__":
    main()
