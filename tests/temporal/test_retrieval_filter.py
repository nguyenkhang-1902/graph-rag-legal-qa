from unittest.mock import MagicMock

from app.retrieval import embedder
from app.temporal.retrieval_filter import filter_valid_versions


def test_keeps_unversioned_drops_expired_returns_picked(monkeypatch):
    new = {"text": "moi", "tu": 20200101, "den": 99991231}
    old = {"text": "cu", "tu": 20100101, "den": 20200101}
    monkeypatch.setattr(embedder, "get_versions", MagicMock(return_value={
        "a": [old, new], "b": [old]}))
    kept, picked = filter_valid_versions(["a", "b", "ext"], 20250101)
    assert kept == ["a", "ext"]
    assert picked == {"a": new}
