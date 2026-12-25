# T010b: parser gaps found by the full-manifest dry run, each pinned on the real source text.
from pathlib import Path

from app.temporal.amendments import parse_amendment_article

FIX = Path(__file__).parent.parent / "fixtures" / "bhxh"


def parse(name, **kw):
    kw = {"source_article_id": "x_dieu-1", "target_doc_id": "25-2008-qh12", "effective": 20150101, **kw}
    return parse_amendment_article((FIX / name).read_text(encoding="utf-8"), **kw)


def acts(r, with_target=False):
    return [((p.target_doc_id,) if with_target else ()) + (p.action, p.so_dieu, p.so_khoan, p.diem, p.after)
            for p in r.patches]




def test_46_2014_every_instruction_yields_exactly_its_targets():
    r = parse("luat-46-2014-dieu-1.txt")
    assert r.unparsed == []
    assert acts(r) == [
        ("replace_clause", "2", "1", None, None), ("insert_clause", "2", "7", None, None),
        ("insert_clause", "2", "8", None, "7"),
        ("replace_clause", "3", "2", None, None), ("replace_clause", "3", "3", None, None),
        ("replace_clause", "6", "3", None, None), ("insert_clause", "6", "10", None, None),
        ("insert_article", "7a", None, None, "7"), ("insert_article", "7b", None, None, "7a"),
        ("insert_article", "7c", None, None, "7b"),
        ("replace_clause", "8", "2", None, None), ("insert_clause", "8", "3", None, None),
        ("replace_article", "12", None, None, None), ("replace_article", "13", None, None, None),
        ("replace_clause", "14", "4", None, None), ("replace_clause", "14", "5", None, None),
        ("replace_article", "15", None, None, None),
        ("replace_clause", "16", "3", None, None), ("replace_clause", "16", "5", None, None),
        ("replace_article", "17", None, None, None),
        ("replace_clause", "18", "3", None, None), ("replace_clause", "18", "4", None, None),
        ("insert_point", "20", "1", "c", None),
        ("repeal_point", "21", "1", "b", None), ("replace_point", "21", "1", "c", None),
        ("replace_clause", "21", "2", None, None),
        ("replace_article", "22", None, None, None),
        ("repeal_clause", "23", "10", None, None), ("repeal_clause", "23", "12", None, None),
        ("replace_clause", "23", "7", None, None), ("replace_clause", "23", "9", None, None),
        ("replace_article", "24", None, None, None),
        ("replace_point", "25", "2", "a", None), ("replace_clause", "25", "4", None, None),
        ("replace_point", "30", "1", "a", None),
        ("replace_clause", "31", "2", None, None), ("insert_clause", "31", "5", None, None),
        ("replace_article", "32", None, None, None),
        ("replace_clause", "34", "1", None, None), ("insert_clause", "34", "3", None, None),
        ("replace_article", "35", None, None, None), ("replace_clause", "36", "2", None, None),
        ("replace_clause", "41", "2", None, None), ("replace_clause", "41", "10", None, None),
        ("replace_clause", "43", "2", None, None), ("insert_clause", "43", "7", None, None),
        ("insert_clause", "43", "8", None, "7"),
        ("replace_clause", "45", "3", None, None), ("replace_article", "49", None, None, None),
    ]
    by = {(p.so_dieu, p.so_khoan, p.diem): " ".join(p.new_text.split()) for p in r.patches}
    assert by[("2", "1", None)].startswith("1. Bảo hiểm y tế") and by[("2", "1", None)].endswith("tổ chức thực hiện.")
    assert by[("2", "7", None)].startswith("7. Hộ gia đình") and by[("2", "8", None)].startswith("8. Gói dịch vụ")
    assert by[("7b", None, None)].startswith("Điều 7b. Trách nhiệm của Bộ Giáo dục")
    # the source renumbers the amended point after repealing b: new text of point c is labelled "b)"
    assert by[("21", "1", "c")].startswith("b) Vận chuyển người bệnh")
    assert all("”" not in t[-2:] and not t.startswith("“") for t in by.values())


def test_53_2026_lists_headings_and_mixed_points_are_complete():
    r = parse("luat-53-2026-dieu-1.txt", target_doc_id="41-2024-qh15", effective=20270301)
    assert r.unparsed == []
    got = acts(r)
    assert len(got) == 96
    assert ("replace_heading", "136", None, None, None) in got
    assert [p.new_text for p in r.patches if p.action == "replace_heading"] == ["Trách nhiệm của Bộ Nội vụ"]
    assert [g[2] for g in got if g[1] == "136" and g[0] == "replace_clause"] == ["1", "2", "3", "4", "5", "10"]
    assert [g for g in got if g[1] == "137" and g[0] == "insert_clause"] == [
        ("insert_clause", "137", "7", None, "6"), ("insert_clause", "137", "8", None, "7"),
        ("insert_clause", "137", "9", None, "8")]
    assert [g for g in got if g[0] == "repeal_point"] == [
        ("repeal_point", "139", "1", d, None) for d in ("d", "đ", "e")]
    assert [(g[1], g[2]) for g in got if g[0] == "repeal_clause"] == [
        ("16", "2"), ("18", "2"), ("18", "18"), ("76", "4"), ("76", "5"), ("136", "11")]
    repealed = "24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112, 113"
    assert [g[1] for g in got if g[0] == "repeal_article"] == repealed.split(", ")
    assert [(g[1], g[2], g[3]) for g in got if g[0] == "replace_phrase" and g[1] in ("64", "65")] == [
        ("64", "1", "b"), ("64", "2", "b"), ("65", "1", "c"), ("65", "2", "b")]


