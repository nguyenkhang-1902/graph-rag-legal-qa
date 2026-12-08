# -*- coding: utf-8 -*-
"""Test 2 helper thuần của cơ chế trích dẫn [N] (T-generation-01)."""
from app.serving.api import _REFUSAL, _resolve_citations, _truncate_at_refusal


def test_truncate_cat_bo_phan_sau_tu_choi():
    ans = f"{_REFUSAL}\n\nNhưng theo Điều 129 Nghị định bịa..."
    assert _truncate_at_refusal(ans) == _REFUSAL


def test_truncate_giu_nguyen_khi_khong_tu_choi():
    ans = "Bạn được hưởng thai sản [1]."
    assert _truncate_at_refusal(ans) == ans


def test_resolve_map_so_khoi_ra_article_id():
    order = ["41-2024-qh15_dieu-50", "41-2024-qh15_dieu-58"]
    cited, rewritten = _resolve_citations("Điều kiện [1] và trợ cấp [2].", order)
    assert cited == order
    assert "(Điều 50, 41-2024-qh15)" in rewritten
    assert "(Điều 58, 41-2024-qh15)" in rewritten
    assert "[1]" not in rewritten and "[2]" not in rewritten


def test_resolve_bo_so_khoi_ngoai_pham_vi():
    order = ["41-2024-qh15_dieu-50"]
    cited, rewritten = _resolve_citations("Theo [1] và [9].", order)
    assert cited == ["41-2024-qh15_dieu-50"]
    assert "[9]" not in rewritten  # ngoài phạm vi -> gỡ


def test_resolve_khu_trung_khoi_lap_lai():
    order = ["x_dieu-1", "y_dieu-2"]
    cited, _ = _resolve_citations("[1] blah [1] blah [2]", order)
    assert cited == ["x_dieu-1", "y_dieu-2"]


def test_resolve_khong_co_trich_dan():
    cited, rewritten = _resolve_citations("Không có số khối.", ["x_dieu-1"])
    assert cited == []
    assert rewritten == "Không có số khối."
