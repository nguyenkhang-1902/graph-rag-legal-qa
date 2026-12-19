import json
from app.temporal.applicable_date import mentions_time, resolve_applicable_date

T = 20261214
def llm(obj):
    return lambda prompt, schema: json.dumps(obj)
def boom(prompt, schema):
    raise RuntimeError("ollama down")

def test_prefilter():
    assert mentions_time("tôi nghỉ hưu tháng 6/2025")
    assert mentions_time("năm ngoái em sinh con")
    assert not mentions_time("đóng BHXH 15 năm có được lương hưu không")

def test_no_time_mention_skips_llm():
    called = []
    ad = resolve_applicable_date("đóng 15 năm có lương hưu không", lambda p, s: called.append(1), T)
    assert (ad.value, ad.source, called) == (T, "mac_dinh", [])

def test_day_month_year_precision():
    assert resolve_applicable_date("nghỉ 3/2025", llm({"ngay": "2025-03", "su_kien": "nghỉ việc"}), T).value == 20250315
    ad = resolve_applicable_date("năm 2025 sinh con", llm({"ngay": "2025", "su_kien": "sinh con"}), T)
    assert (ad.value, ad.source, ad.year) == (20251231, "uoc_luong", 2025)
    assert resolve_applicable_date("ngày 2/7/2025", llm({"ngay": "2025-07-02", "su_kien": None}), T).source == "cau_hoi"

def test_failures_fall_back_to_today():
    for call in (boom, llm({"ngay": "abc"}), llm({"ngay": None}), llm({"ngay": "1850-01-01"}), llm({"ngay": "2025-02-30"})):
        ad = resolve_applicable_date("hồi 2024 tôi nghỉ", call, T)
        assert (ad.value, ad.source) == (T, "mac_dinh")

def test_prompt_contains_today_and_event_rule():
    seen = {}
    def cap(prompt, schema):
        seen["p"] = prompt; return json.dumps({"ngay": None})
    resolve_applicable_date("đóng từ 2010, nghỉ hưu 6/2025", cap, T)
    assert "14/12/2026" in seen["p"] and "phát sinh quyền lợi" in seen["p"]


def test_future_date_is_clamped_to_today():  # FR-021/FR-037
    ad = resolve_applicable_date("tháng 5/2027 tôi nộp hồ sơ", llm({"ngay": "2027-05", "su_kien": "nộp hồ sơ"}), T)
    assert (ad.value, ad.source, ad.requested) == (T, "tuong_lai", 20270515)


def test_future_year_only_is_tuong_lai_not_estimate():
    ad = resolve_applicable_date("năm 2027 tôi nghỉ hưu", llm({"ngay": "2027", "su_kien": None}), T)
    assert (ad.value, ad.source, ad.requested) == (T, "tuong_lai", 20271231)


def test_today_itself_is_not_clamped():
    ad = resolve_applicable_date("ngày 14/12/2026 tôi nghỉ", llm({"ngay": "2026-12-14", "su_kien": None}), T)
    assert (ad.value, ad.source, ad.requested) == (T, "cau_hoi", None)


def test_document_reference_years_do_not_trigger():  # I3
    for q in ("Mức lương tối thiểu vùng I theo Nghị định 293/2025/NĐ-CP là bao nhiêu?",
              "NĐ 293/2025 quy định gì?", "Luật BHXH 2024 có gì mới?", "BLLĐ 2019 quy định thử việc thế nào?",
              "Bộ luật Lao động 2019 quy định nghỉ phép ra sao?", "Luật Bảo hiểm xã hội năm 2024 có gì mới?",
              "Thông tư 12/2025/TT-BLĐTBXH hướng dẫn gì?", "Luật số 41/2024/QH15 áp dụng cho ai?"):
        assert not mentions_time(q), q


def test_real_time_phrases_still_trigger_next_to_document_names():  # I3
    for q in ("năm 2019 tôi nghỉ việc", "hồi 2015 tôi đóng BHXH", "tháng 3/2020 tôi sinh con",
              "theo Luật BHXH 2024, năm 2019 tôi nghỉ việc thì sao", "luật thì năm 2019 tôi nghỉ việc",
              "theo NĐ 293/2025 thì tháng 3/2020 lương vùng I bao nhiêu"):
        assert mentions_time(q), q


def test_document_reference_only_question_skips_llm():  # I3
    called = []
    ad = resolve_applicable_date("Lương vùng I theo Nghị định 293/2025 là bao nhiêu?", lambda p, s: called.append(1), T)
    assert (ad.source, called) == ("mac_dinh", [])


def test_prompt_says_document_year_is_not_the_date():  # I3
    seen = {}
    def cap(prompt, schema):
        seen["p"] = prompt; return json.dumps({"ngay": None})
    resolve_applicable_date("năm 2019 tôi nghỉ việc theo BLLĐ 2019", cap, T)
    assert "tên hoặc số hiệu văn bản" in seen["p"] and "Nghị định 293/2025 là bao nhiêu\" -> {\"ngay\": null" in seen["p"]


def test_before_coverage_guard_on_llm_fallback():  # B: luoi an toan nhom E
    # LLM tra null nhung co dau hieu truoc moc du lieu -> tra nam truoc do (api se tu choi)
    ad = resolve_applicable_date("nghỉ việc theo Quyết định 176-HĐBT trước năm 1995", llm({"ngay": None}), T)
    assert (ad.value, ad.year) == (19941231, 1994)
    # LLM doc nham thanh tuong lai nhung van co dau hieu -> van ve nam truoc do
    ad2 = resolve_applicable_date("trước năm 1990 tôi đã nghỉ việc", llm({"ngay": "2030-01"}), T)
    assert ad2.value == 19891231
    # KHONG co dau hieu -> giu nguyen hanh vi cu (ve hom nay)
    ad3 = resolve_applicable_date("hồi 2024 tôi nghỉ việc", llm({"ngay": None}), T)
    assert (ad3.value, ad3.source) == (T, "mac_dinh")


def test_prompt_keeps_multidate_and_maternity_rules():  # A: chong hoi quy prompt (chi kiem tu khoa, chat luong can LLM)
    seen = {}
    def cap(prompt, schema):
        seen["p"] = prompt; return json.dumps({"ngay": None})
    resolve_applicable_date("làm IVF 6/2025, dự kiến sinh con 9/2026, hỏi chế độ thai sản", cap, T)
    assert "NGÀY SINH CON" in seen["p"]
    assert "mốc sớm nhất" in seen["p"]  # giu luat chong neo moc som nhat (noi gon sau ban va 2026-12-19)
