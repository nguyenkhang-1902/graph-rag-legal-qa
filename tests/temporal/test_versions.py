from pathlib import Path
from types import SimpleNamespace

import pytest

from app.temporal.amendments import Patch, parse_amendment_article
from app.temporal.dates import OPEN_END
from app.temporal.versions import ArticleSnapshot, DocSpan, apply_patch, build_versions, snapshot_from_article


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


def test_snapshot_resplits_clauses_when_parser_found_none():
    art = SimpleNamespace(article_id="x_dieu-2", so_dieu=2, clauses=[],
                          full_text="Tên\n1. Một.\n\nĐiều khoản được sửa đổi, bổ sung\n\n2. Hai.\nĐiều khoản được bổ sung\n3. Ba.")
    s = snapshot_from_article(art, "x")
    assert s.clauses == {"1": "Một.", "2": "Hai.", "3": "Ba."} and s.intro == ""
    assert "Điều khoản được" not in s.render()


def test_patch_on_missing_clause_is_error_not_silent():
    versions, errors = build_versions({"a": snap()}, SPANS,
                                      [patch("replace_clause", so_khoan="9", new_text="9. X.")])
    assert errors == ["ban va tro toi khoan khong ton tai: 25-2008-qh12_dieu-3 khoan 9 (51-2024-qh15_dieu-1)"]
    assert [(v.tu, v.den) for v in versions] == [(20090701, OPEN_END)]


def test_noop_patch_is_error_and_emits_no_version():
    versions, errors = build_versions({"a": snap()}, SPANS,
                                      [patch("replace_phrase", so_khoan="1", old="khong co", new_text="Y")])
    assert errors == ["ban va cum tu khong tim thay: 25-2008-qh12_dieu-3 khoan 1 'khong co' (51-2024-qh15_dieu-1)"]
    assert [(v.tu, v.den) for v in versions] == [(20090701, OPEN_END)]


def test_noop_replacement_with_same_text_is_error():
    versions, errors = build_versions({"a": snap()}, SPANS,
                                      [patch("replace_phrase", so_khoan="1", old="Cũ", new_text="Cũ")])
    assert errors == ["ban va khong thay doi noi dung: 25-2008-qh12_dieu-3 (51-2024-qh15_dieu-1)"]


def test_missing_docspan_is_error():
    versions, errors = build_versions({"a": snap()}, {}, [])
    assert versions == [] and errors == ["thieu DocSpan cho van ban: 25-2008-qh12"]


_RAW = Path("data/raw/bhxh/luat-bao-hiem-y-te-so-25-2008-qh12.txt")


@pytest.mark.skipif(not _RAW.exists(), reason="real corpus absent")
def test_real_data_luat_bhyt_regression():
    from app.extraction.vbpl_parser import parse_vbpl_content
    from app.ingest import _all_articles
    doc = parse_vbpl_content(_RAW.read_text(encoding="utf-8"), _RAW.with_suffix(".tt.txt").read_text(encoding="utf-8"))
    snaps = {a.article_id: snapshot_from_article(a, "25-2008-qh12") for a in _all_articles(doc.parsed)}
    res = parse_amendment_article(Path("tests/fixtures/bhxh/luat-51-2024-dieu-1.txt").read_text(encoding="utf-8"),
                                  source_article_id="51-2024-qh15_dieu-1", target_doc_id="25-2008-qh12",
                                  effective=20250701)
    versions, errors = build_versions(snaps, SPANS, res.patches)
    print(len(versions), errors)
    assert not any("Điều khoản được" in v.text for v in versions)
    new6 = next(v for v in versions if v.version_id == "25-2008-qh12_dieu-6@20250701")
    new1 = next(p for p in res.patches if p.so_dieu == "6" and p.so_khoan == "1").new_text
    new1 = new1.split(". ", 1)[1] if new1[:1].isdigit() else new1
    old6 = next(v for v in versions if v.version_id == "25-2008-qh12_dieu-6@20090701")
    old1 = next(l for l in old6.text.split("\n") if l.startswith("1. ")).split(". ", 1)[1]
    assert new6.text.count(new1) == 1 and old1 not in new6.text
    # T010b: case-aware phrase replace removed the "khong thay doi" errors (Dieu 29, 48). This test skips
    # 46/2014 (which rewrites Dieu 15 to 6 khoan), so inserting khoan 7 now fails loudly instead of overwriting.
    # Dieu 34 renamed by 46/2014 (skipped here) -> phrase of 51/2024 not found: reported, never silent (N12)
    assert [e for e in errors if "cum tu khong tim thay" in e] == [
        "ban va cum tu khong tim thay: 25-2008-qh12_dieu-34 khoan 1 'Hội đồng quản lý bảo hiểm xã hội Việt Nam'"
        " (51-2024-qh15_dieu-1)"]
    assert all("khong ton tai" in e for e in errors if "da ton tai" not in e and "cum tu khong tim thay" not in e)
    assert [e for e in errors if "da ton tai" in e] == [
        "ban va bo sung khoan da ton tai: 25-2008-qh12_dieu-15 khoan 7 (51-2024-qh15_dieu-1)"]
    assert {e.split(": ")[1].split(" ")[0] for e in errors if "Dieu khong ton tai" in e} == {
        "25-2008-qh12_dieu-7a", "25-2008-qh12_dieu-7c"}


