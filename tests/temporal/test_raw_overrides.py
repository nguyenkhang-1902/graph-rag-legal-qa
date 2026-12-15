import json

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
