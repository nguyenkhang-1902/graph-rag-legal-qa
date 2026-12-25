import pytest

import json
import unicodedata
from collections import Counter

from scripts.check_change_catalog import DEFAULT_PATH, load_catalog
from scripts.split_temporal_eval import DEV_GROUP, DEV_THAT, dedupe, main, split, validate_item

CATALOG = {
    "hom_nay": "2026-12-14",
    "moc_du_lieu_som_nhat": "2016-01-01",
    "hieu_luc_van_ban": [
        {"so_hieu": "58/2014/QH13", "hieu_luc_tu": "2016-01-01", "hieu_luc_den": "2025-06-30"},
        {"so_hieu": "41/2024/QH15", "hieu_luc_tu": "2025-07-01", "hieu_luc_den": None},
    ],
    "thay_doi": [{
        "ma": "TD-01", "chu_de": "Số năm đóng BHXH tối thiểu", "loai": "thay_toan_bo",
        "cu": {"so_hieu": "58/2014/QH13", "dieu": 54, "hieu_luc_den": "2025-06-30"},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 64, "hieu_luc_tu": "2025-07-01"},
        "tom_tat_cu": "phải đóng đủ 20 năm trở lên mới được hưởng lương hưu",
        "tom_tat_moi": "chỉ cần đóng đủ 15 năm trở lên là được hưởng lương hưu",
    }, {
        "ma": "G-01", "chu_de": "Quy định sắp đổi một", "loai": "thay_toan_bo", "sap_hieu_luc": True,
        "cu": {"so_hieu": "41/2024/QH15", "dieu": 10, "hieu_luc_den": "2027-02-28", "dieu_phu": [{"dieu": 11, "khoan": None}]},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 12, "hieu_luc_tu": "2027-03-01", "sua_boi": "53/2026/QH16, Điều 1"},
        "tom_tat_cu": "nội dung cũ alpha beta", "tom_tat_moi": "nội dung mới gamma delta",
    }, {
        "ma": "G-02", "chu_de": "Điều bị bãi bỏ", "loai": "bai_bo", "sap_hieu_luc": True,
        "cu": {"so_hieu": "41/2024/QH15", "dieu": 20, "hieu_luc_den": "2027-02-28"},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 20, "hieu_luc_tu": "2027-03-01", "sua_boi": "53/2026/QH16, Điều 1"},
    }, {
        "ma": "G-03", "chu_de": "Có bản kế tiếp", "loai": "thay_toan_bo",
        "cu": {"so_hieu": "58/2014/QH13", "dieu": 56, "hieu_luc_den": "2025-06-30"},
        "moi": {"so_hieu": "41/2024/QH15", "dieu": 141, "hieu_luc_tu": "2025-07-01", "hieu_luc_den": "2027-02-28",
                "dieu_phu": [{"dieu": 142, "khoan": None}]},
        "phien_ban_ke_tiep": {"so_hieu": "41/2024/QH15", "dieu": 141, "hieu_luc_tu": "2027-03-01",
                              "sua_boi": "53/2026/QH16, Điều 1", "dau_hieu": ["mốc kế tiếp"]},
    }],
}
OLD = {"so_hieu": "58/2014/QH13", "dieu": 54}
NEW = {"so_hieu": "41/2024/QH15", "dieu": 64}


def item(**kw):
    base = {"id": "TD001", "nguon": "soan", "ma_thay_doi": "TD-01", "nhom": "B", "co_F": False,
            "cau_hoi": "bố em nghỉ hưu hồi tháng 3 năm 2025 thì lãnh được không ạ", "loai_moc": "ro_rang",
            "ngay_ap_dung_dung": "2025-03-15", "gold_dieu": [OLD]}
    out = {**base, **kw}
    if out["nguon"] == "that":
        out.setdefault("url_nguon", "https://example.org/hoi-dap")
    return out


def test_valid_item():
    assert validate_item(item(), CATALOG) == []


def test_leaked_phrase_dropped():
    assert validate_item(item(cau_hoi="Tôi muốn biết phải đóng đủ 20 năm trở lên không"), CATALOG)


def test_short_everyday_term_shared_with_catalog_is_allowed():
    assert validate_item(item(cau_hoi="mẹ em năm 2025 thì khi nào được hưởng lương hưu ạ"), CATALOG) == []


