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
    monkeypatch.setattr(api.config, "TEMPORAL_ENABLED", True)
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
    assert "bản có hiệu lực tại 15/03/2025" in wired["llm"].call_args.args[0]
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


def _full(text, tu, den, **kw):
    return {"version_id": f"art_1@{tu}", "text": text, "tu": tu, "den": den, "nguon": "goc",
            "so_hieu": "51/2024/QH15", "sua_doi_boi": "", "thay_cho": "", "doc_id": "d", **kw}


def _versions(monkeypatch, *vs):
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(return_value={"art_1": "Điều 1. nội dung"}))
    monkeypatch.setattr(api.embedder, "get_versions", MagicMock(return_value={"art_1": list(vs)}))


def test_header_prepended_and_new_response_fields(client, wired):
    body = client.post("/chat", json={"question": "q"}).json()
    assert body["answer"].startswith("📅 Áp dụng quy định tại thời điểm 15/03/2025 (theo câu hỏi).\n\n")
    assert (body["ngay_ap_dung"], body["nguon_ngay"], body["canh_bao_chuyen_tiep"]) == ("2025-03-15", "cau_hoi", [])


def test_out_of_coverage_carries_date_fields(client, wired, monkeypatch):
    monkeypatch.setattr(api, "resolve_applicable_date", lambda q, c, t: ApplicableDate(20100601, "cau_hoi"))
    body = client.post("/chat", json={"question": "q"}).json()
    assert (body["ngay_ap_dung"], body["nguon_ngay"], body["canh_bao_chuyen_tiep"]) == ("2010-06-01", "cau_hoi", [])


def test_transition_note_for_default_date_only_for_cited(client, wired, monkeypatch):
    monkeypatch.setattr(api, "resolve_applicable_date", lambda q, c, t: ApplicableDate(20250915, "mac_dinh"))
    _versions(monkeypatch, _full("Điều 1.\n1. cũ.", 20200101, 20250701),
              _full("Điều 1.\n1. mới.", 20250701, OPEN_END, sua_doi_boi="x"))
    body = client.post("/chat", json={"question": "q"}).json()
    assert len(body["canh_bao_chuyen_tiep"]) == 1 and "1. cũ." in body["canh_bao_chuyen_tiep"][0]
    assert body["canh_bao_chuyen_tiep"][0] in body["answer"]
    wired["llm"].return_value = "khong trich"
    assert client.post("/chat", json={"question": "q"}).json()["canh_bao_chuyen_tiep"] == []


def test_no_transition_note_when_date_from_question(client, wired, monkeypatch):
    _versions(monkeypatch, _full("a", 20200101, 20250101), _full("b", 20250101, OPEN_END))
    assert client.post("/chat", json={"question": "q"}).json()["canh_bao_chuyen_tiep"] == []


def test_estimate_note_lowers_label_and_citation_carries_version(client, wired, monkeypatch):
    monkeypatch.setattr(api, "resolve_applicable_date", lambda q, c, t: ApplicableDate(20251231, "uoc_luong", year=2025))
    _versions(monkeypatch, _full("a", 20200101, 20250701), _full("b", 20250701, OPEN_END, sua_doi_boi="51-2024-qh15"))
    body = client.post("/chat", json={"question": "q"}).json()
    assert any(w["kind"] == "uoc_luong" for w in body["temporal_warnings"])
    assert body["evidence_label"] == api.CAN_KIEM_CHUNG
    assert "— sửa đổi bởi 51-2024-qh15" in body["answer"]
    item = body["citation_path"][0]
    assert (item["version_id"], item["tu"], item["den"]) == ("art_1@20250701", 20250701, OPEN_END)


def test_generated_suffix_not_flagged_but_prose_mention_is(client, wired, monkeypatch):
    _versions(monkeypatch, _full("a", 20200101, 20250101), _full("b", 20250101, OPEN_END, sua_doi_boi="51-2024-qh15"))
    body = client.post("/chat", json={"question": "q"}).json()
    assert "— sửa đổi bởi 51-2024-qh15" in body["answer"] and body["hallucinated_citations"] == []
    wired["llm"].return_value = "ok [1] theo 51-2024-qh15"
    body = client.post("/chat", json={"question": "q"}).json()
    assert body["hallucinated_citations"] == ["51-2024-qh15"]


_FUT_TEXT = "NOI DUNG SAP AP DUNG"


def _future_versions(monkeypatch):
    _versions(monkeypatch, _full("Điều 1.\n1. hiện hành.", 20250701, 20270301, sua_doi_boi="51-2024-qh15"),
              _full(f"Điều 1.\n1. {_FUT_TEXT}.", 20270301, OPEN_END, sua_doi_boi="53-2026-qh16"))


