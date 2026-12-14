# tests/temporal/test_amendments.py
from app.temporal.amendments import parse_amendment_article

KW = dict(source_article_id="51-2024-qh15_dieu-1", target_doc_id="25-2008-qh12", effective=20250701)

REAL = '''Sửa đổi, bổ sung một số điều của Luật Bảo hiểm y tế
1. Bổ sung khoản 9 vào sau khoản 8 Điều 2 như sau:

"9. Mức tham chiếu là mức tiền do Chính phủ quyết định.".

2. Sửa đổi, bổ sung khoản 2 Điều 3 như sau:

"2. Mức đóng bảo hiểm y tế được xác định theo tỷ lệ phần trăm của tiền lương tháng.".

3. Sửa đổi, bổ sung một số khoản của Điều 6 như sau:

a) Sửa đổi, bổ sung khoản 1 như sau:

"1. Ban hành theo thẩm quyền chính sách về bảo hiểm y tế;";

b) Bổ sung khoản 1a vào sau khoản 1 như sau:

"1a. Quy định mức tham chiếu;".
'''

def test_real_excerpt_parses_all_instructions():
    r = parse_amendment_article(REAL, **KW)
    assert r.unparsed == []
    acts = [(p.action, p.so_dieu, p.so_khoan, p.after) for p in r.patches]
    assert acts == [
        ("insert_clause", "2", "9", "8"),
        ("replace_clause", "3", "2", None),
        ("replace_clause", "6", "1", None),
        ("insert_clause", "6", "1a", "1"),
    ]
    assert r.patches[1].new_text.startswith("2. Mức đóng") and not r.patches[1].new_text.endswith('"')
    assert all(p.effective == 20250701 and p.target_doc_id == "25-2008-qh12" for p in r.patches)

def test_replace_whole_article_and_point():
    text = ('1. Sửa đổi, bổ sung Điều 22 như sau:\n"Điều 22. Mức hưởng\n1. Nội dung mới."\n'
            '2. Sửa đổi điểm b khoản 1 Điều 12 như sau:\n"b) Người lao động mới;"\n')
    r = parse_amendment_article(text, **KW)
    assert [(p.action, p.so_dieu, p.so_khoan, p.diem) for p in r.patches] == [
        ("replace_article", "22", None, None), ("replace_point", "12", "1", "b")]
    assert r.patches[0].new_text.startswith("Điều 22. Mức hưởng")

def test_insert_article_repeal_and_phrase():
    text = ('1. Bổ sung Điều 22a vào sau Điều 22 như sau:\n"Điều 22a. Điều mới\nNội dung."\n'
            '2. Bãi bỏ khoản 3 Điều 15 và Điều 16.\n'
            '3. Thay thế cụm từ "mức lương cơ sở" bằng cụm từ "mức tham chiếu" tại khoản 1 Điều 13, Điều 14.\n')
    r = parse_amendment_article(text, **KW)
    got = [(p.action, p.so_dieu, p.so_khoan, p.after, p.old_phrase, p.new_text) for p in r.patches]
    assert got == [
        ("insert_article", "22a", None, "22", None, "Điều 22a. Điều mới\nNội dung."),
        ("repeal_clause", "15", "3", None, None, ""),
        ("repeal_article", "16", None, None, None, ""),
        ("replace_phrase", "13", "1", None, "mức lương cơ sở", "mức tham chiếu"),
        ("replace_phrase", "14", None, None, "mức lương cơ sở", "mức tham chiếu"),
    ]

def test_unknown_instruction_is_reported_not_dropped():
    r = parse_amendment_article('1. Điều chỉnh tên Chương III như sau:\n"Chương III. Tên mới"\n', **KW)
    assert r.patches == [] and r.unparsed == ["Điều chỉnh tên Chương III như sau:"]
