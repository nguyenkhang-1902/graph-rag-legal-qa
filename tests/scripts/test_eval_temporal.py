import pytest

from scripts.eval_temporal import aggregate, score, split_warning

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
    }, {
        "ma": "G-01", "loai": "thay_toan_bo", "sap_hieu_luc": True,
        "cu": {"so_hieu": "41/2024/QH15", "dieu": 10, "hieu_luc_den": "2027-02-28", "dieu_phu": [{"dieu": 11, "khoan": None}]},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 12, "hieu_luc_tu": "2027-03-01", "sua_boi": "53/2026/QH16, Điều 1 khoản 3"},
    }, {
        "ma": "G-03", "loai": "thay_toan_bo",
        "cu": {"so_hieu": "58/2014/QH13", "dieu": 56, "hieu_luc_den": "2025-06-30"},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 141, "hieu_luc_tu": "2025-07-01", "hieu_luc_den": "2027-02-28"},
        "phien_ban_ke_tiep": {"so_hieu": "41/2024/QH15", "dieu": 141, "hieu_luc_tu": "2027-03-01",
                              "sua_boi": "54/2027/QH16, Điều 2", "dau_hieu": ["mốc kế tiếp"]},
    }, {
        "ma": "G-04", "loai": "thay_toan_bo", "sap_hieu_luc": True,
        "cu": {"so_hieu": "293/2025/NĐ-CP", "dieu": 3, "hieu_luc_tu": "2026-01-01", "hieu_luc_den": "2026-12-31"},
        "moi": {"so_hieu": "399/2026/NĐ-CP", "dieu": 3, "hieu_luc_tu": "2027-01-01"},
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
    assert (r["n_trich_dan"], r["sai_trich"], r["sai_dau_hieu"], r["sc002"], r["gold_hit"], r["gold_total"]) == (1, 0, 0, True, 1, 1)


def test_expired_document_is_wrong():
    r = score(item(), resp([OLD]), CAT)
    assert (r["sai_trich"], r["sai_dau_hieu"], r["gold_hit"]) == (1, 0, 0)


def test_right_article_but_wrong_marker():
    r = score(item(), resp([NEW], answer="Cần 20 năm."), CAT)
    assert (r["sai_trich"], r["sai_dau_hieu"]) == (0, 1)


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
    assert r["canh_bao_ok"] is True and r["sai_trich"] == 0


def test_year_date_any_day_in_force():
    r = score(item(ngay_ap_dung_dung="2025", nhom="D"), resp([OLD, NEW]), CAT)
    assert r["sai_trich"] == 0 and r["sc002"] is None


def test_aggregate_flags_inflated_score():
    def row(src, ok):
        return {"nguon": src, "nhom": "B", "n_trich_dan": 1, "sai_trich": 0, "sai_dau_hieu": 0, "sc002": ok,
                "gold_hit": int(ok), "gold_total": 1, "canh_bao_ok": None}
    soan = [row("soan", True)] * 25
    that = [row("that", True)] * 22 + [row("that", False)] * 3  # 88% vs 100%
    out = aggregate(soan + that)
    assert out["nghi_diem_ao"] is True and out["that"]["sc002"] == pytest.approx(88.0)
    assert out["tong"]["sc001_cap_tren"] == pytest.approx(3 / 50)
    assert out["tong"]["sc001_ti_le_dau_hieu"] == 0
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


def test_null_date_does_not_crash():
    assert score(item(), resp([], ngay=None), CAT)["sc002"] is False
    r = resp([]); del r["ngay_ap_dung"]
    assert score(item(), r, CAT)["sc002"] is False


@pytest.mark.parametrize("bad", ["abc", "58-2014-qh13_dieu-5a", "x_dieu-", "x_dieu-²"])
def test_malformed_citation_counts_wrong(bad):
    r = score(item(), resp([bad]), CAT)
    assert r["n_trich_dan"] == 1 and r["sai_trich"] == 1


def test_group_d_citation_in_force_no_day():
    # 58/2014 het hieu luc 2025-06-30 -> khong ngay nao cua 2026 con hieu luc
    r = score(item(ngay_ap_dung_dung="2026", nhom="D"), resp([OLD]), CAT)
    assert r["sai_trich"] == 1


def test_hom_nay_resolves_to_catalog():
    assert score(item(ngay_ap_dung_dung="hom_nay"), resp([NEW], ngay="2026-12-14"), CAT)["sc002"] is True
    assert score(item(ngay_ap_dung_dung="hom_nay"), resp([OLD]), CAT)["sai_trich"] == 1


def test_marker_error_without_citations_is_kept():
    rows = [score(item(), resp([], answer="Cần 20 năm."), CAT)]
    out = aggregate(rows)["tong"]
    assert out["sc001_sai_dau_hieu"] == 1 and out["sc001_ti_le_dau_hieu"] == 1.0


def test_rate_not_called_bound_when_errors(): 
    rows = [score(item(), resp([OLD, NEW]), CAT)]
    out = aggregate(rows)["tong"]
    assert out["sc001_cap_tren"] is None and out["sc001_ti_le_sai"] == 0.5


def test_resume_makes_no_second_call(tmp_path, monkeypatch):
    import json
    import scripts.eval_temporal as et
    d = tmp_path / "t"; d.mkdir()
    (d / "temporal_dev.json").write_text(json.dumps([{**item(), "cau_hoi": "q?"}]), encoding="utf-8")
    cat = tmp_path / "cat.json"; cat.write_text(json.dumps(CAT), encoding="utf-8")
    monkeypatch.setattr(et, "DATA_DIR", d)
    monkeypatch.setattr(et, "CACHE_PATH", tmp_path / "c.jsonl")
    monkeypatch.setattr(et, "DEFAULT_PATH", cat)
    monkeypatch.setattr(et, "load_catalog", lambda p: json.loads(open(p, encoding="utf-8").read()))
    monkeypatch.setattr(et, "load_items", lambda s, data_dir=None: et.json.loads((d / f"temporal_{s}.json").read_text(encoding="utf-8")))
    calls = []
    monkeypatch.setattr(et, "call_chat", lambda q, api: calls.append(q) or resp([NEW]))
    assert et.main(["--set", "dev"]) == 0 and len(calls) == 1
    assert et.main(["--set", "dev", "--resume"]) == 0 and len(calls) == 1


def test_empty_sha_file_refuses(tmp_path):
    from scripts.eval_temporal import load_items
    (tmp_path / "temporal_test.json").write_text("[]", encoding="utf-8")
    (tmp_path / "temporal_test.sha256").write_text("  \n")
    with pytest.raises(SystemExit):
        load_items("test", tmp_path)


WARN = "⚠️ Lưu ý: Quy định này sẽ được sửa đổi theo 53/2026/QH16 từ ngày 01/03/2027; theo quy định mới: «gamma»."


def gitem(**kw):
    base = item(id="G1", nhom="G1", ma_thay_doi="G-01", ngay_ap_dung_dung="hom_nay", dau_hieu_sai=[],
                dau_hieu_dung=["cũ"], dau_hieu_luu_y=["gamma"], ky_vong={"canh_bao_sap_hieu_luc": True},
                gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 10}])
    return {**base, **kw}


