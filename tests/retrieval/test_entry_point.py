"""Tests cho app/retrieval/entry_point.py (T010).

Da so test mock o ranh gioi (cung quy uoc "honest mocking" nhu
tests/retrieval/test_embedder.py): mock `embed_texts` va Chroma collection's
`.query` return value, khong tai model/Chroma that. Rieng
`test_real_model_and_chroma_confirms_distance_to_similarity_conversion` la
test THAT DUY NHAT - dung model BGE-m3 that + mot Chroma collection tam
thoi, doc lap (tmp_path, TEN COLLECTION RIENG) de xac nhan cong thuc
`similarity = 1 - distance` dung tren chromadb==1.5.9 that, khong chi la
gia dinh code. Test nay KHONG dung `config.CHROMA_PERSIST_DIR` that (khong
dung/ghi vao chroma_db/ that dang duoc backfill that o may nay).

Cac test mock duoi day GHIM TUONG MINH SIMILARITY_THRESHOLD=0.75 qua
monkeypatch (khong dua vao gia tri mac dinh hien tai cua config.py, von
co the doi theo thoi gian khi hieu chinh bang du lieu that - xem
research.md ADR-004, tung gay 1 test fail vi ngam dinh 0.75 la mac dinh
"vinh vien") - distance/similarity cu the da tinh tay trong comment o moi
test, doc lap voi gia tri mac dinh THAT dang dung trong production.
"""
import pytest
from unittest.mock import MagicMock

from app import config
from app.retrieval import embedder, entry_point


@pytest.fixture(autouse=True)
def _reset_embedder_caches():
    """Cache o cap module trong embedder.py se ro ri trang thai giua cac
    test (dac biet quan trong cho test that o cuoi file - phai bat dau tu
    trang thai chua load gi de tro ve dung collection/model duoc chi dinh
    trong tung test)."""
    embedder._model_cache["instance"] = None
    embedder._collection_cache["instance"] = None
    yield
    embedder._model_cache["instance"] = None
    embedder._collection_cache["instance"] = None


def _mock_chroma_query_result(ids: list[str], distances: list[float]) -> dict:
    """Chroma `collection.query(...)` tra ve dict voi cac key la list-of-list
    (mot list con cho moi query_embedding dau vao - o day luon chi co 1)."""
    return {"ids": [ids], "distances": [distances]}


def test_returns_only_results_above_threshold_with_correct_similarity(monkeypatch):
    """distance=0.1 -> similarity = 1 - 0.1 = 0.9  (>= 0.75, GIU LAI)
    distance=0.4 -> similarity = 1 - 0.4 = 0.6  (< 0.75, LOC BO)
    """
    monkeypatch.setattr(config, "SIMILARITY_THRESHOLD", 0.75)
    monkeypatch.setattr(entry_point, "embed_texts", lambda texts: [[0.1, 0.2]])
    mock_collection = MagicMock()
    mock_collection.query.return_value = _mock_chroma_query_result(
        ids=["dieu_1", "dieu_2"], distances=[0.1, 0.4]
    )
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: mock_collection)

    result = entry_point.find_entry_points("cau hoi test", top_k=5)

    assert len(result) == 1
    assert result[0].article_id == "dieu_1"
    assert result[0].similarity == pytest.approx(0.9)


def test_empty_chroma_collection_returns_empty_list(monkeypatch):
    monkeypatch.setattr(entry_point, "embed_texts", lambda texts: [[0.1, 0.2]])
    mock_collection = MagicMock()
    mock_collection.query.return_value = _mock_chroma_query_result(
        ids=[], distances=[]
    )
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: mock_collection)

    result = entry_point.find_entry_points("cau hoi test", top_k=5)

    assert result == []


def test_all_results_below_threshold_returns_empty_list(monkeypatch):
    """distance=0.5 -> similarity=0.5, distance=0.9 -> similarity=0.1 - ca
    hai deu < SIMILARITY_THRESHOLD (0.75)."""
    monkeypatch.setattr(config, "SIMILARITY_THRESHOLD", 0.75)
    monkeypatch.setattr(entry_point, "embed_texts", lambda texts: [[0.1, 0.2]])
    mock_collection = MagicMock()
    mock_collection.query.return_value = _mock_chroma_query_result(
        ids=["dieu_1", "dieu_2"], distances=[0.5, 0.9]
    )
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: mock_collection)

    result = entry_point.find_entry_points("cau hoi test", top_k=5)

    assert result == []


