# -*- coding: utf-8 -*-
from app.retrieval.lay_terms import expand_lay_terms


def test_nghi_khong_phep_ra_tu_y_bo_viec():
    out = expand_lay_terms("nghỉ không phép là sao ?")
    assert out.startswith("nghỉ không phép là sao ?")
    assert "tự ý bỏ việc" in out and "sa thải" in out
    assert "nghỉ hằng năm" not in out  # "nghỉ không phép" KHONG duoc khop nham "nghỉ phép"


def test_go_khong_dau_van_khop():
    assert "chế độ ốm đau" in expand_lay_terms("nop giay kham benh vien duoc bao nhieu %")


def test_khong_khop_tu_giua_chu():
    # "đẻ" khong duoc khop ben trong tu khac ("để")
    assert expand_lay_terms("đưa giấy cho cty để làm gì") == "đưa giấy cho cty để làm gì"


def test_cau_go_lan_co_dau_khong_dau_van_khop():
    assert "tự ý bỏ việc" in expand_lay_terms("Công ty hỏi nghi khong phep thi sao")


def test_cong_ty_bi_phat_khong_keo_ve_cam_phat_nguoi_lao_dong():
    out = expand_lay_terms("công ty không đóng BHXH bị phạt tiền bao nhiêu")
    assert "phạt tiền, cắt lương" not in out
    assert "trốn đóng" in out  # van khop dung y "khong dong bao hiem"


def test_nhieu_khop_khong_trung_thuat_ngu():
    out = expand_lay_terms("tăng ca ngày lễ, làm ngày lễ")
    assert out.count("làm thêm giờ") == 1
