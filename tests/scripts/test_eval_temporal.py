import pytest

from scripts.eval_temporal import aggregate, score

CAT = {
    "hom_nay": "2026-12-14",
    "hieu_luc_van_ban": [
        {"so_hieu": "58/2014/QH13", "hieu_luc_tu": "2016-01-01", "hieu_luc_den": "2025-06-30"},
        {"so_hieu": "41/2024/QH15", "hieu_luc_tu": "2025-07-01", "hieu_luc_den": None},
    ],
    "thay_doi": [{
        "ma": "TD-01", "loai": "thay_toan_bo",
        "cu": {"so_hieu": "58/2014/QH13", "dieu": 54, "hieu_luc_den": "2025-06-30"},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 64, "hieu_luc_tu": "2025-07-01"},
    }],
}
NEW, OLD = "41-2024-qh15_dieu-64", "58-2014-qh13_dieu-54"


def item(**kw):
    base = {"id": "Q1", "nguon": "soan", "ma_thay_doi": "TD-01", "nhom": "B", "co_F": False,
            "ngay_ap_dung_dung": "2026-01-10", "gold_dieu": [{"so_hieu": "41/2024/QH15", "dieu": 64}],
            "dau_hieu_dung": ["15 năm"], "dau_hieu_sai": ["20 năm"], "ky_vong": {}}
    return {**base, **kw}


def resp(cited, answer="Cần 15 năm.", ngay="2026-01-10", **kw):
    return {"answer": answer, "cited_article_ids": cited, "ngay_ap_dung": ngay,
            "temporal_warnings": [], "canh_bao_chuyen_tiep": [], **kw}


def test_correct_citation():
    r = score(item(), resp([NEW + "@20250701"]), CAT)
    assert (r["n_trich_dan"], r["sai"], r["sc002"], r["gold_hit"], r["gold_total"]) == (1, 0, True, 1, 1)


def test_expired_document_is_wrong():
    r = score(item(), resp([OLD]), CAT)
    assert r["sai"] >= 1 and r["gold_hit"] == 0


def test_right_article_but_wrong_marker():
    r = score(item(), resp([NEW], answer="Cần 20 năm."), CAT)
    assert r["sai"] == 1


def test_different_period_fails_sc002():
    assert score(item(), resp([NEW], ngay="2025-01-01"), CAT)["sc002"] is False


def test_group_a_missing_transition_warning():
    r = score(item(nhom="A", ky_vong={"canh_bao_chuyen_tiep": True}), resp([NEW]), CAT)
    assert r["canh_bao_ok"] is False
    r = score(item(nhom="A", ky_vong={"canh_bao_chuyen_tiep": True}),
              resp([NEW], canh_bao_chuyen_tiep=["lưu ý"]), CAT)
    assert r["canh_bao_ok"] is True


def test_group_e_refusal():
    msg = "Hệ thống chỉ có dữ liệu pháp luật từ ngày 01/01/2016."
    r = score(item(nhom="E", ngay_ap_dung_dung="2010-01-01", gold_dieu=[]), resp([], answer=msg), CAT)
    assert r["canh_bao_ok"] is True and r["sai"] == 0


def test_year_date_any_day_in_force():
    r = score(item(ngay_ap_dung_dung="2025", nhom="D"), resp([OLD, NEW]), CAT)
    assert r["sai"] == 0 and r["sc002"] is None


def test_aggregate_flags_inflated_score():
    def row(src, ok):
        return {"nguon": src, "nhom": "B", "n_trich_dan": 1, "sai": 0, "sc002": ok,
                "gold_hit": int(ok), "gold_total": 1, "canh_bao_ok": None}
    soan = [row("soan", True)] * 25
    that = [row("that", True)] * 22 + [row("that", False)] * 3  # 88% vs 100%
    out = aggregate(soan + that)
    assert out["nghi_diem_ao"] is True and out["that"]["sc002"] == pytest.approx(88.0)
    assert out["tong"]["sc001_cap_tren"] == pytest.approx(3 / 50)
    assert aggregate(soan)["nghi_diem_ao"] is False


def test_slug_matches_norm_so_hieu_on_real_doc_ids():
    from scripts.check_change_catalog import norm_so_hieu
    for so_hieu, slug in [("41/2024/QH15", "41-2024-qh15"), ("12/2022/NĐ-CP", "12-2022-nd-cp"),
                          ("10/2020/TT-BLĐTBXH", "10-2020-tt-bldtbxh")]:
        assert norm_so_hieu(so_hieu) == slug


def test_test_set_refuses_on_sha_mismatch(tmp_path):
    from scripts.eval_temporal import load_items
    (tmp_path / "temporal_test.json").write_text("[]", encoding="utf-8")
    with pytest.raises(SystemExit):
        load_items("test", tmp_path)  # thieu .sha256
    (tmp_path / "temporal_test.sha256").write_text("0" * 64)
    with pytest.raises(SystemExit):
        load_items("test", tmp_path)
    import hashlib
    (tmp_path / "temporal_test.sha256").write_text(hashlib.sha256(b"[]").hexdigest())
    assert load_items("test", tmp_path) == []