def test_group_d_rejects_change_on_new_year_day():
    row = {**CATALOG["thay_doi"][0], "cu": {**OLD, "hieu_luc_den": "2024-12-31"},
           "moi": {**NEW, "hieu_luc_tu": "2025-01-01"}}
    catalog = {**CATALOG, "thay_doi": [row]}
    d = item(nhom="D", loai_moc="chi_nam", ngay_ap_dung_dung="2025", gold_dieu=[])
    assert "nhom_d_dau_nam" in [e.split(":")[0] for e in validate_item(d, catalog)]


def test_wrong_period_gold_dropped():
    assert validate_item(item(gold_dieu=[NEW]), CATALOG)


def test_unknown_ma_and_group_mismatch():
    assert validate_item(item(ma_thay_doi="TD-99"), CATALOG)
    assert validate_item(item(loai_moc="chi_nam"), CATALOG)


def test_group_rules():
    a = item(nhom="A", loai_moc="khong_neu", ngay_ap_dung_dung="hom_nay", gold_dieu=[NEW])
    assert validate_item(a, CATALOG) == []  # 2025-07-01 nằm trong 24 tháng trước 2026-12-14
    assert validate_item({**a, "ma_thay_doi": "TD-01"}, {**CATALOG, "hom_nay": "2028-01-01"})
    d = item(nhom="D", loai_moc="chi_nam", ngay_ap_dung_dung="2025", gold_dieu=[OLD])
    assert validate_item(d, CATALOG) == []
    assert validate_item({**d, "ngay_ap_dung_dung": "2024"}, CATALOG)
    e = item(nhom="E", loai_moc="ngoai_vung", ma_thay_doi=None, ngay_ap_dung_dung="2010-05-15", gold_dieu=[])
    assert validate_item(e, CATALOG) == []
    assert validate_item({**e, "ngay_ap_dung_dung": "2020-05-15"}, CATALOG)


def test_dedupe_merges():
    items = [item(id="1"), item(id="2", cau_hoi="BỐ EM nghỉ hưu hồi tháng 3 năm 2025, thì lãnh được không ạ!"),
             item(id="3", cau_hoi="câu khác hẳn"), item(id="4", cau_hoi="một câu khác nữa", ngay_ap_dung_dung="2024-01-01")]
    assert [i["id"] for i in dedupe(items)] == ["1", "4"]  # 2 trùng câu, 3 trùng ma+nhom+ngày


GROUPS = {"A": "khong_neu", "B": "ro_rang", "C": "nhieu_moc", "D": "chi_nam", "E": "ngoai_vung",
          "G1": "sap_hieu_luc", "G2": "sap_hieu_luc"}


def pool():
    out = []
    for g in GROUPS:
        for src in ("soan", "that"):
            for k in range(30):
                out.append(item(id=f"{g}{src}{k}", nguon=src, nhom=g, co_F=k % 3 == 0, cau_hoi=f"{g}{src}{k}"))
    return out


def test_split_allocation_and_seed_stable():
    dev, test = split(pool())
    assert len(dev) == 55 and len(test) == 420 - 55
    assert sum(i["nguon"] == "soan" for i in dev) == 40
    counts = {g: sum(i["nhom"] == g for i in dev) for g in GROUPS}
    assert counts == {"A": 10, "B": 15, "C": 11, "D": 9, "E": 5, "G1": 3, "G2": 2}
    assert sum(i["co_F"] for i in dev) >= 10
    assert {i["id"] for i in dev}.isdisjoint(i["id"] for i in test)
    assert split(pool())[0] == dev
    assert split(pool(), seed=1)[0] != dev


def test_removing_an_item_changes_at_most_one_dev_slot():
    dev_ids = {i["id"] for i in split(pool())[0]}
    for gone in ("Bthat0", sorted(dev_ids)[0]):
        after = {i["id"] for i in split([i for i in pool() if i["id"] != gone])[0]}
        assert len(dev_ids - after - {gone}) == 0 and len(after - dev_ids) <= 1


def test_split_fixes_co_f_shortage_and_raises_on_short_stratum():
    items = [{**i, "co_F": i["nhom"] == "B" and int(i["id"].lstrip("Bsoanth")) % 2 == 0} for i in pool()]
    assert sum(i["co_F"] for i in split(items)[0]) >= 10
    short = [i for i in pool() if i["id"] not in {f"Cthat{k}" for k in range(2, 30)}]
    with pytest.raises(ValueError, match="nhóm C.*that"):
        split(short)
    with pytest.raises(ValueError, match="co_F"):
        split([{**i, "co_F": False} for i in pool()])


def codes(it):
    return [e.split(":")[0] for e in validate_item(it, CATALOG)]


