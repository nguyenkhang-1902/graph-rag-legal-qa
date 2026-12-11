"""poc_decomp_recall.py (POC — Huong 3): Query decomposition + loc loai canh
+ traversal BIDIRECTIONAL. Do RETRIEVAL recall that, KHONG commit, KHONG sua
app/retrieval/*.py tai cho (file script RIENG, tai dung harness).

So sanh tren 2 bo cau hoi:
  - Bo 31 single-gold: data/eval/_multihop_raw.json
  - Bo 7 multi-article: data/eval/_multi7.json

Cac cau hinh:
  DENSE  : 1 query -> find_entry_points -> top-10              (baseline)
  DECOMP : tach cau -> dense moi sub-q -> round-robin -> top-10 (dong gop decompose)
  BIDIR  : 1 query dense + traversal BIDIRECTIONAL append -> 10 (dong gop bidir)
  H3     : DECOMP + traversal BIDIRECTIONAL append -> top-10    (Huong 3 day du)

Decompose dung LLM Ollama qwen2.5:7b CO SAN (tai dung _call_ollama shape tu
app/serving/api.py). Ollama loi -> DUNG & bao, KHONG tai model moi.

Ranking: dense lam FLOOR (SIMILARITY_THRESHOLD=0.60 nen moi dense entry >=0.6,
graph-only node khong co sim -> append sau dense), cat top-10. Bidirectional
giup khi gold KHONG dense-reachable nhung noi qua canh REFERENCES (ca 2 chieu).

CACH DUNG: python -m scripts.poc_decomp_recall
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import httpx

# Console Windows mac dinh cp1252 -> in tieng Viet crash. Ep UTF-8.
try:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
except Exception:  # noqa: BLE001
    pass

# Cache decompose ra dia: rerun KHONG goi lai LLM (idempotent, do 1 lan ~400s).
_SUBQ_CACHE_FILE = Path("scripts/.poc_subq_cache.json")

from app import config
from app.graph_store.neo4j_client import Neo4jClient
from app.retrieval.entry_point import find_entry_points

TOP_K = 10
FETCH_K = 15
MAX_SUBQ = 3

MULTIHOP_FILE = "data/eval/_multihop_raw.json"
MULTI7_FILE = "data/eval/_multi7.json"


# ---------------------------------------------------------------------------
# Decompose qua Ollama (tai dung API shape tu app/serving/api.py::_call_ollama)
# ---------------------------------------------------------------------------
_DECOMP_PROMPT = """Bạn là trợ lý pháp lý. Nhiệm vụ: tách một câu hỏi pháp luật \
thành các câu hỏi con ĐỘC LẬP, mỗi câu hỏi con hỏi về MỘT nội dung/điều luật \
riêng để tra cứu. Nếu câu hỏi đã đơn giản (chỉ hỏi 1 việc) thì giữ nguyên 1 câu.

QUY TẮC:
- Tối đa 3 câu hỏi con, mỗi câu NGẮN GỌN, bằng tiếng Việt.
- Mỗi câu con phải tự đứng được (không dùng "điều đó", "nó").
- CHỈ trả về một mảng JSON các chuỗi, KHÔNG giải thích. Ví dụ: ["...", "..."]

CÂU HỎI: {question}

