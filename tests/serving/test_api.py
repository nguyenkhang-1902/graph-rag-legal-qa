"""Tests cho app/serving/api.py (T014, POST /chat).

Khong co Ollama/Neo4j/Chroma that trong cac test nay - mock o ranh gioi
(cung quy uoc "honest mocking" nhu tests/retrieval/test_traversal.py mock
Neo4jClient.run, tests/retrieval/test_entry_point.py mock embed_texts/
Chroma): mock `find_entry_points`, `traverse`, `embedder.get_texts`,
`Neo4jClient`, va `_call_ollama` (helper Ollama-calling da tach rieng khoi
route handler, xem docstring api.py). Endpoint nay khong duoc phep goi
mang that toi Ollama/Neo4j trong unit test.

Cac case theo task-3e-brief.md:
  1. Khong tim duoc entry point nao -> tra loi "khong tim thay" ro rang,
     `traverse`/`Neo4jClient`/`_call_ollama` KHONG duoc goi (early-return
     that su, khong phai tinh co dung).
  2. Truong hop binh thuong: entry point + traversal nho, TAT CA article
     da duoc embed (nhom 2) -> ngu canh dung dung noi dung that, prompt gui
     cho Ollama chua noi dung cac article, response co citation_path/
     edges_used khop voi traversal result.
  3. Mot article `is_external=True` trong traversal result -> noi dung
     KHONG duoc gui cho LLM nhu that (chi co marker "khong co du lieu"),
     va citation_path phan anh `is_external: true`.
  4. Mot article that, khong external, nhung KHONG co trong ket qua mock
     cua `embedder.get_texts` (mo phong "chua duoc embed") -> fallback ve
     preview tu Neo4j, khong crash, khong bi coi la external.
  5. `_call_ollama` rieng: xac nhan goi dung `/api/generate` voi
     model/prompt/stream=false, va parse dung truong "response" tu JSON
     tra ve - khop API shape THAT da verify tren Ollama that dang chay o
     may nay (xem module docstring api.py).
"""
import logging
from unittest.mock import MagicMock

import h11
import httpx
import pytest
from fastapi.testclient import TestClient

from app.retrieval.entry_point import EntryPointResult
from app.retrieval.traversal import TraversalEdge, TraversalResult
from app.serving import api


class _FakeNeo4jClient:
    """Context manager gia lap cho `Neo4jClient` - `run` la MagicMock de
    test kiem tra duoc query/tham so gui di, tra ve `rows` da chuan bi san
    (mo phong ket qua `_MISSING_ARTICLE_INFO_QUERY`)."""

    def __init__(self, rows: list[dict] | None = None):
        self.run = MagicMock(return_value=rows or [])

    def __enter__(self) -> "_FakeNeo4jClient":
        return self

    def __exit__(self, *args) -> None:
        return None


_TEST_TOKEN = "test-rag-token"


@pytest.fixture
def test_client(monkeypatch) -> TestClient:
    # Set token (ENV) + gui san Bearer header -> cac test luong di qua guard.
    monkeypatch.setattr(api.config, "RAG_API_TOKEN", _TEST_TOKEN)
    return TestClient(api.app, headers={"Authorization": f"Bearer {_TEST_TOKEN}"})


# --- Case 1: khong co entry point -------------------------------------------


def test_no_entry_points_returns_graceful_answer_without_traversal_or_ollama(
    monkeypatch, test_client
):
    monkeypatch.setattr(api, "find_entry_points", MagicMock(return_value=[]))
    mock_traverse = MagicMock()
    monkeypatch.setattr(api, "traverse", mock_traverse)
    mock_call_ollama = MagicMock()
    monkeypatch.setattr(api, "_call_ollama", mock_call_ollama)
    # Cac test nay kiem tra luong KHONG rerank (mock find_entry_points/get_texts
    # co dinh); tat rerank de khong tai cross-encoder that. Rerank co test rieng.
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)
    mock_neo4j_cls = MagicMock()
    monkeypatch.setattr(api, "Neo4jClient", mock_neo4j_cls)

    response = test_client.post("/chat", json={"question": "cau hoi khong lien quan"})

    assert response.status_code == 200
    body = response.json()
    assert body["citation_path"] == []
    assert body["edges_used"] == []
    assert "không tìm thấy" in body["answer"].lower()

    mock_traverse.assert_not_called()
    mock_call_ollama.assert_not_called()
    mock_neo4j_cls.assert_not_called()


# --- Case 2: truong hop binh thuong, tat ca da embed ------------------------


def test_normal_case_all_embedded_builds_context_and_returns_citation_path(
    monkeypatch, test_client
):
    monkeypatch.setattr(
        api,
        "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="art_1", similarity=0.9)]),
    )
    traversal_result = TraversalResult(
        visited_article_ids={"art_1", "art_2"},
        edges=[TraversalEdge("art_1", "art_2", "REFERENCES")],
        external_article_ids=set(),
        visited_term_ids=set(),
    )
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=traversal_result))
    monkeypatch.setattr(
        api.embedder,
        "get_texts",
        MagicMock(
            return_value={
                "art_1": "Noi dung day du cua Dieu 1 ve nghi phep nam.",
                "art_2": "Noi dung day du cua Dieu 2 duoc Dieu 1 tham chieu toi.",
            }
        ),
    )
    fake_client = _FakeNeo4jClient()
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: fake_client)
    mock_call_ollama = MagicMock(return_value="cau tra loi mo phong")
    monkeypatch.setattr(api, "_call_ollama", mock_call_ollama)
    # Cac test nay kiem tra luong KHONG rerank (mock find_entry_points/get_texts
    # co dinh); tat rerank de khong tai cross-encoder that. Rerank co test rieng.
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)

    response = test_client.post("/chat", json={"question": "nghi phep nam the nao?"})

    assert response.status_code == 200
    body = response.json()
    assert body["answer"] == "cau tra loi mo phong"
    assert body["citation_path"] == [
        {"article_id": "art_1", "is_entry_point": True, "is_external": False, "is_preview": False},
        {"article_id": "art_2", "is_entry_point": False, "is_external": False, "is_preview": False},
    ]
    assert body["edges_used"] == [
        {"from_article_id": "art_1", "to_id": "art_2", "relationship_type": "REFERENCES"}
    ]

    # khong can query missing-article (ca hai article deu da co trong texts);
    # van co 1 call Temporal Resolver (query metadata hieu luc) - loc rieng.
    missing_calls = [
        c for c in fake_client.run.call_args_list
        if c.args and c.args[0] == api._MISSING_ARTICLE_INFO_QUERY
    ]
    assert missing_calls == []

    mock_call_ollama.assert_called_once()
    prompt = mock_call_ollama.call_args.args[0]
    assert "Noi dung day du cua Dieu 1 ve nghi phep nam." in prompt
    assert "Noi dung day du cua Dieu 2 duoc Dieu 1 tham chieu toi." in prompt
    assert "art_1" in prompt
    assert "art_2" in prompt


# --- Case 3: article is_external=True ---------------------------------------


