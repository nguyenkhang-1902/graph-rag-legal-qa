"""Tests cho danh muc thay doi phap ly doc lap (T012, spec 004 §7.3)."""
import copy
import json

import pytest

from scripts.check_change_catalog import (
    check_catalog,
    in_force,
    load_catalog,
    norm_so_hieu,
    period_key,
)

BASE = {
    "hom_nay": "2026-12-14",
    "moc_du_lieu_som_nhat": "2016-01-01",
    "hieu_luc_van_ban": [
        {"so_hieu": "58/2014/QH13", "hieu_luc_tu": "2016-01-01", "hieu_luc_den": "2025-06-30",
         "bi_thay_boi": "41/2024/QH15", "nguon_kiem_chung": "u", "nguoi_duyet": "K"},
        {"so_hieu": "41/2024/QH15", "hieu_luc_tu": "2025-07-01", "hieu_luc_den": None,
         "ngoai_le_dieu": [{"dieu": 141, "hieu_luc_tu": "2025-01-01"}],
         "nguon_kiem_chung": "u", "nguoi_duyet": "K"},
        {"so_hieu": "25/2008/QH12", "hieu_luc_tu": "2009-07-01", "hieu_luc_den": None,
         "nguon_kiem_chung": "u", "nguoi_duyet": ""},
    ],
    "thay_doi": [
        {"ma": "TD-C01", "chu_de": "x", "loai": "thay_toan_bo",
         "cu": {"so_hieu": "58/2014/QH13", "dieu": 54, "khoan": "1", "hieu_luc_den": "2025-06-30"},
         "moi": {"so_hieu": "41/2024/QH15", "dieu": 64, "khoan": "1", "hieu_luc_tu": "2025-07-01"},
         "dau_hieu_cu": ["20 năm"], "dau_hieu_moi": ["15 năm"],
         "nguon_kiem_chung": "u", "nguoi_duyet": "K"},
        {"ma": "TD-C02", "chu_de": "x", "loai": "bai_bo",
         "cu": {"so_hieu": "41/2024/QH15", "dieu": 100, "khoan": "", "hieu_luc_den": "2026-06-30"},
         "dau_hieu_cu": ["abc"], "nguon_kiem_chung": "u", "nguoi_duyet": ""},
        {"ma": "TD-C03", "chu_de": "x", "loai": "bo_sung",
         "moi": {"so_hieu": "25/2008/QH12", "dieu": 21, "khoan": "", "hieu_luc_tu": "2025-07-01"},
         "dau_hieu_moi": ["xyz"], "nguon_kiem_chung": "u", "nguoi_duyet": ""},
    ],
}


@pytest.fixture
def cat():
    return copy.deepcopy(BASE)


def test_valid_catalog_has_no_errors(cat):
    assert check_catalog(cat) == []


@pytest.mark.parametrize("field", ["ma", "loai", "cu", "moi", "dau_hieu_cu", "dau_hieu_moi", "nguon_kiem_chung"])
def test_missing_required_field_is_error(cat, field):
    del cat["thay_doi"][0][field]
    assert check_catalog(cat)


def test_bai_bo_needs_cu_but_not_moi(cat):
    assert check_catalog(cat) == []
    del cat["thay_doi"][1]["cu"]
    assert check_catalog(cat)


def test_unknown_loai_is_error(cat):
    cat["thay_doi"][0]["loai"] = "doi"
    assert check_catalog(cat)


@pytest.mark.parametrize("bad", ["2025/06/30", "30-06-2025", "20250630", "2025-02-30", ""])
def test_bad_iso_date_is_error(cat, bad):
    cat["thay_doi"][0]["cu"]["hieu_luc_den"] = bad
    assert check_catalog(cat)


def test_bad_document_date_is_error(cat):
    cat["hieu_luc_van_ban"][0]["hieu_luc_tu"] = "01/01/2016"
    assert check_catalog(cat)


def test_cu_end_must_be_day_before_moi_start(cat):
    cat["thay_doi"][0]["cu"]["hieu_luc_den"] = "2025-07-01"
    errors = check_catalog(cat)
    assert any("TD-C01" in e for e in errors)


def test_duplicate_ma_is_error(cat):
    cat["thay_doi"][1]["ma"] = "TD-C01"
    assert any("TD-C01" in e for e in check_catalog(cat))


def test_unknown_document_in_row_is_error(cat):
    cat["thay_doi"][0]["moi"]["so_hieu"] = "99/2099/QH99"
    assert check_catalog(cat)


def test_norm_so_hieu():
    assert norm_so_hieu("145/2020/NĐ-CP") == "145-2020-nd-cp"
    assert norm_so_hieu("41/2024/QH15") == "41-2024-qh15"


def test_in_force_replaced_document_end_is_inclusive(cat):
    assert in_force(cat, "58/2014/QH13", 54, "2025-06-30") is True
    assert in_force(cat, "58/2014/QH13", 54, "2025-07-01") is False
    assert in_force(cat, "58/2014/QH13", 54, "2015-12-31") is False


def test_in_force_matches_normalized_so_hieu(cat):
    assert in_force(cat, "58-2014-qh13", 54, "2020-01-01") is True