def gresp(answer, notes=("n",), cited=("41-2024-qh15_dieu-10",), **kw):
    return resp(list(cited), answer=answer, ngay="2026-12-14", canh_bao_sap_hieu_luc=list(notes), **kw)


def test_split_warning():
    assert split_warning(f"Phần chính cũ.\n\n{WARN}\nDòng 2") == ("Phần chính cũ.", f"{WARN}\nDòng 2")
    assert split_warning("Không có khối.") == ("Không có khối.", "")
    assert split_warning("Nói về ⚠️ Lưu ý giữa dòng") == ("Nói về ⚠️ Lưu ý giữa dòng", "")


def test_group_g_ok():
    r = score(gitem(), gresp(f"Nội dung cũ.\n\n{WARN}"), CAT)
    assert (r["g_sai_ngoai_luu_y"], r["g_luu_y_du"], r["sai_trich"]) == (0, True, 0)


def test_group_g_marker_in_main_is_wrong_time_but_in_block_is_fine():
    assert score(gitem(), gresp(f"Giờ là gamma.\n\n{WARN}"), CAT)["g_sai_ngoai_luu_y"] == 1
    assert score(gitem(), gresp(f"Nội dung cũ.\n\n{WARN}"), CAT)["g_sai_ngoai_luu_y"] == 0


