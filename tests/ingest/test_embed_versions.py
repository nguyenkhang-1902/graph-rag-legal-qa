from unittest.mock import MagicMock

import scripts.embed_versions as ev
from app.temporal.versions import Version


def test_embed_versions_ids_and_metadata(monkeypatch):
    up = MagicMock()
    monkeypatch.setattr(ev.embedder, "upsert_embeddings", up)
    v = Version("d_dieu-1@20250701", "d_dieu-1", "d", "1", 20250701, 99991231, "sua_doi", "txt", "s", "s_dieu-1")
    n = ev.embed_versions([v], {"d": {"so_hieu": "1/2024/QH15", "thay_cho": "old", "thay_boi": "2/2026/NĐ-CP"}})
    ids, texts, metas = up.call_args.args
    assert n == 1 and ids == ["d_dieu-1@20250701"] and texts == ["txt"]
    assert metas[0] == {"article_id": "d_dieu-1", "doc_id": "d", "so_dieu": "1", "so_hieu": "1/2024/QH15",
                        "tu": 20250701, "den": 99991231, "nguon": "sua_doi", "sua_doi_boi": "s", "thay_cho": "old", "dong_boi": "",
                        "thay_boi": "2/2026/NĐ-CP"}


def _ver(i, n):
    return Version(f"d_dieu-{i}@20250701", f"d_dieu-{i}", "d", str(i), 20250701, 99991231, "sua_doi", "x" * n, "s", "s")


def test_batch_by_chars_respects_both_limits_and_keeps_all():
    items = [(f"id{i}", "x" * (10 + i)) for i in range(50)]
    batches = ev.batch_by_chars(items, max_chars=100, max_items=4)
    assert all(len(b) <= 4 and sum(len(t) for _, t in b) <= 100 for b in batches)
    flat = [i for b in batches for i, _ in b]
    assert sorted(flat) == sorted(i for i, _ in items) and len(flat) == len(set(flat))


def test_batch_by_chars_oversize_text_alone():
    items = [("a", "x" * 10), ("big", "x" * 500), ("b", "x" * 10)]
    batches = ev.batch_by_chars(items, max_chars=100, max_items=256)
    assert [("big", "x" * 500)] in batches
    assert sum(len(b) for b in batches) == 3


def test_batch_by_chars_deterministic():
    items = [(f"id{i}", "x" * (i % 7 + 1)) for i in range(40)]
    assert ev.batch_by_chars(items, 20, 5) == ev.batch_by_chars(list(items), 20, 5)


def test_embed_versions_splits_by_chars(monkeypatch):
    up = MagicMock()
    monkeypatch.setattr(ev.embedder, "upsert_embeddings", up)
    monkeypatch.setattr(ev.config, "EMBED_MAX_BATCH_CHARS", 200000)
    vs = [_ver(1, 150000), _ver(2, 150000), _ver(3, 10000)]
    assert ev.embed_versions(vs, {}) == 3
    assert up.call_count >= 2
    for call in up.call_args_list:
        texts = call.args[1]
        assert len(texts) == 1 or sum(map(len, texts)) <= 200000
    assert sum(len(c.args[0]) for c in up.call_args_list) == 3
