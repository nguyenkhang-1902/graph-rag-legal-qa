# N9: splitter gaps found by the BHXH dry run (N4), each pinned on the real source text.
from app.temporal.amendments import parse_amendment_article

KW = dict(source_article_id="x_dieu-1", target_doc_id="t", effective=20260101)

LAW_113_HEAD = "Sửa đổi, bổ sung một số điều của các luật có liên quan đến công tác dân số\n"
LAW_113 = LAW_113_HEAD + (
    "1. Sửa đổi, bổ sung khoản 1 Điều 139 của Bộ luật Lao động số 49/2019/QH14 đã được sửa đổi, bổ sung theo "
    "Luật số 71/2025/QH15 như sau: “1. Lao động nữ được nghỉ thai sản trước và sau khi sinh con là 06 tháng; "
    "thời gian nghỉ trước khi sinh không quá 02 tháng.”.\n\n"
    "2. Sửa đổi, bổ sung điểm c khoản 2 Điều 53 của Luật Bảo hiểm xã hội số 41/2024/QH14 đã được sửa đổi, bổ sung "
    "một số điều theo Luật số 73/2025/QH15 và Luật số 84/2025/QH15 như sau: “c) Trường hợp vợ sinh đôi hoặc vợ "
    "sinh con thứ hai thì được nghỉ 10 ngày làm việc. Trường hợp sinh ba trở lên thì được nghỉ thêm 03 ngày làm "
    "việc cho mỗi con tính từ con thứ ba trở đi;”.")

LAW_73 = (
    "Sửa đổi, bổ sung Điều 66 của Luật Bảo hiểm xã hội số 41/2024/QH15\n"
    "Bổ sung khoản 3a vào sau khoản 3 Điều 66 như sau:\n\n"
    "“3a. Mức lương hưu hằng tháng của đối tượng quy định tại khoản 2 Điều 26 của Luật Nhà giáo được tính như "
    "quy định tại khoản 1 Điều này, thời gian nghỉ hưu ở tuổi thấp hơn thì không giảm tỷ lệ phần trăm hưởng "
    "lương hưu theo quy định tại khoản 3 Điều này.”.")

LAW_52_ITEM_11 = (
    "Sửa đổi, bổ sung một số điều của Bộ luật Lao động\n"
    "11. Sửa đổi, bổ sung một số điểm của khoản 1 Điều 151 như sau:\n\n"
    "a) Sửa đổi, bổ sung điểm b như sau:\n\n"
    "“b) Có trình độ chuyên môn, kỹ thuật, tay nghề, kinh nghiệm làm việc; có đủ sức khỏe làm việc theo quy "
    "định của pháp luật nước ngoài hoặc pháp luật Việt Nam;”;\n\n"
    "b) Sửa đổi, bổ sung điểm d như sau:\n\n"
    "“d) Có giấy phép lao động do cơ quan nhà nước có thẩm quyền của Việt Nam cấp, trừ trường hợp quy định tại "
    "Điều 154 của Bộ luật này hoặc nghị quyết của Quốc hội có quy định khác.”.\n")


def acts(r):
    return [(p.action, p.so_dieu, p.so_khoan, p.diem, p.new_text[:12]) for p in r.patches]


def test_113_2025_inline_quote_after_nhu_sau():
    r = parse_amendment_article(LAW_113, **KW)
    assert r.unparsed == []
    assert acts(r) == [("replace_clause", "139", "1", None, "1. Lao động "),
                       ("replace_point", "53", "2", "c", "c) Trường hợ")]


def test_73_2025_single_unnumbered_instruction():
    r = parse_amendment_article(LAW_73, **KW)
    assert r.unparsed == []
    assert [(p.action, p.so_dieu, p.so_khoan, p.after) for p in r.patches] == [("insert_clause", "66", "3a", "3")]
    assert r.patches[0].new_text.startswith("3a. Mức lương hưu")


def test_52_2026_points_inherit_clause_from_container():
    r = parse_amendment_article(LAW_52_ITEM_11, **KW)
    assert r.unparsed == []
    assert acts(r) == [("replace_point", "151", "1", "b", "b) Có trình "), ("replace_point", "151", "1", "d", "d) Có giấy p")]


def test_article_with_content_but_no_recognised_instruction_goes_to_unparsed():
    text = "Sửa đổi, bổ sung Điều 5\nĐiều này được thực hiện theo quy định của Chính phủ về lộ trình áp dụng."
    r = parse_amendment_article(text, **KW)
    assert r.patches == []
    assert len(r.unparsed) == 1 and r.unparsed[0].startswith("Sửa đổi, bổ sung Điều 5")


def test_effective_by_item_overrides_article_date():
    r = parse_amendment_article(LAW_113, **KW, effective_by_item={"2": 20250101})
    assert [(p.so_dieu, p.effective) for p in r.patches] == [("139", 20260101), ("53", 20250101)]


def test_two_unnumbered_instructions_are_both_handled():
    text = LAW_73 + "\nBãi bỏ khoản 5 Điều 66.\nSửa đổi tùy ý điều khoản không rõ."
    r = parse_amendment_article(text, **KW)
    assert [(p.action, p.so_khoan) for p in r.patches] == [("insert_clause", "3a"), ("repeal_clause", "5")]
    assert r.unparsed == ["Sửa đổi tùy ý điều khoản không rõ."]


def test_verb_line_inside_open_quote_stays_in_quoted_text():
    text = ("Sửa đổi, bổ sung một số điều\nBổ sung khoản 3a vào sau khoản 3 Điều 66 như sau:\n"
            '"3a. Quy định mới.\nBổ sung thêm trường hợp sau đây thì được hưởng."')
    r = parse_amendment_article(text, **KW)
    assert r.unparsed == []
    assert len(r.patches) == 1 and "Bổ sung thêm trường hợp" in r.patches[0].new_text