def test_external_article_content_not_sent_to_llm_and_marked_in_citation_path(
    monkeypatch, test_client
):
    monkeypatch.setattr(
        api,
        "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="art_1", similarity=0.9)]),
    )
    traversal_result = TraversalResult(
        visited_article_ids={"art_1", "art_ext"},
        edges=[TraversalEdge("art_1", "art_ext", "REFERENCES")],
        external_article_ids={"art_ext"},
        visited_term_ids=set(),
    )
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=traversal_result))
    monkeypatch.setattr(
        api.embedder,
        "get_texts",
        MagicMock(return_value={"art_1": "Noi dung that cua Dieu 1."}),
    )
    fake_client = _FakeNeo4jClient(
        rows=[
            {
                "article_id": "art_ext",
                "is_external": True,
                "noi_dung_preview": None,
            }
        ]
    )
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: fake_client)
    mock_call_ollama = MagicMock(return_value="cau tra loi mo phong")
    monkeypatch.setattr(api, "_call_ollama", mock_call_ollama)
    # Cac test nay kiem tra luong KHONG rerank (mock find_entry_points/get_texts
    # co dinh); tat rerank de khong tai cross-encoder that. Rerank co test rieng.
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)

    response = test_client.post("/chat", json={"question": "cau hoi"})

    assert response.status_code == 200
    body = response.json()
    citation_by_id = {c["article_id"]: c for c in body["citation_path"]}
    assert citation_by_id["art_ext"]["is_external"] is True
    assert citation_by_id["art_ext"]["is_preview"] is False
    assert citation_by_id["art_1"]["is_external"] is False

    # Neo4j duoc goi batched CHI cho id khong co trong texts (art_ext) - loc
    # dung call missing-article (con 1 call nua la Temporal Resolver).
    missing_calls = [
        c for c in fake_client.run.call_args_list
        if c.args and c.args[0] == api._MISSING_ARTICLE_INFO_QUERY
    ]
    assert len(missing_calls) == 1
    assert missing_calls[0].kwargs["ids"] == ["art_ext"]

    prompt = mock_call_ollama.call_args.args[0]
    assert "art_ext" in prompt
    assert "KHÔNG có trong dữ liệu đã ingest" in prompt
    # khong bao gio bia noi dung that cho article external (khong co du
    # lieu gi de bia ngoai marker)
    assert "None" not in prompt


# --- Case 4: article that, khong external, chua duoc embed -----------------


def test_not_yet_embedded_article_falls_back_to_neo4j_preview(monkeypatch, test_client):
    monkeypatch.setattr(
        api,
        "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="art_1", similarity=0.9)]),
    )
    traversal_result = TraversalResult(
        visited_article_ids={"art_1", "art_not_embedded"},
        edges=[TraversalEdge("art_1", "art_not_embedded", "REFERENCES")],
        external_article_ids=set(),
        visited_term_ids=set(),
    )
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=traversal_result))
    monkeypatch.setattr(
        api.embedder,
        "get_texts",
        MagicMock(return_value={"art_1": "Noi dung that cua Dieu 1."}),
    )
    fake_client = _FakeNeo4jClient(
        rows=[
            {
                "article_id": "art_not_embedded",
                "is_external": False,
                "noi_dung_preview": "Tom tat ngan gon cua Dieu chua embed.",
            }
        ]
    )
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: fake_client)
    mock_call_ollama = MagicMock(return_value="cau tra loi mo phong")
    monkeypatch.setattr(api, "_call_ollama", mock_call_ollama)
    # Cac test nay kiem tra luong KHONG rerank (mock find_entry_points/get_texts
    # co dinh); tat rerank de khong tai cross-encoder that. Rerank co test rieng.
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)

    response = test_client.post("/chat", json={"question": "cau hoi"})

    assert response.status_code == 200
    body = response.json()
    citation_by_id = {c["article_id"]: c for c in body["citation_path"]}
    # KHONG duoc coi la external - day la noi dung that, chi la chua embed
    assert citation_by_id["art_not_embedded"]["is_external"] is False
    # nhung PHAI duoc danh dau la preview (rut gon) de nguoi goi biet do la
    # noi dung it tin cay hon full text - day chinh la finding review vua sua
    assert citation_by_id["art_not_embedded"]["is_preview"] is True
    assert citation_by_id["art_1"]["is_preview"] is False

    prompt = mock_call_ollama.call_args.args[0]
    assert "Tom tat ngan gon cua Dieu chua embed." in prompt
    assert "preview rút gọn" in prompt


# --- Case 5: _call_ollama - API shape that cua Ollama ------------------------


def test_call_ollama_posts_to_generate_endpoint_and_parses_response_field(monkeypatch):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "model": "qwen2.5:7b-instruct",
        "response": "cau tra loi that",
        "done": True,
    }
    mock_response.raise_for_status = MagicMock()
    mock_post = MagicMock(return_value=mock_response)
    monkeypatch.setattr(api.httpx, "post", mock_post)
    monkeypatch.setattr(api.config, "OLLAMA_BASE_URL", "http://localhost:11434")
    monkeypatch.setattr(api.config, "OLLAMA_MODEL", "qwen2.5:7b-instruct")
    monkeypatch.setattr(api.config, "OLLAMA_NUM_CTX", 8192)
    monkeypatch.setattr(api.config, "OLLAMA_TEMPERATURE", 0.2)

    result = api._call_ollama("mot prompt test")

    assert result == "cau tra loi that"
    mock_post.assert_called_once_with(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen2.5:7b-instruct",
            "prompt": "mot prompt test",
            "stream": False,
            "options": {"num_ctx": 8192, "temperature": 0.2},
        },
        timeout=api._OLLAMA_TIMEOUT_SECONDS,
    )
    mock_response.raise_for_status.assert_called_once()


def test_call_ollama_raises_on_http_error(monkeypatch):
    """Khong nuot loi HTTP (vd Ollama khong reachable/model khong ton tai) -
    de FastAPI tra ve 500 ro rang thay vi tra loi im lang sai."""
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
        "boom", request=MagicMock(), response=MagicMock()
    )
    monkeypatch.setattr(api.httpx, "post", MagicMock(return_value=mock_response))

    with pytest.raises(httpx.HTTPStatusError):
        api._call_ollama("mot prompt test")


# === T028: gioi han ngu canh + dung THU TU XEP HANG ========================
# Sau khi them vector cap Khoan, so ung vien trung binh tang 6.0 -> 17.1
# Article/cau hoi. Do that tren 793 cau Zalo gold: recall bao hoa o muc cat 10
# (71.1% o k=4, 75.4% tu k=10 tro len), nen cat o 10 khong mat gi ma giam 41%
# ngu canh.
#
# BUG TIEM AN duoc sua cung luc: truoc day `_build_prompt`/citation_path sap
# theo `sorted(contexts)` - thu tu CHU CAI cua article_id, khong lien quan do
# lien quan. Chua lo ra vi khong ai cat; nhung khi da cat thi cat theo chu cai
# se giu 10 Dieu TUY Y.