def test_malformed_items_become_errors():
    for bad in (item(ngay_ap_dung_dung="15/03/2025"), item(cau_hoi=None), {k: v for k, v in item().items() if k != "co_F"},
                item(gold_dieu=[{"dieu": 54}]), item(ngay_ap_dung_dung=None)):
        assert codes(bad) == ["dinh_dang"]


def test_nfd_question_still_leaks():
    q = unicodedata.normalize("NFD", "Tôi muốn biết phải đóng đủ 20 năm trở lên không")
    assert "ro_tu_ngu" in codes(item(cau_hoi=q))


def test_gold_must_belong_to_row():
    other = {"so_hieu": "58/2014/QH13", "dieu": 99}
    assert "gold_ngoai_danh_muc" in codes(item(gold_dieu=[other]))


def test_duplicate_ids_raise():
    items = pool()
    items[1] = {**items[1], "id": items[0]["id"]}
    with pytest.raises(ValueError, match=items[0]["id"]):
        split(items)


def test_co_f_swap_keeps_strata():
    items = pool()
    for i in items:  # co_F chi o nhom B (k >= 20): bốc ngẫu nhiên không đủ 10 trong dev
        i["co_F"] = i["nhom"] == "B" and int(i["id"].lstrip("ABCDEsoanth")) >= 20
    dev, _ = split(items)
    assert sum(i["co_F"] for i in dev) >= 10
    c = Counter((i["nhom"], i["nguon"]) for i in dev)
    assert c == {(g, s): n for g, t in DEV_THAT.items() for s, n in (("that", t), ("soan", DEV_GROUP[g] - t)) if n}


def _write_inputs(tmp_path, soan, that):
    cat = {**CATALOG, "hieu_luc_van_ban": [{**d, "nguoi_duyet": "x"} for d in CATALOG["hieu_luc_van_ban"]],
           "thay_doi": [{**CATALOG["thay_doi"][0], "ma": f"TD-{k}", "nguoi_duyet": "x"} for k in range(60)]
           + [{**CATALOG["thay_doi"][1], "ma": f"G-{k}", "nguoi_duyet": "x"} for k in range(20)]}
    for name, data in (("cat", cat), ("soan", soan), ("that", that)):
        (tmp_path / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")
    return ["--soan", str(tmp_path / "soan.json"), "--that", str(tmp_path / "that.json"),
            "--catalog", str(tmp_path / "cat.json"), "--out-dir", str(tmp_path / "out")]


def _full_pool():
    items = []
    for g, loai in GROUPS.items():
        for src in ("soan", "that"):
            for k in range(10 if g[0] == "G" else 30):
                extra = {"ma_thay_doi": f"TD-{k + (30 if src == 'that' else 0)}"}
                if g[0] == "G":
                    extra = {"ma_thay_doi": f"G-{k + (10 if src == 'that' else 0)}", "ngay_ap_dung_dung": "hom_nay",
                             "gold_dieu": [{"so_hieu": "41/2024/QH15", "dieu": 10}], "dau_hieu_luu_y": ["x"],
                             "ky_vong": {"canh_bao_sap_hieu_luc": True}}
                if g == "A":
                    extra |= {"ngay_ap_dung_dung": "hom_nay", "gold_dieu": [NEW]}
                if g == "D":
                    extra |= {"ngay_ap_dung_dung": "2025"}
                if g == "E":
                    extra |= {"ma_thay_doi": None, "ngay_ap_dung_dung": "2010-05-15", "gold_dieu": []}
                items.append(item(id=f"{g}{src}{k}", nguon=src, nhom=g, loai_moc=loai, co_F=k % 3 == 0,
                                  cau_hoi=f"cau so {g} {src} {k}", **extra))
    return items


def test_main_groups_reasons_and_writes_files(tmp_path, capsys):
    items = _full_pool()
    items += [item(id=f"bad{k}", ma_thay_doi=f"X{k}", cau_hoi=f"cau loi {k}") for k in range(3)]
    items += [item(id="bad_gold", cau_hoi="mot cau rieng biet", ma_thay_doi="TD-5", gold_dieu=[NEW])]
    args = _write_inputs(tmp_path, [i for i in items if i["nguon"] == "soan"], [i for i in items if i["nguon"] == "that"])
    assert main(args) == 0
    text = capsys.readouterr().out
    assert "loại 3: ma_khong_co" in text and "loại 1: gold_sai_thoi_ky" in text
    out = tmp_path / "out"
    assert len(json.loads((out / "temporal_dev.json").read_text(encoding="utf-8"))) == 55
    assert len(json.loads((out / "temporal_test.json").read_text(encoding="utf-8"))) == 340 - 55


def gitem(**kw):
    base = item(id="G001", ma_thay_doi="G-01", nhom="G1", loai_moc="sap_hieu_luc", ngay_ap_dung_dung="hom_nay",
                cau_hoi="mẹ em hỏi chuyện này hiện nay ra sao ạ", gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 10}],
                dau_hieu_luu_y=["gamma"], ky_vong={"canh_bao_sap_hieu_luc": True})
    return {**base, **kw}


