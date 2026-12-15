from scripts.scan_truncated_clauses import find_suspect_lines

REAL = """Điều 19. Hội đồng quản lý bảo hiểm xã hội

1. Hội đồng được tổ chức ở cấp quốc gia có trách nhiệm giúp Chính phủ,

2. Hội đồng gồm đại diện Tổng Liên đoàn Lao động Việt Nam.

3. Hội đồng có Chủ tịch, các Phó Chủ tịch và các ủy viên do

4. Chính phủ quy định chi tiết.
"""


def test_flags_clauses_cut_before_next_clause():
    assert [(n, k) for n, k, _ in find_suspect_lines(REAL)] == [(3, "cut"), (7, "cut")]


def test_complete_clauses_are_not_flagged():
    assert find_suspect_lines("1. Câu đủ ý;\n\n2. Câu đủ ý.\n\nĐiều 5. Tên\n") == []


def test_heading_repeating_its_lead_sentence_is_flagged():
    dup = "Điều 71. Người lao động được bảo lưu.\n\nNgười lao động được bảo lưu.\n"
    assert [k for _, k, _ in find_suspect_lines(dup)] == ["tieu_de_dinh_cau_dan"]
