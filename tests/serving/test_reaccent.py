# -*- coding: utf-8 -*-
"""Thêm dấu lại cho câu gõ không dấu: chọn dấu theo cặp từ của kho luật, không đổi được chữ."""
import unicodedata
from types import SimpleNamespace

import pytest

from app.retrieval.lay_terms import fold_accents, lay_legal_terms
from app.serving import api, reaccent as module
from app.serving.reaccent import needs_reaccent, reaccent

# Kho giả nhỏ: "nam/năm", "nghi/nghỉ/nghị", "bao/báo" đều có nhiều cách bỏ dấu trùng nhau.
DOCS = [
    "Lao động nam được nghỉ việc khi vợ sinh con. Lao động nam đóng bảo hiểm xã hội.",
    "Mỗi năm làm việc được trợ cấp nửa tháng lương. Tính theo năm làm việc.",
    "Người lao động đơn phương chấm dứt hợp đồng phải báo trước. Nghỉ việc không báo trước.",
    "Nghị định số 145/2020/NĐ-CP quy định về tiền lương và BHXH.",
    "Công ty trả lương để người lao động nghỉ. Mức phạt tiền. Đuổi việc đúng luật.",
]


@pytest.fixture(autouse=True)
def corpus(monkeypatch):
    """Kho giả; đếm số lần đọc để biết câu nào không cần tới kho."""
    reads = []

    def get(include):
        reads.append(include)
        return {"documents": DOCS}

    monkeypatch.setattr(module.config, "REACCENT_ENABLED", True)
    monkeypatch.setattr(module, "get_chroma_collection", lambda: SimpleNamespace(get=get))
    module._word_counts.cache_clear()
    yield reads
    module._word_counts.cache_clear()


@pytest.mark.parametrize("question, expected", [
    ("nghi viec khong bao truoc bi phat gi", True),
    ("NGHI VIEC KHONG BAO TRUOC BI PHAT GI", True),
    ("cong ty no luong toi 3 thang, phai lam sao bây giờ?", True),   # gõ lẫn, phần lớn không dấu
    ("Nghỉ việc không báo trước bị phạt gì?", False),
    ("Lao động nữ được nghỉ thai sản khi sinh con trong bao lâu?", False),  # nhiều chữ vốn không dấu
    ("BHXH TNCN", False),
    ("bhxh tncn 2026", False),
    ("145/2020/NĐ-CP", False),
    ("", False),
    ("???", False),
])
def test_only_unaccented_questions_need_accents(question, expected):
    assert needs_reaccent(question) is expected


@pytest.mark.parametrize("question", [
    "Nghỉ việc không báo trước bị phạt gì?",
    unicodedata.normalize("NFD", "Nghỉ việc không báo trước bị phạt gì?"),
    "BHXH TNCN", "145/2020/NĐ-CP", "", "???",
])
def test_accented_and_abbreviation_only_questions_are_untouched(question, corpus):
    assert reaccent(question) == question
    assert corpus == []


@pytest.mark.parametrize("question, expected", [
    ("lao dong nam nghi viec", "lao động nam nghỉ việc"),
    ("moi nam lam viec", "mỗi năm làm việc"),
    ("nghi dinh 145/2020/nd-cp", "nghị định 145/2020/nđ-cp"),
    ("nghi viec khong bao truoc", "nghỉ việc không báo trước"),
])
def test_neighbouring_words_decide_the_accent(question, expected):
    assert reaccent(question) == expected


def test_everyday_phrases_missing_from_the_corpus_are_known():
    assert reaccent("cong ty toi khong tra luong thi phai lam gi") == "công ty tôi không trả lương thì phải làm gì"


def test_keeps_original_case_spacing_and_punctuation():
    assert reaccent("Nghi viec,  BHXH  tien luong ?") == "Nghỉ việc,  BHXH  tiền lương ?"
    assert reaccent("DUOI VIEC dung luat") == "ĐUỔI VIỆC đúng luật"
    assert reaccent("MOI NAM LAM VIEC") == "MỖI NĂM LÀM VIỆC"


def test_words_already_accented_are_never_touched():
    # "đẻ" bỏ dấu trùng "để" - kho chỉ có "để", nhưng đó là chữ người dùng đã gõ.
    assert reaccent("cong ty tra luong đẻ nguoi lao dong nghi") == "công ty trả lương đẻ người lao động nghỉ"


