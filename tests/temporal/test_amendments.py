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


import re
from pathlib import Path

FIXTURE = Path(__file__).parent.parent / "fixtures" / "bhxh" / "luat-51-2024-dieu-1.txt"
INSTR = re.compile(r"^(?:\d+\.|[a-zđ]\))\s+(?:Sửa đổi|Bổ sung|Bãi bỏ|Thay)")


def test_real_51_2024_dieu_1_accounts_for_every_instruction():
    text = FIXTURE.read_text(encoding="utf-8")
    lines = [l for l in text.split("\n") if INSTR.match(l)]
    assert len(lines) == 48
    r = parse_amendment_article(text, **KW)
    assert all(INSTR.match(u) or INSTR.match("1. " + u) for u in r.unparsed)
    assert all(p.so_dieu is not None for p in r.patches)
    dieus = {p.so_dieu for p in r.patches}
    assert {"12", "13", "14", "22", "48a", "48b"} <= dieus
    # every top-level header naming an Điều is either unparsed or yields a patch for that Điều
    for l in lines:
        h = re.sub(r"^(?:\d+\.|[a-zđ]\))\s+", "", l).strip()
        if h in r.unparsed:
            continue
        m = re.search(r"Điều (\d+[a-z]?)", h)
        if m and "cụm từ" not in h and "vào sau" not in h:
            assert m.group(1) in dieus, l
    # 75 -> 76 (T010b): 'ten Dieu va khoan 5 Dieu 40' used to drop the heading of Dieu 40 silently
    assert r.unparsed == [] and len(r.patches) == 76 and max(len(p.new_text) for p in r.patches) < 9000


def test_multi_target_clause_header_splits_body():
    text = '1. Sửa đổi, bổ sung khoản 3 và khoản 4 Điều 6 như sau:\n"3. A.\n4. B."\n'
    r = parse_amendment_article(text, **KW)
    assert [(p.action, p.so_dieu, p.so_khoan, p.new_text) for p in r.patches] == [
        ("replace_clause", "6", "3", "3. A."), ("replace_clause", "6", "4", "4. B.")]


def test_multi_target_unsplittable_goes_to_unparsed():
    text = '1. Sửa đổi, bổ sung khoản 3 và khoản 4 Điều 6 như sau:\n"3. Chỉ một khoản."\n'
    r = parse_amendment_article(text, **KW)
    assert r.patches == [] and len(r.unparsed) == 1


def test_phrase_container_parses_sub_items():
    text = ('1. Thay thế cụm từ tại một số điểm, khoản sau đây:\n'
            'a) Thay thế cụm từ "X" bằng cụm từ "Y" tại khoản 1 Điều 5;\n'
            'b) Thay thế cụm từ "P" bằng cụm từ "Q" tại Điều 7.')
    r = parse_amendment_article(text, **KW)
    assert r.unparsed == []
    assert [(p.action, p.so_dieu, p.so_khoan, p.old_phrase, p.new_text) for p in r.patches] == [
        ("replace_phrase", "5", "1", "X", "Y"), ("replace_phrase", "7", None, "P", "Q")]


def test_header_without_article_goes_to_unparsed():
    r = parse_amendment_article('1. Sửa đổi, bổ sung khoản 2 như sau:\n"2. A."\n', **KW)
    assert r.patches == [] and r.unparsed == ["Sửa đổi, bổ sung khoản 2 như sau:"]


def test_stray_instruction_line_is_never_silently_dropped():
    text = '1. Sửa đổi, bổ sung Điều 5 như sau:\n"Điều 5. A\na) Bổ sung gì đó\nHết."\n'
    r = parse_amendment_article(text, **KW)
    assert [p.so_dieu for p in r.patches] == ["5"] and r.unparsed == ["Bổ sung gì đó"]


def test_patches_record_their_item_position_for_later_repeal():
    # shape of 41/2024 Dieu 139: khoan 1 holds points amending another law; 53/2026 later repeals "diem d khoan 1"
    text = ("Điều 139. Sửa đổi, bổ sung một số luật có liên quan\n\n"
            "1. Sửa đổi, bổ sung một số điều của Luật An toàn, vệ sinh lao động số 84/2015/QH13 như sau:\n\n"
            "a) Sửa đổi, bổ sung khoản 7 Điều 42 như sau:\n\n\"7. Chi tổ chức.\";\n\n"
            "đ) Sửa đổi, bổ sung khoản 5 Điều 49 như sau:\n\n\"5. Trợ cấp một lần.\";\n\n"
            "2. Sửa đổi, bổ sung khoản 2 Điều 57 như sau:\n\n\"2. Chi bảo hiểm thất nghiệp.\".\n")
    r = parse_amendment_article(text, source_article_id="41-2024-qh15_dieu-139", target_doc_id="",
                                effective=20250701, target_by_item={"1": "84-2015-qh13", "2": "38-2013-qh13"})
    assert r.unparsed == []
    assert [(p.muc, p.target_doc_id, p.so_dieu, p.so_khoan) for p in r.patches] == [
        ("1.a", "84-2015-qh13", "42", "7"), ("1.đ", "84-2015-qh13", "49", "5"), ("2", "38-2013-qh13", "57", "2")]
