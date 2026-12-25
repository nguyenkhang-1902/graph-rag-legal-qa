from app.retrieval.exact_lookup import build_doc_index, build_pins
from scripts.check_change_catalog import norm_so_hieu

TODAY = 20261214
Y2020 = 20200601

# (so_hieu, dieu, tu, den) -> article_id dung norm_so_hieu cho nhat quan voi corpus that
_ROWS = [
    ("58/2014/QH13", 54, 20160101, 20250701),   # Luat BHXH cu
    ("41/2024/QH15", 64, 20250701, 99991231),    # Luat BHXH moi
    ("41/2024/QH15", 70, 20250701, 99991231),
    ("45/2019/QH14", 36, 20210101, 99991231),    # Bo luat Lao dong moi
    ("10/2012/QH13", 36, 20130501, 20210101),    # Bo luat Lao dong cu
    ("158/2025/NĐ-CP", 14, 20250701, 99991231),  # Nghi dinh
]


def _aid(so_hieu, dieu):
    return f"{norm_so_hieu(so_hieu)}_dieu-{dieu}"


def _index():
    return build_doc_index([(_aid(sh, d), sh, tu, den) for sh, d, tu, den in _ROWS])


IDX = _index()


def test_full_so_hieu_with_dieu_pins_that_article():
    pins, sweep = build_pins("Điều 64 Luật Bảo hiểm xã hội 41/2024/QH15 quy định gì?", IDX, TODAY)
    assert pins == [_aid("41/2024/QH15", 64)]
    assert sweep == []


def test_partial_decree_reference_pins_article():
    pins, sweep = build_pins("Theo khoản 2 Điều 14 Nghị định 158/2025 thì sao?", IDX, TODAY)
    assert pins == [_aid("158/2025/NĐ-CP", 14)]


def test_document_without_dieu_is_a_sweep():
    pins, sweep = build_pins("Theo Nghị định 158/2025 người lao động được gì?", IDX, TODAY)
    assert pins == []
    assert sweep == [norm_so_hieu("158/2025/NĐ-CP")]


def test_alias_picks_current_version_today():
    pins, _ = build_pins("Điều 64 Luật Bảo hiểm xã hội nói gì?", IDX, TODAY)
    assert pins == [_aid("41/2024/QH15", 64)]


def test_alias_picks_old_version_by_date():
    # Nam 2020: Luat BHXH la 58/2014; Dieu 54 cua ban cu
    pins, _ = build_pins("Năm 2020, Điều 54 Luật Bảo hiểm xã hội quy định thế nào?", IDX, Y2020)
    assert pins == [_aid("58/2014/QH13", 54)]


def test_explicit_expired_so_hieu_is_pinned_even_today():
    # Nguoi dung neu dich danh van ban het hieu luc -> van ghim (lop canh bao se bao het han)
    pins, _ = build_pins("Điều 54 Luật Bảo hiểm xã hội 58/2014/QH13 còn áp dụng không?", IDX, TODAY)
    assert pins == [_aid("58/2014/QH13", 54)]


def test_bare_dieu_without_document_is_ignored():
    assert build_pins("Điều 64 quy định gì?", IDX, TODAY) == ([], [])


def test_bare_bhxh_abbrev_is_not_treated_as_law_citation():
    # "co quan BHXH" / "dong BHXH" rat pho bien, khong duoc coi la trich dan luat
    assert build_pins("Cơ quan BHXH yêu cầu đóng BHXH đủ 20 năm có đúng không?", IDX, TODAY) == ([], [])


def test_nonexistent_article_pins_nothing_and_does_not_sweep():
    assert build_pins("Điều 999 Luật Bảo hiểm xã hội 41/2024/QH15 là gì?", IDX, TODAY) == ([], [])


def test_unknown_document_resolves_to_nothing():
    assert build_pins("Theo Nghị định 999/2099 thì sao?", IDX, TODAY) == ([], [])


def test_two_distinct_documents_both_pinned_in_order():
    q = "So sánh Điều 64 Luật Bảo hiểm xã hội 41/2024/QH15 và Điều 36 Bộ luật Lao động 45/2019/QH14."
    pins, _ = build_pins(q, IDX, TODAY)
    assert pins == [_aid("41/2024/QH15", 64), _aid("45/2019/QH14", 36)]


def test_multiple_dieu_same_document():
    pins, _ = build_pins("Điều 64 và Điều 70 Luật Bảo hiểm xã hội 41/2024/QH15.", IDX, TODAY)
    assert pins == [_aid("41/2024/QH15", 64), _aid("41/2024/QH15", 70)]


def test_full_so_hieu_and_alias_same_doc_no_spurious_sweep():
    # alias + so hieu cung tro 41/2024, Dieu 64 -> chi ghim, khong quet ca van ban
    pins, sweep = build_pins("Điều 64 Luật Bảo hiểm xã hội (41/2024/QH15)?", IDX, TODAY)
    assert pins == [_aid("41/2024/QH15", 64)] and sweep == []


def test_duplicate_so_hieu_keeps_doc_with_more_articles():
    # Ban hop nhat mang cung so hieu nhung it Dieu -> so_hieu_to_doc phai giu luat that
    entries = [(f"41-2024-qh15_dieu-{d}", "41/2024/QH15", 20250701, 99991231) for d in (64, 70, 1)]
    entries.append(("vbhn-41-2024_dieu-1", "41/2024/QH15", 20250701, 99991231))
    idx = build_doc_index(entries)
    assert idx["so_hieu_to_doc"][norm_so_hieu("41/2024/QH15")] == "41-2024-qh15"
    pins, _ = build_pins("Điều 64 Luật 41/2024/QH15?", idx, TODAY)
    assert pins == ["41-2024-qh15_dieu-64"]
