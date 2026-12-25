from app.temporal.dates import OPEN_END, add_months, fmt_vn, to_int, to_iso


def test_roundtrip():
    assert to_int("2025-07-01") == 20250701
    assert to_iso(20250701) == "2025-07-01"


def test_fmt_vn_and_open_end():
    assert fmt_vn(20250701) == "01/07/2025"
    assert OPEN_END == 99991231


def test_add_months_clamps_day():
    assert add_months(20251231, -24) == 20231231
    assert add_months(20250331, -1) == 20250228
