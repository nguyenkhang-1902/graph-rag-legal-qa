"""Tests cho app/serving/grounding.py — hậu kiểm số liệu (thuần, chỉ re)."""
import time

import unicodedata

import re

import pytest

from app.serving.grounding import (
    HIDDEN_SENTENCE, hide_ungrounded_contacts, hide_ungrounded_sentences, ungrounded_numbers,
)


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


@pytest.mark.parametrize("answer, flagged", [
    ("Nghỉ hưu khi đủ 55 tuổi.", "55 tuổi"),
    ("Được nhận 5 triệu đồng.", "5 triệu"),
    ("Phạt 1,5 tỷ đồng.", "1,5 tỷ"),
    ("Hưởng 60 phần trăm lương.", "60 phần trăm"),
    ("Hưởng sáu mươi phần trăm lương.", "sáu mươi phần trăm"),
    ("Được nghỉ sáu tháng.", "sáu tháng"),
    ("Nghỉ một trăm tám mươi ngày.", "một trăm tám mươi ngày"),
    ("Đủ năm mươi lăm tuổi.", "năm mươi lăm tuổi"),
    ("Được khoản 5.000.000 đồng.", "5.000.000"),
    ("Phạt 5000000 đồng.", "5000000 đồng"),
    ("Được khoản 3 tháng lương.", "3 tháng"),
    (unicodedata.normalize("NFD", "Được nghỉ sáu tháng."), "sáu tháng"),
])
def test_invented_number_flagged_however_it_is_written(answer, flagged):
    """Loi that (2026-12-28): chi bat "75%", cac cach viet thuong gap deu lot."""
    assert ungrounded_numbers(answer, "") == [flagged]


@pytest.mark.parametrize("answer, source", [
    ("Được nhận 5 triệu đồng.", "mức 5.000.000 đồng"),
    ("Được nhận 5.310.000 đồng.", "mức 5,31 triệu đồng"),
    ("Hưởng 60 phần trăm.", "bằng 60% mức bình quân"),
    ("Hưởng 12.5%.", "bằng 12,5%"),
    ("Được nghỉ sáu tháng.", "được nghỉ 06 tháng"),
    ("Nghỉ 180 ngày.", "không quá một trăm tám mươi ngày"),
    ("Đủ 55 tuổi.", "đủ năm mươi lăm tuổi"),
    ("Đủ hai mươi tư tháng.", "đủ 24 tháng"),
    ("Đóng đủ mười năm.", "đóng đủ 10 năm"),
    pytest.param("Được nhận 5 triệu 500 nghìn đồng.", "mức 5.500.000 đồng"),
])
def test_same_value_written_differently_is_grounded(answer, source):
    assert ungrounded_numbers(answer, source) == []


@pytest.mark.parametrize("answer", [
    "Hưởng bảo hiểm xã hội một lần.",
    "Tính theo số năm tháng đã đóng.",
    "Có hiệu lực từ tháng bảy năm 2025.",
    "Lần thứ hai năm 2024.",
    "Theo Điều 139 năm 2019 và Khoản 2 ngày ban hành.",
    "Người lao động nghỉ hằng năm, hằng tháng.",
    pytest.param("Theo khoản 2 đồng thời nộp hồ sơ."),
])
def test_ordinary_words_are_not_numbers(answer):
    assert ungrounded_numbers(answer, "") == []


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


@pytest.mark.parametrize("text", ["Xem bhxh-hotro.ru nhé.", "Nộp tại hotro.dev/nop nhé.", "Vào nhan-tien.icu nhé."])
def test_common_scam_domain_endings_hidden(text):
    assert hide_ungrounded_contacts(text, "")[1] == 1


@pytest.mark.parametrize("text", [
    "1.Ai được hưởng?", "Mức 5 triệu đồng.Theo luật", "khoản 2.Người lao động", "Đóng BHXH.Theo Điều 5",
    "(Điều 139, 01-2019-nd-cp)", "(Điều 84, 115-2015-nd-cp)", "(Điều 0, 41-2024-qh15)",
])
def test_ordinary_text_and_citations_not_hidden(text):
    assert hide_ungrounded_contacts(text, "") == (text, 0)


@pytest.mark.parametrize("answer, source", [
    ("Hỗ trợ hai nghìn tỷ đồng.", "2.000 tỷ đồng"),
    ("Được nhận 5 000 000 đồng.", "5 triệu đồng"),
    ("Được nhận 5.500.000 đồng.", "5 triệu 500 nghìn đồng"),
])
def test_compound_money_is_one_value(answer, source):
    assert ungrounded_numbers(answer, source) == []