def test_in_force_unknown_document_is_false(cat):
    assert in_force(cat, "1/2000/QH10", 1, "2020-01-01") is False


def test_in_force_article_exception_starts_earlier(cat):
    assert in_force(cat, "41/2024/QH15", 141, "2025-03-01") is True
    assert in_force(cat, "41/2024/QH15", 64, "2025-03-01") is False


def test_in_force_bai_bo_whole_article_ends(cat):
    assert in_force(cat, "41/2024/QH15", 100, "2026-06-30") is True
    assert in_force(cat, "41/2024/QH15", 100, "2026-07-01") is False


def test_in_force_bo_sung_article_starts(cat):
    assert in_force(cat, "25/2008/QH12", 21, "2025-06-30") is False
    assert in_force(cat, "25/2008/QH12", 21, "2025-07-01") is True
    assert in_force(cat, "25/2008/QH12", 13, "2025-06-30") is True


def test_period_key(cat):
    assert period_key(cat, "TD-C01", "2025-03-15") == "cu"
    assert period_key(cat, "TD-C01", "2025-07-01") == "moi"
    assert period_key(cat, "TD-C02", "2026-06-30") == "cu"
    assert period_key(cat, "TD-C02", "2026-07-01") == "moi"
    assert period_key(cat, "TD-C03", "2025-06-30") == "cu"


def test_load_catalog_keeps_only_reviewed_rows(cat, tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cat, ensure_ascii=False), encoding="utf-8")
    loaded = load_catalog(p)
    assert [r["ma"] for r in loaded["thay_doi"]] == ["TD-C01"]
    assert [d["so_hieu"] for d in loaded["hieu_luc_van_ban"]] == ["58/2014/QH13", "41/2024/QH15"]
    assert loaded["hom_nay"] == "2026-12-14"


def _add_row(cat, **row):
    base = {"chu_de": "x", "nguon_kiem_chung": "u", "nguoi_duyet": "K"}
    base.update(row)
    cat["thay_doi"].append(base)


def test_in_force_thay_toan_bo_new_article_waits_for_moi_start(cat):
    cat["hieu_luc_van_ban"].append({"so_hieu": "10/2020/QH14", "hieu_luc_tu": "2020-01-01",
                                    "hieu_luc_den": None, "nguon_kiem_chung": "u", "nguoi_duyet": "K"})
    _add_row(cat, ma="TD-C04", loai="thay_toan_bo",
             cu={"so_hieu": "58/2014/QH13", "dieu": 1, "khoan": "", "hieu_luc_den": "2022-12-31"},
             moi={"so_hieu": "10/2020/QH14", "dieu": 5, "khoan": "", "hieu_luc_tu": "2023-01-01"},
             dau_hieu_cu=["a"], dau_hieu_moi=["b"])
    assert check_catalog(cat) == []
    assert in_force(cat, "10/2020/QH14", 5, "2022-12-31") is False
    assert in_force(cat, "10/2020/QH14", 5, "2023-01-01") is True


def test_in_force_sua_khoan_article_exists_before_change(cat):
    _add_row(cat, ma="TD-C05", loai="sua_khoan",
             cu={"so_hieu": "25/2008/QH12", "dieu": 22, "khoan": "4", "hieu_luc_den": "2025-06-30"},
             moi={"so_hieu": "25/2008/QH12", "dieu": 22, "khoan": "4", "hieu_luc_tu": "2025-07-01"},
             dau_hieu_cu=["a"], dau_hieu_moi=["b"])
    assert check_catalog(cat) == []
    assert in_force(cat, "25/2008/QH12", 22, "2025-06-30") is True
    assert in_force(cat, "25/2008/QH12", 22, "2025-07-01") is True


def test_malformed_ngoai_le_hieu_luc_den_is_error(cat):
    cat["hieu_luc_van_ban"][1]["ngoai_le_dieu"][0]["hieu_luc_den"] = "31/12/2025"
    assert check_catalog(cat)


def test_period_key_unknown_ma_raises_value_error(cat):
    with pytest.raises(ValueError):
        period_key(cat, "TD-KHONG", "2025-01-01")


# --- N1: truong moi cua danh muc da duyet ---------------------------------
from pathlib import Path  # noqa: E402

from scripts.check_change_catalog import DEFAULT_PATH, main  # noqa: E402

REAL = Path(__file__).resolve().parents[2] / DEFAULT_PATH


def _errs(cat, ma="TD-C01"):
    return [e for e in check_catalog(cat) if ma in e]


def test_dieu_phu_valid_and_invalid(cat):
    cat["thay_doi"][0]["moi"]["dieu_phu"] = [{"dieu": 5, "khoan": "1"}, {"dieu": 6, "khoan": None}]
    assert check_catalog(cat) == []
    for bad in ("x", [{"dieu": 0, "khoan": "1"}], [{"dieu": "5", "khoan": "1"}], [{"dieu": 5, "khoan": 1}], ["a"]):
        cat["thay_doi"][0]["cu"]["dieu_phu"] = bad
        assert _errs(cat), bad


