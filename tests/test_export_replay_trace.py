"""Offline check cho export_replay_trace: assemble_trace tao dung shape
ReplayTrace va _validate_shape bat loi - KHONG can Neo4j/Ollama/Chroma."""
import pytest

from scripts.export_replay_trace import assemble_trace, _validate_shape

_SPEC = {
    "id": "demo-lookup",
    "kind": "lookup",
    "fixture": False,
    "question": {"vi": "Câu hỏi?", "en": "A question?"},
    "summary_en": "An English summary.",
}
_RUN = {
    "date": "2026-12-02", "source_commit": "abc1234",
    "embedder": "BAAI/bge-m3", "reranker": "BAAI/bge-reranker-v2-m3",
    "model": "qwen2.5:7b-instruct", "hardware": "test",
}
_KW = dict(
    embed_ms=12.0, entry_ms=30.0,
    entry_items=[{"article_id": "41-2024-qh15_dieu-70", "score": 0.81}],
    traversal={"ms": 5.0, "edges": [], "added_ids": []},
    rerank={"ms": 40.0, "before": ["41-2024-qh15_dieu-70"],
            "after": [{"article_id": "41-2024-qh15_dieu-70", "score": 2.1}]},
    answer_ms=900.0, raw_answer="Trả lời có căn cứ (Điều 70).",
    guardrails={"hallucinated_citations": [], "temporal_warnings": []},
    articles={"41-2024-qh15_dieu-70": {
        "title": "41/2024/QH15 — Điều 70", "excerpt": "nội dung...",
        "url": None, "is_external": False}},
)


def test_assemble_trace_valid_shape():
    trace = assemble_trace(_SPEC, _RUN, **_KW)
    assert trace["schema_version"] == 1
    assert trace["id"] == "demo-lookup"
    assert set(trace["steps"]) == {
        "embed", "entry_points", "traversal", "rerank", "answer", "guardrails"}
    assert trace["steps"]["answer"]["summary_en"] == "An English summary."
    assert trace["articles"]["41-2024-qh15_dieu-70"]["is_external"] is False


def test_validate_rejects_empty_answer():
    trace = assemble_trace(_SPEC, _RUN, **_KW)
    trace["steps"]["answer"]["text_vi"] = ""
    with pytest.raises(AssertionError):
        _validate_shape(trace)


def test_validate_rejects_missing_guardrail_key():
    trace = assemble_trace(_SPEC, _RUN, **_KW)
    del trace["steps"]["guardrails"]["temporal_warnings"]
    with pytest.raises(AssertionError):
        _validate_shape(trace)