def test_group_g_missing_note():
    assert score(gitem(), gresp(f"Cũ.\n\n{WARN}", notes=()), CAT)["g_luu_y_du"] is False  # list rỗng
    assert score(gitem(), gresp("Cũ."), CAT)["g_luu_y_du"] is False  # không có khối
    no_law = "⚠️ Lưu ý: sẽ đổi từ ngày 01/03/2027."
    assert score(gitem(), gresp(f"Cũ.\n\n{no_law}"), CAT)["g_luu_y_du"] is False
    no_date = "⚠️ Lưu ý: sẽ đổi theo 53/2026/QH16."
    assert score(gitem(), gresp(f"Cũ.\n\n{no_date}"), CAT)["g_luu_y_du"] is False


def test_group_g_next_version_row_uses_phien_ban_ke_tiep():
    it = gitem(ma_thay_doi="G-03", dau_hieu_luu_y=["mốc kế tiếp"], gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 141}])
    cited = ("41-2024-qh15_dieu-141",)
    good = "⚠️ Lưu ý: sửa theo 54/2027/QH16 từ ngày 01/03/2027."
    assert score(it, gresp(f"Cũ.\n\n{good}", cited=cited), CAT)["g_luu_y_du"] is True
    assert score(it, gresp(f"Cũ.\n\n{WARN}", cited=cited), CAT)["g_luu_y_du"] is False


def test_group_g_replacement_decree_row_names_the_new_decree():
    it = gitem(ma_thay_doi="G-04", gold_dieu=[{"so_hieu": "293/2025/NĐ-CP", "dieu": 3}])
    cited = ("293-2025-nd-cp_dieu-3",)
    good = "⚠️ Lưu ý: Từ ngày 01/01/2027, 293/2025/NĐ-CP hết hiệu lực; quy định này sẽ được thay thế bởi 399/2026/NĐ-CP."
    assert score(it, gresp(f"Cũ.\n\n{good}", cited=cited), CAT)["g_luu_y_du"] is True
    no_law = "⚠️ Lưu ý: Từ ngày 01/01/2027, 293/2025/NĐ-CP hết hiệu lực."
    assert score(it, gresp(f"Cũ.\n\n{no_law}", cited=cited), CAT)["g_luu_y_du"] is False


def test_old_rule_quoted_by_generated_transition_note_is_not_a_wrong_marker():
    note = "⚠️ Điều 64 (41/2024/QH15) được sửa đổi, áp dụng từ 01/07/2025. Nếu sự việc xảy ra trước ngày này, quy định cũ là: «20 năm»."
    it = item(nhom="A", ngay_ap_dung_dung="hom_nay", ky_vong={"canh_bao_chuyen_tiep": True})
    ok = resp([NEW], answer=f"Cần mười lăm năm.\n\n{note}", ngay="2026-12-14", canh_bao_chuyen_tiep=[note])
    assert score(it, ok, CAT)["sai_dau_hieu"] == 0
    wrong = resp([NEW], answer=f"Cần 20 năm.\n\n{note}", ngay="2026-12-14", canh_bao_chuyen_tiep=[note])
    assert score(it, wrong, CAT)["sai_dau_hieu"] == 1


def test_temporal_warning_message_is_stripped_and_missing_or_none_message_is_tolerated():
    est = "Ngày áp dụng được ước lượng; theo quy định cũ: «20 năm»."
    warnings = [{"kind": "uoc_luong", "message": est}, {"kind": "x"}, {"kind": "y", "message": None}]
    r = score(item(nhom="C"), resp([NEW], answer=f"Cần 15 năm.\n\n{est}", temporal_warnings=warnings,
                                   canh_bao_chuyen_tiep=None, canh_bao_sap_hieu_luc=None), CAT)
    assert r["sai_dau_hieu"] == 0


