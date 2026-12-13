import json

import pytest

from app.serving.decompose import Analysis, analyze, looks_multi_part


@pytest.mark.parametrize(
    "question, expected",
    [
        ("Nghỉ phép năm được bao nhiêu ngày?", False),
        ("Làm hầm lò tối đa mấy tiếng và nghỉ phép bao nhiêu ngày?", True),
        ("Thử việc bao lâu? Lương thử việc bao nhiêu?", True),
        ("Em có được nghỉ hay phải đi làm?", True),
        ("Vậy tháng này em được bao nhiêu?", False),  # "Vậy" không phải "và"
    ],
)
def test_looks_multi_part(question, expected):
    assert looks_multi_part(question) is expected


def _fake(payload):
    calls = []

    def call(prompt, schema):
        calls.append((prompt, schema))
        return payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)

    return call, calls


def test_analyze_independent_parts_with_profile():
    call, calls = _fake({"loai": "doc_lap", "cac_y": [" Ý một? ", "Ý hai?"], "ho_so": "nữ, sinh 1990"})
    result = analyze("Câu gốc", call, max_parts=4)
    assert result == Analysis("doc_lap", ["Ý một?", "Ý hai?"], "nữ, sinh 1990", False)
    assert "Câu gốc" in calls[0][0] and calls[0][1]["required"]


def test_analyze_single_or_one_part_means_don():
    call, _ = _fake({"loai": "doc_lap", "cac_y": ["Chỉ một ý?"], "ho_so": ""})
    assert analyze("Q", call, max_parts=4).kind == "don"
    call, _ = _fake({"loai": "don", "cac_y": [], "ho_so": ""})
    assert analyze("Q", call, max_parts=4) == Analysis("don", ["Q"], "", False)


def test_analyze_truncates_overflow():
    call, _ = _fake({"loai": "doc_lap", "cac_y": ["a?", "b?", "c?", "d?", "e?"], "ho_so": ""})
    result = analyze("Q", call, max_parts=4)
    assert result.parts == ["a?", "b?", "c?", "d?"] and result.overflow


@pytest.mark.parametrize("payload", ["not json", {"loai": "khac", "cac_y": ["a", "b"]}, {"cac_y": "a"}])
def test_analyze_bad_output_returns_none(payload):
    call, _ = _fake(payload)
    assert analyze("Q", call, max_parts=4) is None


def test_analyze_call_error_returns_none():
    def boom(prompt, schema):
        raise TimeoutError

    assert analyze("Q", boom, max_parts=4) is None
