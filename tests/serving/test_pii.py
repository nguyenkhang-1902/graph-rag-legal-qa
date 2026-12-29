"""Che thông tin cá nhân trước khi câu hỏi tới model. Mọi số ở đây đều là số bịa."""
import logging
import unicodedata
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.retrieval.entry_point import EntryPointResult
from app.retrieval.traversal import TraversalResult
from app.serving import api
from app.serving.pii import mask_pii

MASKED = [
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
]

KEPT = [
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
