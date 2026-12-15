import json
from pathlib import Path

import pytest

from app.temporal.amendment_phrases import parse_phrase_command
from app.temporal.amendments import parse_amendment_article
from app.temporal.dates import OPEN_END
from app.temporal.manifest import load_manifest
from app.temporal.versions import ArticleSnapshot, DocSpan, apply_patch, build_versions
from tests.temporal.test_versions import patch

# nguyen van 84/2025 Dieu 62 khoan 1 diem s va 52/2026 Dieu 1 khoan 16 diem b, d
S_84 = ('Bãi bỏ cụm từ "thanh tra chuyên ngành về đóng bảo hiểm xã hội, bảo hiểm thất nghiệp, bảo hiểm y tế;" '
        'tại khoản 1 Điều 16; cụm từ "Thanh tra chuyên ngành về đóng bảo hiểm xã hội, bảo hiểm thất nghiệp, '
        'bảo hiểm y tế." tại khoản 5 Điều 17; cụm từ "thanh tra," tại khoản 5 Điều 136; cụm từ "thanh tra," '
        'tại khoản 2, khoản 6 Điều 137 của Luật Bảo hiểm xã hội số 41/2024/QH15')
B_52 = ("Thay thế cụm từ “cơ quan chuyên môn về lao động thuộc Ủy ban nhân dân cấp tỉnh” bằng cụm từ “cơ quan "
        "chuyên môn tham mưu, giúp Ủy ban nhân dân cấp tỉnh thực hiện quản lý nhà nước về lao động” tại khoản 2 "
        "Điều 12, khoản 5 Điều 56, khoản 2 Điều 60, khoản 5 Điều 76, Điều 77, khoản 4 Điều 107, các khoản 1, 3 "
        "và 4 Điều 119, khoản 3 Điều 145, khoản 3 Điều 177, điểm a khoản 2 và điểm b khoản 3 Điều 185; cụm từ "
        "“cơ quan chuyên môn về lao động thuộc Ủy ban nhân dân” bằng cụm từ “cơ quan chuyên môn tham mưu, giúp "
        "Ủy ban nhân dân thực hiện quản lý nhà nước về lao động” tại khoản 3 Điều 181")
D_52 = "Thay thế cụm từ “THANH TRA LAO ĐỘNG” bằng cụm từ “THANH TRA, KIỂM TRA” tại tên Chương XVI;"


def test_repeal_phrases_split_on_semicolons_outside_quotes():
    got = parse_phrase_command(S_84, None, None)
    assert [(g["so_dieu"], g["so_khoan"], g["old_phrase"][:12], g["new_text"]) for g in got] == [
        ("16", "1", "thanh tra ch", ""), ("17", "5", "Thanh tra ch", ""), ("136", "5", "thanh tra,", ""),
        ("137", "2", "thanh tra,", ""), ("137", "6", "thanh tra,", "")]
    assert got[0]["old_phrase"].endswith("bảo hiểm y tế;")


def test_replace_phrase_target_list_and_second_phrase():
    got = parse_phrase_command(B_52, None, None)
    first = [(g["so_dieu"], g["so_khoan"], g["diem"]) for g in got if "tham mưu, giúp Ủy ban nhân dân cấp" in g["new_text"]]
    assert first == [("12", "2", None), ("56", "5", None), ("60", "2", None), ("76", "5", None), ("77", None, None),
                     ("107", "4", None), ("119", "1", None), ("119", "3", None), ("119", "4", None),
                     ("145", "3", None), ("177", "3", None), ("185", "2", "a"), ("185", "3", "b")]
    assert [(g["so_dieu"], g["so_khoan"]) for g in got[13:]] == [("181", "3")] and len(got) == 14


@pytest.mark.parametrize("cmd", [
    'Thay thế cụm từ "A" tại khoản 1 Điều 2',  # thay the thieu "bang"
    'Bãi bỏ cụm từ "A" bằng cụm từ "B" tại khoản 1 Điều 2',  # bai bo co "bang"
    'Bãi bỏ cụm từ "A" tại khoản 1',  # dich thieu Dieu
    'Bãi bỏ cụm từ "A" tại khoản 1 Điều 2; cụm từ "B"'])  # doan sau sai mau
def test_malformed_phrase_commands_return_none(cmd):
    assert parse_phrase_command(cmd, None, None) is None


def test_chapter_target_goes_to_unparsed_with_reason():
    r = parse_amendment_article(f"Điều 1. X\n1. Sửa đổi một số quy định:\na) {D_52}", source_article_id="s_dieu-1",
                                target_doc_id="45-2019-qh14", effective=20270301)
    assert r.patches == [] and len(r.unparsed) == 1 and "tên Chương XVI" in r.unparsed[0]
    assert "ngoai mo hinh phien ban Dieu" in r.unparsed[0]


def test_points_of_one_item_target_different_laws_by_letter():
    text = ('Điều 62. Sửa đổi\n1. Bãi bỏ các điều, khoản, điểm, cụm từ tại các luật sau đây:\n'
            'a) Bãi bỏ Điều 101 của Luật Khác số 23/2004/QH11;\n'
            'r) Bãi bỏ cụm từ "thanh tra," tại khoản 5 Điều 136 của Luật Bảo hiểm xã hội số 41/2024/QH15;\n'
            '2. Hiệu lực.')
    r = parse_amendment_article(text, source_article_id="84_dieu-62", target_doc_id="", effective=20250701,
                                target_by_item={"1": {"r": "41-2024-qh15"}})
    assert [(p.target_doc_id, p.so_dieu, p.old_phrase) for p in r.patches] == [("41-2024-qh15", "136", "thanh tra,")]
    assert [s[0] for s in r.skipped] == ["1.a", "2"]