@pytest.mark.parametrize("question", [
    "luong 20.000.000 dong, nghi 3thang o Samsung thi sao a?",
    "cty ko tra luong nv, xin zalo 0912 345 678 hoac [EMAIL]",
    "nghi\nviec\t??? {cua} toi 100%",
    "nghi viec İstanbul ı ß",
])
def test_letters_numbers_and_symbols_never_change(question):
    result = reaccent(question)
    assert result != question
    assert fold_accents(result) == fold_accents(question)


def test_decomposed_accents_in_an_unaccented_question_are_kept():
    # Bàn phím/macOS có thể gửi NFD: chữ đã có dấu vẫn phải được nhận là một từ và giữ nguyên.
    question = unicodedata.normalize("NFD", "cong ty tra luong đẻ nguoi lao dong nghi")
    assert reaccent(question) == "công ty trả lương đẻ người lao động nghỉ"


def test_corpus_is_read_once(corpus):
    reaccent("nghi viec khong bao truoc")
    reaccent("lao dong nam nghi viec")
    assert len(corpus) == 1


def test_corpus_failure_keeps_the_question_without_logging_it_and_recovers(monkeypatch, caplog):
    question = "nghi viec khong bao truoc"

    def broken():
        raise RuntimeError(question)

    with monkeypatch.context() as patch:
        patch.setattr(module, "get_chroma_collection", broken)
        assert reaccent(question) == question
    assert "RuntimeError" in caplog.text and question not in caplog.text
    assert reaccent(question) == "nghỉ việc không báo trước"


@pytest.mark.parametrize("question, expected", [
    ("em la nam dong bhxh 30 nam", "em là nam đóng bhxh 30 năm"),
    ("cong ty co nam 61 tuoi nghi viec", "công ty có nam 61 tuổi nghỉ việc"),   # cụm mẫu chỉ có "nam 60 tuổi"
    ("lao dong nam sinh nam 1972", "lao động nam sinh năm 1972"),
    ("nam dong bhxh 30 nam", "nam đóng bhxh 30 năm"),
    ("dong bao hiem bao nhieu nam", "đóng bảo hiểm bao nhiêu năm"),
])
def test_male_is_not_confused_with_year(question, expected, monkeypatch):
    """Tuổi hưu của nam và nữ khác nhau; kho luật thì "năm" nhiều gấp bội "nam"."""
    year = "Đóng bảo hiểm 15 năm. Năm 2025 là năm đóng đủ, có năm đủ 60 tuổi. Có năm nghỉ việc."
    monkeypatch.setattr(module, "get_chroma_collection",
                        lambda: SimpleNamespace(get=lambda include: {"documents": DOCS + [year] * 20}))
    assert reaccent(question) == expected


def test_lay_terms_still_match_after_accents_are_added(monkeypatch):
    """Cụm đời thường bị thêm sai dấu sẽ mất phần ghép thuật ngữ luật mà bản không dấu vẫn có."""
    rival = "Những ngày lẻ được cộng dồn. Bệnh đó nghề nào cũng gặp."
    monkeypatch.setattr(module, "get_chroma_collection",
                        lambda: SimpleNamespace(get=lambda include: {"documents": DOCS + [rival] * 20}))
    for question in ("tang ca ngay le duoc tra bao nhieu", "benh do nghe"):
        assert lay_legal_terms(question) and lay_legal_terms(reaccent(question)) == lay_legal_terms(question)


@pytest.mark.parametrize("question", ["can I take a day off", "What is the minimum wage in Vietnam?"])
def test_foreign_language_questions_are_untouched(question, corpus):
    assert reaccent(question) == question
    assert corpus == []


def test_short_uppercase_abbreviations_are_kept(monkeypatch):
    monkeypatch.setattr(module, "get_chroma_collection",
                        lambda: SimpleNamespace(get=lambda include: {"documents": DOCS + ["quả ớt, vật nặng"]}))
    assert reaccent("cong ty khong tra luong OT, VAT") == "công ty không trả lương OT, VAT"


