"""Tests cho SC-010: ranh gioi phien ban Dieu so voi danh muc da duyet."""
from scripts.check_catalog_vs_versions import compare

OPEN = 99991231


def _row(ma, loai, cu=None, moi=None):
    row = {"ma": ma, "loai": loai}
    if cu:
        row["cu"] = {"so_hieu": "58/2014/QH13", "dieu": cu[0], "hieu_luc_den": cu[1]}
    if moi:
        row["moi"] = {"so_hieu": "41/2024/QH15", "dieu": moi[0], "hieu_luc_tu": moi[1]}
    return row


def _v(tu, den):
    return {"tu": tu, "den": den}


def cat(*rows):
    return {"hieu_luc_van_ban": [], "thay_doi": list(rows)}


def test_three_rows_two_errors():
    catalog = cat(
        _row("TD-01", "thay_toan_bo", cu=(54, "2025-06-30"), moi=(64, "2025-07-01")),
        _row("TD-02", "thay_toan_bo", cu=(55, "2025-06-30"), moi=(65, "2025-07-01")),
        _row("TD-03", "thay_toan_bo", cu=(56, "2025-06-30"), moi=(66, "2025-07-01")),
    )
    versions = {
        "58-2014-qh13_dieu-54": [_v(20160101, 20250701)],
        "41-2024-qh15_dieu-64": [_v(20250701, OPEN)],
        "58-2014-qh13_dieu-55": [_v(20160101, 20250702)],  # lech ngay
        "41-2024-qh15_dieu-65": [_v(20250701, OPEN)],
        # Dieu 56 / 66 khong co trong kho
    }
    errors = compare(catalog, versions)
    assert len([e for e in errors if "TD-02" in e]) == 1
    assert len([e for e in errors if "TD-03" in e]) >= 1
    assert not any("TD-01" in e for e in errors)
    assert "20250701" in [e for e in errors if "TD-02" in e][0]


def test_three_rows_exactly_two_errors_when_one_side_missing():
    catalog = cat(
        _row("TD-01", "bai_bo", cu=(54, "2025-06-30")),
        _row("TD-02", "bai_bo", cu=(55, "2025-06-30")),
        _row("TD-03", "bai_bo", cu=(56, "2025-06-30")),
    )
    versions = {
        "58-2014-qh13_dieu-54": [_v(20160101, 20250701)],
        "58-2014-qh13_dieu-55": [_v(20160101, 20250702)],
    }
    assert len(compare(catalog, versions)) == 2


def test_inclusive_to_exclusive_across_year_end():
    catalog = cat(_row("TD-01", "bai_bo", cu=(54, "2024-12-31")))
    assert compare(catalog, {"58-2014-qh13_dieu-54": [_v(20200101, 20250101)]}) == []
    assert compare(catalog, {"58-2014-qh13_dieu-54": [_v(20200101, 20241231)]}) != []


def test_month_end_leap_day():
    catalog = cat(_row("TD-01", "bai_bo", cu=(54, "2024-02-28")))
    assert compare(catalog, {"58-2014-qh13_dieu-54": [_v(20200101, 20240229)]}) == []


def test_bo_sung_only_moi():
    catalog = cat(_row("TD-01", "bo_sung", moi=(64, "2025-07-01")))
    assert compare(catalog, {"41-2024-qh15_dieu-64": [_v(20250701, OPEN)]}) == []
    assert compare(catalog, {"41-2024-qh15_dieu-64": [_v(20250801, OPEN)]}) != []


def test_sua_khoan_same_article_boundary():
    row = _row("TD-01", "sua_khoan", cu=(10, "2025-06-30"), moi=(10, "2025-07-01"))
    row["moi"]["so_hieu"] = "58/2014/QH13"
    ok = {"58-2014-qh13_dieu-10": [_v(20160101, 20250701), _v(20250701, OPEN)]}
    assert compare(cat(row), ok) == []
    bad = {"58-2014-qh13_dieu-10": [_v(20160101, 20250701)]}
    assert len(compare(cat(row), bad)) == 1


def test_document_span():
    catalog = {"thay_doi": [], "hieu_luc_van_ban": [
        {"so_hieu": "58/2014/QH13", "hieu_luc_tu": "2016-01-01", "hieu_luc_den": "2025-06-30"},
        {"so_hieu": "41/2024/QH15", "hieu_luc_tu": "2025-07-01", "hieu_luc_den": None,
         "ngoai_le_dieu": [{"dieu": 141, "hieu_luc_tu": "2025-01-01"}]},
    ]}
    good = {
        "58-2014-qh13_dieu-1": [_v(20160101, 20250701)],
        "41-2024-qh15_dieu-1": [_v(20250701, OPEN)],
        "41-2024-qh15_dieu-141": [_v(20250101, OPEN)],
    }
    assert compare(catalog, good) == []
    bad = dict(good, **{"58-2014-qh13_dieu-1": [_v(20160101, 20250630)]})
    assert len(compare(catalog, bad)) == 1
    assert len(compare(catalog, {})) == 2  # ca hai van ban khong co phien ban


def test_bai_bo_extra_open_ended_version_fails():
    catalog = cat(_row("TD-01", "bai_bo", cu=(54, "2025-06-30")))
    v = {"58-2014-qh13_dieu-54": [_v(20160101, 20250701), _v(20250701, OPEN)]}
    assert len(compare(catalog, v)) == 1


def test_thay_toan_bo_extra_earlier_moi_version_fails():
    catalog = cat(_row("TD-01", "thay_toan_bo", cu=(54, "2025-06-30"), moi=(64, "2025-07-01")))
    v = {"58-2014-qh13_dieu-54": [_v(20160101, 20250701)],
         "41-2024-qh15_dieu-64": [_v(20200101, 20250701), _v(20250701, OPEN)]}
    assert len(compare(catalog, v)) == 1


def test_bo_sung_khoan_on_existing_article_uses_any_version():
    row = _row("TD-36", "bo_sung", moi=(154, "2026-01-01"))
    row["moi"]["khoan"] = "8a"
    v = {"41-2024-qh15_dieu-154": [_v(20210101, 20260101), _v(20260101, OPEN)]}
    assert compare(cat(row), v) == []


def test_missing_required_side_or_bad_loai():
    assert len(compare(cat(_row("TD-01", "thay_toan_bo", cu=(54, "2025-06-30"))), {})) >= 1
    assert len(compare(cat(_row("TD-02", "bai_bo")), {})) >= 1
    errs = compare(cat(_row("TD-03", "la_hoac")), {})
    assert len(errs) == 1 and "TD-03" in errs[0]
    v = {"58-2014-qh13_dieu-54": [_v(20160101, 20250701)]}
    errs = compare(cat(_row("TD-04", "thay_toan_bo", cu=(54, "2025-06-30"))), v)
    assert any("TD-04" in e and "moi" in e for e in errs)


def _tt(khoan):
    row = _row("TD-01", "thay_toan_bo", cu=(54, "2025-06-30"), moi=(64, "2025-07-01"))
    row["cu"]["khoan"] = khoan
    return row


_CONTINUING = {"58-2014-qh13_dieu-54": [_v(20160101, 20250701), _v(20250701, OPEN)],
               "41-2024-qh15_dieu-64": [_v(20250701, OPEN)]}


def test_thay_toan_bo_cu_with_khoan_allows_continuing_article():
    assert compare(cat(_tt("1")), _CONTINUING) == []


def test_thay_toan_bo_cu_without_khoan_requires_last_version_boundary():
    assert len(compare(cat(_tt("")), _CONTINUING)) == 1
