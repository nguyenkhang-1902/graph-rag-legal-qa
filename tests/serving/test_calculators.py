from unittest.mock import MagicMock

import pytest

from app import config
from app.serving import calculators as calc


@pytest.mark.parametrize("income, dependents, expected_tax", [
    (20_000_000, 0, 120_000),        # 20 - 2,1 BH - 15,5 = 2,4tr x 5%
    (35_000_000, 2, 171_250),        # 35 - 3,675 - 15,5 - 12,4 = 3,425tr
    (15_500_000, 0, 0),              # duoi muc giam tru
    (100_000_000, 0, 12_700_000),    # taxable 74tr: 0,5 + 2 + 6 + 4,2
    (200_000_000, 0, 42_725_000),    # taxable 163,5tr cham bac 35%
    (28_491_620, 0, 500_000),        # taxable dung 10tr: chi bac 5%
    (50_837_989, 0, 2_500_000),      # taxable dung 30tr: 0,5 + 2tr
    (84_357_541, 0, 8_500_000),      # taxable dung 60tr: 0,5 + 2 + 6tr
    (129_050_279, 0, 20_500_000),    # taxable dung 100tr: 8,5 + 12tr
    (10_000_000, 3, 0),              # giam tru phu thuoc vuot thu nhap -> taxable 0, khong am
])
def test_personal_income_tax(income, dependents, expected_tax):
    text = calc.personal_income_tax(income, dependents).text
    if expected_tax:
        assert f"KẾT LUẬN: Phải nộp thuế TNCN {calc._vnd(expected_tax)}/tháng" in text
    else:
        assert "KHÔNG phải nộp thuế" in text


def test_tax_cites_law_articles():
    assert "109-2025-qh15_dieu-9" in calc.personal_income_tax(20_000_000).source_article_ids


@pytest.mark.parametrize("gender, year, month, expected", [
    ("nu", 1966, 1, (2021, 5, 664)),    # 55t4th - dong dau lo trinh
    ("nam", 1961, 1, (2021, 4, 723)),   # 60t3th
    ("nu", 1975, 1, (2034, 9, 716)),    # 59t8th
    ("nu", 1975, 5, (2035, 5, 720)),    # cham tran 60 tuoi
    ("nam", 1966, 8, (2028, 8, 744)),   # cham tran 62 tuoi
    ("nam", 1960, 6, (2020, 6, 720)),   # truoc lo trinh: 60 tuoi
    ("nu", 1980, 1, (2040, 1, 720)),    # sau 2035 giu tran 60 tuoi
    ("nam", 1970, 3, (2032, 3, 744)),   # sau 2028 giu tran 62 tuoi
])
def test_retirement_date(gender, year, month, expected):
    assert calc.retirement_date(gender, year, month) == expected


def test_retirement_without_month_gives_range():
    text = calc.retirement_age("nu", 1975).text
    assert "từ 59 tuổi 8 tháng đến 60 tuổi" in text
    assert "sinh tháng 1/1975: tuổi nghỉ hưu 59 tuổi 8 tháng, đủ tuổi nghỉ hưu vào tháng 9/2034" in text
    assert "sinh tháng 12/1975: tuổi nghỉ hưu 60 tuổi, đủ tuổi nghỉ hưu vào tháng 12/2035" in text


def test_tax_lists_every_intermediate_number():
    text = calc.personal_income_tax(35_000_000, 2).text
    for n in (2_800_000, 525_000, 350_000, 3_675_000, 12_400_000, 27_900_000, 3_425_000, 171_250):
        assert calc._vnd(n) in text


@pytest.mark.parametrize("name, args", [
    ("tinh_tuoi_nghi_huu", {"gioi_tinh": "nu"}),                  # thieu nam sinh
    ("tinh_tuoi_nghi_huu", {"gioi_tinh": "x", "nam_sinh": 1975}),
    ("tinh_tuoi_nghi_huu", {"gioi_tinh": "nam", "nam_sinh": 1975, "thang_sinh": 13}),
    ("tinh_thue_tncn", {"thu_nhap_trieu": -5}),
    ("tinh_thue_tncn", {"thu_nhap_trieu": "abc"}),
    ("ham_la", {}),
])
def test_dispatch_rejects_bad_args(name, args):
    assert calc._dispatch(name, args, "sinh năm 1975") is None


