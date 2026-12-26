import pytest

from scripts.product_eval.stats import ty_le, wilson


def test_wilson_known_value():
    lo, hi = wilson(50, 100)
    assert lo == pytest.approx(0.4038, abs=1e-4) and hi == pytest.approx(0.5962, abs=1e-4)


def test_wilson_zero_successes_keeps_upper_bound_above_zero():
    lo, hi = wilson(0, 10)
    assert lo == 0.0 and hi == pytest.approx(0.2775, abs=1e-4)


def test_wilson_all_successes_keeps_lower_bound_below_one():
    lo, hi = wilson(10, 10)
    assert hi == 1.0 and lo == pytest.approx(0.7225, abs=1e-4)


def test_wilson_empty_sample_is_uninformative():
    assert wilson(0, 0) == (0.0, 1.0)


@pytest.mark.parametrize("k,n", [(-1, 5), (6, 5), (1, -1)])
def test_wilson_rejects_impossible_counts(k, n):
    with pytest.raises(ValueError):
        wilson(k, n)


def test_ty_le_reports_n_and_interval():
    r = ty_le(2, 200)
    assert r["k"] == 2 and r["n"] == 200 and r["ty_le"] == pytest.approx(0.01)
    assert r["ci95"][0] < 0.01 < r["ci95"][1]
    assert ty_le(0, 0)["ty_le"] is None