@pytest.mark.parametrize("answer", ["Hai đồng nghiệp cùng nộp.", "Áp dụng ba tỷ lệ hưởng.", "Có hai đồng thời điểm."])
def test_words_that_only_look_like_money(answer):
    assert ungrounded_numbers(answer, "") == []


def test_number_split_from_unit_by_block_ref():
    assert ungrounded_numbers("Được nghỉ 6[1] tháng.", "") == ["6 tháng"]


def test_unusual_letter_does_not_crash():
    assert ungrounded_numbers("Nghỉ ſáu tháng.", "6 tháng") == []


def test_known_link_cannot_carry_a_fake_one():
    answer, hidden = hide_ungrounded_contacts("Xem vbpl.vn[1].evil.com nhé.", "vbpl.vn")
    assert hidden and "evil" not in answer


def test_calendar_date_is_not_a_duration():
    assert ungrounded_numbers("Áp dụng từ ngày 29 tháng 6 năm 2024.", "") == []
    assert ungrounded_numbers("Đủ 2 năm 6 tháng, sau 3 tháng 15 ngày.", "") == ["2 năm", "6 tháng", "3 tháng", "15 ngày"]


def test_long_digit_run_stays_fast():
    start = time.perf_counter()
    ungrounded_numbers("1" * 20000 + " " + "1." * 10000, "9" * 20000)
    hide_ungrounded_contacts("0[1]" * 5000 + "a.[1]" * 5000, "")
    assert time.perf_counter() - start < 2


@pytest.mark.parametrize("answer, shown", [
    ("Gọi 0912[1]345678 nhé.", "Gọi (liên hệ đã ẩn) nhé."),
    ("Gọi 0912 [1][2] 345 678 nhé.", "Gọi (liên hệ đã ẩn) nhé."),
    ("Xem evil[1].com nhé.", "Xem (liên hệ đã ẩn) nhé."),
    ("Xem evil.com[1]abc nhé.", "Xem (liên hệ đã ẩn)[1]abc nhé."),
])
def test_contact_split_by_block_ref_hidden(answer, shown):
    assert hide_ungrounded_contacts(answer, "") == (shown, 1)


@pytest.mark.parametrize("answer", [
    "Nghỉ 6 tháng[1].Theo luật[2], hưởng 100%[1][2].",
    "Xem https://vbpl.vn/a[1]. Gọi 1900 9068 [2] để hỏi.",
    "Xem https://vbpl.vn/a[1].Theo luật thì nộp ở đó.",
])
def test_block_refs_next_to_text_or_known_contact_kept(answer):
    assert hide_ungrounded_contacts(answer, "https://vbpl.vn/a, 1900 9068") == (answer, 0)


# --- An cau van co so lieu khong co trong Dieu da trich --------------------------

_LAW = "Tỷ lệ hưởng là 45%, sau đó mỗi năm thêm 2%. Nghỉ tối đa 50 ngày."


def test_hides_only_the_sentence_with_a_strange_number():
    answer = "Bạn đủ điều kiện [1]. Mức hưởng là 71% [1]. Tỷ lệ ban đầu là 45% [1]."
    assert hide_ungrounded_sentences(answer, _LAW) == (
        f"Bạn đủ điều kiện [1]. {HIDDEN_SENTENCE} [1] Tỷ lệ ban đầu là 45% [1].", ["71%"])


def test_answer_without_strange_number_is_returned_unchanged():
    answer = "Bạn đủ điều kiện [1].  Tỷ lệ là 45%;\n\n- nghỉ 50 ngày [1]."
    assert hide_ungrounded_sentences(answer, _LAW) == (answer, [])


@pytest.mark.parametrize("line, expected", [
    ("- Nam: mức hưởng 71%.", f"- {HIDDEN_SENTENCE}"),
    ("  * Nam: mức hưởng 71%.", f"  * {HIDDEN_SENTENCE}"),
    ("1. Phạt 80.000.000 đồng.", f"1. {HIDDEN_SENTENCE}"),
    ("a) phạt 80 triệu; b) nghỉ 50 ngày", f"a) {HIDDEN_SENTENCE} b) nghỉ 50 ngày"),
])
def test_hidden_sentence_keeps_list_marker(line, expected):
    assert hide_ungrounded_sentences(line, _LAW)[0] == expected


def test_neighbouring_hidden_sentences_share_one_notice():
    text, hidden = hide_ungrounded_sentences("Nam: 56 tuổi. Nữ: 54 tuổi.\nNghỉ 50 ngày.", _LAW)
    assert text == f"{HIDDEN_SENTENCE}\nNghỉ 50 ngày."
    assert hidden == ["56 tuổi", "54 tuổi"]


def test_same_strange_number_is_hidden_everywhere_but_listed_once():
    text, hidden = hide_ungrounded_sentences("Hưởng 71%.\nVậy là 71% [2].", _LAW)
    assert "71%" not in text and "[2]" in text
    assert hidden == ["71%"]