def test_group_g_valid_and_each_rule_fails():
    assert codes(gitem()) == []
    assert codes(gitem(nhom="G2")) == []
    assert codes(gitem(ma_thay_doi="TD-01")) != []  # dòng không sắp hiệu lực
    assert codes(gitem(ngay_ap_dung_dung="2027-05-01")) != []
    assert codes(gitem(gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 12}])) != []  # phía mới
    assert codes(gitem(ky_vong={"canh_bao_sap_hieu_luc": False})) != []
    assert codes(gitem(dau_hieu_luu_y=[])) != []
    assert codes(gitem(nhom="A", loai_moc="sap_hieu_luc")) != []  # nhóm không khớp loai_moc


def test_group_g_dieu_phu_and_bai_bo_exemption():
    assert codes(gitem(gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 11}])) == []  # dieu_phu phía cu
    bb = gitem(ma_thay_doi="G-02", gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 20}], dau_hieu_luu_y=[])
    assert codes(bb) == []
    assert codes({**bb, "ma_thay_doi": "G-01", "gold_dieu": gitem()["gold_dieu"]}) != []


def test_group_g_next_version_row_uses_moi_side():
    ok = gitem(ma_thay_doi="G-03", gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 141}], dau_hieu_luu_y=["mốc kế tiếp"])
    assert codes(ok) == []
    assert codes({**ok, "gold_dieu": [{"so_hieu": "41/2024/QH15", "dieu": 142}]}) == []  # dieu_phu của moi
    assert codes({**ok, "gold_dieu": [{"so_hieu": "58/2014/QH13", "dieu": 56}]}) != []  # phía cu


def test_groups_a_to_e_reject_sap_hieu_luc_row_and_accept_dieu_phu():
    assert "nhom_sap_hieu_luc" in codes(item(ma_thay_doi="G-01", gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 10}]))
    ok = item(ma_thay_doi="G-03", ngay_ap_dung_dung="hom_nay", gold_dieu=[{"so_hieu": "41/2024/QH15", "dieu": 142}])
    assert codes(ok) == []


def test_real_catalog_bhxh03_group_g_item():
    catalog = load_catalog(DEFAULT_PATH)
    row = next(r for r in catalog["thay_doi"] if r["ma"] == "BHXH-03")
    g = gitem(ma_thay_doi="BHXH-03", gold_dieu=[{"so_hieu": row["moi"]["so_hieu"], "dieu": row["moi"]["dieu"]}],
              dau_hieu_luu_y=row["phien_ban_ke_tiep"]["dau_hieu"], cau_hoi="bác em lương hưu thấp thì nhận bao nhiêu")
    assert validate_item(g, catalog) == []


def test_real_question_is_not_checked_for_catalog_leakage():
    q = "Tôi muốn biết phải đóng đủ 20 năm trở lên không"
    assert validate_item(item(nguon="that", url_nguon="https://x", cau_hoi=q), CATALOG) == []


def test_dedupe_key_does_not_collapse_real_into_authored():
    soan = item(id="TD001")
    that = item(id="TT001", nguon="that", cau_hoi="hồi tháng 3 năm 2025 bố em nghỉ hưu có lãnh không")
    assert [i["id"] for i in dedupe([soan, that])] == ["TD001", "TT001"]


def test_co_f_top_up_stays_stable_when_an_item_drops():
    scarce = [{**i, "co_F": i["co_F"] and i["nhom"] in ("B", "C") and i["nguon"] == "soan"} for i in pool()]
    dev_ids = {i["id"] for i in split(scarce)[0]}
    for gone in [i["id"] for i in scarce if i["id"] not in dev_ids][:40]:
        after = {i["id"] for i in split([i for i in scarce if i["id"] != gone])[0]}
        assert len(after - dev_ids) <= 1, gone


def test_nguon_must_be_known_and_real_needs_url():
    assert "dinh_dang" in codes(item(nguon="thật"))
    assert "dinh_dang" in codes(item(nguon="that", url_nguon=""))
