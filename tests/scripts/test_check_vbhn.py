from scripts.check_vbhn import compare


def test_compare_ratio_after_normalisation():
    current = {"1": "Điều 1. A\n1. “Nội  dung”", "2": "Điều 2. B", "3": "Điều 3. C khác"}
    vbhn = {"1": 'Điều 1. A\n1. "Nội dung"', "2": "Điều 2. B\nĐiều khoản được sửa đổi, bổ sung", "3": "Điều 3. C"}
    r = compare(current, vbhn)
    assert r["khop"] == 2 and r["lech"] == ["3"] and r["ti_le"] == 2 / 3
