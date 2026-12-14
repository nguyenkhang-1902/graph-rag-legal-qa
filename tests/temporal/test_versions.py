from app.temporal.amendments import Patch
from app.temporal.dates import OPEN_END
from app.temporal.versions import ArticleSnapshot, DocSpan, apply_patch, build_versions


def snap(so="3", clauses=None):
    return ArticleSnapshot(article_id=f"25-2008-qh12_dieu-{so}", doc_id="25-2008-qh12", so_dieu=so,
                           heading="Nguyên tắc", clauses=clauses or {"1": "Cũ một.", "2": "Cũ hai."})


def patch(action, so_dieu="3", so_khoan=None, new_text="", after=None, diem=None, old=None, eff=20250701):
    return Patch(action=action, target_doc_id="25-2008-qh12", so_dieu=so_dieu, so_khoan=so_khoan, diem=diem,
                 new_text=new_text, after=after, old_phrase=old, source_article_id="51-2024-qh15_dieu-1",
                 effective=eff)


SPANS = {"25-2008-qh12": DocSpan("25-2008-qh12", 20090701, OPEN_END)}


def test_render_numbers_clauses():
    assert snap().render() == "Điều 3. Nguyên tắc\n1. Cũ một.\n2. Cũ hai."


def test_replace_clause_strips_number_prefix():
    s = apply_patch(snap(), patch("replace_clause", so_khoan="2", new_text="2. Mới hai."))
    assert s.clauses == {"1": "Cũ một.", "2": "Mới hai."}


def test_insert_clause_keeps_order_and_repeal():
    s = apply_patch(snap(), patch("insert_clause", so_khoan="1a", after="1", new_text="1a. Chèn."))
    assert list(s.clauses) == ["1", "1a", "2"]
    s = apply_patch(s, patch("repeal_clause", so_khoan="1a"))
    assert list(s.clauses) == ["1", "2"]
    assert apply_patch(s, patch("repeal_article")) is None


def test_replace_point_and_phrase():
    s = snap(clauses={"1": "Gồm:\na) Một;\nb) Hai cũ;\nc) Ba."})
    s = apply_patch(s, patch("replace_point", so_khoan="1", diem="b", new_text="b) Hai mới;"))
    assert s.clauses["1"] == "Gồm:\na) Một;\nb) Hai mới;\nc) Ba."
    s = apply_patch(s, patch("replace_phrase", so_khoan="1", old="Một", new_text="Một'"))
    assert "a) Một';" in s.clauses["1"]


def test_replace_phrase_whole_article_includes_heading():
    s = ArticleSnapshot("25-2008-qh12_dieu-3", "25-2008-qh12", "3", "Mức lương cơ sở",
                        {"1": "Theo Mức lương cơ sở."})
    s = apply_patch(s, patch("replace_phrase", old="Mức lương cơ sở", new_text="Mức lương tối thiểu"))
    assert s.heading == "Mức lương tối thiểu"
    assert s.clauses["1"] == "Theo Mức lương tối thiểu."


def test_build_versions_splits_at_effective_date():
    versions, errors = build_versions({"a": snap()}, SPANS,
                                      [patch("replace_clause", so_khoan="2", new_text="2. Mới hai.")])
    assert errors == []
    v1, v2 = sorted(versions, key=lambda v: v.tu)
    assert (v1.tu, v1.den, v1.nguon) == (20090701, 20250701, "goc")
    assert (v2.tu, v2.den, v2.nguon, v2.sua_doi_boi, v2.sua_doi_tu_dieu) == (
        20250701, OPEN_END, "sua_doi", "51-2024-qh15", "51-2024-qh15_dieu-1")
    assert (v1.sua_doi_boi, v1.sua_doi_tu_dieu) == ("", "")
    assert v2.version_id == "25-2008-qh12_dieu-3@20250701" and "Mới hai." in v2.text


def test_replaced_document_closes_all_versions():
    spans = {"25-2008-qh12": DocSpan("25-2008-qh12", 20090701, 20260101)}
    versions, _ = build_versions({"a": snap()}, spans, [])
    assert [(v.tu, v.den) for v in versions] == [(20090701, 20260101)]


def test_insert_article_starts_at_effective_and_missing_target_is_error():
    versions, errors = build_versions({"a": snap()}, SPANS, [
        patch("insert_article", so_dieu="3a", after="3", new_text="Điều 3a. Mới\nNội dung."),
        patch("replace_clause", so_dieu="99", so_khoan="1", new_text="1. X."),
    ])
    new = [v for v in versions if v.article_id.endswith("dieu-3a")]
    assert [(v.tu, v.den) for v in new] == [(20250701, OPEN_END)]
    assert errors == ["ban va tro toi Dieu khong ton tai: 25-2008-qh12_dieu-99 (51-2024-qh15_dieu-1)"]


def test_article_start_override():
    versions, _ = build_versions({"a": snap()}, SPANS, [], article_start={"25-2008-qh12_dieu-3": 20100101})
    assert versions[0].tu == 20100101
