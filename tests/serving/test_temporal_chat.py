"""T016: ngay ap dung noi vao /chat (loc theo as_of, do thi, bo tinh, ngoai vung)."""
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.retrieval.entry_point import EntryPointResult
from app.retrieval.traversal import TraversalEdge, TraversalResult
from app.serving import api
from app.serving.calculators import RETIREMENT_VALID, TAX_VALID, route_calculation
from app.temporal.applicable_date import ApplicableDate
from app.temporal.dates import OPEN_END

AS_OF = 20250315


def _version(text, tu, den):
    return {"version_id": "x", "text": text, "tu": tu, "den": den}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api.config, "RAG_API_TOKEN", "tok")
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)
    return TestClient(api.app, headers={"Authorization": "Bearer tok"})


@pytest.fixture
def wired(monkeypatch):
    class _Client:
        run = MagicMock(return_value=[])

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return None

    m = {
        "fep": MagicMock(return_value=[EntryPointResult(article_id="art_1", similarity=0.9)]),
        "llm": MagicMock(return_value="ok [1]"),
    }
    monkeypatch.setattr(api, "find_entry_points", m["fep"])
    monkeypatch.setattr(api, "_call_ollama", m["llm"])
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _Client())
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1"}, edges=[], external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(return_value={}))
    monkeypatch.setattr(api.embedder, "get_versions", MagicMock(return_value={}))
    monkeypatch.setattr(api, "resolve_applicable_date",
                        lambda q, call, today: ApplicableDate(AS_OF, "cau_hoi"))
    return m


def test_find_entry_points_receives_as_of(client, wired):
    client.post("/chat", json={"question": "hop dong thu viec"})
    assert wired["fep"].call_args.kwargs["as_of"] == AS_OF


def test_neighbour_without_valid_version_dropped_external_kept(client, wired, monkeypatch):
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2", "art_3"},
        edges=[TraversalEdge("art_1", "art_2", "REFERENCES"), TraversalEdge("art_1", "art_3", "REFERENCES")],
        external_article_ids={"art_3"}, visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_versions", MagicMock(return_value={
        "art_1": [_version("Bản 1", 20200101, OPEN_END)],
        "art_2": [_version("Bản cũ hết hạn", 20200101, 20240101)],
    }))
    monkeypatch.setattr(api.config, "MAX_CONTEXT_ARTICLES", 10)
    ids = [p["article_id"] for p in client.post("/chat", json={"question": "q"}).json()["citation_path"]]
    assert "art_2" not in ids and "art_1" in ids and "art_3" in ids


def test_prompt_uses_text_of_version_valid_at_date(client, wired, monkeypatch):
    monkeypatch.setattr(api.embedder, "get_versions", MagicMock(return_value={"art_1": [
        _version("NOI DUNG BAN CU", 20200101, 20250101),
        _version("NOI DUNG BAN MOI", 20250101, OPEN_END),
    ]}))
    client.post("/chat", json={"question": "q"})
    assert "NOI DUNG BAN MOI" in wired["llm"].call_args.args[0]
    assert "NOI DUNG BAN CU" not in wired["llm"].call_args.args[0]
    monkeypatch.setattr(api, "resolve_applicable_date",
                        lambda q, call, today: ApplicableDate(20230601, "cau_hoi"))
    client.post("/chat", json={"question": "q"})
    assert "NOI DUNG BAN CU" in wired["llm"].call_args.args[0]


def test_before_coverage_returns_out_of_coverage_without_llm_or_retrieval(client, wired, monkeypatch):
    monkeypatch.setattr(api, "resolve_applicable_date",
                        lambda q, call, today: ApplicableDate(20100601, "cau_hoi"))
    body = client.post("/chat", json={"question": "q"}).json()
    assert body["answer"] == api._OUT_OF_COVERAGE.format(ngay="01/01/2016")
    wired["llm"].assert_not_called()
    wired["fep"].assert_not_called()


def test_resolve_error_still_200_with_today(client, wired, monkeypatch):
    seen = {}

    def boom(q, call, today):
        raise RuntimeError("x")

    monkeypatch.setattr(api, "resolve_applicable_date", boom)
    monkeypatch.setattr(api.config, "TEMPORAL_TODAY", "2026-12-14")
    resp = client.post("/chat", json={"question": "q"})
    assert resp.status_code == 200
    assert wired["fep"].call_args.kwargs["as_of"] == 20261214


def _router_returns(monkeypatch, name, args):
    monkeypatch.setattr("app.serving.calculators.config.CALC_TOOLS_ENABLED", True)
    resp = MagicMock()
    resp.json.return_value = {"choices": [{"message": {"tool_calls": [
        {"function": {"name": name, "arguments": args}}]}}]}
    monkeypatch.setattr("app.serving.calculators.httpx.post", MagicMock(return_value=resp))


def test_tax_calculator_outside_validity_returns_none(monkeypatch):
    _router_returns(monkeypatch, "tinh_thue_tncn", {"thu_nhap_trieu": 20})
    assert TAX_VALID == (20260701, OPEN_END)
    assert route_calculation("thuế lương 20 triệu", as_of=20250101) is None
    assert route_calculation("thuế lương 20 triệu", as_of=20260801) is not None
    assert route_calculation("thuế lương 20 triệu") is not None


def test_retirement_calculator_validity(monkeypatch):
    _router_returns(monkeypatch, "tinh_tuoi_nghi_huu", {"gioi_tinh": "nam", "nam_sinh": 1970})
    assert RETIREMENT_VALID == (20210101, OPEN_END)
    assert route_calculation("nam sinh 1970 khi nào hưu", as_of=20200101) is None
    assert route_calculation("nam sinh 1970 khi nào hưu", as_of=20250101) is not None


def test_expired_neighbour_does_not_take_a_pool_slot(client, wired, monkeypatch):
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2", "art_3"},
        edges=[TraversalEdge("art_1", "art_2", "REFERENCES"), TraversalEdge("art_1", "art_3", "REFERENCES")],
        external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_versions", MagicMock(return_value={
        "art_1": [_version("a", 20200101, OPEN_END)],
        "art_2": [_version("b", 20200101, 20240101)],
        "art_3": [_version("c", 20200101, OPEN_END)],
    }))
    monkeypatch.setattr(api.config, "MAX_CONTEXT_ARTICLES", 2)
    ids = [p["article_id"] for p in client.post("/chat", json={"question": "q"}).json()["citation_path"]]
    assert ids == ["art_1", "art_3"]
