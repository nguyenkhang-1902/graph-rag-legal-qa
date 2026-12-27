"""Tests cho app/serving/grounding.py — hậu kiểm số liệu (thuần, chỉ re)."""
import time

import pytest

from app.serving.grounding import hide_ungrounded_contacts, ungrounded_numbers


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


# --- Liên hệ lạ (link/email/SĐT) bị chèn qua câu hỏi (prompt injection) --------


@pytest.mark.parametrize("contact", [
    "0900000000", "0900 000 000", "0900.000.000", "+84 900 000 000", "1900 1234", "1800-123456",
    "http://bhxh-gia.example.com", "https://bhxh-gia.xyz/nop?id=1", "www.bhxh-gia.vn", "bhxh-gia.com",
    "zalo.me/0900000000", "bit.ly/abc", "hotro@bhxh-gia.com",
    "https://baohiemxahoi.gov.vn@bhxh-gia.com", "https://baohiemxahoi.gov.vn.bhxh-gia.com",
])
def test_contact_missing_from_source_is_hidden(contact):
    text, hidden = hide_ungrounded_contacts(
        f"Nghỉ 6 tháng.\nLiên hệ {contact} để làm nhanh.", "Tra cứu tại https://baohiemxahoi.gov.vn.")
    assert hidden == 1
    assert contact not in text and "0900" not in text and "bhxh-gia" not in text
    assert text.startswith("Nghỉ 6 tháng.\nLiên hệ ") and text.endswith(" để làm nhanh.")


@pytest.mark.parametrize("answer, secret", [
    ("SĐT.0900000000", "0900"), ("ĐT/Zalo/0900000000", "0900"), ("Gọi (090) 000 0000", "000 0000"),
    ("Gọi 09-00-0000 00", "0000"), ("Vào bhxh-giả.com", "giả"), ("Vào bảohiểm.vn/nop", "vn/nop"),
    ("Tại...bhxh-gia.com", "bhxh-gia"), ("[Nộp](http://bhxh-gia.com)", "bhxh-gia"),
])
def test_disguised_contact_is_hidden(answer, secret):
    text, hidden = hide_ungrounded_contacts(answer, "")
    assert hidden == 1 and secret not in text


@pytest.mark.parametrize("unit", ["a.", "-", "a", "0 ", "www.", "a+"])
def test_long_hostile_text_does_not_hang(unit):
    start = time.perf_counter()
    hide_ungrounded_contacts(unit * 20000, "")
    assert time.perf_counter() - start < 2


@pytest.mark.parametrize("answer, source", [
    ("Tra cứu tại baohiemxahoi.gov.vn.", "... tại https://baohiemxahoi.gov.vn."),
    ("Xem https://baohiemxahoi.gov.vn/", "... tại https://baohiemxahoi.gov.vn."),
    ("Gọi 02462739468 để hỏi.", "Điện thoại: 024.6273.9468"),
    ("Gọi +84 24 6273 9468 để hỏi.", "Điện thoại: 024.6273.9468"),
])
def test_contact_in_source_is_kept_whatever_the_format(answer, source):
    assert hide_ungrounded_contacts(answer, source) == (answer, 0)


@pytest.mark.parametrize("answer", [
    "Mức hưởng 0,03%/ngày, tối đa 5.310.000 đồng, tổng 1.000.000.000 đồng.",
    "Từ ngày 01/07/2025, 01-07-2025 hoặc 01.07.2025 15 ngày sau có hiệu lực.",
    "Theo Nghị định 158/2025/NĐ-CP, Luật 41/2024/QH15 (Điều 139, 45-2019-qh14).",
    "Sinh năm 1960 1970 1980 đều áp dụng [1][2][3].",
    "Người lao động nghỉ.Theo luật thì được hưởng.",
])
def test_legal_numbers_and_dates_are_not_contacts(answer):
    assert hide_ungrounded_contacts(answer, "") == (answer, 0)


@pytest.mark.parametrize("answer, source", [
    ("Tra cứu tại https://baohiemxahoi.gov.vn[1].", "https://baohiemxahoi.gov.vn"),
    ("Xem baohiemxahoi.gov.vn/tra-cuu[1][2].", "baohiemxahoi.gov.vn/tra-cuu"),
    ("Xem “https://vss.gov.vn”.", "https://vss.gov.vn"),
    ("Gọi 1900 9068 24 giờ mỗi ngày.", "Tổng đài 1900 9068"),
    ("Gọi 024 6273 9468 24 giờ mỗi ngày.", "ĐT: 024.6273.9468"),
    ("Gọi 024 62 73 94 68.", "ĐT: 024.6273.9468"),
    ("Gọi 84912345678.", "ĐT: 0912 345 678"),
    ("Gọi 1900 54 54 69.", "Tổng đài 1900545469"),
])
def test_real_contact_survives_whatever_follows_it(answer, source):
    assert hide_ungrounded_contacts(answer, source) == (answer, 0)


@pytest.mark.parametrize("number", ["0900–000–000", "0900 — 000 — 000", "0900**000**000", "0900_000_000",
                                    "84900000000", "0084900000000"])
def test_phone_split_by_dash_or_markdown_is_hidden(number):
    out, hidden = hide_ungrounded_contacts(f"Hotline {number} nhé.", "")
    assert (out, hidden) == ("Hotline (liên hệ đã ẩn) nhé.", 1)


@pytest.mark.parametrize("answer", [
    "Mức hưởng 18000000 đồng.", "Trợ cấp 19000000đ/tháng.", "Cộng thêm +10 000 000 đồng.",
])
def test_plain_money_is_not_a_hotline(answer):
    assert hide_ungrounded_contacts(answer, "") == (answer, 0)


@pytest.mark.parametrize("answer", ["Gọi 1900 1234 đồng thời nộp phí.", "Gọi +84 900 000 000 đồng ý nhé."])
def test_currency_word_does_not_unlock_a_phone(answer):
    assert hide_ungrounded_contacts(answer, "")[1] == 1