def test_equal_scores_always_give_the_same_accent(monkeypatch):
    # Thứ tự set đổi theo PYTHONHASHSEED; nhiều cặp ngang điểm thì khó trúng do may.
    forms = [("bá", "bà"), ("cá", "cà"), ("lá", "là"), ("xú", "xù"), ("ví", "vì"), ("tó", "tò"), ("ké", "kè"), ("rú", "rù")]
    monkeypatch.setattr(module, "LAY_TERMS", {})
    monkeypatch.setattr(module, "_EVERYDAY", [])
    monkeypatch.setattr(module, "get_chroma_collection",
                        lambda: SimpleNamespace(get=lambda include: {"documents": [w for pair in forms for w in pair]}))
    assert [reaccent(fold_accents(a)) for a, _ in forms] == [min(pair) for pair in forms]


# --- Nối vào chat() ----------------------------------------------------------


@pytest.fixture
def seen(monkeypatch):
    """Chạy chat() tới đúng lúc truy hồi rồi dừng; trả về câu hỏi mà khâu truy hồi nhận."""
    got = []
    monkeypatch.setattr(api.config, "TEMPORAL_ENABLED", False)
    monkeypatch.setattr(api, "_analyze_question", lambda q: None)
    monkeypatch.setattr(api, "_answer_part", lambda asked, *a, **k: got.append(asked))
    return got


def _chat(question, history=()):
    return api.chat(api.ChatRequest(question=question, history=list(history)))


def test_chat_retrieves_with_the_accented_question(seen):
    _chat("nghi viec khong bao truoc")
    assert seen == ["nghỉ việc không báo trước"]


def test_chat_leaves_the_question_alone_when_disabled(monkeypatch, seen, corpus):
    monkeypatch.setattr(api.config, "REACCENT_ENABLED", False)
    _chat("nghi viec khong bao truoc")
    assert seen == ["nghi viec khong bao truoc"]
    assert corpus == []


def test_explain_again_reaccents_the_older_unaccented_question(monkeypatch, seen):
    """'Giải thích lại' chạy lại câu cũ lấy từ history - câu đó vẫn là bản không dấu client gửi lên."""
    monkeypatch.setattr(api, "_call_ollama", lambda prompt: api._EXPLAIN_AGAIN)
    _chat("Giải thích lại dễ hiểu hơn được không?", [
        api.ChatTurn(role="user", content="nghi viec khong bao truoc"),
        api.ChatTurn(role="assistant", content="Theo Điều 35..."),
    ])
    assert seen == ["nghỉ việc không báo trước"]


def test_follow_up_is_rewritten_from_the_accented_question(monkeypatch, seen):
    """Câu nối tiếp: model viết lại phải đọc bản đã có dấu, không phải bản người dùng gõ."""
    prompts = []
    monkeypatch.setattr(api, "_call_ollama", lambda prompt: prompts.append(prompt) or "Lao động nam nghỉ việc thì sao?")
    _chat("lao dong nam nghi viec", [
        api.ChatTurn(role="user", content="Nghỉ việc không báo trước?"),
        api.ChatTurn(role="assistant", content="Theo Điều 35..."),
    ])
    assert "lao động nam nghỉ việc" in prompts[0] and "lao dong nam" not in prompts[0]
    assert seen == ["Lao động nam nghỉ việc thì sao?"]


# --- Nối với bước che thông tin cá nhân --------------------------------------


@pytest.mark.parametrize("history", [[], [{"role": "user", "content": "chao em"}]])
def test_chat_masks_before_restoring_accents(seen, monkeypatch, history):
    monkeypatch.setattr(api.config, "PII_MASK_ENABLED", True)
    monkeypatch.setattr(api, "_call_ollama", lambda prompt: prompt.rsplit("TIN NHẮN MỚI: ", 1)[1].split("\n\n")[0])
    _chat("cccd 079201001234, nghi viec khong bao truoc", history)
    assert seen == ["cccd [CCCD], nghỉ việc không báo trước"]


def test_labels_do_not_make_a_question_look_accented():
    assert reaccent("nghi viec [ĐỊA CHỈ] [SỐ]") == "nghỉ việc [ĐỊA CHỈ] [SỐ]"


@pytest.mark.parametrize("label", ["CCCD", "CMND", "MST", "BHXH", "BHYT", "STK", "SĐT", "EMAIL", "ID", "HỘ CHIẾU", "ĐỊA CHỈ", "SỐ"])
@pytest.mark.parametrize("question", ["nghi viec [{}] khong bao truoc", "NGHI VIEC [{}] KHONG BAO TRUOC"])
def test_labels_survive_accent_restoring(label, question):
    assert f"[{label}]" in reaccent(question.format(label))