MẢNG JSON:"""


def _call_ollama(prompt: str) -> str:
    """Tai dung dung shape goi Ollama cua app (POST /api/generate, no stream)."""
    response = httpx.post(
        f"{config.OLLAMA_BASE_URL}/api/generate",
        json={
            "model": config.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_ctx": config.OLLAMA_NUM_CTX,
                "temperature": config.OLLAMA_TEMPERATURE,
            },
        },
        timeout=config.OLLAMA_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["response"]


def _parse_subquestions(raw: str, fallback: str) -> list[str]:
    """Parse mang JSON cac chuoi; fallback: tach dong co so thu tu / giu nguyen."""
    text = raw.strip()
    start, end = text.find("["), text.rfind("]")
    if start != -1 and end != -1 and end > start:
        try:
            arr = json.loads(text[start : end + 1])
            subs = [str(s).strip() for s in arr if str(s).strip()]
            if subs:
                return subs[:MAX_SUBQ]
        except json.JSONDecodeError:
            pass
    # fallback: moi dong khong rong
    lines = [ln.strip(" -*0123456789.)\t") for ln in text.splitlines()]
    subs = [ln for ln in lines if len(ln) > 10]
    return subs[:MAX_SUBQ] if subs else [fallback]


def decompose(question: str) -> list[str]:
    raw = _call_ollama(_DECOMP_PROMPT.format(question=question))
    return _parse_subquestions(raw, question)


# ---------------------------------------------------------------------------
# Bidirectional traversal (loc loai canh: REFERENCES + DEFINES, CA 2 CHIEU)
# DEFINES tro toi Term (to_article_id = null) -> tu nhien bi bo khi gom
# article_id, nen chi REFERENCES dong gop vao article recall.
# ---------------------------------------------------------------------------
_BIDIR_QUERY = (
    "UNWIND $frontier_ids AS fid\n"
    "MATCH (a:Article {article_id: fid})-[r:REFERENCES|DEFINES]-(b:Article)\n"
    "RETURN fid AS from_id, b.article_id AS to_id"
)


def traverse_bidir(client: Neo4jClient, seeds: list[str], max_hop: int) -> dict[str, float]:
    """BFS bidirectional toi da max_hop hop. Tra ve {article_id: graph_score}
    cho cac Article den duoc (KHONG gom seed). graph_score = tong 1/hop
    (gan hon = diem cao hon), chi de sap xep phan graph append."""
    if not seeds:
        return {}
    visited: set[str] = set(seeds)
    frontier: set[str] = set(seeds)
    score: dict[str, float] = {}
    for hop in range(1, max_hop + 1):
        if not frontier:
            break
        rows = client.run(_BIDIR_QUERY, frontier_ids=sorted(frontier))
        next_frontier: set[str] = set()
        for row in rows:
            to_id = row["to_id"]
            if to_id is None:
                continue
            score[to_id] = score.get(to_id, 0.0) + 1.0 / hop
            if to_id not in visited:
                visited.add(to_id)
                next_frontier.add(to_id)
        frontier = next_frontier
    return score


# ---------------------------------------------------------------------------
# Retrieval configs
# ---------------------------------------------------------------------------
def _dense_entries(query: str) -> list[tuple[str, float]]:
    eps = find_entry_points(query, top_k=FETCH_K)
    return [(e.article_id, e.similarity) for e in eps]


def _round_robin(lists: list[list[tuple[str, float]]]) -> list[str]:
    """Tron round-robin: hang 1 cua moi sub-q, roi hang 2, ... (dedup, giu lan dau)."""
    merged: list[str] = []
    seen: set[str] = set()
    depth = max((len(l) for l in lists), default=0)
    for i in range(depth):
        for l in lists:
            if i < len(l):
                aid = l[i][0]
                if aid not in seen:
                    seen.add(aid)
                    merged.append(aid)
    return merged


def _append_graph(dense_ranked: list[str], graph_score: dict[str, float]) -> list[str]:
    """Dense lam floor; append Article graph-reached chua co, sap theo graph_score."""
    out = list(dense_ranked)
    seen = set(dense_ranked)
    extra = sorted(
        (aid for aid in graph_score if aid not in seen),
        key=lambda a: graph_score[a],
        reverse=True,
    )
    out.extend(extra)
    return out


def retrieve_dense(question: str, subq: list[str], client: Neo4jClient) -> list[str]:
    return [a for a, _ in _dense_entries(question)][:TOP_K]


def retrieve_decomp(question: str, subq: list[str], client: Neo4jClient) -> list[str]:
    lists = [_dense_entries(s) for s in subq]
    return _round_robin(lists)[:TOP_K]


def retrieve_bidir(question: str, subq: list[str], client: Neo4jClient) -> list[str]:
    entries = _dense_entries(question)
    dense_ranked = [a for a, _ in entries]
    seeds = dense_ranked[:FETCH_K]
    gscore = traverse_bidir(client, seeds, config.MAX_HOP)
    return _append_graph(dense_ranked, gscore)[:TOP_K]


def retrieve_h3(question: str, subq: list[str], client: Neo4jClient) -> list[str]:
    lists = [_dense_entries(s) for s in subq]
    dense_ranked = _round_robin(lists)
    seeds = dense_ranked[:FETCH_K]
    gscore = traverse_bidir(client, seeds, config.MAX_HOP)
    return _append_graph(dense_ranked, gscore)[:TOP_K]


CONFIGS = [
    ("DENSE ", retrieve_dense),
    ("DECOMP", retrieve_decomp),
    ("BIDIR ", retrieve_bidir),
    ("H3    ", retrieve_h3),
]


# ---------------------------------------------------------------------------
# Data loaders
# ---------------------------------------------------------------------------
def _load_31() -> list[dict]:
    data = json.loads(Path(MULTIHOP_FILE).read_text(encoding="utf-8"))
    return [
        {"q": q["question"], "gold": q["gold_article_ids"]}
        for q in data["questions"]
        if q.get("gold_article_ids") and q.get("question")
    ]


def _load_7() -> list[dict]:
    data = json.loads(Path(MULTI7_FILE).read_text(encoding="utf-8"))
    return [{"q": q["q"], "gold": q["gold"]} for q in data]


# ---------------------------------------------------------------------------
# Eval
# ---------------------------------------------------------------------------
def main() -> None:
    # 1) Kiem tra Ollama song + decompose san toan bo (do latency 1 lan)
    q31 = _load_31()
    q7 = _load_7()
    all_qs = q31 + q7

    print("== Kiem tra Ollama + decompose ==")
    try:
        _ = _call_ollama("Trả lời đúng một từ: OK")
    except Exception as e:  # noqa: BLE001
        print(f"OLLAMA LOI, DUNG (khong tai model moi): {type(e).__name__}: {e}")
        return

    cached: dict[str, list[str]] = {}
    if _SUBQ_CACHE_FILE.exists():
        cached = json.loads(_SUBQ_CACHE_FILE.read_text(encoding="utf-8"))
    subq_cache: dict[str, list[str]] = {}
    t0 = time.perf_counter()
    n_called = 0
    for item in all_qs:
        q = item["q"]
        if q in cached:
            subq_cache[q] = cached[q]
        else:
            subq_cache[q] = decompose(q)
            n_called += 1
    decomp_secs = time.perf_counter() - t0
    _SUBQ_CACHE_FILE.write_text(
        json.dumps(subq_cache, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    n = len(all_qs)
    if n_called:
        print(f"Decompose {n_called}/{n} cau (LLM) trong {decomp_secs:.1f}s "
              f"(~{decomp_secs / max(n_called,1):.2f}s/cau, model={config.OLLAMA_MODEL}).")
    else:
        print(f"Decompose: {n} cau lay tu cache dia (0 goi LLM).")

    # vi du 1 cau tach
    ex = q7[2]  # "Cong ty co tinh khong dong BHXH..."
    print("\n-- Vi du decompose --")
    print(f"GOC : {ex['q']}")
    for i, s in enumerate(subq_cache[ex["q"]], 1):
        print(f"  {i}. {s}")

    def run(dataset: list[dict], retrieve) -> tuple[int, int, int, list[str]]:
        """Tra ve (so cau du gold, so gold tim thay, tong gold, danh sach cau du)."""
        full = partial = total = 0
        done = []
        for item in dataset:
            gold = set(item["gold"])
            ranked = set(retrieve(item["q"], subq_cache[item["q"]], client))
            hit = len(gold & ranked)
            partial += hit
            total += len(gold)
            if hit == len(gold):
                full += 1
                done.append(item["q"])
        return full, partial, total, done

    with Neo4jClient() as client:
        print("\n" + "=" * 64)
        print(f"BO 31 single-gold ({len(q31)} cau)  —  recall@{TOP_K}")
        print("=" * 64)
        r31 = {}
        for name, fn in CONFIGS:
            full, _p, _t, _d = run(q31, fn)
            r31[name.strip()] = full
            print(f"  {name}: {full}/{len(q31)} ({full/len(q31):.1%})")

        print("\n" + "=" * 64)
        print(f"BO 7 multi-article ({len(q7)} cau)  —  recall@{TOP_K}")
        print("=" * 64)
        r7 = {}
        for name, fn in CONFIGS:
            full, part, tot, _d = run(q7, fn)
            r7[name.strip()] = (full, part, tot)
            print(f"  {name}: {full}/{len(q7)} du gold ; "
                  f"{part}/{tot} dieu ({part/tot:.1%})")

        # Cuu duoc nhung cau nao? so DENSE vs cac config
        print("\n" + "=" * 64)
        print("CAU DUOC CUU (so voi DENSE)")
        print("=" * 64)
        base_done = set(run(q31, retrieve_dense)[3]) | set(run(q7, retrieve_dense)[3])
        for name, fn in CONFIGS[1:]:
            d31 = run(q31, fn)[3]
            d7 = run(q7, fn)[3]
            rescued = (set(d31) | set(d7)) - base_done
            print(f"\n  [{name.strip()}] cuu them {len(rescued)} cau:")
            for q in rescued:
                print(f"    - {q[:85]}")

        # Chi tiet co che bo 7: gold nao dense, gold nao do graph (DENSE vs H3)
        print("\n" + "=" * 64)
        print("CHI TIET BO 7: DENSE vs H3 (gold dense / gold nho graph)")
        print("=" * 64)
        for item in q7:
            gold = item["gold"]
            dense_hit = set(retrieve_dense(item["q"], subq_cache[item["q"]], client))
            h3_rank = retrieve_h3(item["q"], subq_cache[item["q"]], client)
            h3_hit = set(h3_rank)
            print(f"\n  Q: {item['q'][:70]}")
            for g in gold:
                din = "dense✓" if g in dense_hit else "dense✗"
                h3in = "H3✓" if g in h3_hit else "H3✗"
                print(f"    {g:28} {din}  {h3in}")


if __name__ == "__main__":
    main()
