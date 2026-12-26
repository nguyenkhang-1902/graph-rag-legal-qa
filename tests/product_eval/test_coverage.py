import json

import pytest

from scripts.product_eval import coverage as c

KHO = {"van_ban": [
    {"doc_id": "41-2024-qh15", "so_hieu": "41/2024/QH15", "ten": "Luật BHXH 2024", "dieu": ["64"]},
    {"doc_id": "158-2025-nd-cp", "so_hieu": "158/2025/NĐ-CP", "ten": "NĐ 158", "dieu": ["1"]},
]}


def _q(i, chu_de="huu_tri_tu_tuat", can_cu=("41/2024/QH15",), pham_vi="trong", con_hieu_luc=True, trang_thai="nhap"):
    return {
        "id": f"Q{i:03d}", "nguon": "that", "chu_de": chu_de, "pham_vi": pham_vi, "trang_thai": trang_thai,
        "van_ban_can_cu": [{"so_hieu": s, "con_hieu_luc": con_hieu_luc} for s in can_cu],
    }


def test_question_covered_only_when_every_basis_is_in_store():
    items = [_q(1), _q(2, can_cu=("41/2024/QH15", "159/2025/NĐ-CP")), _q(3, can_cu=("nđ 158/2025",))]
    rep = c.compute(items, KHO)
    assert rep["do_phu"]["tong"]["k"] == 2 and rep["do_phu"]["tong"]["n"] == 3


def test_out_of_scope_not_in_denominator():
    rep = c.compute([_q(1), _q(2, pham_vi="ngoai", chu_de=None, can_cu=())], KHO)
    assert rep["do_phu"]["tong"]["n"] == 1
    assert rep["so_cau"] == {"tong": 2, "trong_pham_vi": 1, "ngoai_pham_vi": 1}


def test_coverage_by_topic_with_interval():
    items = [_q(1), _q(2, chu_de="bhyt", can_cu=("51/2024/QH15",)), _q(3, chu_de="bhyt")]
    by = c.compute(items, KHO)["do_phu"]["theo_chu_de"]
    assert by["huu_tri_tu_tuat"]["k"] == 1 and by["bhyt"]["k"] == 1 and by["bhyt"]["n"] == 2
    assert len(by["bhyt"]["ci95"]) == 2


def _missing(items):
    return {m["khoa"]: m for m in c.compute(items, KHO)["van_ban_thieu"]}


def _pool(n_total, n_need, need="159/2025/NĐ-CP", topic_of_need="huu_tri_tu_tuat", **kw):
    items = [_q(i, chu_de="that_nghiep") for i in range(n_total - n_need)]
    items += [_q(1000 + i, chu_de=topic_of_need, can_cu=(need,), **kw) for i in range(n_need)]
    return items


def test_exactly_three_percent_is_a_candidate():
    m = _missing(_pool(100, 3, topic_of_need="that_nghiep"))["159-2025-nd"]
    assert m["ty_le_chu_de_cao_nhat"] == pytest.approx(0.03)
    assert m["so_cau_can"] == 3 and m["ty_le_tong"] == pytest.approx(0.03) and m["ung_vien"] is True


def test_just_below_three_percent_is_not_a_candidate():
    items = _pool(1000, 29, topic_of_need="that_nghiep")
    m = _missing(items)["159-2025-nd"]
    assert m["ty_le_tong"] == pytest.approx(0.029) and m["ung_vien"] is False


def test_twenty_percent_of_one_topic_is_a_candidate_even_below_three_percent_overall():
    items = [_q(i, chu_de="that_nghiep") for i in range(200)]
    items += [_q(500 + i, chu_de="bhyt") for i in range(4)]
    items.append(_q(900, chu_de="bhyt", can_cu=("159/2025/NĐ-CP",)))
    m = _missing(items)["159-2025-nd"]
    assert m["ty_le_tong"] < 0.03 and m["ty_le_chu_de_cao_nhat"] == pytest.approx(0.2)
    assert m["chu_de_cao_nhat"] == "bhyt" and m["ung_vien"] is True