def test_results_sorted_by_similarity_descending_even_if_input_order_differs(
    monkeypatch,
):
    """Feed mock results KHONG theo thu tu similarity giam dan (dieu_3 co
    similarity cao nhat nhung dung cuoi trong input) - chung minh
    find_entry_points tu sap xep, khong dua vao thu tu Chroma tra ve.
    distance=0.3 -> similarity=0.7 (< 0.75, se bi loc, khong anh huong sort)
    distance=0.2 -> similarity=0.8
    distance=0.05 -> similarity=0.95
    """
    monkeypatch.setattr(config, "SIMILARITY_THRESHOLD", 0.75)
    monkeypatch.setattr(entry_point, "embed_texts", lambda texts: [[0.1, 0.2]])
    mock_collection = MagicMock()
    mock_collection.query.return_value = _mock_chroma_query_result(
        ids=["dieu_low", "dieu_mid", "dieu_high"],
        distances=[0.3, 0.2, 0.05],
    )
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: mock_collection)

    result = entry_point.find_entry_points("cau hoi test", top_k=5)

    assert [r.article_id for r in result] == ["dieu_high", "dieu_mid"]
    assert result[0].similarity > result[1].similarity


def test_embed_texts_called_once_with_only_the_query(monkeypatch):
    mock_embed = MagicMock(return_value=[[0.1, 0.2]])
    monkeypatch.setattr(entry_point, "embed_texts", mock_embed)
    mock_collection = MagicMock()
    mock_collection.query.return_value = _mock_chroma_query_result(
        ids=[], distances=[]
    )
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: mock_collection)

    entry_point.find_entry_points("cau hoi rieng le cua nguoi dung", top_k=5)

    mock_embed.assert_called_once_with(["cau hoi rieng le cua nguoi dung"])


def test_real_model_and_chroma_confirms_distance_to_similarity_conversion(
    tmp_path, monkeypatch
):
    """Test THAT (khong mock model, khong mock Chroma) - dung BGE-m3 that +
    mot PersistentClient Chroma tam thoi trong tmp_path (KHONG dung
    config.CHROMA_PERSIST_DIR that - repo nay dang chay backfill embedding
    that vao chroma_db/ that o may nay, khong duoc dung chung).

    Xac nhan cu the: upsert 2 cau giong het nhau (article giong query) ->
    query lai bang chinh cau do -> distance phai ~0.0 -> similarity ~1.0.
    Upsert them 1 cau hoan toan khac chu de -> similarity cua no phai thap
    hon nhieu (< threshold, bi loc boi threshold). Day la bang chung THAT
    cho cong thuc similarity = 1 - distance tren chromadb==1.5.9, khong
    phai gia dinh (xem module docstring cua entry_point.py)."""
    monkeypatch.setattr(config, "SIMILARITY_THRESHOLD", 0.75)
    monkeypatch.setattr(config, "CHROMA_PERSIST_DIR", str(tmp_path / "chroma_test"))
    monkeypatch.setattr(config, "CHROMA_COLLECTION_NAME", "legal_articles_t010_smoke")

    identical_text = "Nguoi lao dong co quyen duoc nghi phep nam theo quy dinh."
    different_text = "Con meo dang ngu tren mai nha vao buoi chieu."

    embedder.upsert_embeddings(
        ids=["dieu_giong", "dieu_khac"],
        texts=[identical_text, different_text],
        metadatas=[{"note": "giong query"}, {"note": "khac chu de"}],
    )

    result = entry_point.find_entry_points(identical_text, top_k=5)

    article_ids = [r.article_id for r in result]
    assert "dieu_giong" in article_ids
    matched = next(r for r in result if r.article_id == "dieu_giong")
    # cau hoi trung khop tuyet doi voi mot van ban da upsert -> distance
    # phai rat gan 0 -> similarity rat gan 1.0 (cho phep sai so nho do
    # xap xi so hoc cua HNSW/embedding, khong phai bang chinh xac tuyet doi)
    assert matched.similarity > 0.99
    # van ban khac chu de hoan toan khong duoc vuot threshold da ghim (0.75)
    assert "dieu_khac" not in article_ids