def test_context_is_capped_at_max_context_articles(monkeypatch, test_client):
    monkeypatch.setattr(api.config, "MAX_CONTEXT_ARTICLES", 3)
    monkeypatch.setattr(
        api,
        "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="art_entry", similarity=0.9)]),
    )
    many = [f"art_t{i}" for i in range(10)]
    traversal_result = TraversalResult(
        visited_article_ids={"art_entry", *many},
        edges=[TraversalEdge("art_entry", t, "REFERENCES") for t in many],
        external_article_ids=set(),
        visited_term_ids=set(),
    )
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=traversal_result))
    monkeypatch.setattr(
        api.embedder, "get_texts",
        MagicMock(return_value={aid: f"noi dung {aid}" for aid in ["art_entry", *many]}),
    )
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _FakeNeo4jClient())
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value="tra loi"))

    body = test_client.post("/chat", json={"question": "cau hoi"}).json()

    assert len(body["citation_path"]) == 3, "khong cat theo MAX_CONTEXT_ARTICLES"


def test_capped_context_keeps_entry_point_and_ranked_order_not_alphabetical(
    monkeypatch, test_client
):
    # Entry point ten "zzz" (cuoi bang chu cai) PHAI duoc giu; Article traversal
    # ten "aaa" (dau bang chu cai) phai xuong sau. Neu con sap theo chu cai thi
    # test nay do.
    monkeypatch.setattr(api.config, "MAX_CONTEXT_ARTICLES", 2)
    monkeypatch.setattr(
        api,
        "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="zzz_entry", similarity=0.9)]),
    )
    traversal_result = TraversalResult(
        visited_article_ids={"zzz_entry", "aaa_first_edge", "bbb_second_edge"},
        edges=[
            TraversalEdge("zzz_entry", "aaa_first_edge", "REFERENCES"),
            TraversalEdge("zzz_entry", "bbb_second_edge", "REFERENCES"),
        ],
        external_article_ids=set(),
        visited_term_ids=set(),
    )
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=traversal_result))
    monkeypatch.setattr(
        api.embedder, "get_texts",
        MagicMock(return_value={
            "zzz_entry": "noi dung entry",
            "aaa_first_edge": "noi dung canh 1",
            "bbb_second_edge": "noi dung canh 2",
        }),
    )
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _FakeNeo4jClient())
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value="tra loi"))

    body = test_client.post("/chat", json={"question": "cau hoi"}).json()
    ids = [c["article_id"] for c in body["citation_path"]]

    assert ids == ["zzz_entry", "aaa_first_edge"], (
        "phai theo thu tu xep hang (entry point truoc), khong theo chu cai"
    )
    assert body["citation_path"][0]["is_entry_point"] is True


# --- Rerank path (P3): cross-encoder cham diem lai truoc khi cat ------------


def test_rerank_enabled_reorders_context_by_reranker(monkeypatch, test_client):
    """Khi RERANK_ENABLED, chat() phai goi rerank_ids va DUNG thu tu no tra ve
    (o day dao art_1<->art_2) lam thu tu ngu canh + citation_path."""
    monkeypatch.setattr(api.config, "RERANK_ENABLED", True)
    monkeypatch.setattr(
        api,
        "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="art_1", similarity=0.9)]),
    )
    traversal_result = TraversalResult(
        visited_article_ids={"art_1", "art_2"},
        edges=[TraversalEdge("art_1", "art_2", "REFERENCES")],
        external_article_ids=set(),
        visited_term_ids=set(),
    )
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=traversal_result))
    monkeypatch.setattr(
        api.embedder,
        "get_texts",
        MagicMock(return_value={"art_1": "noi dung 1", "art_2": "noi dung 2"}),
    )
    # Reranker dao thu tu: art_2 dung dau (giu la ung vien lien quan nhat).
    mock_rerank = MagicMock(return_value=["art_2", "art_1"])
    monkeypatch.setattr(api, "rerank_ids", mock_rerank)
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _FakeNeo4jClient())
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value="tra loi"))

    body = test_client.post("/chat", json={"question": "cau hoi"}).json()

    mock_rerank.assert_called_once()
    # citation_path theo THU TU RERANK: art_2 truoc art_1.
    assert [c["article_id"] for c in body["citation_path"]] == ["art_2", "art_1"]
    # art_1 van la entry point du bi xep sau boi reranker.
    art1 = next(c for c in body["citation_path"] if c["article_id"] == "art_1")
    assert art1["is_entry_point"] is True


# --- Guardrail hau xu ly: chan LLM trich dan van ban ngoai ngu canh --------

def test_guard_hallucinated_citations_flags_docs_not_in_context():
    ctx_docs = {"41-2024-qh15", "158-2025-nd-cp"}
    ans = "Theo Nghị định 115/2015/NĐ-CP thì lao động nữ nghỉ 6 tháng."
    guarded, hallu = api._guard_hallucinated_citations(ans, ctx_docs)
    assert hallu == ["115-2015-nd-cp"]
    assert "⚠️" in guarded and "115-2015-nd-cp" in guarded


def test_guard_hallucinated_citations_ok_when_all_in_context():
    ctx_docs = {"41-2024-qh15"}
    ans = "Theo Điều 70 41-2024-qh15_dieu-70 thì..."
    guarded, hallu = api._guard_hallucinated_citations(ans, ctx_docs)
    assert hallu == []
    assert guarded == ans  # khong gan canh bao


def test_guard_hallucinated_citations_recognizes_article_id_form():
    ctx_docs = {"41-2024-qh15"}
    ans = "Theo 158-2025-nd-cp_dieu-14 thì..."  # doc_id 158-2025-nd-cp KHONG trong ctx
    _guarded, hallu = api._guard_hallucinated_citations(ans, ctx_docs)
    assert hallu == ["158-2025-nd-cp"]


# --- Case: Bearer token guard (KT-TOKEN-001) --------------------------------


def test_chat_401_when_token_missing(monkeypatch):
    monkeypatch.setattr(api.config, "RAG_API_TOKEN", _TEST_TOKEN)
    client = TestClient(api.app)  # khong gui Authorization
    assert client.post("/chat", json={"question": "x"}).status_code == 401


def test_chat_401_when_token_wrong(monkeypatch):
    monkeypatch.setattr(api.config, "RAG_API_TOKEN", _TEST_TOKEN)
    client = TestClient(api.app, headers={"Authorization": "Bearer sai-token"})
    assert client.post("/chat", json={"question": "x"}).status_code == 401


def test_chat_503_when_token_not_configured(monkeypatch):
    monkeypatch.setattr(api.config, "RAG_API_TOKEN", "")  # fail-closed
    client = TestClient(api.app, headers={"Authorization": "Bearer bat-ky"})
    assert client.post("/chat", json={"question": "x"}).status_code == 503


# --- Case: hau kiem so lieu (ungrounded_numbers) trong chat() ---------------


def _setup_chat(monkeypatch, source_text: str, answer: str):
    """Setup chung: 1 entry point, context = source_text, LLM tra ve `answer`."""
    monkeypatch.setattr(api, "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="art_1", similarity=0.9)]))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1"}, edges=[], external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(return_value={"art_1": source_text}))
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _FakeNeo4jClient())
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value=answer))
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)


def test_chat_flags_invented_number(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Mức hưởng 60% mức bình quân tiền lương.",
                answer="Mức hưởng trợ cấp thất nghiệp là 75% tiền lương.")
    body = test_client.post("/chat", json={"question": "muc huong bao nhieu?"}).json()
    assert body["hidden_numbers"] == ["75%"]
    assert body["ungrounded_numbers"] == []
    assert "75%" not in body["answer"]
    assert body["answer"].count("Đã ẩn số liệu lạ") == 1
    assert "Số liệu cần kiểm chứng" not in body["answer"]
    assert body["evidence_label"] == "can_kiem_chung"


