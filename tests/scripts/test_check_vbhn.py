import unicodedata

from scripts.check_vbhn import compare, current_articles, exit_code, vbhn_articles_from_text


def test_compare_ratio_after_normalisation():
    current = {"1": "Điều 1. A\n1. “Nội  dung”", "2": "Điều 2. B", "3": "Điều 3. C khác"}
    vbhn = {"1": 'Điều 1. A\n1. "Nội dung"', "2": "Điều 2. B\nĐiều khoản được sửa đổi, bổ sung", "3": "Điều 3. C"}
    r = compare(current, vbhn)
    assert r["khop"] == 2 and r["lech"] == ["3"] and r["ti_le"] == 2 / 3


def test_unicode_composition_is_ignored():
    text = "Điều 5. Thai sản"
    assert compare({"5": unicodedata.normalize("NFD", text)}, {"5": unicodedata.normalize("NFC", text)})["lech"] == []


def test_section_heading_dot_and_footnote_marks_are_noise():
    ours = "Điều 15. A\n1. Nội dung\nMục 2 TỔ CHỨC\na) Trong trường hợp"
    vbhn = "Điều 15. A\n1. Nội dung\nMục 2. TỔ CHỨC\na)[4] Trong trường hợp"
    assert compare({"15": ours}, {"15": vbhn})["lech"] == []


def test_real_wording_difference_is_not_masked():
    assert compare({"1": "giúp Chính phủ,"}, {"1": "giúp Chính phủ, Thủ tướng Chính phủ chỉ đạo"})["lech"] == ["1"]


def test_site_trailer_on_last_article_is_ignored():
    trailer = "Luật này được Quốc hội thông qua ngày 29 tháng 6 năm 2024.\nCHỦ TỊCH QUỐC HỘI\nTrần Thanh Mẫn\nCƠ SỞ DỮ LIỆU QUỐC GIA VỀ PHÁP LUẬT"
    ours = "Điều 141. X\n15. Chính phủ quy định./.\n" + trailer
    assert compare({"141": ours}, {"141": "Điều 141. X\n15. Chính phủ quy định."})["lech"] == []


def test_marker_mid_article_does_not_hide_later_differences():
    ours = "Điều 5. X\n1. Luật này được Quốc hội thông qua.\n2. Nội dung A"
    vbhn = ours.replace("A", "B")
    assert compare({"5": ours}, {"5": vbhn})["lech"] == ["5"]


def test_unexplained_mismatches_are_reported_separately():
    r = compare({"1": "a", "2": "b"}, {"1": "x", "2": "y"}, {"1": "Luật 84/2025 bỏ cụm từ"})
    assert r["lech"] == ["1", "2"] and r["lech_chua_giai_thich"] == ["2"]


def test_current_articles_picks_version_in_force_on_date():
    items = [
        ({"so_dieu": "1", "tu": 20250701, "den": 20270301}, "cu"),
        ({"so_dieu": "1", "tu": 20270301, "den": 99991231}, "tuong lai"),
        ({"so_dieu": "2", "tu": 20270301, "den": 99991231}, "chua hieu luc"),
    ]
    assert current_articles(items, 20261215) == {"1": "cu"}
    assert current_articles(items, 20270301) == {"1": "tuong lai", "2": "chua hieu luc"}


def test_vbhn_footnotes_after_certification_block_are_cut():
    noi_dung = "Điều 1. A\n\n1. Nội dung.\n\nVĂN PHÒNG QUỐC HỘI\n\n[1] Luật khác\n\nĐiều 1. Không phải của luật này\n\n1. Khác"
    arts = vbhn_articles_from_text(noi_dung, "", ("41", "2024", "QH15"))
    assert list(arts) == ["1"] and "Không phải" not in arts["1"]


def test_exit_code_requires_ratio_and_explanations():
    ok = {"ti_le": 0.97, "lech_chua_giai_thich": []}
    assert exit_code({"x": ok}) == 0
    assert exit_code({"x": {**ok, "ti_le": 0.9}}) == 1
    assert exit_code({"x": {**ok, "lech_chua_giai_thich": ["3"]}}) == 1
    assert exit_code({}) == 1