def test_moi_hieu_luc_den(cat):
    cat["thay_doi"][0]["moi"]["hieu_luc_den"] = "2027-02-28"
    assert check_catalog(cat) == []
    cat["thay_doi"][0]["moi"]["hieu_luc_den"] = "2025-06-30"
    assert _errs(cat)
    cat["thay_doi"][0]["moi"]["hieu_luc_den"] = "28/02/2027"
    assert _errs(cat)


def _with_next(cat, **over):
    cat["thay_doi"][0]["moi"]["hieu_luc_den"] = "2027-02-28"
    nxt = {"so_hieu": "41/2024/QH15", "dieu": 64, "khoan": "1", "hieu_luc_tu": "2027-03-01",
           "sua_boi": "L53", "tom_tat": "t", "trich": "t", "dau_hieu": ["x"], "nguon_kiem_chung": "u"}
    nxt.update(over)
    cat["thay_doi"][0]["phien_ban_ke_tiep"] = nxt


def test_phien_ban_ke_tiep_valid(cat):
    _with_next(cat)
    assert check_catalog(cat) == []


@pytest.mark.parametrize("over", [
    {"hieu_luc_tu": "2027-03-02"}, {"so_hieu": None}, {"dieu": None}, {"sua_boi": None},
    {"dau_hieu": []}, {"dau_hieu": None}, {"hieu_luc_tu": None},
])
def test_phien_ban_ke_tiep_invalid(cat, over):
    _with_next(cat, **over)
    assert _errs(cat)


def test_phien_ban_ke_tiep_requires_moi_hieu_luc_den(cat):
    _with_next(cat)
    del cat["thay_doi"][0]["moi"]["hieu_luc_den"]
    assert _errs(cat)


def test_sap_hieu_luc(cat):
    row = cat["thay_doi"][0]
    row["moi"]["hieu_luc_tu"], row["cu"]["hieu_luc_den"] = "2027-03-01", "2027-02-28"
    row["sap_hieu_luc"] = True
    assert check_catalog(cat) == []
    row["sap_hieu_luc"] = "true"
    assert _errs(cat)
    row["sap_hieu_luc"] = True
    row["moi"]["hieu_luc_tu"], row["cu"]["hieu_luc_den"] = "2025-07-01", "2025-06-30"
    assert _errs(cat)


def test_sap_hieu_luc_bai_bo_uses_cu_end_plus_one(cat):
    row = cat["thay_doi"][1]
    row["nguoi_duyet"] = "K"
    row["sap_hieu_luc"] = True
    row["cu"]["hieu_luc_den"] = "2026-12-13"
    assert _errs(cat, "TD-C02")
    row["cu"]["hieu_luc_den"] = "2027-02-28"
    assert _errs(cat, "TD-C02") == []


def test_quy_tac_rieng(cat):
    cat["thay_doi"][0]["quy_tac_rieng"] = "cham theo Dieu 141"
    assert check_catalog(cat) == []
    for bad in ("  ", 3, None):
        cat["thay_doi"][0]["quy_tac_rieng"] = bad
        assert _errs(cat), bad


def test_ma_must_not_be_in_dong_bi_loai(cat):
    cat["dong_bi_loai"] = [{"ma": "TD-X", "ly_do_loai": "r"}]
    assert check_catalog(cat) == []
    cat["dong_bi_loai"].append({"ma": "TD-C01", "ly_do_loai": "r"})
    assert _errs(cat)


def test_load_catalog_keeps_dong_bi_loai_out_of_thay_doi(cat, tmp_path):
    cat["dong_bi_loai"] = [{"ma": "TD-X", "nguoi_duyet": "K", "ly_do_loai": "r"}]
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cat, ensure_ascii=False), encoding="utf-8")
    loaded = load_catalog(p)
    assert "TD-X" not in [r["ma"] for r in loaded["thay_doi"]]


def test_period_key_ke_tiep_synthetic(cat):
    _with_next(cat)
    assert period_key(cat, "TD-C01", "2027-02-28") == "moi"
    assert period_key(cat, "TD-C01", "2027-03-01") == "ke_tiep"


def test_period_key_hieu_luc_den_without_next_stays_moi(cat):
    cat["thay_doi"][0]["moi"]["hieu_luc_den"] = "2027-02-28"
    assert period_key(cat, "TD-C01", "2030-01-01") == "moi"


def test_real_catalog_has_no_errors():
    assert check_catalog(json.loads(REAL.read_text(encoding="utf-8"))) == []


def test_real_bhxh03_period_key():
    cat = load_catalog(REAL)
    assert period_key(cat, "BHXH-03", "2025-06-30") == "cu"
    assert period_key(cat, "BHXH-03", "2026-12-14") == "moi"
    assert period_key(cat, "BHXH-03", "2027-03-01") == "ke_tiep"


def test_real_bhyt08_secondary_article_in_force():
    cat = load_catalog(REAL)
    assert in_force(cat, "25/2008/QH12", 28, "2024-06-01") is True


def test_main_reports_dong_bi_loai(capsys):
    assert main([str(REAL)]) == 0
    assert "dòng bị loại (dong_bi_loai) — không dùng." in capsys.readouterr().out
