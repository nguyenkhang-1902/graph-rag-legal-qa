"""Tests cho app/serving/grounding.py — hậu kiểm số liệu (thuần, chỉ re)."""
from app.serving.grounding import ungrounded_numbers


def test_number_in_source_not_flagged_leading_zero_variant():
    # "6 tháng" trong answer khớp "06 tháng" trong nguồn (chuẩn hoá số 0 đầu).
    assert ungrounded_numbers("Lao động nữ nghỉ thai sản 6 tháng.",
                              "... được nghỉ 06 tháng ...") == []


def test_invented_percent_flagged():
    r = ungrounded_numbers("Mức hưởng 75% tiền lương.", "... mức hưởng 60% ...")
    assert r == ["75%"]


def test_money_grounded_despite_dong_suffix():
    assert ungrounded_numbers("Lương tối thiểu vùng I là 5.310.000 đồng.",
                              "Vùng I: 5.310.000 đồng/tháng") == []


def test_invented_duration_flagged():
    assert ungrounded_numbers("Phải đóng đủ 12 tháng.", "đóng đủ 6 tháng") == ["12 tháng"]


def test_citation_numbers_not_treated_as_facts():
    # "Điều 139", "Khoản 1" — số hiệu trích dẫn, KHÔNG phải số liệu -> không cờ,
    # dù nguồn rỗng. "năm 2024" cũng không (năm đứng trước số).
    assert ungrounded_numbers("Theo Điều 139, Khoản 1, ban hành năm 2024.", "") == []


def test_all_grounded_returns_empty():
    assert ungrounded_numbers("Nghỉ 6 tháng, hưởng 60%.",
                              "nghỉ 06 tháng ... hưởng 60% mức bình quân") == []