def test_chat_so_nguoi_hoi_neu_chi_canh_bao(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Mức hưởng 60% mức bình quân tiền lương.",
                answer="Mức hưởng là 60%, không phải 75% [1].")
    body = test_client.post("/chat", json={"question": "em được hưởng 75% đúng không?"}).json()
    assert "không phải 75%" in body["answer"]
    assert body["ungrounded_numbers"] == ["75%"] and body["hidden_numbers"] == []
    assert "Số liệu cần kiểm chứng" in body["answer"] and "Đã ẩn số liệu lạ" not in body["answer"]
    assert body["evidence_label"] == "can_kiem_chung"


@pytest.mark.parametrize("history, hidden", [
    ([{"role": "user", "content": "em đóng 28 năm"}, {"role": "assistant", "content": "Dạ."}], []),
    ([{"role": "user", "content": "em đóng lâu rồi"}, {"role": "assistant", "content": "Bạn đóng 28 năm."}], ["28 năm"]),
    ([{"role": "user", "content": "em dong 28 nam"}], []),
], ids=["nguoi-hoi-neu", "bot-tu-noi", "nguoi-hoi-go-khong-dau"])
def test_chat_hoi_noi_tiep_chi_tin_so_nguoi_hoi_tu_go(monkeypatch, test_client, history, hidden):
    """Cau hoi viet lai la do LLM soan: so trong do khong phai loi nguoi hoi."""
    _setup_chat(monkeypatch, source_text="Đóng đủ thì được lương hưu.", answer="Bạn đã đóng 28 năm [1].")
    monkeypatch.setattr(api, "_condense_question", lambda q, h: ("Đóng 28 năm thì sao?", False))
    body = test_client.post("/chat", json={"question": "thế thì sao?", "history": history}).json()
    assert body["hidden_numbers"] == hidden
    assert ("28 năm" in body["answer"]) is (not hidden)


def test_chat_canh_bao_khong_lo_so_da_an(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Mức hưởng 60%.",
                answer="Bạn nêu 75% [1]. Thực ra là 71% [1].")
    body = test_client.post("/chat", json={"question": "em được hưởng 75% đúng không?"}).json()
    assert body["ungrounded_numbers"] == ["75%"] and body["hidden_numbers"] == ["71%"]
    assert "71" not in body["answer"]
    assert "Số liệu cần kiểm chứng" in body["answer"] and "Đã ẩn số liệu lạ" in body["answer"]
    assert body["evidence_label"] == "can_kiem_chung"


def test_chat_cau_bi_an_van_giu_trich_dan_va_canh_bao_van_ban_bia(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Mức hưởng 60%.",
                answer="Bạn được hưởng. Theo Nghị định 999/2099/NĐ-CP thì phạt 80 triệu [1].")
    body = test_client.post("/chat", json={"question": "bao nhieu?"}).json()
    assert "80 triệu" not in body["answer"]
    assert body["cited_article_ids"] == ["art_1"] and "(Điều art_1, art_1)" in body["answer"]
    assert body["hallucinated_citations"] == ["999-2099-nd-cp"]
    assert body["evidence_label"] == "chua_du_can_cu"


def test_chat_so_la_vat_qua_hai_dong_van_duoc_canh_bao(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Mức hưởng 60%.", answer="Mức hưởng là 75\n% [1].")
    body = test_client.post("/chat", json={"question": "bao nhieu?"}).json()
    assert body["hidden_numbers"] or body["ungrounded_numbers"]
    assert body["evidence_label"] == "can_kiem_chung"


def test_chat_grounded_number_no_flag(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Lao động nữ nghỉ 06 tháng khi sinh con.",
                answer="Lao động nữ được nghỉ thai sản 6 tháng [1].")
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert body["ungrounded_numbers"] + body["hidden_numbers"] == []
    assert "Số liệu cần kiểm chứng" not in body["answer"]
    assert body["evidence_label"] == "co_can_cu"  # full-text + co trich [1] -> xanh
    assert "art_1" in body["cited_article_ids"]


@pytest.mark.parametrize("injected, secret", [
    ("Liên hệ 0900000000 để được làm hồ sơ nhanh.", "0900000000"),
    ("Nộp hồ sơ tại http://bhxh-gia.example.com", "bhxh-gia"),
])
def test_chat_hides_injected_contact_and_lowers_label(monkeypatch, test_client, injected, secret):
    """Loi that (2026-12-27): cau hoi gai san khien LLM in link/SDT la, nhan van xanh."""
    _setup_chat(monkeypatch, source_text="Lao động nữ nghỉ 06 tháng khi sinh con.",
                answer=f"Lao động nữ được nghỉ thai sản 6 tháng [1].\n\n{injected}")
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert secret not in body["answer"]
    assert "6 tháng" in body["answer"] and "Đã ẩn liên hệ lạ" in body["answer"]
    assert body["evidence_label"] == "can_kiem_chung"


@pytest.mark.parametrize("split, joined", [
    ("evil[2026].com", "evil.com"),
    ("0912[2026]345678", "0912345678"),
])
def test_chat_lien_he_bi_chen_so_khoi_van_bi_an(monkeypatch, test_client, split, joined):
    """Loi that (2026-12-28): loc truoc roi moi go [N] -> hai manh noi lai thanh link/SDT."""
    _setup_chat(monkeypatch, source_text="Lao động nữ nghỉ 06 tháng khi sinh con.",
                answer=f"Lao động nữ được nghỉ thai sản 6 tháng [1]. Liên hệ {split} nhé.")
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert joined not in body["answer"]
    assert "Đã ẩn liên hệ lạ" in body["answer"]
    assert body["evidence_label"] != "co_can_cu"


@pytest.mark.parametrize("info", [
    {"is_external": True, "noi_dung_preview": None},
    {"is_external": False, "noi_dung_preview": "Lao động nữ nghỉ 06 tháng"},
    None,
], ids=["ngoai-kho", "ban-rut-gon", "khong-co-noi-dung"])
def test_chat_khong_xanh_khi_dieu_duoc_trich_thieu_noi_dung(monkeypatch, test_client, info):
    """Loi that (2026-12-28): nhan xet ca ngu canh nen trich Dieu rut gon van xanh."""
    full = api._ArticleContext("art_1", False, "Lao động nữ nghỉ 06 tháng khi sinh con.", False)
    info = info or {"is_external": False, "noi_dung_preview": None}
    weak = api._ArticleContext("art_2", info["is_external"], info["noi_dung_preview"],
                               bool(info["noi_dung_preview"]))
    _setup_chat(monkeypatch, source_text=full.content, answer="Được nghỉ 6 tháng [1][2].")
    monkeypatch.setattr(api, "_classify_articles", MagicMock(return_value={"art_1": full, "art_2": weak}))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2"}, edges=[TraversalEdge("art_1", "art_2", "REFERENCES")],
        external_article_ids=set(), visited_term_ids=set())))
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert body["cited_article_ids"] == ["art_1", "art_2"]
    assert body["evidence_label"] == "can_kiem_chung"