def test_upcoming_warning_listed_and_future_text_never_in_prompt(client, wired, monkeypatch):
    monkeypatch.setattr(api.config, "TEMPORAL_TODAY", "2026-12-14")
    monkeypatch.setattr(api, "resolve_applicable_date", lambda q, c, t: ApplicableDate(20261214, "mac_dinh"))
    _future_versions(monkeypatch)
    body = client.post("/chat", json={"question": "q"}).json()
    assert len(body["canh_bao_sap_hieu_luc"]) == 1
    assert "53/2026/QH16" in body["canh_bao_sap_hieu_luc"][0] and "01/03/2027" in body["canh_bao_sap_hieu_luc"][0]
    assert body["canh_bao_sap_hieu_luc"][0] in body["answer"]
    assert _FUT_TEXT not in wired["llm"].call_args.args[0]


def test_future_question_is_answered_by_today_with_notice(client, wired, monkeypatch):
    monkeypatch.setattr(api.config, "TEMPORAL_TODAY", "2026-12-14")
    monkeypatch.setattr(api, "resolve_applicable_date",
                        lambda q, c, t: ApplicableDate(20261214, "tuong_lai", requested=20270515))
    _future_versions(monkeypatch)
    body = client.post("/chat", json={"question": "q"}).json()
    assert body["nguon_ngay"] == "tuong_lai" and body["ngay_ap_dung"] == "2026-12-14"
    assert "Câu hỏi nêu thời điểm 15/05/2027: hiện quy định mới chưa có hiệu lực" in body["answer"]
    assert len(body["canh_bao_sap_hieu_luc"]) == 1 and "Câu hỏi nêu" not in body["canh_bao_sap_hieu_luc"][0]
    assert _FUT_TEXT not in wired["llm"].call_args.args[0]


def test_no_upcoming_warning_without_future_version(client, wired, monkeypatch):
    monkeypatch.setattr(api.config, "TEMPORAL_TODAY", "2026-12-14")
    monkeypatch.setattr(api, "resolve_applicable_date",
                        lambda q, c, t: ApplicableDate(20261214, "tuong_lai", requested=20270515))
    _versions(monkeypatch, _full("a", 20200101, OPEN_END))
    body = client.post("/chat", json={"question": "q"}).json()
    assert body["canh_bao_sap_hieu_luc"] == [] and "Câu hỏi nêu thời điểm 15/05/2027:" not in body["answer"]


def test_temporal_off_serves_like_before_spec_004(client, wired, monkeypatch):  # I1: kho v1 khong co tu/den
    monkeypatch.setattr(api.config, "TEMPORAL_ENABLED", False)
    resolve = MagicMock()
    monkeypatch.setattr(api, "resolve_applicable_date", resolve)
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(return_value={"art_1": "Điều 1. nội dung"}))
    body = client.post("/chat", json={"question": "năm 2010 tôi nghỉ việc"}).json()
    resolve.assert_not_called()
    assert wired["fep"].call_args.kwargs["as_of"] is None
    api.embedder.get_versions.assert_not_called()
    assert not body["answer"].startswith("📅") and "ngay_ap_dung" not in body
    assert "Điều 1. nội dung" in wired["llm"].call_args.args[0]


def _doc_rows(monkeypatch, rows):
    class _Client:
        def run(self, query, **kw):
            return rows if query == api._DOC_TEMPORAL_QUERY else []

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return None

    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _Client())


def test_document_expired_today_but_in_force_at_question_date_gets_no_warning(client, wired, monkeypatch):  # I5
    monkeypatch.setattr(api.config, "TEMPORAL_TODAY", "2026-12-14")
    _doc_rows(monkeypatch, [{"doc_id": "art", "so_hieu": "58/2014/QH13", "hieu_luc": "2016-01-01",
                             "het_hieu_luc": "2025-07-01", "trang_thai": "active"}])
    _versions(monkeypatch, _full("Điều 1. bản 58/2014", 20160101, 20250701))
    monkeypatch.setattr(api, "resolve_applicable_date", lambda q, c, t: ApplicableDate(20230601, "cau_hoi"))
    body = client.post("/chat", json={"question": "tháng 6/2023 tôi nghỉ việc"}).json()
    assert body["temporal_warnings"] == [] and "hết hiệu lực" not in body["answer"]
    assert body["evidence_label"] == api.CO_CAN_CU