# === T028: gop vector cap KHOAN ve article_id, lay similarity CAO NHAT =====
# BOI CANH (do that 2026-08-08): mot vector cho ca Dieu lam loang tin hieu -
# Spearman(similarity, do dai Dieu) = -0.312, nhom Dieu dai nhat fail 37% so
# voi 15% o nhom ngan nhat. Pilot tren 274 cau gold: dung similarity cao nhat
# cua tung KHOAN thay vi ca Dieu cuu duoc 39/81 cau dang fail (48%).
#
# Collection se chua CA HAI loai vector:
#   - `{article_id}`                  -> vector ca Dieu (da co san)
#   - `{article_id}#khoan-{n}`        -> vector tung Khoan (them moi)
# Giu ca hai co chu dich: lay `max` khi gop nen vector Dieu lam SAN - chi co
# the THEM, khong the MAT (pilot do duoc 10 cau bi ha neu CHI dung Khoan).
#
# HAI dieu bat buoc, neu thieu se LAM GIAM recall:
#   1. Fetch RONG hon top_k roi moi gop - nhieu Khoan cua CUNG mot Dieu co the
#      chiem nhieu slot, neu chi fetch top_k thi mot Dieu dai se day cac Dieu
#      khac ra khoi ket qua.
#   2. Gop ve article_id giu similarity CAO NHAT, KHONG tra ve id Khoan tho -
#      traversal/graph lam viec tren article_id, id "...#khoan-3" khong ton tai
#      trong Neo4j.


def _fake_collection(ids, distances):
    class FakeCollection:
        def __init__(self):
            self.last_n_results = None

        def query(self, query_embeddings, n_results, **kwargs):
            self.last_n_results = n_results
            return {"ids": [ids], "distances": [distances]}

    return FakeCollection()


def test_clause_vector_id_is_mapped_back_to_article_id(monkeypatch):
    from app.retrieval import entry_point as ep

    monkeypatch.setattr(ep, "embed_texts", lambda texts: [[0.0]])
    monkeypatch.setattr(ep.config, "SIMILARITY_THRESHOLD", 0.5)
    col = _fake_collection(["luat-a_dieu-1#khoan-3"], [0.2])  # sim 0.8
    monkeypatch.setattr(ep, "get_chroma_collection", lambda: col)

    results = ep.find_entry_points("cau hoi", top_k=5)

    assert [r.article_id for r in results] == ["luat-a_dieu-1"]
    assert results[0].similarity == pytest.approx(0.8)


def test_multiple_clauses_of_same_article_collapse_to_one_entry_with_max_sim(monkeypatch):
    from app.retrieval import entry_point as ep

    monkeypatch.setattr(ep, "embed_texts", lambda texts: [[0.0]])
    monkeypatch.setattr(ep.config, "SIMILARITY_THRESHOLD", 0.5)
    col = _fake_collection(
        ["luat-a_dieu-1#khoan-1", "luat-a_dieu-1#khoan-2", "luat-b_dieu-9"],
        [0.4, 0.1, 0.3],  # sim 0.6, 0.9, 0.7
    )
    monkeypatch.setattr(ep, "get_chroma_collection", lambda: col)

    results = ep.find_entry_points("cau hoi", top_k=5)

    assert [r.article_id for r in results] == ["luat-a_dieu-1", "luat-b_dieu-9"]
    assert results[0].similarity == pytest.approx(0.9)  # max cua 0.6 va 0.9


def test_article_vector_acts_as_floor_so_clause_can_only_help(monkeypatch):
    # Vector ca Dieu (0.8) cao hon moi Khoan (0.55) -> ket qua phai la 0.8.
    # Day la ly do GIU ca hai loai vector: chi THEM, khong MAT.
    from app.retrieval import entry_point as ep

    monkeypatch.setattr(ep, "embed_texts", lambda texts: [[0.0]])
    monkeypatch.setattr(ep.config, "SIMILARITY_THRESHOLD", 0.5)
    col = _fake_collection(
        ["luat-a_dieu-1", "luat-a_dieu-1#khoan-1"], [0.2, 0.45]
    )
    monkeypatch.setattr(ep, "get_chroma_collection", lambda: col)

    results = ep.find_entry_points("cau hoi", top_k=5)

    assert len(results) == 1
    assert results[0].similarity == pytest.approx(0.8)