@pytest.mark.parametrize("answer", ["Tiền là 5.000.000 đồng.", "Tỷ lệ là 2,5% mỗi năm.", "Nghỉ 71[1]% nhé."])
def test_number_with_separator_is_never_cut_in_half(answer):
    text, _ = hide_ungrounded_sentences(answer, _LAW)
    assert not re.search(r"\d", text.replace("[1]", ""))


@pytest.mark.parametrize("stated, answer", [
    ("em 30 tuổi, đóng được 28 năm", "Bạn 30 tuổi và đã đóng 28 năm."),
    ("em dong duoc 28 nam, nghi 3 thang", "Bạn đã đóng 28 năm, nghỉ 3 tháng."),
    ("luong em 20tr, phu cap 500k", "Lương 20 triệu, phụ cấp 500 nghìn đồng."),
    ("lương 5tr5", "Lương 5.500.000 đồng."),
    ("luong 5000000 co phai dong khong", "Lương 5 triệu đồng thì phải đóng."),
    ("lương 5 000 000 thì sao", "Lương 5 triệu đồng thì phải đóng."),
    ("luong 12 500 000 dong", "Lương 12.500.000 đồng."),
    ("nghi 2-3 ngay", "Nghỉ 2 ngày hay 3 ngày đều được."),
    ("lương từ 5 đến 7 triệu", "Lương 5 triệu hoặc 7 triệu."),
    ("huong 60-75%", "Mức 60% hay 75%."),
    ("nop tre hai thang", "Nộp trễ 2 tháng."),
    ("nghi viec sau 5 nam dong bao hiem", "Bạn đã đóng 5 năm."),
    ("huong 75 phan tram a", "Mức 75% như bạn nêu."),
    ("con em 2 tuoi, om 10 ngay", "Con bạn 2 tuổi, ốm 10 ngày."),
])
def test_number_stated_by_the_asker_is_not_hidden(stated, answer):
    assert hide_ungrounded_sentences(answer, _LAW, stated) == (answer, [])


@pytest.mark.parametrize("stated", ["9" * 60_000, "1 000 " * 10_000, "2-3 " * 15_000, "5 đến " * 10_000, "2" + " " * 60_000,
                                    "hai" + " " * 60_000, "2 -" + " " * 60_000], ids=range(7))
def test_very_long_question_does_not_hang(stated):
    start = time.perf_counter()
    hide_ungrounded_sentences("Đã 28 năm.", _LAW, stated)
    assert time.perf_counter() - start < 2


def test_refusal_that_names_a_number_is_kept():
    answer = "Được hưởng 45% [1].\nChưa tìm thấy quy định cụ thể trong dữ liệu về trường hợp nộp trễ 2 tháng."
    assert hide_ungrounded_sentences(answer, _LAW) == (answer, [])


@pytest.mark.parametrize("tail", [", nhưng mức phạt là 80 triệu đồng.", " nhưng mức phạt là 80 triệu đồng.", ": phạt 80 triệu đồng.",
                                  " (thường là 80 triệu đồng)."])
def test_number_invented_right_after_a_refusal_is_hidden(tail):
    answer = "Chưa tìm thấy quy định cụ thể trong dữ liệu về việc nộp trễ 2,5 tháng" + tail
    assert hide_ungrounded_sentences(answer, _LAW)[1] == ["80 triệu"]


def test_asker_number_does_not_excuse_another_number_in_the_sentence():
    text, hidden = hide_ungrounded_sentences("Đóng 28 năm thì hưởng 71%.", _LAW, "em đóng 28 năm")
    assert text == HIDDEN_SENTENCE
    assert hidden == ["71%"]


@pytest.mark.parametrize("stated", ["em 28 tuổi", "Điều 28", "nam 1968", "so 28", "28 kg"])
def test_asker_number_with_another_unit_is_not_an_excuse(stated):
    assert hide_ungrounded_sentences("Phải đóng đủ 28 năm.", _LAW, stated)[1] == ["28 năm"]


def test_grounded_amount_broken_across_lines_is_kept():
    answer = "Mức là 5 triệu\n500 nghìn đồng."
    source = "Mức là 5.500.000 đồng."
    assert ungrounded_numbers(answer, source) == []
    assert hide_ungrounded_sentences(answer, source) == (answer, [])


def test_hidden_number_does_not_survive_when_broken_across_lines():
    text, hidden = hide_ungrounded_sentences("Mức 75\n% nhé. Lại là 75%.", _LAW)
    assert len(hidden) == 1 and "75" not in text
    assert ungrounded_numbers(text, _LAW) == []
