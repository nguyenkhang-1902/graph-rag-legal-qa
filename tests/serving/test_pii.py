"""Che thông tin cá nhân trước khi câu hỏi tới model. Mọi số ở đây đều là số bịa."""
import json
import logging
import re
import unicodedata
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.retrieval.entry_point import EntryPointResult
from app.retrieval.traversal import TraversalResult
from app.serving import api
from app.serving.pii import mask_pii

MASKED = [
    ("bhxh tháng 9 7912345678 chưa chốt", "bhxh tháng 9 [BHXH] chưa chốt"),
    ("Mail em là an.nguyen+1@example.com.vn nhé", "Mail em là [EMAIL] nhé"),
    # SĐT: không cần từ ngữ cảnh, chỉ nhận đầu số Việt Nam
    ("Gọi em số 0912345678 nhé", "Gọi em số [SĐT] nhé"),
    ("Gọi 0912 345 678 hoặc 0987.654.321", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi 0912345678,0987654321", "Gọi [SĐT],[SĐT]"),
    ("Gọi 0912-345-678 hoặc +84 912 345 678", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi (+84) 912345678 hoặc 84912345678", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi 09 12 34 56 78 hoặc 024 3812 3456", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi 0912345678 2025 có đổi không", "Gọi [SĐT] 2025 có đổi không"),
    ("sđt 912345678", "sđt [SĐT]"),
    # Số giấy tờ: cần từ ngữ cảnh
    ("CCCD 001099012345 của tôi", "CCCD [CCCD] của tôi"),
    ("căn cước công dân số: 079 099 012 345", "căn cước công dân số: [CCCD]"),
    ("CCCD cấp ngày 12/05/2021 số 001099012345", "CCCD cấp ngày 12/05/2021 số [CCCD]"),
    ("CCCD cấp 12.05.2021 001099012345", "CCCD cấp 12.05.2021 [CCCD]"),
    ("001099012345 là số căn cước của em", "[CCCD] là số căn cước của em"),
    ("CMND 123456789 hết hạn", "CMND [CMND] hết hạn"),
    ("chứng minh nhân dân 123.456.789", "chứng minh nhân dân [CMND]"),
    ("CMND 123 456 789\n45 tuổi", "CMND [CMND]\n45 tuổi"),
    ("MST 0312345678-001 của em", "MST [MST] của em"),
    ("mã số thuế cá nhân của em là 8312345678", "mã số thuế cá nhân của em là [MST]"),
    ("mã số BHXH 7912345678 đóng được 5 năm", "mã số BHXH [BHXH] đóng được 5 năm"),
    ("số sổ bảo hiểm xã hội: 0123456789", "số sổ bảo hiểm xã hội: [BHXH]"),
    ("số sổ của tôi 7912345678", "số sổ của tôi [BHXH]"),
    ("thẻ BHYT DN4010123456789 hết hạn", "thẻ BHYT [BHYT] hết hạn"),
    ("số thẻ bảo hiểm y tế DN 4 01 0123456789", "số thẻ bảo hiểm y tế [BHYT]"),
    ("em có thẻ gd4790123456789", "em có thẻ [BHYT]"),
    ("stk0123456789 Vietcombank", "stk[STK] Vietcombank"),
    ("Vietcombank chi nhánh Tân Bình 0071001234567", "Vietcombank chi nhánh Tân Bình [STK]"),
    ("số tài khoản 19031234567890 hoặc 0123456789", "số tài khoản [STK] hoặc [STK]"),
    ("stk 012345 678901", "stk [STK]"),
    # Gõ không dấu
    ("so tai khoan cua em 0123456789", "so tai khoan cua em [STK]"),
    ("ma so bhxh 7912345678 dong duoc 5 nam", "ma so bhxh [BHXH] dong duoc 5 nam"),
    ("can cuoc cong dan 001099012345", "can cuoc cong dan [CCCD]"),
    ("ma so thue 8312345678", "ma so thue [MST]"),
    ("the bao hiem y te 7912345678", "the bao hiem y te [BHYT]"),
    # Từ ngữ cảnh và lương nằm cùng câu
    ("chuyển lương 15000000 vào stk 0123456789", "chuyển lương 15000000 vào stk [STK]"),
    ("stk 0123456789 nhận lương 15500500", "stk [STK] nhận lương 15500500"),
    ("stk nhận lương 15000000 là 0123456789", "stk nhận lương 15000000 là [STK]"),
    ("lương 15.500.000 đ, CCCD 001099012345, sđt 0912345678", "lương 15.500.000 đ, CCCD [CCCD], sđt [SĐT]"),
    ("stk 0912345678", "stk [STK]"),
    # Dấu câu, xuống dòng, nhiều loại số trong một câu
    ("(CCCD:001099012345).", "(CCCD:[CCCD])."),
    ("CCCD:\n001099012345", "CCCD:\n[CCCD]"),
    ("sdt 0912345678 cccd 001099012345 mst 8312345678 stk 19031234567", "sdt [SĐT] cccd [CCCD] mst [MST] stk [STK]"),
    ("chung minh thu 123456789", "chung minh thu [CMND]"),
    # Số tròn nghìn hoặc tách nhóm 3 vẫn che khi đứng sát từ chỉ giấy tờ, tài khoản
    ("Số CMND của tôi là 123456000", "Số CMND của tôi là [CMND]"),
    ("MST 1234567000 của công ty", "MST [MST] của công ty"),
    ("stk 1234567000 vietcombank", "stk [STK] vietcombank"),
    ("stk Vietcombank: 1234567000", "stk Vietcombank: [STK]"),
    ("tài khoản của tôi là 1234567000", "tài khoản của tôi là [STK]"),
    ("sđt 912345000", "sđt [SĐT]"),
    ("1234567000 là stk của em", "[STK] là stk của em"),
    ("CMND của nhân viên 123456789", "CMND của nhân viên [CMND]"),
    # Bắt đầu bằng 0, không có từ ngữ cảnh
    ("001099012345 muốn rút bhxh thì làm sao", "[CCCD] muốn rút bhxh thì làm sao"),
    ("001099012345 - cccd của em", "[CCCD] - cccd của em"),
    ("079.099.012.345 rút một lần", "[CCCD] rút một lần"),
    ("0123456789 rút một lần", "[ID] rút một lần"),
    # Danh sách
    ("tôi có 2 sổ bhxh 7912345678 7912345679", "tôi có 2 sổ bhxh [BHXH] [BHXH]"),
    ("sổ bhxh 7912345678\n7912345679", "sổ bhxh [BHXH]\n[BHXH]"),
    ("sổ bhxh 7912345678 7912345000", "sổ bhxh [BHXH] [BHXH]"),
    ("CMND 823 083 162\n0913/460/379", "CMND [CMND]\n[SĐT]"),
    ("CMND 123.456.789 145/2020/NĐ-CP", "CMND [CMND] 145/2020/NĐ-CP"),
    ("sổ bhxh 7912 345 678 7912 345 679", "sổ bhxh [BHXH] [BHXH]"),
    # Giới hạn độ dài theo loại
    ("CMND 123 456 789 45 tuổi nghỉ hưu được chưa", "CMND [CMND] 45 tuổi nghỉ hưu được chưa"),
    ("CCCD 001 099 012 345 45 tuổi", "CCCD [CCCD] 45 tuổi"),
    ("CMND 001 099 012 345", "CMND [CMND]"),
    ("mã số bhxh 7912 345 678 15 năm", "mã số bhxh [BHXH] 15 năm"),
    # Dấu ngăn khác trong SĐT
    ("gọi 0912–345–678 nhé", "gọi [SĐT] nhé"),
    ("gọi 0912_345_678 nhé", "gọi [SĐT] nhé"),
    ("gọi 0912/345/678 nhé", "gọi [SĐT] nhé"),
    ("gọi 84 912 345 678 nhé", "gọi [SĐT] nhé"),
    # Lương đứng trước, từ ngữ cảnh của số sau nằm trong ngoặc
    ("lương 15500500 (stk 0123456789)", "lương 15500500 (stk [STK])"),
    # Tên ngân hàng cạnh dãy từ 9 chữ số, kể cả số tròn nghìn
    ("Vietcombank 1234567000", "Vietcombank [STK]"),
    ("1234567000 vietcombank", "[STK] vietcombank"),
    ("1234567000 - ngân hàng BIDV", "[STK] - ngân hàng BIDV"),
    ("ck vào MB 0123456789", "ck vào MB [STK]"),
    ("chuyen qua mb bank 123456000", "chuyen qua mb bank [STK]"),
    ("vietcom bank 1234567000", "vietcom bank [STK]"),
    ("stk vietcom bank 1234567000", "stk vietcom bank [STK]"),
    ("SeABank: 1234 5670 00", "SeABank: [STK]"),
    ("SCB của em 19031234567000", "SCB của em [STK]"),
    ("lương 15000000 chuyển vào Vietcombank 1234567000", "lương 15000000 chuyển vào Vietcombank [STK]"),
    ("nhận lương qua Vietcombank 1234567890", "nhận lương qua Vietcombank [STK]"),
    # Dãy từ 9 chữ số, không có từ ngữ cảnh
    ("123456789 của em tra giúp", "[ID] của em tra giúp"),
    ("79123456789012 là gì", "[ID] là gì"),
    ("12345678901234567890123 là gì", "[ID] là gì"),
    ("em đóng được 5 năm, 7912345678 tra giúp", "em đóng được 5 năm, [ID] tra giúp"),
    ("giấy chứng nhận 123456789", "giấy chứng nhận [ID]"),
    ("anh trả lời giúp 123456789", "anh trả lời giúp [ID]"),
    # Số kế bên không được mượn từ ngữ cảnh, từ tiền hay chữ số của nhau
    ("1234567000 ACB\n08/12/2025", "[STK] ACB\n08/12/2025"),
    ("MB: 403357360851 lương 158730646", "MB: [STK] lương 158730646"),
    ("vay 196000000. 731178037 là gì", "vay 196000000. [ID] là gì"),
    ("đóng 10,5%, vcb 683532176", "đóng 10,5%, vcb [STK]"),
    ("phạt 71.000đ - vcb 847346609", "phạt 71.000đ - vcb [STK]"),
    ("thu nhập 227.242.027. 094080895695, 644896907", "thu nhập 227.242.027. [CCCD], [ID]"),
    ("từ 08/12/2025, 09.11666.197", "từ 08/12/2025, [SĐT]"),
    ("cmnd 123 456 789 đóng bhxh", "cmnd [CMND] đóng bhxh"),
    ("cmnd 1-6-7-4-4-7-2-7-8", "cmnd [CMND]"),
    ("cmnd 123 456 789 k biết", "cmnd [CMND] k biết"),
    ("cmnd 123 456 789 ngân hàng ACB", "cmnd [CMND] ngân hàng ACB"),
    ("tk 2100 2053 1122 7 năm nay", "tk [STK] 7 năm nay"),
    ("mst 8312 345 678 - 278k", "mst [MST] - 278k"),
    ("lương 196000000\n731178037 là gì", "lương 196000000\n[ID] là gì"),
    ("MB 64820351667 41/2024/QH15", "MB [STK] 41/2024/QH15"),
    ("145/2020/NĐ-CP 1319560041685 MB", "145/2020/NĐ-CP [STK] MB"),
    ("sđt 0860/025/051 - 464542000 vcb", "sđt [SĐT] - [STK] vcb"),
    ("lương 38707582, 97942967000 BIDV", "lương 38707582, [STK] BIDV"),
    ("792786555000 ACB 0700729418", "[STK] ACB [STK]"),
    ("Vietcombank từ 08.12.2025 0706 378 278", "Vietcombank từ 08.12.2025 [STK]"),
    ("Vietcombank năm 2025. 0865 742 116", "Vietcombank năm 2025. [STK]"),
]

KEPT = [
    # Dãy số nhỏ hoặc nhiều số tiền liền nhau sau chữ "bhxh" không phải mã BHXH
    "Luật BHXH điều 50 51 52 53 54 quy định gì",
    "bhxh tháng 1 2 3 4 5 6 7 8 9 10 chưa đóng",
    "bảng lương bhxh 5.310.000 4.730.000 4.140.000 3.700.000",
    "Lương 120000000 một tháng",
    "Lương 5.000.000 2025 có đổi không?",
    "Lương 1.098.500.000 5 tháng thì đóng thuế bao nhiêu?",
    "Tài khoản nhận lương 15.000.000 có phải nộp thuế không?",
    "tai khoan nhan 15000000 moi thang",
    "Tài khoản nhận 15500500 đồng một tháng",
    "đóng BHXH mức 5729500 thì lương hưu bao nhiêu",
    "Nghị định 145/2020/NĐ-CP và Luật 41/2024/QH15, Điều 169 khoản 2",
    "Sinh ngày 08.12.1970 15 năm đóng BHXH thì nghỉ hưu năm nào?",
    "Nghỉ từ 08.12.2025 10 ngày có lương không?",
    "Áp dụng từ 08.2024-2025 đúng không?",
    "sổ BHXH từ 01.2015 - 12.2020 có rút một lần được không",
    "Nữ 55 tuổi, mang thai 32 tuần, bị ung thư, đóng bảo hiểm 18 năm 6 tháng",
    "Hotline 1900 9068 của BHXH",
    "CCCD của tôi hết hạn năm 2025 thì sao?",
    "",
    "đóng bhxh trên lương 125.500.500 thì thuế bao nhiêu",
    "đóng bhxh trên lương 125500500 thì thuế bao nhiêu",
    "sổ BHXH ghi mức lương 125500500",
    "tài khoản nhận 15500500 mỗi tháng",
    "Tài khoản nhận lương 15.000.000",
    "vay ngân hàng 500000000 mua nhà",
    "luong 120000000 mot thang",
    "Vietcombank cho vay 500000000",
    "vay Vietcombank 500000000",
    "500000000 Vietcombank cho vay thì trả lãi sao",
    "thu nhập năm 1200000000 đóng thuế sao",
    "bán nhà 1500000000 đóng thuế bao nhiêu",
    "lương chuyển qua Vietcombank 125500500 một tháng",
    "doanh thu 150000000000 một năm",
    "lương từ 120500500 đến 125500500",
    "lương từ 120500500đ lên 125500500",
    "Vietcombank cho vay 70.843.947 41/2024/QH15",
    "Vietcombank cho vay 60.506.728. 08/12/2025",
    "chuyển 15500500 Vietcombank",
    "em có 125500500 tiền lương",
    "Vietcombank báo có 125500500đ",
    "Vietcombank trừ 5000000 phí",
    "được 125500500 vnd, 125500500 đồng, 500000000k",
    "công ty nợ 125500500, phạt 125500500",
    "Vietcombank 123.456.789",
    "file 512 MB thì gửi sao",
    "từ 08/12/2025, 51 tuổi",
    "nghỉ 08/12, 09/12, 10/12 có lương không",
    "nghỉ 08.12 09.12 10.12 có lương không",
    "nghỉ 08/12 - 09/12 - 10/12 có lương không",
    "tài khoản 5.500.000đ rút sao",
    "hệ số 2,34 2,67 3,00 3,33 đóng bhxh",
    "lương 15tr5, phạt 150k, thưởng 1tỷ2, trợ cấp 15,5 triệu",
    "lương 125 500 000, vay 125,500,000",
    "đóng bhxh lương 5.500.000 - 892.500",
    "lương 84.560.926 145 giờ làm thêm",
    "Nghỉ thai sản từ 08/12/2025 – 10/06/2026",
    "Hợp đồng 08/2024/HĐLĐ, từ 09/2020 10/2023",
    "Nghị định 84/2019/NĐ-CP, Thông tư 09/2020/TT-BLĐTBXH",
]


@pytest.mark.parametrize("text,expected", MASKED)
def test_masks(text, expected):
    assert mask_pii(text) == expected


@pytest.mark.parametrize("text", KEPT)
def test_keeps(text):
    assert mask_pii(text) == text


@pytest.mark.parametrize("text", [t for t, _ in MASKED] + KEPT)
def test_second_pass_changes_nothing(text):
    once = mask_pii(text)
    assert mask_pii(once) == once


HARD = json.loads(Path(__file__).with_name("pii_hard_cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", HARD, ids=lambda c: c["id"])
def test_hard_cases(case):
    """Bộ do người khác soạn từ đặc tả. So từng chữ số nên che dở dang cũng là sai."""
    expected = case["text"]
    for value in case["phai_mat"]:
        expected = expected.replace(value, " ", 1)
    masked = mask_pii(case["text"])
    assert re.sub(r"\D", "", masked) == re.sub(r"\D", "", expected)
    assert all(value not in masked for value in case["phai_mat"])
    assert all(value in masked for value in case["phai_con"])
    assert mask_pii(masked) == masked


def test_decomposed_unicode_does_not_shift_positions():
    text = unicodedata.normalize("NFD", "Số tài khoản của tôi là 0123456789 nhé")
    assert mask_pii(text) == "Số tài khoản của tôi là [STK] nhé"


REAL = ["0912345678", "001099012345", "0123456789", "a.b@example.com"]


@pytest.fixture
def llm(monkeypatch):
    """`chat()` với model giả chép lại nguyên prompt: số thật lọt vào là lộ ra câu trả lời."""
    client = MagicMock()
    client.__enter__.return_value.run.return_value = []
    fake = MagicMock(side_effect=lambda prompt: prompt)
    monkeypatch.setattr(api, "_call_ollama", fake)
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: client)
    monkeypatch.setattr(api, "find_entry_points", MagicMock(return_value=[EntryPointResult("art_1", 0.9)]))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1"}, edges=[], external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(return_value={"art_1": "Nội dung"}))
    monkeypatch.setattr(api, "route_calculation", MagicMock(return_value=None))
    for flag in ("RERANK_ENABLED", "TEMPORAL_ENABLED", "DECOMPOSE_ENABLED", "HYDE_ENABLED"):
        monkeypatch.setattr(api.config, flag, False)
    monkeypatch.setattr(api.config, "PII_MASK_ENABLED", True)
    return fake


def _request():
    return api.ChatRequest(
        question="Em sđt 0912345678, CCCD 001099012345, lương 15000000, đóng thuế sao?",
        history=[
            {"role": "user", "content": "stk của em 0123456789"},
            {"role": "assistant", "content": "Đã ghi nhận a.b@example.com"},
        ],
    )


def test_chat_hides_real_values_from_model_and_answer(llm):
    body = api.chat(_request())
    prompts = "\n".join(call.args[0] for call in llm.call_args_list)
    retrieval = str(api.find_entry_points.call_args_list) + str(api.route_calculation.call_args_list)
    for value in REAL:
        assert value not in prompts + retrieval + str(body)
    condense_prompt = llm.call_args_list[0].args[0]
    for kept in ("[SĐT]", "[CCCD]", "[STK]", "[EMAIL]", "15000000"):
        assert kept in condense_prompt


def test_chat_flag_off_keeps_question(llm, monkeypatch):
    monkeypatch.setattr(api.config, "PII_MASK_ENABLED", False)
    api.chat(_request())
    assert "0912345678" in llm.call_args_list[0].args[0]


def test_masking_error_stops_before_model(llm, monkeypatch):
    monkeypatch.setattr(api, "mask_pii", MagicMock(side_effect=RuntimeError("boom")))
    monkeypatch.setattr(api.config, "RAG_API_TOKEN", "tok")
    client = TestClient(api.app, headers={"Authorization": "Bearer tok"}, raise_server_exceptions=False)
    assert client.post("/chat", json={"question": "sđt 0912345678"}).status_code == 500
    llm.assert_not_called()
    api.find_entry_points.assert_not_called()


def test_date_error_log_has_no_question(monkeypatch, caplog):
    def boom(asked, call, today):
        raise RuntimeError(asked)

    monkeypatch.setattr(api, "resolve_applicable_date", boom)
    with caplog.at_level(logging.DEBUG):
        api._applicable_date("em bị ung thư thì sao")
    assert "RuntimeError" in caplog.text and "ung thư" not in caplog.text