def test_replace_phrase_matches_capitalised_sentence_start_from_real_text():
    # 51/2024 Dieu 1 khoan 35.a replaces "tổ chức bảo hiểm y tế" at khoan 3 Dieu 29 of 25/2008,
    # whose real text starts the sentence with a capital letter.
    s = snap(so="29", clauses={"3": "Tổ chức bảo hiểm y tế thực hiện việc giám định bảo hiểm y tế; "
                                    "tổ chức bảo hiểm y tế chịu trách nhiệm."})
    s = apply_patch(s, patch("replace_phrase", so_dieu="29", so_khoan="3", old="tổ chức bảo hiểm y tế",
                             new_text="cơ quan bảo hiểm xã hội"))
    assert s.clauses["3"] == ("Cơ quan bảo hiểm xã hội thực hiện việc giám định bảo hiểm y tế; "
                              "cơ quan bảo hiểm xã hội chịu trách nhiệm.")


def test_heading_patches_touch_only_the_heading():
    s = snap(clauses={"1": "Tổ chức bảo hiểm y tế làm."})
    s = apply_patch(s, patch("replace_heading", new_text="Trách nhiệm của Bộ Nội vụ"))
    assert s.heading == "Trách nhiệm của Bộ Nội vụ" and s.clauses["1"] == "Tổ chức bảo hiểm y tế làm."
    s = apply_patch(s, patch("replace_phrase_heading", old="Bộ Nội vụ", new_text="Bộ Y tế"))
    assert s.heading == "Trách nhiệm của Bộ Y tế" and s.clauses["1"] == "Tổ chức bảo hiểm y tế làm."


def test_later_patch_on_inserted_article_is_not_an_error():
    versions, errors = build_versions({"a": snap()}, SPANS, [
        patch("insert_article", so_dieu="3a", after="3", new_text="Điều 3a. Mới\n1. Một.", eff=20150101),
        patch("replace_clause", so_dieu="3a", so_khoan="1", new_text="1. Một mới.", eff=20250701),
    ])
    assert errors == []
    assert [(v.tu, v.den) for v in versions if v.so_dieu == "3a"] == [(20150101, 20250701), (20250701, OPEN_END)]


def test_insert_clause_over_existing_clause_is_error_not_silent_overwrite():
    versions, errors = build_versions({"a": snap()}, SPANS,
                                      [patch("insert_clause", so_khoan="2", new_text="2. Ghi đè.")])
    assert errors == ["ban va bo sung khoan da ton tai: 25-2008-qh12_dieu-3 khoan 2 (51-2024-qh15_dieu-1)"]
    assert [(v.tu, v.den) for v in versions] == [(20090701, OPEN_END)]


def test_point_patch_on_missing_point_is_error_not_silent():
    s = snap(clauses={"1": "Gồm:\na) Một;\nb) Hai."})
    versions, errors = build_versions({"a": s}, SPANS, [
        patch("replace_clause", so_khoan="1", new_text="1. Gồm:\na) Một mới;\nb) Hai."),
        patch("repeal_point", so_khoan="1", diem="c")])
    assert errors == ["ban va tro toi diem khong ton tai: 25-2008-qh12_dieu-3 khoan 1 diem c (51-2024-qh15_dieu-1)"]


def test_insert_point_over_existing_point_is_error_not_silent():
    s = snap(clauses={"1": "Gồm:\na) Một;\nb) Hai."})
    versions, errors = build_versions({"a": s}, SPANS, [
        patch("insert_point", so_khoan="1", diem="b", after="a", new_text="b) Ghi đè.")])
    assert errors == ["ban va bo sung diem da ton tai: 25-2008-qh12_dieu-3 khoan 1 diem b (51-2024-qh15_dieu-1)"]
    assert [(v.tu, v.den) for v in versions] == [(20090701, OPEN_END)]


def test_repeal_article_records_closing_document():
    versions, errors = build_versions({"a": snap()}, SPANS, [patch("repeal_article", eff=20270301)])
    assert errors == [] and [(v.tu, v.den, v.dong_boi) for v in versions] == [(20090701, 20270301, "51-2024-qh15")]
    versions, _ = build_versions({"a": snap()}, SPANS, [patch("replace_clause", so_khoan="2", new_text="2. M.")])
    assert [v.dong_boi for v in versions] == ["", ""]