def test_manifest_accepts_point_level_targets_and_rejects_bad_shape(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps([{"url": "u", "che_do": [], "sua_doi": {"62": {"1": {"s": "41-2024-qh15"}}}}]),
                 encoding="utf-8")
    assert load_manifest(p)[0].sua_doi == {"62": {"1": {"s": "41-2024-qh15"}}}
    p.write_text(json.dumps([{"url": "u", "che_do": [], "sua_doi": {"62": {"1": {"s": 1}}}}]), encoding="utf-8")
    with pytest.raises(ValueError, match="sua_doi"):
        load_manifest(p)


def test_repeal_phrase_leaves_no_double_space_or_trailing_space():
    s = ArticleSnapshot("a", "25-2008-qh12", "3", "H", {"1": "Kiểm tra, thanh tra, xử lý.", "2": "Giao Bộ, thanh tra,",
                                                      "3": "Khác."})
    out = apply_patch(s, patch("replace_phrase", old="thanh tra,", new_text=""))
    assert out.clauses == {"1": "Kiểm tra, xử lý.", "2": "Giao Bộ,", "3": "Khác."}


def test_phrase_not_in_target_is_error_for_each_clause_and_heading():
    s = ArticleSnapshot("25-2008-qh12_dieu-3", "25-2008-qh12", "3", "Nguyên tắc", {"1": "có X.", "2": "không."})
    spans = {"25-2008-qh12": DocSpan("25-2008-qh12", 20090701, OPEN_END)}
    ps = [patch("replace_phrase", so_khoan="2", old="X", new_text="Y"),
          patch("replace_phrase", old="Z", new_text="Y"),
          patch("replace_phrase_heading", old="Z", new_text="Y")]
    _, errors = build_versions({"a": s}, spans, ps)
    assert len(errors) == 3 and all("cum tu khong tim thay" in e for e in errors)


def test_patch_on_start_date_of_target_makes_no_empty_or_overlapping_version():
    s = ArticleSnapshot("25-2008-qh12_dieu-3", "25-2008-qh12", "3", "H", {"1": "Kiểm tra, thanh tra, xử lý."})
    spans = {"25-2008-qh12": DocSpan("25-2008-qh12", 20250701, OPEN_END)}
    versions, errors = build_versions({"a": s}, spans, [patch("replace_phrase", old="thanh tra,", new_text="",
                                                              eff=20250701)])
    assert errors == [] and [(v.tu, v.den) for v in versions] == [(20250701, OPEN_END)]
    assert versions[0].text.endswith("Kiểm tra, xử lý.")


@pytest.mark.skipif(not Path("data/raw/bhxh/luat-thanh-tra-so-84-2025-qh15.txt").exists(), reason="real corpus absent")
def test_real_corpus_84_2025_and_52_2026_phrase_patches_apply():
    from scripts.build_versions import build_all_versions
    res = build_all_versions(Path("data/raw/bhxh"), load_manifest())
    assert res.errors == [] and "84-2025-qh15_dieu-62" not in res.suspect_amending
    assert [u for u in res.unparsed if "Chương XVI" in u["text"] and "ngoai mo hinh" in u["text"]]
    d136 = [v for v in res.versions if v.article_id == "41-2024-qh15_dieu-136" and v.tu == 20250701]
    assert len(d136) == 1 and "thanh tra," not in d136[0].text
    d12 = [v for v in res.versions if v.article_id == "45-2019-qh14_dieu-12" and v.tu == 20270301]
    assert d12 and "cơ quan chuyên môn tham mưu, giúp Ủy ban nhân dân cấp tỉnh" in d12[0].text


def _point_snap():
    body = "Mức X:\na) có mức X.\nb) cũng mức X."
    spans = {"25-2008-qh12": DocSpan("25-2008-qh12", 20090701, OPEN_END)}
    return ArticleSnapshot("25-2008-qh12_dieu-3", "25-2008-qh12", "3", "H", {"2": body}), spans


def test_phrase_aimed_at_a_point_changes_only_that_point():
    s, _ = _point_snap()
    out = apply_patch(s, patch("replace_phrase", so_khoan="2", diem="a", old="mức X", new_text="mức Y"))
    assert out.clauses["2"] == "Mức X:\na) có mức Y.\nb) cũng mức X."


def test_phrase_missing_from_named_point_but_in_sibling_is_error():
    s, spans = _point_snap()
    s.clauses["2"] = "Giới thiệu.\na) không có.\nb) cũng mức X."
    _, errors = build_versions({"a": s}, spans, [patch("replace_phrase", so_khoan="2", diem="a", old="mức X",
                                                       new_text="mức Y")])
    assert len(errors) == 1 and "cum tu khong tim thay" in errors[0]


def test_point_map_on_item_without_points_is_unparsed_never_empty_target():
    text = "Điều 62. Sửa đổi\n1. Bãi bỏ cụm từ \"A\" tại khoản 1 Điều 5 của Luật Khác.\n2. Hiệu lực."
    r = parse_amendment_article(text, source_article_id="x_dieu-62", target_doc_id="", effective=20250701,
                                target_by_item={"1": {"s": "41-2024-qh15"}})
    assert r.patches == [] and len(r.unparsed) == 1 and "khong co diem de chon" in r.unparsed[0]