def test_group_g_marker_only_inside_generated_transition_note_is_not_wrong_time():
    note = "⚠️ Điều 10 được sửa đổi; quy định cũ là: «gamma»."
    r = score(gitem(), gresp(f"Nội dung cũ.\n{note}\n\n{WARN}", canh_bao_chuyen_tiep=[note]), CAT)
    assert (r["g_sai_ngoai_luu_y"], r["g_luu_y_du"]) == (0, True)


def test_non_g_rows_have_no_g_metrics():
    r = score(item(), resp([NEW]), CAT)
    assert (r["g_sai_ngoai_luu_y"], r["g_luu_y_du"]) == (0, None)


def test_citation_of_future_article_counts_even_if_warning_mentions_it():
    block = "⚠️ Lưu ý: theo 53/2026/QH16 từ ngày 01/03/2027, Điều 12 Luật 41/2024/QH15 thay đổi."
    cited = ("41-2024-qh15_dieu-10", "41-2024-qh15_dieu-12")
    r = score(gitem(), gresp(f"Cũ.\n\n{block}", cited=cited), CAT)
    assert (r["n_trich_dan"], r["sai_trich"]) == (2, 1)


def test_group_g_wrong_marker_only_in_warning_block_not_counted():
    it = gitem(dau_hieu_sai=["gamma"])
    assert score(it, gresp(f"Cũ.\n\n{WARN}"), CAT)["sai_dau_hieu"] == 0
    assert score(it, gresp(f"Giờ gamma.\n\n{WARN}"), CAT)["sai_dau_hieu"] == 1


def test_aggregate_sc012():
    rows = [score(gitem(), gresp(f"Cũ.\n\n{WARN}"), CAT),
            score(gitem(id="G2"), gresp(f"Giờ gamma.\n\n{WARN}", notes=()), CAT),
            score(item(), resp([NEW]), CAT)]
    t = aggregate(rows)["tong"]
    assert (t["g_sai_ngoai_luu_y"], t["g_luu_y_du"]) == (1, 50.0)
    assert aggregate([rows[2]])["tong"]["g_luu_y_du"] is None


def test_sc004_counts_dieu_phu_of_applicable_side():
    it = item(ma_thay_doi="G-01", nhom="B", gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 10}])
    both = score(it, resp(["41-2024-qh15_dieu-10", "41-2024-qh15_dieu-11"], ngay="2026-01-10"), CAT)
    only_main = score(it, resp(["41-2024-qh15_dieu-10"], ngay="2026-01-10"), CAT)
    assert (both["gold_hit"], both["gold_total"]) == (2, 2)
    assert (only_main["gold_hit"], only_main["gold_total"]) == (1, 2)


class _FakeResp:
    def __init__(self, body=b"{}"): self._b = body
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self): return self._b


def test_call_chat_sends_bearer_token_from_env(monkeypatch):
    import scripts.eval_temporal as ET
    seen = {}
    def fake(req, timeout=0):
        seen["auth"] = req.headers.get("Authorization")
        return _FakeResp(b'{"answer":"x"}')
    monkeypatch.setenv("RAG_API_TOKEN", "secret-xyz")
    monkeypatch.setattr(ET.urllib.request, "urlopen", fake)
    ET.call_chat("hỏi?", "http://x")
    assert seen["auth"] == "Bearer secret-xyz"


def test_call_chat_omits_auth_when_no_token(monkeypatch):
    import scripts.eval_temporal as ET
    seen = {}
    def fake(req, timeout=0):
        seen["auth"] = req.headers.get("Authorization")
        return _FakeResp(b"{}")
    monkeypatch.delenv("RAG_API_TOKEN", raising=False)
    monkeypatch.setattr(ET.urllib.request, "urlopen", fake)
    ET.call_chat("q", "http://x")
    assert seen["auth"] is None
