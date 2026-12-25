"""Embed 1 vector/phien ban (spec 004 FR-003). Ngay dang int de Chroma loc khoang."""
from app import config
from app.retrieval import embedder

_MAX_ITEMS = 256


def batch_by_chars(texts_with_ids, max_chars: int, max_items: int):
    """Chia lo theo tong ky tu (giam RAM tokenize+encode); van ban > max_chars nam rieng 1 lo."""
    ordered = sorted(texts_with_ids, key=lambda p: (-len(p[1]), p[0]))
    batches, cur, size = [], [], 0
    for item in ordered:
        n = len(item[1])
        if cur and (size + n > max_chars or len(cur) >= max_items):
            batches.append(cur)
            cur, size = [], 0
        cur.append(item)
        size += n
    if cur:
        batches.append(cur)
    return batches


def embed_versions(versions, doc_meta) -> int:
    by_id = {v.version_id: v for v in versions}
    for batch in batch_by_chars([(v.version_id, v.text) for v in versions], config.EMBED_MAX_BATCH_CHARS, _MAX_ITEMS):
        chunk = [by_id[i] for i, _ in batch]
        metas = [{"article_id": v.article_id, "doc_id": v.doc_id, "so_dieu": v.so_dieu,
                  "so_hieu": doc_meta.get(v.doc_id, {}).get("so_hieu", v.doc_id), "tu": v.tu, "den": v.den,
                  "nguon": v.nguon, "sua_doi_boi": v.sua_doi_boi, "dong_boi": v.dong_boi,
                  "thay_cho": doc_meta.get(v.doc_id, {}).get("thay_cho", ""),
                  "thay_boi": doc_meta.get(v.doc_id, {}).get("thay_boi", "")} for v in chunk]
        embedder.upsert_embeddings([v.version_id for v in chunk], [v.text for v in chunk], metas)
    return len(versions)