def test_dispatch_accepts_accented_gender():
    assert calc._dispatch("tinh_tuoi_nghi_huu", {"gioi_tinh": "nữ", "nam_sinh": 1975}, "mẹ sinh năm 1975") is not None


def _router_reply(monkeypatch, message):
    post = MagicMock()
    post.return_value.json.return_value = {"choices": [{"message": message}]}
    monkeypatch.setattr(calc.httpx, "post", post)
    monkeypatch.setattr(config, "CALC_TOOLS_ENABLED", True)
    return post


def test_route_calls_tool(monkeypatch):
    _router_reply(monkeypatch, {"tool_calls": [{"function": {
        "name": "tinh_thue_tncn", "arguments": '{"thu_nhap_trieu": 20}'}}]})
    result = calc.route_calculation("lương 20 triệu có phải đóng thuế không")
    assert "120.000 đồng" in result.text


def test_route_skips_llm_without_gate_keyword(monkeypatch):
    post = _router_reply(monkeypatch, {})
    assert calc.route_calculation("nghỉ không phép là sao") is None
    post.assert_not_called()


def test_route_no_tool_call_returns_none(monkeypatch):
    _router_reply(monkeypatch, {"content": "KHONG"})
    assert calc.route_calculation("tuổi nghỉ hưu quy định thế nào") is None


def _timeout(post):
    post.side_effect = TimeoutError("qua gio")


def _http_500(post):
    post.return_value.raise_for_status.side_effect = RuntimeError("500")


def _broken_json(post):
    post.return_value.json.return_value = {"choices": [{"message": {"tool_calls": [
        {"function": {"name": "tinh_thue_tncn", "arguments": "{hong"}}]}}]}


def _no_choices(post):
    post.return_value.json.return_value = {"error": "model not found"}


@pytest.mark.parametrize("break_router", [_timeout, _http_500, _broken_json, _no_choices])
def test_route_failure_is_reported_and_logged(monkeypatch, caplog, break_router):
    """Loi that (2026-12-28): router hong -> None khong log, LLM am tham tu tinh."""
    break_router(_router_reply(monkeypatch, {}))
    monkeypatch.setattr(config, "CALC_ROUTER_API_KEY", "khoa-gia-de-test")
    with pytest.raises(calc.CalcUnavailable):
        calc.route_calculation("lương bí mật 77 triệu đóng thuế bao nhiêu")
    assert [r.levelname for r in caplog.records] == ["WARNING"]
    assert "khoa-gia-de-test" not in caplog.text and "77 triệu" not in caplog.text


def test_route_accepts_dict_arguments(monkeypatch):
    _router_reply(monkeypatch, {"tool_calls": [{"function": {
        "name": "tinh_thue_tncn", "arguments": {"thu_nhap_trieu": 20}}}]})
    assert "120.000 đồng" in calc.route_calculation("lương 20 triệu đóng thuế bao nhiêu").text


def test_dispatch_rejects_birth_year_not_in_question():
    # LLM suy nam sinh tu "62 tuoi" -> khong duoc keo sang bo tinh tuoi huu
    q = "Bố tôi năm nay 62 tuổi, đóng BHXH 16 năm thì lương hưu bao nhiêu"
    assert calc._dispatch("tinh_tuoi_nghi_huu", {"gioi_tinh": "nam", "nam_sinh": 1964}, q) is None


def test_dispatch_annual_income_divided_by_12():
    r = calc._dispatch("tinh_thue_tncn", {"thu_nhap_trieu": 240, "ky": "nam"}, "thu nhập năm 240 triệu")
    assert "Thu nhập tháng: 20.000.000 đồng" in r.text


def test_tax_warns_above_insurance_cap():
    text = calc.personal_income_tax(100_000_000).text
    assert "ƯỚC TÍNH" in text and "CẢNH BÁO" in text
    assert "CẢNH BÁO" not in calc.personal_income_tax(20_000_000).text
