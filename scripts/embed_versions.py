"""Embed 1 vector/phien ban (spec 004 FR-003). Ngay dang int de Chroma loc khoang."""
from app.retrieval import embedder

_BATCH = 256


def embed_versions(versions, doc_meta) -> int:
    for i in range(0, len(versions), _BATCH):
        chunk = versions[i:i + _BATCH]
        metas = [{"article_id": v.article_id, "doc_id": v.doc_id, "so_dieu": v.so_dieu,
                  "so_hieu": doc_meta.get(v.doc_id, {}).get("so_hieu", v.doc_id), "tu": v.tu, "den": v.den,
                  "nguon": v.nguon, "sua_doi_boi": v.sua_doi_boi, "dong_boi": v.dong_boi,
                  "thay_cho": doc_meta.get(v.doc_id, {}).get("thay_cho", "")} for v in chunk]
        embedder.upsert_embeddings([v.version_id for v in chunk], [v.text for v in chunk], metas)
    return len(versions)
