import json

import pytest

from scripts.product_eval import validate as v
from scripts.product_eval.schema import CHU_DE
from scripts.product_eval.so_hieu import khoa_so_hieu


def _item(**over):
    base = {
        "id": "TQ001",
        "nguon": "that",
        "url": "https://baohiemxahoi.gov.vn/hoidap/Pages/hoi-dap.aspx?id=1",
        "ngay_dang": "2025-09-12",
        "chu_de": "huu_tri_tu_tuat",
        "pham_vi": "trong",
        "cau_hoi": "Tôi đóng BHXH 16 năm, nay 62 tuổi thì có được hưởng lương hưu không?",
        "van_ban_can_cu": [{"so_hieu": "41/2024/QH15", "dieu": [64], "con_hieu_luc": True}],
        "y_bat_buoc": ["đủ 15 năm đóng BHXH", "đủ tuổi nghỉ hưu"],
        "dieu_gold": [{"so_hieu": "41/2024/QH15", "dieu": 64}],
        "trang_thai": "nhap",
    }
    base.update(over)
    return base


def test_valid_item_has_no_errors():
    assert v.validate_item(_item()) == []


def test_topic_enum_has_eleven_topics():
    assert len(CHU_DE) == 11 and "thu_nop_so_the" in CHU_DE


@pytest.mark.parametrize("field", ["id", "nguon", "pham_vi", "cau_hoi", "trang_thai"])
def test_missing_required_field(field):
    item = _item()
    del item[field]
    assert any(field in e for e in v.validate_item(item))


def test_unknown_field_rejected():
    assert any("chu_dee" in e for e in v.validate_item(_item(chu_dee="bhyt")))


def test_topic_outside_enum():
    assert any("chu_de" in e for e in v.validate_item(_item(chu_de="dat_dai")))


def test_out_of_scope_may_have_no_topic_or_basis():
    item = _item(pham_vi="ngoai", chu_de=None, van_ban_can_cu=[], y_bat_buoc=[], dieu_gold=[])
    assert v.validate_item(item) == []


def test_in_scope_requires_topic():
    assert any("chu_de" in e for e in v.validate_item(_item(chu_de=None)))


@pytest.mark.parametrize("field", ["url", "ngay_dang"])
def test_real_question_needs_url_and_date(field):
    item = _item()
    del item[field]
    assert any(field in e for e in v.validate_item(item))


def test_synthetic_question_needs_no_url():
    item = _item(nguon="soan", id="TS001")
    del item["url"], item["ngay_dang"]
    assert v.validate_item(item) == []


def test_old_date_rejected_without_flag():
    errs = v.validate_item(_item(ngay_dang="2025-06-30"))
    assert any("2025-07-01" in e for e in errs)


def test_old_date_allowed_with_reason():
    assert v.validate_item(_item(ngay_dang="2024-03-01", quy_dinh_khong_doi="Điều 64 giữ nguyên mốc 15 năm")) == []


def test_empty_flag_reason_does_not_count():
    assert v.validate_item(_item(ngay_dang="2024-03-01", quy_dinh_khong_doi="  ")) != []


def test_bad_date_format():
    assert any("ngay_dang" in e for e in v.validate_item(_item(ngay_dang="12/09/2025")))


def test_unparseable_so_hieu():
    errs = v.validate_item(_item(van_ban_can_cu=[{"so_hieu": "Luật BHXH mới"}]))
    assert any("so_hieu" in e for e in errs)


def test_gold_article_must_come_from_basis():
    errs = v.validate_item(_item(dieu_gold=[{"so_hieu": "158/2025/NĐ-CP", "dieu": 5}]))
    assert any("dieu_gold" in e for e in errs)


@pytest.mark.parametrize("n", [1, 5])
def test_in_scope_needs_two_to_four_required_points(n):
    assert any("y_bat_buoc" in e for e in v.validate_item(_item(y_bat_buoc=["ý"] * n)))


def test_status_enum():
    assert any("trang_thai" in e for e in v.validate_item(_item(trang_thai="ok")))


def test_long_official_answer_summary_rejected():
    assert any("tom_tat_tra_loi" in e for e in v.validate_item(_item(tom_tat_tra_loi="x" * 601)))


@pytest.mark.parametrize("text", [
    "Số điện thoại của tôi là 0912 345 678, mong được giải đáp",
    "liên hệ +84 912345678",
    "email tôi: nguyen.van.a@gmail.com",
    "Mã số BHXH 0123456789 của tôi bị sai",
    "CCCD 001203004567",
    "Tôi tên Nguyễn Văn An ở Hà Nội, đóng BHXH 10 năm",
    "Bà Trần Thị Lan hỏi về chế độ thai sản",
    "Gọi tôi theo số 0912.345.678.",
    "Số sổ BHXH là 7912345678.",
    "STK 0123456789012345 tại ngân hàng",
])
def test_pii_detected(text):
    assert v.find_pii(text), text