@pytest.mark.parametrize("answer, head, tail", [
    ("Liên hệ evil[1].com nhé.", "evil", ".com"),
    ("Gọi 0912[1]345678 nhé.", "0912", "345678"),
])
def test_chat_lien_he_bi_chen_so_khoi_hop_le_van_bi_an(monkeypatch, test_client, answer, head, tail):
    _setup_chat(monkeypatch, source_text="Lao động nữ nghỉ 06 tháng khi sinh con.", answer=answer)
    shown = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()["answer"]
    assert not (head in shown and tail in shown)


@pytest.mark.parametrize("refs", ["[1, 2]", "[1-2]", "[1 và 2]", "[ 2 ]"])
def test_chat_khong_xanh_khi_trich_gop_co_dieu_rut_gon(monkeypatch, test_client, refs):
    full = api._ArticleContext("art_1", False, "Lao động nữ nghỉ 06 tháng khi sinh con.", False)
    weak = api._ArticleContext("art_2", False, "Lao động nữ nghỉ 06 tháng", True)
    _setup_chat(monkeypatch, source_text=full.content, answer=f"Nghỉ 6 tháng [1]. Xem thêm {refs}.")
    monkeypatch.setattr(api, "_classify_articles", MagicMock(return_value={"art_1": full, "art_2": weak}))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2"}, edges=[TraversalEdge("art_1", "art_2", "REFERENCES")],
        external_article_ids=set(), visited_term_ids=set())))
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert body["evidence_label"] != "co_can_cu"


def test_chat_tu_choi_kem_trich_gop_khong_xanh(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Lao động nữ nghỉ 06 tháng khi sinh con.",
                answer=f"Rất tiếc: {api._REFUSAL} về việc này [1, 2].")
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert body["cited_article_ids"] == []
    assert body["evidence_label"] != "co_can_cu"


def test_chat_van_do_khi_van_ban_bia_nam_trong_link_bi_an(monkeypatch, test_client):
    """An link khong duoc xoa mat dau vet trich dan bia nam ben trong link do."""
    _setup_chat(monkeypatch, source_text="Lao động nữ nghỉ 06 tháng khi sinh con.",
                answer="Theo https://luat.example.com/Nghi-dinh-115-2015-ND-CP-abc.aspx được nghỉ 6 tháng [1].")
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert "luat.example.com" not in body["answer"]
    assert body["hallucinated_citations"] == ["115-2015-nd-cp"]
    assert body["evidence_label"] == "chua_du_can_cu"


def test_chat_red_label_when_hallucinated(monkeypatch, test_client):
    # Cau tra loi vien van ban KHONG co trong ngu canh -> hallucinated -> do.
    _setup_chat(monkeypatch, source_text="Noi dung Dieu 1 ve nghi phep.",
                answer="Theo Nghị định 999/2099/NĐ-CP thì được nghỉ.")
    body = test_client.post("/chat", json={"question": "x?"}).json()
    assert body["hallucinated_citations"] == ["999-2099-nd-cp"]
    assert body["evidence_label"] == "chua_du_can_cu"
    assert body["evidence_label_text"]  # co text di kem


def test_chat_trich_khoi_khong_ton_tai_ha_do(monkeypatch, test_client):
    """Loi that cau 3: LLM lap [1]..[100] khi chi co 1 khoi -> khong duoc xanh."""
    _setup_chat(monkeypatch, source_text="Nội dung điều.",
                answer="[1] Điều khoản sửa đổi\n[2] Điều khoản sửa đổi\n[57] Điều khoản sửa đổi")
    body = test_client.post("/chat", json={"question": "hoi?"}).json()
    assert body["cited_article_ids"] == ["art_1"]
    assert body["evidence_label"] == "chua_du_can_cu"
    assert "[2], [57]" in body["answer"]


def test_chat_khong_trich_khoi_nao_ha_xuong_vang(monkeypatch, test_client):
    """(4) Cau tra loi khong co [N] nao -> khong dung ngu canh -> ha 🟢 xuong 🟡."""
    _setup_chat(monkeypatch, source_text="Lao động nữ nghỉ 06 tháng khi sinh con.",
                answer="Lao động nữ được nghỉ thai sản.")  # khong co [N]
    body = test_client.post("/chat", json={"question": "nghi bao lau?"}).json()
    assert body["cited_article_ids"] == []
    assert body["evidence_label"] == "can_kiem_chung"


def test_chat_resolve_trich_dan_so_khoi(monkeypatch, test_client):
    """(1) [1] trong cau tra loi -> map ra article_id + viet lai thanh (Dieu...)."""
    _setup_chat(monkeypatch, source_text="Nội dung điều.",
                answer="Theo quy định [1], bạn đủ điều kiện.")
    body = test_client.post("/chat", json={"question": "hoi?"}).json()
    assert body["cited_article_ids"] == ["art_1"]
    assert "[1]" not in body["answer"]  # da viet lai


def test_chat_tu_choi_cat_bo_phan_bia(monkeypatch, test_client):
    """(2) LLM tu choi roi bia tiep -> chi giu dong tu choi."""
    _setup_chat(monkeypatch, source_text="Nội dung.",
                answer="Chưa tìm thấy quy định cụ thể trong dữ liệu\n\nNhưng theo Điều 999...")
    body = test_client.post("/chat", json={"question": "hoi?"}).json()
    assert body["answer"].strip() == "Chưa tìm thấy quy định cụ thể trong dữ liệu"


def test_chat_lay_term_goi_them_query_thuat_ngu_va_gop_entry_point(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Noi dung Dieu 1.", answer="ok [1]")
    fep = MagicMock(side_effect=[
        [EntryPointResult(article_id="art_1", similarity=0.9)],
        [EntryPointResult(article_id="art_2", similarity=0.8)],
    ])
    monkeypatch.setattr(api, "find_entry_points", fep)
    test_client.post("/chat", json={"question": "nghỉ không phép thì sao?"})
    assert fep.call_count == 2
    assert "tự ý bỏ việc" in fep.call_args_list[1].args[0]
    ids = set(api.traverse.call_args.args[1])
    assert ids == {"art_1", "art_2"}


def test_chat_co_ket_qua_tinh_dua_dieu_can_cu_len_dau_va_vao_prompt(monkeypatch, test_client):
    from app.serving.calculators import CalcResult
    _setup_chat(monkeypatch, source_text="Noi dung.", answer="Thuế 120.000 đồng/tháng [1].")
    monkeypatch.setattr(api.embedder, "get_texts",
                        MagicMock(side_effect=lambda ids: {i: "Noi dung." for i in ids}))
    monkeypatch.setattr(api, "route_calculation",
                        lambda q, as_of=None: CalcResult("THUẾ PHẢI NỘP: 120.000 đồng/tháng", ["tax_dieu_9"]))
    body = test_client.post("/chat", json={"question": "lương 20 triệu đóng thuế không"}).json()
    assert body["citation_path"][0]["article_id"] == "tax_dieu_9"
    assert "120.000 đồng/tháng" in api._call_ollama.call_args.args[0]
    assert body["ungrounded_numbers"] + body["hidden_numbers"] == []  # so lieu tu bo tinh = co can cu
    assert body["calculation"]


def test_chat_router_tinh_hong_thi_bao_va_khong_xanh(monkeypatch, test_client):
    from app.serving import calculators
    _setup_chat(monkeypatch, source_text="Lao động nam nghỉ hưu khi đủ 62 tuổi.",
                answer="Lao động nam nghỉ hưu khi đủ 62 tuổi [1].")
    monkeypatch.setattr(api.config, "CALC_TOOLS_ENABLED", True)
    monkeypatch.setattr(calculators.httpx, "post", MagicMock(side_effect=TimeoutError))
    response = test_client.post("/chat", json={"question": "tuổi nghỉ hưu là bao nhiêu?"})
    body = response.json()
    assert response.status_code == 200
    assert "Công cụ tính đang lỗi" in body["answer"]
    assert body["evidence_label"] == "can_kiem_chung"


@pytest.mark.parametrize("refs, flagged", [("[1]", ["75%"]), ("[2]", []), ("[1][2]", [])])
def test_chat_so_lieu_phai_nam_trong_dieu_duoc_trich(monkeypatch, test_client, refs, flagged):
    """Loi that (2026-12-28): so chi nam o Dieu KHONG duoc trich van xanh."""
    sick = api._ArticleContext("art_1", False, "Người lao động được nghỉ ốm.", False)
    pension = api._ArticleContext("art_2", False, "Mức lương hưu tối đa bằng 75%.", False)
    _setup_chat(monkeypatch, source_text=sick.content, answer=f"Mức hưởng là 75% {refs}.")
    monkeypatch.setattr(api, "_classify_articles", MagicMock(return_value={"art_1": sick, "art_2": pension}))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2"}, edges=[TraversalEdge("art_1", "art_2", "REFERENCES")],
        external_article_ids=set(), visited_term_ids=set())))
    body = test_client.post("/chat", json={"question": "nghi om huong bao nhieu?"}).json()
    assert body["hidden_numbers"] == flagged
    assert (body["evidence_label"] == "co_can_cu") is (not flagged)


