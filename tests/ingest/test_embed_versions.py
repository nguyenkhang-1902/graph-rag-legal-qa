from unittest.mock import MagicMock

import scripts.embed_versions as ev
from app.temporal.versions import Version


def test_embed_versions_ids_and_metadata(monkeypatch):
    up = MagicMock()
    monkeypatch.setattr(ev.embedder, "upsert_embeddings", up)
    v = Version("d_dieu-1@20250701", "d_dieu-1", "d", "1", 20250701, 99991231, "sua_doi", "txt", "s", "s_dieu-1")
    n = ev.embed_versions([v], {"d": {"so_hieu": "1/2024/QH15", "thay_cho": "old"}})
    ids, texts, metas = up.call_args.args
    assert n == 1 and ids == ["d_dieu-1@20250701"] and texts == ["txt"]
    assert metas[0] == {"article_id": "d_dieu-1", "doc_id": "d", "so_dieu": "1", "so_hieu": "1/2024/QH15",
                        "tu": 20250701, "den": 99991231, "nguon": "sua_doi", "sua_doi_boi": "s", "thay_cho": "old", "dong_boi": ""}
