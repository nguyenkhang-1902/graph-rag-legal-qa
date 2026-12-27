"""Tests cho app/retrieval/reranker.py (P3).

Mock cross-encoder model (khong tai model that) - kiem tra LOGIC sap xep +
xu ly ung vien thieu text, khong kiem tra chat luong diem cua model.
"""
from unittest.mock import MagicMock

from app import config
from app.retrieval import reranker


def _fake_model(scores: list[float]) -> MagicMock:
    model = MagicMock()
    model.predict.return_value = scores
    return model


def test_rerank_sorts_by_score_desc_and_cuts_top_k(monkeypatch):
    # 3 ung vien, diem khien thu tu dao lai: c (0.9) > a (0.5) > b (0.1).
    monkeypatch.setattr(reranker, "_get_model", lambda: _fake_model([0.5, 0.1, 0.9]))
    out = reranker.rerank_ids(
        "q",
        ["a", "b", "c"],
        {"a": "text a", "b": "text b", "c": "text c"},
        top_k=2,
    )
    assert out == ["c", "a"]


def test_rerank_appends_untexted_candidates_after_scored(monkeypatch):
    # "b" khong co text -> khong cham diem, giu lai o SAU cac id da rerank.
    monkeypatch.setattr(reranker, "_get_model", lambda: _fake_model([0.2, 0.9]))
    out = reranker.rerank_ids(
        "q",
        ["a", "b", "c"],
        {"a": "text a", "c": "text c"},  # b thieu text
        top_k=3,
    )
    # scored: c (0.9) > a (0.2); roi b (khong text) noi sau.
    assert out == ["c", "a", "b"]


def test_rerank_empty_candidates_returns_empty_without_loading_model(monkeypatch):
    called = {"loaded": False}

    def _boom():
        called["loaded"] = True
        raise AssertionError("khong duoc tai model khi khong co ung vien")

    monkeypatch.setattr(reranker, "_get_model", _boom)
    assert reranker.rerank_ids("q", [], {}, top_k=5) == []
    assert called["loaded"] is False


def test_rerank_no_scoreable_text_returns_original_order_without_model(monkeypatch):
    monkeypatch.setattr(
        reranker, "_get_model", lambda: (_ for _ in ()).throw(AssertionError("khong tai"))
    )
    # Khong ung vien nao co text -> tra ve thu tu goc (cat top_k), khong tai model.
    out = reranker.rerank_ids("q", ["a", "b", "c"], {}, top_k=2)
    assert out == ["a", "b"]


def _patch_cross_encoder(monkeypatch, predict_by_device: dict):
    """Thay CrossEncoder that bang ban gia: ghi lai kwargs, `predict` theo device."""
    import sentence_transformers

    loaded = []

    def _fake(_name, **kwargs):
        loaded.append(kwargs)
        model = MagicMock()
        model.predict.side_effect = predict_by_device[kwargs["device"]]
        return model

    monkeypatch.setattr(sentence_transformers, "CrossEncoder", _fake)
    monkeypatch.setattr(reranker, "_model", None)
    return loaded


def test_gpu_model_uses_half_precision(monkeypatch):
    import torch

    monkeypatch.setattr(config, "RERANKER_DEVICE", "cuda")
    loaded = _patch_cross_encoder(monkeypatch, {"cuda": lambda *a, **k: [0.1, 0.9]})
    assert reranker.rerank_ids("q", ["a", "b"], {"a": "x", "b": "y"}, top_k=2) == ["b", "a"]
    assert loaded[0]["model_kwargs"] == {"dtype": torch.float16}


def test_gpu_out_of_memory_falls_back_to_cpu_and_stays_there(monkeypatch):
    """Card bi chuong trinh khac chiem -> cau hoi van phai duoc tra loi."""
    import torch

    def _oom(*_a, **_k):
        raise torch.cuda.OutOfMemoryError("het VRAM")

    monkeypatch.setattr(config, "RERANKER_DEVICE", "cuda")
    loaded = _patch_cross_encoder(monkeypatch, {"cuda": _oom, "cpu": lambda *a, **k: [0.1, 0.9]})
    for _ in range(2):
        assert reranker.rerank_ids("q", ["a", "b"], {"a": "x", "b": "y"}, top_k=2) == ["b", "a"]
    assert [k["device"] for k in loaded] == ["cuda", "cpu"]


def test_concurrent_requests_never_score_at_the_same_time(monkeypatch):
    """/chat chay nhieu luong: 2 cau cung luc khong duoc giam len nhau tren GPU."""
    import threading
    import time
    from concurrent.futures import ThreadPoolExecutor

    busy, overlaps = threading.Lock(), []

    def _slow(*_a, **_k):
        got = busy.acquire(blocking=False)
        overlaps.append(not got)
        time.sleep(0.05)
        if got:
            busy.release()
        return [0.1, 0.9]

    monkeypatch.setattr(config, "RERANKER_DEVICE", "cpu")
    loaded = _patch_cross_encoder(monkeypatch, {"cpu": _slow})
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda _: reranker.rerank_ids("q", ["a", "b"], {"a": "x", "b": "y"}, 2), range(4)))
    assert not any(overlaps) and len(loaded) == 1