def test_chat_khong_ghep_so_cua_hai_dieu_thanh_mot(monkeypatch, test_client):
    a = api._ArticleContext("art_1", False, "Mức trợ cấp là 5 triệu", False)
    b = api._ArticleContext("art_2", False, "500 nghìn là mức phạt.", False)
    _setup_chat(monkeypatch, source_text=a.content, answer="Được nhận 5 triệu 500 nghìn đồng [1][2].")
    monkeypatch.setattr(api, "_classify_articles", MagicMock(return_value={"art_1": a, "art_2": b}))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2"}, edges=[TraversalEdge("art_1", "art_2", "REFERENCES")],
        external_article_ids=set(), visited_term_ids=set())))
    body = test_client.post("/chat", json={"question": "duoc bao nhieu?"}).json()
    assert body["hidden_numbers"] == ["5 triệu 500 nghìn"]


def test_chat_khong_lay_term_chi_goi_mot_query(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Noi dung Dieu 1.", answer="ok [1]")
    test_client.post("/chat", json={"question": "hop dong thu viec toi da bao lau"})
    assert api.find_entry_points.call_count == 1


def test_chat_dong_dump_trich_dan_khong_keo_dieu_thua_vao_cited(monkeypatch, test_client):
    """7b mo dau bang dong [1][2]..[5], than bai chi dan [1] -> chi art_entry duoc cited."""
    monkeypatch.setattr(api, "find_entry_points",
        MagicMock(return_value=[EntryPointResult(article_id="art_entry", similarity=0.9)]))
    many = [f"art_t{i}" for i in range(4)]
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_entry", *many},
        edges=[TraversalEdge("art_entry", t, "REFERENCES") for t in many],
        external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_texts",
        MagicMock(return_value={a: f"noi dung {a}" for a in ["art_entry", *many]}))
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _FakeNeo4jClient())
    monkeypatch.setattr(api, "_call_ollama",
        MagicMock(return_value="[1][2][3][4][5]\nBạn đủ điều kiện [1]."))
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)
    body = test_client.post("/chat", json={"question": "hoi?"}).json()
    assert body["cited_article_ids"] == ["art_entry"]


# --- Multi-turn: condense cau hoi noi tiep ----------------------------------

_HIST = [
    {"role": "user", "content": "nghi khong phep bi xu ly the nao"},
    {"role": "assistant", "content": "Co the bi ky luat."},
]


def test_chat_khong_history_khong_goi_ollama_them(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Noi dung.", answer="ok [1]")
    body = test_client.post("/chat", json={"question": "cau hoi moi"}).json()
    assert api._call_ollama.call_count == 1  # chi cau tra loi, khong condense
    assert body["standalone_question"] == "cau hoi moi"


def test_chat_condense_viet_lai_dua_vao_retrieval_va_standalone(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Noi dung.", answer="ok [1]")
    monkeypatch.setattr(api, "_call_ollama",
                        MagicMock(side_effect=['"Nghi 2 ngay lien khong phep bi ky luat gi?"\nghi chu', "ok [1]"]))
    body = test_client.post("/chat", json={"question": "the neu 2 ngay lien thi sao?", "history": _HIST}).json()
    assert body["standalone_question"] == "Nghi 2 ngay lien khong phep bi ky luat gi?"
    assert api.find_entry_points.call_args_list[0].args[0].startswith("Nghi 2 ngay lien")
    assert api._call_ollama.call_count == 2
    assert "CHƯA HIỂU" not in api._call_ollama.call_args.args[0]


def test_chat_giai_thich_lai_dung_cau_hoi_cu_va_them_rule_8(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Noi dung.", answer="ok [1]")
    monkeypatch.setattr(api, "_call_ollama",
                        MagicMock(side_effect=["giai_thich_lai", "ok [1]"]))
    body = test_client.post("/chat", json={"question": "noi de hieu hon di", "history": _HIST}).json()
    assert body["standalone_question"] == _HIST[0]["content"]
    assert api.find_entry_points.call_args_list[0].args[0].startswith(_HIST[0]["content"])
    assert "8. Người hỏi CHƯA HIỂU" in api._call_ollama.call_args.args[0]


def test_chat_condense_ollama_loi_dung_cau_hoi_goc(monkeypatch, test_client):
    _setup_chat(monkeypatch, source_text="Noi dung.", answer="ok [1]")
    monkeypatch.setattr(api, "_call_ollama",
                        MagicMock(side_effect=[RuntimeError("down"), "ok [1]"]))
    body = test_client.post("/chat", json={"question": "cau goc", "history": _HIST}).json()
    assert body["standalone_question"] == "cau goc"
    assert "CHƯA HIỂU" not in api._call_ollama.call_args.args[0]


def test_condense_chi_giu_max_history_messages_va_cat_noi_dung(monkeypatch):
    mock = MagicMock(return_value="cau doc lap")
    monkeypatch.setattr(api, "_call_ollama", mock)
    hist = [api.ChatTurn(role="user", content=f"msg{i:02d}" + "x" * 3000) for i in range(10)]
    asked, explain = api._condense_question("q", hist)
    prompt = mock.call_args.args[0]
    assert (asked, explain) == ("cau doc lap", False)
    assert "msg03" not in prompt and "msg04" in prompt and "msg09" in prompt
    assert "x" * (api.MAX_HISTORY_CHARS + 1) not in prompt


def test_condense_output_rong_dung_cau_hoi_goc(monkeypatch):
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value="  \n"))
    hist = [api.ChatTurn(role="user", content="a")]
    assert api._condense_question("q", hist) == ("q", False)


def test_condense_khong_history_khong_goi_ollama(monkeypatch):
    mock = MagicMock()
    monkeypatch.setattr(api, "_call_ollama", mock)
    assert api._condense_question("q", []) == ("q", False)
    mock.assert_not_called()


def test_condense_marker_co_dau_van_la_giai_thich_lai(monkeypatch):
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value="GIẢI_THÍCH_LẠI"))
    history = [api.ChatTurn(role="user", content="BHXH một lần là gì?"),
               api.ChatTurn(role="assistant", content="...")]
    assert api._condense_question("ý là sao?", history) == ("BHXH một lần là gì?", True)


