from app.serving import refusal_check as rc

R = rc.REFUSAL


def _fake(prob):
    calls = []

    def entails(premises, hyp):
        calls.append((premises, hyp))
        return prob
    return entails, calls


def test_tu_choi_mau_thuan_voi_phan_da_tra_loi_bi_bo():
    ans = f"Được nghỉ khám thai 05 lần, mỗi lần không quá 02 ngày [1].\n\n{R} về thời gian nghỉ mỗi lần khám thai."
    entails, calls = _fake(0.9)
    assert rc.drop_answered_refusals(ans, entails, 0.5) == "Được nghỉ khám thai 05 lần, mỗi lần không quá 02 ngày [1]."
    premises, hyp = calls[0]
    assert hyp == "Có quy định về thời gian nghỉ mỗi lần khám thai."
    assert premises == ["Được nghỉ khám thai 05 lần, mỗi lần không quá 02 ngày."]


def test_y_thieu_that_su_duoc_giu():
    ans = f"1. Mức hưởng 75% lương [1].\n2. {R} về việc rút tiền ký quỹ khi doanh nghiệp giải thể."
    entails, _ = _fake(0.1)
    assert rc.drop_answered_refusals(ans, entails, 0.5) == ans


def test_tu_choi_toan_phan_khong_goi_nli():
    entails, calls = _fake(0.99)
    ans = f"{R} về mức phạt."
    assert rc.drop_answered_refusals(ans, entails, 0.5) == ans and calls == []


def test_N_dinh_truoc_cau_tu_choi_bi_bo_cung():
    ans = f"Doanh nghiệp phải hoàn trả tiền ký quỹ cho người lao động [2].\n[3] {R} về việc rút tiền ký quỹ."
    entails, _ = _fake(0.8)
    assert rc.drop_answered_refusals(ans, entails, 0.5) == "Doanh nghiệp phải hoàn trả tiền ký quỹ cho người lao động [2]."


def test_tu_choi_tron_khong_phai_viec_cua_nli():
    entails, calls = _fake(0.99)
    ans = f"Được hưởng 75% [1].\n{R}"
    assert rc.drop_answered_refusals(ans, entails, 0.5) == ans and calls == []