def test_fetches_wider_than_top_k_so_clauses_do_not_crowd_out_articles(monkeypatch):
    # Neu chi fetch top_k thi nhieu Khoan cua CUNG mot Dieu se day cac Dieu
    # khac ra khoi ket qua -> GIAM recall. Phai fetch rong hon roi moi gop.
    from app.retrieval import entry_point as ep

    monkeypatch.setattr(ep, "embed_texts", lambda texts: [[0.0]])
    monkeypatch.setattr(ep.config, "SIMILARITY_THRESHOLD", 0.0)
    col = _fake_collection(["luat-a_dieu-1"], [0.1])
    monkeypatch.setattr(ep, "get_chroma_collection", lambda: col)

    ep.find_entry_points("cau hoi", top_k=5)

    assert col.last_n_results > 5, (
        f"chi fetch {col.last_n_results} vector cho top_k=5 - Khoan se day "
        "cac Dieu khac ra khoi ket qua"
    )


def test_still_returns_at_most_top_k_articles_after_grouping(monkeypatch):
    from app.retrieval import entry_point as ep

    monkeypatch.setattr(ep, "embed_texts", lambda texts: [[0.0]])
    monkeypatch.setattr(ep.config, "SIMILARITY_THRESHOLD", 0.0)
    ids = [f"luat-a_dieu-{i}" for i in range(1, 11)]
    col = _fake_collection(ids, [0.1 * i for i in range(1, 11)])
    monkeypatch.setattr(ep, "get_chroma_collection", lambda: col)

    results = ep.find_entry_points("cau hoi", top_k=3)

    assert len(results) == 3
    assert [r.article_id for r in results] == ids[:3]  # 3 sim cao nhat


def test_threshold_applied_to_grouped_max_not_to_each_clause(monkeypatch):
    # Khoan-1 duoi nguong, Khoan-2 tren nguong -> Dieu PHAI duoc giu (theo max).
    from app.retrieval import entry_point as ep

    monkeypatch.setattr(ep, "embed_texts", lambda texts: [[0.0]])
    monkeypatch.setattr(ep.config, "SIMILARITY_THRESHOLD", 0.65)
    col = _fake_collection(
        ["luat-a_dieu-1#khoan-1", "luat-a_dieu-1#khoan-2"], [0.5, 0.3]
    )
    monkeypatch.setattr(ep, "get_chroma_collection", lambda: col)

    results = ep.find_entry_points("cau hoi", top_k=5)

    assert [r.article_id for r in results] == ["luat-a_dieu-1"]
    assert results[0].similarity == pytest.approx(0.7)


def test_version_ids_map_back_to_article_and_where_filter(monkeypatch):
    col = MagicMock()
    col.query.return_value = {"ids": [["a_dieu-1@20250701", "a_dieu-2@20090701"]], "distances": [[0.1, 0.2]]}
    monkeypatch.setattr(entry_point, "embed_texts", lambda t: [[0.1, 0.2]])
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: col)
    out = entry_point.find_entry_points("q", top_k=5, as_of=20250801)
    assert [r.article_id for r in out] == ["a_dieu-1", "a_dieu-2"]
    assert col.query.call_args.kwargs["where"] == {"$and": [{"tu": {"$lte": 20250801}}, {"den": {"$gt": 20250801}}]}

def test_no_as_of_means_no_where(monkeypatch):
    col = MagicMock(); col.query.return_value = {"ids": [[]], "distances": [[]]}
    monkeypatch.setattr(entry_point, "embed_texts", lambda t: [[0.1]])
    monkeypatch.setattr(entry_point, "get_chroma_collection", lambda: col)
    entry_point.find_entry_points("q")
    assert "where" not in col.query.call_args.kwargs