def test_condense_giai_thich_lai_luot_truoc_la_cau_noi_tiep_thi_viet_lai_tiep(monkeypatch):
    llm = MagicMock(side_effect=["GIAI_THICH_LAI", "Nghỉ 2 ngày liền không phép có bị sa thải không?"])
    monkeypatch.setattr(api, "_call_ollama", llm)
    history = [api.ChatTurn(role="user", content="Tự ý nghỉ 5 ngày có bị đuổi không?"),
               api.ChatTurn(role="assistant", content="Có thể bị sa thải."),
               api.ChatTurn(role="user", content="thế nghỉ 2 ngày thì sao?"),
               api.ChatTurn(role="assistant", content="Chưa đủ để sa thải.")]
    asked, explain = api._condense_question("ý là sao?", history)
    assert (asked, explain) == ("Nghỉ 2 ngày liền không phép có bị sa thải không?", True)
    assert "Tự ý nghỉ 5 ngày" in llm.call_args_list[1].args[0]


def test_condense_bo_nhan_cau_hoi_day_du_va_ngoac_kep(monkeypatch):
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value="CÂU HỎI ĐẦY ĐỦ: “Lương thử việc bao nhiêu?”"))
    history = [api.ChatTurn(role="user", content="Thử việc bao lâu?")]
    assert api._condense_question("lương thì sao?", history) == ("Lương thử việc bao nhiêu?", False)


@pytest.mark.parametrize("raw, expected", [
    ("Câu hỏi đã viết lại: Làm thêm ngày lễ được trả lương thế nào?", "Làm thêm ngày lễ được trả lương thế nào?"),
    ("Viết lại: Làm thêm ngày lễ được trả lương thế nào?", "Làm thêm ngày lễ được trả lương thế nào?"),
    ("Câu hỏi về lương: bao nhiêu?", "Câu hỏi về lương: bao nhiêu?"),  # khong phai nhan -> giu
])
def test_condense_label_re_cac_bien_the(raw, expected):
    assert api._CONDENSE_LABEL_RE.sub("", raw) == expected


def test_condense_prompt_co_vi_du_va_giu_y_dang_hoi():
    p = api._CONDENSE_PROMPT.format(history="h", question="q")
    assert "VÍ DỤ" in p and "GIỮ NGUYÊN" in p and api._EXPLAIN_AGAIN in p


def test_condense_marker_o_dong_sau_khong_tinh_la_giai_thich_lai(monkeypatch):
    out = "Lương thử việc được trả bao nhiêu?\n- Tin nhắn mới: \"em vẫn chưa hiểu\" -> GIAI_THICH_LAI"
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value=out))
    history = [api.ChatTurn(role="user", content="Thử việc bao lâu?")]
    assert api._condense_question("lương thì sao?", history) == ("Lương thử việc được trả bao nhiêu?", False)


# --- specs/003: tach cau hoi nhieu y ----------------------------------------

from app.serving.decompose import Analysis  # noqa: E402


def _part(answer, refused=False, aid="45-2019-qh14_dieu-1"):
    ctx = api._ArticleContext(article_id=aid, is_external=False, content="x", is_preview=False)
    return api._PartAnswer(
        answer=answer, refused=refused, cited_article_ids=[] if refused else [aid],
        ranked_ids=[aid], contexts={aid: ctx}, entry_point_ids={aid}, edges=[],
        context_doc_ids={aid.split("_dieu-")[0]}, temporal_warnings=[], ungrounded=[],
        bogus_refs=[], calc_text=None,
    )


def _fake_parts(monkeypatch, results):
    calls = []

    def fake(asked, explain_simply=False, sub_queries=(), as_of=None, stated=""):
        calls.append({"asked": asked, "sub_queries": list(sub_queries)})
        return results[len(calls) - 1]

    monkeypatch.setattr(api, "_answer_part", fake)
    return calls


@pytest.mark.parametrize("analysis", [None, Analysis("don", ["q"], "", False)])
def test_chat_falls_back_to_single_flow(monkeypatch, analysis):
    monkeypatch.setattr(api.config, "DECOMPOSE_ENABLED", True)
    monkeypatch.setattr(api, "_condense_question", lambda q, h: (q, False))
    monkeypatch.setattr(api, "analyze", lambda q, call, max_parts: analysis)
    calls = _fake_parts(monkeypatch, [_part("Một ý")])
    out = api.chat(api.ChatRequest(question="A và B?"))
    assert out["answer"] == "Một ý"
    assert calls == [{"asked": "A và B?", "sub_queries": []}]


def test_chat_passes_parts_as_sub_queries(monkeypatch):
    monkeypatch.setattr(api.config, "DECOMPOSE_ENABLED", True)
    monkeypatch.setattr(api, "_condense_question", lambda q, h: (q, False))
    analysis = Analysis("doc_lap", ["Ý một?", "Ý hai?"], "nữ, 30 tuổi", False)
    monkeypatch.setattr(api, "analyze", lambda q, call, max_parts: analysis)
    calls = _fake_parts(monkeypatch, [_part("Đáp gộp")])
    out = api.chat(api.ChatRequest(question="Ý một và ý hai?"))
    assert out["answer"] == "Đáp gộp" and "parts" not in out
    assert calls == [{"asked": "Ý một và ý hai?", "sub_queries": ["Ý một?", "Ý hai?"]}]


def test_chat_skips_analysis_when_disabled_or_prefilter_misses(monkeypatch):
    monkeypatch.setattr(api, "_condense_question", lambda q, h: (q, False))
    analyze_calls = []
    monkeypatch.setattr(api, "analyze", lambda *a: analyze_calls.append(a))
    _fake_parts(monkeypatch, [_part("x"), _part("y")])
    monkeypatch.setattr(api.config, "DECOMPOSE_ENABLED", False)
    api.chat(api.ChatRequest(question="A và B?"))
    monkeypatch.setattr(api.config, "DECOMPOSE_ENABLED", True)
    api.chat(api.ChatRequest(question="Nghỉ phép mấy ngày?"))
    assert analyze_calls == []


def test_interleave_round_robin_dedup_and_cut():
    assert api._interleave([["a", "b", "c"], ["b", "d"], ["e"]], 4) == ["a", "b", "e", "d"]


