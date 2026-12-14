import pytest

from scripts.split_temporal_eval import dedupe, split, validate_item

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
    }],
}
OLD = {"so_hieu": "58/2014/QH13", "dieu": 54}
NEW = {"so_hieu": "41/2024/QH15", "dieu": 64}


def item(**kw):
    base = {"id": "TD001", "nguon": "soan", "ma_thay_doi": "TD-01", "nhom": "B", "co_F": False,
            "cau_hoi": "bố em nghỉ hưu hồi tháng 3 năm 2025 thì lãnh được không ạ", "loai_moc": "ro_rang",
            "ngay_ap_dung_dung": "2025-03-15", "gold_dieu": [OLD]}
    return {**base, **kw}


def test_valid_item():
    assert validate_item(item(), CATALOG) == []


def test_leaked_phrase_dropped():
    assert validate_item(item(cau_hoi="Tôi muốn biết phải đóng đủ 20 năm hay không"), CATALOG)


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


GROUPS = {"A": "khong_neu", "B": "ro_rang", "C": "nhieu_moc", "D": "chi_nam", "E": "ngoai_vung"}


def pool():
    out = []
    for g in GROUPS:
        for src in ("soan", "that"):
            for k in range(30):
                out.append(item(id=f"{g}{src}{k}", nguon=src, nhom=g, co_F=k % 3 == 0, cau_hoi=f"{g}{src}{k}"))
    return out


def test_split_allocation_and_seed_stable():
    dev, test = split(pool())
    assert len(dev) == 50 and len(test) == 300 - 50
    assert sum(i["nguon"] == "soan" for i in dev) == 35
    counts = {g: sum(i["nhom"] == g for i in dev) for g in GROUPS}
    assert counts == {"A": 10, "B": 15, "C": 11, "D": 9, "E": 5}
    assert sum(i["co_F"] for i in dev) >= 10
    assert {i["id"] for i in dev}.isdisjoint(i["id"] for i in test)
    assert split(pool())[0] == dev
    assert split(pool(), seed=1)[0] != dev


def test_split_fixes_co_f_shortage_and_raises_on_short_stratum():
    items = [{**i, "co_F": i["nhom"] == "B" and int(i["id"].lstrip("Bsoanth")) % 2 == 0} for i in pool()]
    assert sum(i["co_F"] for i in split(items)[0]) >= 10
    short = [i for i in pool() if i["id"] not in {f"Cthat{k}" for k in range(2, 30)}]
    with pytest.raises(ValueError, match="nhóm C.*that"):
        split(short)
    with pytest.raises(ValueError, match="co_F"):
        split([{**i, "co_F": False} for i in pool()])