def test_51_2024_phrase_list_keeps_article_headings():
    r = parse("luat-51-2024-dieu-1.txt", effective=20250701)
    assert r.unparsed == []
    heads = [(p.action, p.so_dieu) for p in r.patches if p.so_dieu in ("40", "41") and p.action.startswith("replace_phrase")]
    assert heads == [("replace_phrase_heading", "40"), ("replace_phrase", "40"), ("replace_phrase_heading", "41")]


def test_41_2024_dieu_139_routes_items_to_their_own_laws():
    r = parse("luat-41-2024-dieu-139.txt", target_doc_id="",
              target_by_item={"1": "84-2015-qh13", "2": "38-2013-qh13"})
    assert r.unparsed == []
    assert acts(r, with_target=True) == [
        ("84-2015-qh13", "replace_clause", "42", "7", None, None),
        ("84-2015-qh13", "replace_clause", "43", "1", None, None),
        ("84-2015-qh13", "replace_point", "44", "2", "b", None),
        ("84-2015-qh13", "replace_clause", "49", "3", None, None),
        ("84-2015-qh13", "replace_clause", "49", "5", None, None),
        ("84-2015-qh13", "replace_clause", "53", "3", None, None),
        ("38-2013-qh13", "replace_point", "57", "3", "e", None),
    ]
    assert [item for item, _ in r.skipped] == ["3"]
    assert "Người cao tuổi" in r.skipped[0][1]


def test_45_2019_dieu_219_skips_unmapped_item_without_flagging_its_lines():
    r = parse("blld-45-2019-dieu-219.txt", target_doc_id="", target_by_item={"1": "58-2014-qh13"})
    assert r.unparsed == []
    assert acts(r, with_target=True) == [
        ("58-2014-qh13", "replace_article", "54", None, None, None),
        ("58-2014-qh13", "replace_article", "55", None, None, None),
        ("58-2014-qh13", "replace_clause", "73", "1", None, None),
    ]
    assert [item for item, _ in r.skipped] == ["2"]


def test_158_2025_dieu_43_point_pair_and_skipped_decree():
    r = parse("nd-158-2025-dieu-43.txt", target_doc_id="", target_by_item={"1": "88-2020-nd-cp"})
    assert r.unparsed == []
    assert acts(r, with_target=True) == [
        ("88-2020-nd-cp", "replace_clause", "2", "1", None, None),
        ("88-2020-nd-cp", "replace_point", "11", "3", "b", None),
        ("88-2020-nd-cp", "replace_point", "11", "3", "c", None),
        ("88-2020-nd-cp", "replace_article", "39", None, None, None),
    ]
    assert [item for item, _ in r.skipped] == ["2"]


def test_target_count_guard_never_returns_fewer_patches():
    kw = {"source_article_id": "x_dieu-1", "target_doc_id": "t", "effective": 1}
    ok = parse_amendment_article("1. Bãi bỏ các Điều 24, 27 và 29.", **kw)
    assert [p.so_dieu for p in ok.patches] == ["24", "27", "29"]
    for header in ("Bãi bỏ các Điều 24, 27, … và 113", "Bãi bỏ khoản 2 Mục 3 Điều 5",
                   "Bãi bỏ các điểm a, b khoản 1, 2 Điều 5"):
        r = parse_amendment_article(f"1. {header}.", **kw)
        assert r.patches == [] and r.unparsed == [f"{header}."], header


def test_bo_verb_is_an_instruction():
    r = parse_amendment_article("1. Bỏ khoản 2 Điều 4.", source_article_id="x", target_doc_id="t", effective=1)
    assert [(p.action, p.so_dieu, p.so_khoan) for p in r.patches] == [("repeal_clause", "4", "2")]


# --- T010b fix round 1 ---
KW1 = {"source_article_id": "x_dieu-1", "target_doc_id": "t", "effective": 1}


def test_doc_reference_does_not_swallow_later_targets():
    from app.temporal.amendment_targets import parse_targets
    assert parse_targets("khoản 1 Điều 2 của Luật này và khoản 3 Điều 4") is None
    r = parse_amendment_article("1. Bãi bỏ khoản 1 Điều 2 của Luật này và khoản 3 Điều 4.", **KW1)
    assert r.patches == [] and r.unparsed == ["Bãi bỏ khoản 1 Điều 2 của Luật này và khoản 3 Điều 4."]
    ok = parse_amendment_article("1. Bãi bỏ khoản 2 Điều 17 của Luật Người cao tuổi số 39/2009/QH12.", **KW1)
    assert [(p.so_dieu, p.so_khoan) for p in ok.patches] == [("17", "2")]


def test_point_letter_relaxation_never_reaches_into_a_clause_body():
    header = ("Sửa đổi, bổ sung khoản 1; bãi bỏ điểm b khoản 2; sửa đổi, bổ sung điểm c khoản 2 Điều 5 như sau:")
    text = f"1. {header}\n“1. Đầu khoản:\na) Ý một;\nb) Ý hai.\nb) Điểm c mới.”\n"
    r = parse_amendment_article(text, **KW1)
    assert r.patches == [] and r.unparsed == [header]


def test_body_with_more_chunks_than_labels_is_unparsed():
    for header, body in (("Sửa đổi, bổ sung khoản 3 và khoản 4 Điều 6 như sau:", '"3. A.\n4. B.\n5. C."'),
                         ("Sửa đổi, bổ sung khoản 3 Điều 6 như sau:", '"3. A.\n4. B."')):
        r = parse_amendment_article(f"1. {header}\n{body}\n", **KW1)
        assert r.patches == [] and r.unparsed == [header], header