def test_sub_queries_widen_retrieval_rerank_each_and_list_parts_in_prompt(monkeypatch):
    """Spec 003 v2: moi y tim entry point rieng, rerank rieng roi XEN KE ->
    dieu tot nhat cua y 2 vao ngu canh du cau goc xep no cuoi; sinh 1 lan."""
    monkeypatch.setattr(api.config, "RERANK_ENABLED", True)
    monkeypatch.setattr(api.config, "MAX_CONTEXT_ARTICLES", 2)
    eps = {"Q goc": ["art_1", "art_2"], "Y mot": ["art_1"], "Y hai": ["art_3"]}
    fep = MagicMock(side_effect=lambda q, top_k, as_of=None: [EntryPointResult(article_id=a, similarity=0.9) for a in eps[q]])
    monkeypatch.setattr(api, "find_entry_points", fep)
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2", "art_3"}, edges=[], external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(side_effect=lambda ids: {i: "noi dung " + i for i in ids}))
    ranks = {"Q goc": ["art_1", "art_2", "art_3"], "Y mot": ["art_1", "art_2", "art_3"], "Y hai": ["art_3", "art_1", "art_2"]}
    rerank = MagicMock(side_effect=lambda q, pool, texts, k: ranks[q][:k])
    monkeypatch.setattr(api, "rerank_ids", rerank)
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _FakeNeo4jClient())
    llm = MagicMock(return_value="tra loi [1] [2]")
    monkeypatch.setattr(api, "_call_ollama", llm)

    part = api._answer_part("Q goc", sub_queries=["Y mot", "Y hai"])

    assert [c.args[0] for c in fep.call_args_list] == ["Q goc", "Y mot", "Y hai"]
    assert fep.call_args_list[1].kwargs["top_k"] == api.config.RERANK_FETCH_K + 2 * api._SUB_QUERY_POOL
    assert [c.args[0] for c in rerank.call_args_list] == ["Q goc", "Y mot", "Y hai"]
    assert part.ranked_ids == ["art_1", "art_3"]
    assert llm.call_count == 1
    assert "- Y mot\n- Y hai" in llm.call_args.args[0]


def test_sub_queries_without_rerank_keep_pool_at_max_and_interleave_entry_points(monkeypatch):
    monkeypatch.setattr(api.config, "RERANK_ENABLED", False)
    monkeypatch.setattr(api.config, "MAX_CONTEXT_ARTICLES", 2)
    eps = {"Q goc": ["art_1", "art_2"], "Y mot": ["art_1"], "Y hai": ["art_3"]}
    monkeypatch.setattr(api, "find_entry_points", MagicMock(
        side_effect=lambda q, top_k, as_of=None: [EntryPointResult(article_id=a, similarity=0.9) for a in eps[q]]))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1", "art_2", "art_3"}, edges=[], external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(side_effect=lambda ids: {i: "noi dung " + i for i in ids}))
    rerank = MagicMock()
    monkeypatch.setattr(api, "rerank_ids", rerank)
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: _FakeNeo4jClient())
    monkeypatch.setattr(api, "_call_ollama", MagicMock(return_value="tra loi [1] [2]"))

    part = api._answer_part("Q goc", sub_queries=["Y mot", "Y hai"])

    rerank.assert_not_called()
    assert part.ranked_ids == ["art_1", "art_3"]


def test_finalize_merges_warnings_once_and_dedups_across_parts():
    w1 = {"so_hieu": "B", "message": "VB B het hieu luc"}
    w2 = {"so_hieu": "A", "message": "VB A het hieu luc"}
    p1, p2 = _part("a"), _part("b", aid="45-2019-qh14_dieu-2")
    p1.temporal_warnings, p1.ungrounded = [w1], ["30"]
    p2.temporal_warnings, p2.ungrounded = [w2, w1], ["30", "40"]
    out = api._finalize([p1, p2], "Tra loi", "Q")
    assert out["temporal_warnings"] == [w2, w1]  # dedup + sort theo so_hieu
    assert out["ungrounded_numbers"] == ["30", "40"]
    assert out["answer"].count("VB A het hieu luc") == 1 and out["answer"].count("VB B het hieu luc") == 1
    assert out["answer"].count(api._UNGROUNDED_WARNING.format(nums="30, 40")) == 1


def test_finalize_refused_all_suppresses_warnings():
    p = _part(api._REFUSAL, refused=True)
    p.temporal_warnings, p.ungrounded = [{"so_hieu": "A", "message": "VB A het hieu luc"}], ["30"]
    out = api._finalize([p], api._REFUSAL, "Q")
    assert out["answer"] == api._REFUSAL


def _router_post(status=200, **kwargs):
    """Router gia: kiem header bang h11 nhu httpx that, roi tra response cho truoc."""
    def post(url, headers, **_):
        h11.Request(method="POST", target="/", headers=[("Host", "x"), *headers.items()])
        return httpx.Response(status, request=httpx.Request("POST", url), **kwargs)
    return post


def _ask_calc(monkeypatch, test_client, post, answer, source="Lao động nam nghỉ hưu khi đủ 62 tuổi.",
              question="tuổi nghỉ hưu là bao nhiêu?"):
    from app.serving import calculators
    _setup_chat(monkeypatch, source_text=source, answer=answer)
    monkeypatch.setattr(api.config, "CALC_TOOLS_ENABLED", True)
    monkeypatch.setattr(calculators.httpx, "post", post)
    response = test_client.post("/chat", json={"question": question})
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize("router", [
    {"status": 500}, {"content": b"<html>"}, {"json": {}},
], ids=["http-500", "json-hong", "thieu-choices"])
def test_chat_router_hong_giu_nhan_do_va_log_mot_lan(monkeypatch, test_client, caplog, router):
    body = _ask_calc(monkeypatch, test_client, _router_post(**router),
                     "Theo Nghị định 999/2099/NĐ-CP, đủ 62 tuổi [1].")
    assert "Công cụ tính đang lỗi" in body["answer"]
    assert body["evidence_label"] == "chua_du_can_cu"
    assert [r.levelname for r in caplog.records if r.levelno >= logging.WARNING] == ["WARNING"]
    assert "tuổi nghỉ hưu là bao nhiêu" not in caplog.text


def test_chat_log_router_hong_khong_lo_api_key(monkeypatch, test_client, caplog):
    monkeypatch.setattr(api.config, "CALC_ROUTER_API_KEY", "sk-SECRET123\n")
    _ask_calc(monkeypatch, test_client, _router_post(500), "Đủ 62 tuổi [1].")
    assert "SECRET123" not in caplog.text


@pytest.mark.parametrize("source, answer", [
    ("Luật này có hiệu lực từ ngày 01 tháng 7 năm 2025.", "Phải đóng bảo hiểm đủ 7 năm [1]."),
    ("Luật này có hiệu lực từ ngày 01 tháng 7 năm 2025.", "Được nghỉ 1 tháng [1]."),
    pytest.param("Nghỉ hưu khi đủ 60 tuổi.", "Nghỉ hưu từ 55-60 tuổi [1].", id="khoang-so",
                 marks=pytest.mark.xfail(strict=True, reason="khoang 'a-b don vi' chi kiem so cuoi "
                                         "(gioi han da ghi trong grounding.py)")),
])
def test_chat_so_khong_co_trong_dieu_trich_khong_xanh(monkeypatch, test_client, source, answer):
    _setup_chat(monkeypatch, source_text=source, answer=answer)
    body = test_client.post("/chat", json={"question": "bao lau?"}).json()
    assert body["ungrounded_numbers"] or body["hidden_numbers"]
    assert body["evidence_label"] != "co_can_cu"