def test_document_expired_at_question_date_still_warned(monkeypatch):  # I5
    _doc_rows(monkeypatch, [{"doc_id": "d", "so_hieu": "58/2014/QH13", "hieu_luc": "2016-01-01",
                             "het_hieu_luc": "2025-07-01", "trang_thai": "active"}])
    client = api.Neo4jClient()
    assert [w["kind"] for w in api._temporal_warnings(client, {"d"}, "2026-12-14")] == ["expired"]
    assert [w["kind"] for w in api._temporal_warnings(client, {"d"}, "2026-12-14", "2025-07-01")] == ["expired"]
    assert api._temporal_warnings(client, {"d"}, "2026-12-14", "2025-06-30") == []


# --- Hau kiem cau tra loi (fix/answer-checks) chay CUNG loc theo ngay ap dung ---


def test_numbers_are_checked_against_the_version_in_force(client, wired, monkeypatch):
    """So chi co o ban khac ngay ap dung la so khong can cu, du dung voi ban moi nhat."""
    _versions(monkeypatch, _full("Mức đóng là 8%.", 20200101, 20250701),
              _full("Mức đóng là 10%.", 20250701, OPEN_END))
    wired["llm"].return_value = "Mức đóng là 10% [1]."
    body = client.post("/chat", json={"question": "q"}).json()
    assert body["hidden_numbers"] == ["10%"]
    wired["llm"].return_value = "Mức đóng là 8% [1]."
    assert client.post("/chat", json={"question": "q"}).json()["hidden_numbers"] == []


def test_grouped_refs_get_the_version_suffix_and_its_date_is_not_a_fact(client, wired, monkeypatch):
    _versions(monkeypatch, _full("Mức đóng là 8%.", 20200101, 20250701))
    wired["llm"].return_value = "Mức đóng là 8% [ 1 ]."
    body = client.post("/chat", json={"question": "q"}).json()
    assert "bản hiệu lực đến 30/06/2025)" in body["answer"]
    assert body["cited_article_ids"] == ["art_1"]
    assert body["ungrounded_numbers"] + body["hidden_numbers"] == [] and body["hallucinated_citations"] == []


def test_doc_inside_a_hidden_link_is_still_flagged_next_to_a_version_suffix(client, wired, monkeypatch):
    _versions(monkeypatch, _full("Mức đóng là 8%.", 20200101, OPEN_END, sua_doi_boi="74/2025/QH15"))
    wired["llm"].return_value = "Mức đóng 8% [1]. Xem http://lua-dao.xyz/115-2015-nd-cp nhé."
    body = client.post("/chat", json={"question": "q"}).json()
    assert "lua-dao" not in body["answer"] and "sửa đổi bởi 74/2025/QH15" in body["answer"]
    assert body["hallucinated_citations"] == ["115-2015-nd-cp"]


def test_calculator_gets_the_applicable_date_and_its_failure_is_reported(client, wired, monkeypatch):
    seen = []

    def broken(question, as_of=None):
        seen.append(as_of)
        raise api.CalcUnavailable

    monkeypatch.setattr(api, "route_calculation", broken)
    resp = client.post("/chat", json={"question": "lương 20 triệu đóng thuế bao nhiêu"})
    assert resp.status_code == 200 and seen == [AS_OF]
    assert api._CALC_FAILED_WARNING in resp.json()["answer"]


def test_finalize_keeps_both_sides_across_several_parts():
    """Nhieu _PartAnswer: hau to cua moi phan khong bi soi, van ban trong link an cua mot phan van bi soi."""
    old = _full("a", 20200101, 20250101, so_hieu="1/2020/QH14")
    new = _full("b", 20200101, OPEN_END, sua_doi_boi="74/2025/QH15")

    def part(aid, version, **kw):
        ctx = api._ArticleContext(article_id=aid, content="nội dung", is_external=False, is_preview=False)
        base = dict(answer="", refused=False, cited_article_ids=[aid], ranked_ids=[aid], contexts={aid: ctx},
                    entry_point_ids={aid}, edges=[], context_doc_ids={"d"}, temporal_warnings=[],
                    ungrounded=[], bogus_refs=[], calc_text=None, versions={aid: version})
        return api._PartAnswer(**{**base, **kw})

    text = f"A (Điều 1, d{api.version_suffix(old)}). B (Điều 2, d{api.version_suffix(new)})."
    out = api._finalize([part("d_dieu-1", old, hidden_contacts=1),
                         part("d_dieu-2", new, calc_failed=True, hidden_docs={"115-2015-nd-cp"})], text, "q")
    assert out["answer"].startswith(text)
    assert out["hallucinated_citations"] == ["115-2015-nd-cp"]
    assert out["answer"].count(api._HIDDEN_CONTACT_WARNING) == 1
    assert out["answer"].count(api._CALC_FAILED_WARNING) == 1
    assert [c["version_id"] for c in out["citation_path"]] == ["art_1@20200101", "art_1@20200101"]


