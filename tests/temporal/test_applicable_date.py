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
