import json
from pathlib import Path

import pytest

from app.temporal.raw_overrides import apply_overrides, read_raw_text

CUT = "1. Hội đồng có trách nhiệm giúp Chính phủ,\n\n2. Hội đồng gồm đại diện"
RULE = {"tim": "giúp Chính phủ,\n", "thay": "giúp Chính phủ, Thủ tướng Chính phủ chỉ đạo.\n"}


def test_single_match_is_replaced():
    assert "Thủ tướng Chính phủ chỉ đạo.\n\n2." in apply_overrides(CUT, [RULE])


@pytest.mark.parametrize("text", ["không có đoạn nào", CUT + CUT])
def test_zero_or_many_matches_raise(text):
    with pytest.raises(ValueError, match="khop"):
        apply_overrides(text, [RULE], "doc")


def test_read_raw_text_applies_rule_file(tmp_path):
    (tmp_path / "doc.txt").write_text(CUT, encoding="utf-8")
    ov = tmp_path / "ov"
    ov.mkdir()
    (ov / "doc.json").write_text(json.dumps([RULE]), encoding="utf-8")
    assert "chỉ đạo" in read_raw_text(tmp_path / "doc.txt", ov)
    assert read_raw_text(tmp_path / "doc.txt", tmp_path / "none") == CUT


REAL_DIR = Path(__file__).resolve().parents[2] / "data" / "raw_overrides"
RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw" / "bhxh"


@pytest.mark.parametrize("rule_file", sorted(REAL_DIR.glob("*.json")), ids=lambda p: p.stem[:40])
def test_committed_rules_match_cached_raw(rule_file):
    rules = json.loads(rule_file.read_text(encoding="utf-8"))
    assert all({"tim", "thay", "nguon", "ly_do"} <= set(r) for r in rules)
    raw = RAW_DIR / f"{rule_file.stem}.txt"
    if not raw.exists():
        pytest.skip("raw vbpl chua tai (data/raw bi gitignore)")
    patched = read_raw_text(raw, REAL_DIR)
    assert all(r["thay"] in patched for r in rules)