def test_repealed_document_never_a_candidate():
    m = _missing(_pool(10, 5, con_hieu_luc=False))["159-2025-nd"]
    assert m["ung_vien"] is False and "hết hiệu lực" in m["ly_do"]


def test_unknown_validity_is_not_a_candidate():
    m = _missing(_pool(10, 5, con_hieu_luc=None))["159-2025-nd"]
    assert m["ung_vien"] is False and "chưa rõ" in m["ly_do"]


def test_conflicting_validity_labels_are_not_a_candidate():
    items = _pool(10, 3) + [_q(77, can_cu=("159/2025/NĐ-CP",), con_hieu_luc=False)]
    m = _missing(items)["159-2025-nd"]
    assert m["ung_vien"] is False and "mâu thuẫn" in m["ly_do"]


def test_missing_list_ranked_by_need():
    items = _pool(20, 2) + [_q(300 + i, can_cu=("374/2025/NĐ-CP",)) for i in range(5)]
    ranked = [m["khoa"] for m in c.compute(items, KHO)["van_ban_thieu"]]
    assert ranked[:2] == ["374-2025-nd", "159-2025-nd"]


def test_spelling_variants_counted_as_one_missing_document():
    items = [_q(1, can_cu=("159/2025/NĐ-CP",)), _q(2, can_cu=("nđ 159/2025",))]
    assert _missing(items)["159-2025-nd"]["so_cau_can"] == 2


def test_reviewed_only_filter():
    items = [_q(1, trang_thai="da_duyet"), _q(2, can_cu=("159/2025/NĐ-CP",))]
    rep = c.compute(items, KHO, chi_da_duyet=True)
    assert rep["do_phu"]["tong"]["n"] == 1 and rep["van_ban_thieu"] == []


def test_markdown_mentions_candidates():
    md = c.to_markdown(c.compute(_pool(100, 3), KHO))
    assert "159/2025/NĐ-CP" in md and "ứng viên" in md.lower()


def test_main_refuses_invalid_input(tmp_path, capsys):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps([{"id": "X1"}]), encoding="utf-8")
    assert c.main([str(p), "--out-dir", str(tmp_path)]) == 1
    assert not (tmp_path / "coverage_report.json").exists()


def test_bare_number_merges_into_the_one_matching_document():
    items = [_q(1, can_cu=("159/2025/NĐ-CP",)), _q(2, can_cu=("159/2025",))]
    missing = _missing(items)
    assert list(missing) == ["159-2025-nd"] and missing["159-2025-nd"]["so_cau_can"] == 2


def test_proposed_batch_is_at_most_five_documents():
    items = [_q(i, can_cu=(f"{100 + i}/2025/NĐ-CP",)) for i in range(7)]
    rep = c.compute(items, KHO)
    assert len(rep["van_ban_thieu"]) == 7 and len(rep["lo_de_xuat"]) == 5


@pytest.mark.parametrize("flags, stem", [([], "coverage_report"), (["--chi-da-duyet"], "coverage_report_da_duyet")])
def test_one_command_writes_json_and_markdown(tmp_path, flags, stem):
    item = {
        "id": "TQ001", "nguon": "soan", "chu_de": "huu_tri_tu_tuat", "pham_vi": "trong", "trang_thai": "da_duyet",
        "cau_hoi": "Đóng BHXH 16 năm có được lương hưu không?",
        "van_ban_can_cu": [{"so_hieu": "41/2024/QH15", "con_hieu_luc": True}],
        "y_bat_buoc": ["15 năm", "tuổi nghỉ hưu"], "dieu_gold": [],
    }
    (tmp_path / "q.json").write_text(json.dumps([item], ensure_ascii=False), encoding="utf-8")
    (tmp_path / "kho.json").write_text(json.dumps(KHO), encoding="utf-8")
    assert c.main([str(tmp_path / "q.json"), "--kho", str(tmp_path / "kho.json"), "--out-dir", str(tmp_path), *flags]) == 0
    rep = json.loads((tmp_path / f"{stem}.json").read_text(encoding="utf-8"))
    assert rep["do_phu"]["tong"]["k"] == 1 and (tmp_path / f"{stem}.md").exists()