@pytest.mark.parametrize("text", [
    "Theo Nghị định 158/2025/NĐ-CP thì mức hưởng thế nào?",
    "Lương tháng 15.000.000 đồng thì đóng bao nhiêu?",
    "Tôi là người lao động làm việc ở Bình Dương từ năm 2015",
    "Mức lương cơ sở 2.340.000 đồng từ ngày 01/7/2024",
    "Luật số 41/2024/QH15 có hiệu lực ngày 01/07/2025",
    "Tôi tên là gì không quan trọng, tôi muốn hỏi về BHYT",
])
def test_pii_not_flagged(text):
    assert v.find_pii(text) == [], text


def test_pii_hit_reported_once():
    assert v.find_pii("SĐT 0912345678") == ["0912345678"]


def test_pii_in_question_is_an_error():
    assert any("định danh" in e for e in v.validate_item(_item(cau_hoi="SĐT 0987654321, tôi muốn hỏi")))


def test_duplicate_ids_reported():
    errs = v.validate_items([_item(), _item()])
    assert any("trùng" in e for e in errs)


def test_errors_are_prefixed_with_id():
    errs = v.validate_items([_item(id="TQ009", chu_de="x")])
    assert errs and all(e.startswith("TQ009") for e in errs)


@pytest.mark.parametrize("raw", ["158/2025/NĐ-CP", "nđ 158/2025", "158-2025-nd-cp", "Nghị định số 158/2025/NĐ-CP"])
def test_so_hieu_variants_share_one_key(raw):
    assert khoa_so_hieu(raw) == ("158", "2025", "nd")


def test_so_hieu_drops_leading_zero_and_reads_law_suffix():
    assert khoa_so_hieu("05/2015/NĐ-CP") == ("5", "2015", "nd")
    assert khoa_so_hieu("Luật 41/2024/QH15") == ("41", "2024", "qh")
    assert khoa_so_hieu("10/2020/TT-BLĐTBXH") == ("10", "2020", "tt")


def test_so_hieu_without_type_keeps_family_unknown():
    assert khoa_so_hieu("158/2025") == ("158", "2025", None)


@pytest.mark.parametrize("raw", ["", "Bộ luật Lao động", "Điều 64", "158/25"])
def test_so_hieu_unparseable(raw):
    assert khoa_so_hieu(raw) is None


def test_cli_reports_errors_and_exit_code(tmp_path, capsys):
    good, bad = _item(), _item(id="TQ002", chu_de="x")
    p = tmp_path / "s.json"
    p.write_text(json.dumps([good, bad], ensure_ascii=False), encoding="utf-8")
    assert v.main([str(p)]) == 1
    out = capsys.readouterr().out
    assert "TQ002" in out and "TQ001" not in out
    assert "1/2 câu có lỗi" in out

    p.write_text(json.dumps([good], ensure_ascii=False), encoding="utf-8")
    assert v.main([str(p)]) == 0


def test_window_start_date_needs_no_flag():
    assert v.validate_item(_item(ngay_dang="2025-07-01")) == []


@pytest.mark.parametrize("over", [
    {"tom_tat_tra_loi": "Cơ quan BHXH trả lời số 0912345678"},
    {"y_bat_buoc": ["15 năm", "liên hệ a.b@gmail.com"]},
])
def test_pii_blocked_in_other_stored_text(over):
    assert any("định danh" in e for e in v.validate_item(_item(**over)))


def test_five_item_sample_with_two_bad_reports_exactly_two_errors():
    items = [_item(id=f"TQ{i:03d}") for i in range(1, 6)]
    items[1]["chu_de"] = "dat_dai"
    items[3]["ngay_dang"] = "2025-06-30"
    errs = v.validate_items(items)
    assert len(errs) == 2 and errs[0].startswith("TQ002") and errs[1].startswith("TQ004")


@pytest.mark.parametrize("text", [
    "Bà TRẦN THỊ LAN hỏi về chế độ thai sản",
    "Tôi tên NGUYỄN Văn An, đóng BHXH 10 năm",
    "Em là Nguyễn Văn An, ở Hà Nội",
    "Họ và tên: Nguyễn Văn An, địa chỉ xã Tân Lập",
    "Nguyễn Văn An, trú tại số 12 Lê Lợi, Quận 1, hỏi về BHXH",
    "CCCD 001 203 004 567",
    "CCCD: 001.203.004.567",
    "mã số BHXH 79-1234-5678",
])
def test_pii_review_gaps_detected(text):
    assert v.find_pii(text), text


@pytest.mark.parametrize("text", [
    "Doanh nghiệp nợ 1.234.567.890 đồng tiền BHXH thì bị phạt thế nào?",
    "Bảo Hiểm Xã Hội Việt Nam trả lời như sau",
])
def test_pii_review_gaps_no_false_positive(text):
    assert v.find_pii(text) == [], text


@pytest.mark.parametrize("field,value", [
    ("dieu_gold", ["41/2024/QH15 Điều 64"]),
    ("van_ban_can_cu", ["41/2024/QH15"]),
    ("van_ban_can_cu", "41/2024/QH15"),
    ("y_bat_buoc", "15 năm; lương hưu"),
])
def test_wrong_shapes_reported_not_crashing(field, value):
    errs = v.validate_item(_item(**{field: value}))
    assert any(field in e for e in errs)


def test_empty_alternative_in_required_point_rejected():
    assert any("y_bat_buoc" in e for e in v.validate_item(_item(y_bat_buoc=["15 năm |", "tuổi nghỉ hưu"])))
