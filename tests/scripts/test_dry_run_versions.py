from types import SimpleNamespace as NS

from scripts.dry_run_versions import report_from


def _v(article_id, tu, den):
    return NS(article_id=article_id, tu=tu, den=den)


def test_report_groups_versions_and_runs_sc010():
    result = NS(
        versions=[_v("41-2024-qh15_dieu-53", 20250701, 20260701), _v("41-2024-qh15_dieu-53", 20260701, 99991231)],
        errors=[], unparsed=[], suspect_amending=["x_dieu-1"], skipped_targets=[])
    catalog = {"hieu_luc_van_ban": [], "thay_doi": [{
        "ma": "T-1", "loai": "sua_khoan",
        "cu": {"so_hieu": "41/2024/QH15", "dieu": 53, "khoan": "2", "hieu_luc_den": "2026-06-30"},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 53, "khoan": "2", "hieu_luc_tu": "2026-07-01"}}]}
    rep = report_from(result, catalog)
    assert rep["versions"] == 2 and rep["suspect_amending"] == ["x_dieu-1"] and rep["sc010"] == []
    catalog["thay_doi"][0]["moi"]["hieu_luc_tu"] = "2026-08-01"
    assert len(report_from(result, catalog)["sc010"]) == 1