@pytest.mark.parametrize("temporal", [True, False])
def test_pinned_article_is_checked_like_retrieved_ones(client, wired, monkeypatch, temporal):
    """Exact lookup ghim Dieu ngoai retrieval: so doi chieu voi ban da ghim, hau to chi khi loc theo ngay."""
    pinned = _full("Mức đóng là 8%. Tra cứu tại http://vbpl.vn", 20200101, 20250101)  # het han tai AS_OF
    monkeypatch.setattr(api.config, "TEMPORAL_ENABLED", temporal)
    monkeypatch.setattr(api.config, "EXACT_LOOKUP_ENABLED", True)
    monkeypatch.setattr(api, "_doc_index", lambda: {})
    monkeypatch.setattr(api, "build_pins", lambda q, idx, ref: (["d_dieu-9"], []))
    monkeypatch.setattr(api.embedder, "get_versions", MagicMock(
        side_effect=lambda ids: {"d_dieu-9": [pinned]} if "d_dieu-9" in ids else {}))
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(
        side_effect=lambda ids, **kw: {i: pinned["text"] for i in ids if i == "d_dieu-9"}))
    wired["llm"].return_value = "Mức đóng là 8% [1], không phải 10% [1]. Xem http://vbpl.vn"
    body = client.post("/chat", json={"question": "Điều 9 quy định gì"}).json()
    assert body["cited_article_ids"] == ["d_dieu-9"] and body["hidden_numbers"] == ["10%"]
    assert "http://vbpl.vn" in body["answer"] and api._HIDDEN_CONTACT_WARNING not in body["answer"]
    assert ("bản hiệu lực đến 31/12/2024" in body["answer"]) is temporal
    assert body["hallucinated_citations"] == []


def test_contact_only_in_another_version_is_hidden(client, wired, monkeypatch):
    _versions(monkeypatch, _full("Nộp tại http://cu.gov.vn", 20200101, 20250101),
              _full("Nộp tại cơ quan BHXH.", 20250101, OPEN_END))
    wired["llm"].return_value = "Nộp tại http://cu.gov.vn [1]."
    body = client.post("/chat", json={"question": "q"}).json()
    assert "cu.gov.vn" not in body["answer"] and api._HIDDEN_CONTACT_WARNING in body["answer"]
    assert body["evidence_label"] != api.CO_CAN_CU


def test_calculated_numbers_and_source_article_version_pass_the_checks(client, wired, monkeypatch):
    calc = MagicMock(text="Thuế phải nộp: 120.000 đồng", source_article_ids=["d_dieu-10"])
    monkeypatch.setattr(api, "route_calculation", lambda q, as_of=None: calc)
    monkeypatch.setattr(api.embedder, "get_versions", MagicMock(side_effect=lambda ids: {
        i: [_full("Biểu thuế.", 20200101, OPEN_END, sua_doi_boi="74/2025/QH15")] for i in ids if i == "d_dieu-10"}))
    wired["llm"].return_value = "Thuế là 120.000 đồng [1]."
    body = client.post("/chat", json={"question": "q"}).json()
    assert body["cited_article_ids"] == ["d_dieu-10"] and "sửa đổi bởi 74/2025/QH15" in body["answer"]
    assert body["ungrounded_numbers"] + body["hidden_numbers"] == [] and body["hallucinated_citations"] == []
    assert api._CALC_FAILED_WARNING not in body["answer"]


def test_answer_checks_still_run_with_temporal_off(client, wired, monkeypatch):
    seen = []

    def broken(question, as_of=None):
        seen.append(as_of)
        raise api.CalcUnavailable

    monkeypatch.setattr(api.config, "TEMPORAL_ENABLED", False)
    monkeypatch.setattr(api, "route_calculation", broken)
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(return_value={"art_1": "Mức đóng là 8%."}))
    wired["llm"].return_value = "Mức đóng là 10% [1]. Gọi 0912345678."
    body = client.post("/chat", json={"question": "q"}).json()
    assert seen == [None] and body["hidden_numbers"] == ["10%"] and "0912345678" not in body["answer"]
    assert api._CALC_FAILED_WARNING in body["answer"] and api._HIDDEN_CONTACT_WARNING in body["answer"]
