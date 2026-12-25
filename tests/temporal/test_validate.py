# tests/temporal/test_validate.py
from app.temporal.dates import OPEN_END
from app.temporal.validate import validate_versions
from app.temporal.versions import DocSpan, Version

S = {"d": DocSpan("d", 20200101, OPEN_END)}
def v(tu, den, aid="d_dieu-1"):
    return Version(f"{aid}@{tu}", aid, "d", "1", tu, den, "goc", "x")

def test_contiguous_ok():
    assert validate_versions([v(20200101, 20250701), v(20250701, OPEN_END)], S) == []

def test_overlap_gap_empty_and_missing_start():
    errs = validate_versions([v(20200101, 20250801), v(20250701, OPEN_END),
                              v(20200101, 20200101, "d_dieu-2"), v(0, OPEN_END, "d_dieu-3")], S)
    assert any("chong lan" in e for e in errs)
    assert any("khoang rong" in e and "d_dieu-2" in e for e in errs)
    assert any("thieu ngay bat dau" in e and "d_dieu-3" in e for e in errs)

def test_gap_detected():
    assert any("ho" in e for e in validate_versions([v(20200101, 20210101), v(20220101, OPEN_END)], S))
