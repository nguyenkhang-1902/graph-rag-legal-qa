# -*- coding: utf-8 -*-
"""Test 2 helper thuần của cơ chế trích dẫn [N] (T-generation-01)."""
import pytest

import app.serving.api as api
from app.serving.api import (
    _REFUSAL, _VBPL_NOISE, _ArticleContext, _bogus_block_refs, _hyde_query,
    _numbered_blocks, _resolve_citations, _truncate_at_refusal,
)


def _ctx(aid, content):
    return _ArticleContext(article_id=aid, is_external=False, content=content, is_preview=False)


def test_khoi_dai_bi_cat_va_bo_nhieu_vbpl(monkeypatch):
    monkeypatch.setattr(api.config, "MAX_BLOCK_CHARS", 50)
    ctxs = {"a_dieu-1": _ctx("a_dieu-1", f"Mở đầu. {_VBPL_NOISE} " + "x" * 500)}
    out = _numbered_blocks(ctxs, ["a_dieu-1"])
    assert _VBPL_NOISE not in out
    assert len(out.split("\n", 1)[1]) == 50  # than khoi cat dung tran


def test_merge_entry_points_xen_ke_khong_de_query_thuat_ngu_lan_at():
    from app.retrieval.entry_point import EntryPointResult as E
    q = [E("q1", 0.70), E("q2", 0.65)]
    t = [E("t1", 0.95), E("t2", 0.92), E("q1", 0.90)]
    out = api._merge_entry_points(q, t, 3)
    assert [e.article_id for e in out] == ["q1", "t1", "q2"]  # q2 van con du diem thap


def test_go_trich_dan_chi_tu_cum_tu_choi_tro_di_cung_dong():
    ans = "Mức hưởng 75% [2]; về tiền thuốc chưa tìm thấy quy định cụ thể trong dữ liệu [1][3]."
    out = api._strip_refusal_citations(ans)
    assert "[2]" in out and "[1]" not in out and "[3]" not in out


def test_bogus_refs_bo_qua_nam_trong_ngoac():
    assert _bogus_block_refs("Từ năm [2026] mức hưởng [1].", 3) == []


def test_go_trich_dan_tren_dong_tu_choi_mot_phan():
    ans = "Trợ cấp ốm đau 75% [2].\nVề tiền thuốc, chưa tìm thấy quy định cụ thể trong dữ liệu [1][2][3]."
    out = api._strip_refusal_citations(ans)
    assert out.split("\n")[0] == "Trợ cấp ốm đau 75% [2]."  # dong tra loi giu nguyen
    assert "[1]" not in out.split("\n")[1] and "[3]" not in out


def test_bogus_refs_chi_dem_so_ngoai_pham_vi():
    assert _bogus_block_refs("[1] a [10] b [11] c [0] [100] [11]", 10) == [0, 11, 100]
    assert _bogus_block_refs("[1][2] hợp lệ", 2) == []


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


# --- HyDE (_hyde_query) ---

def test_hyde_tat_tra_nguyen_cau_hoi(monkeypatch):
    monkeypatch.setattr(api.config, "HYDE_ENABLED", False)
    assert _hyde_query("Nghỉ hưu non bị trừ bao nhiêu?") == "Nghỉ hưu non bị trừ bao nhiêu?"


def test_hyde_bat_ghep_cau_gia_dinh(monkeypatch):
    monkeypatch.setattr(api.config, "HYDE_ENABLED", True)
    monkeypatch.setattr(api, "_call_ollama", lambda p: "Tỷ lệ hưởng lương hưu bị giảm 2% mỗi năm nghỉ trước tuổi.")
    out = _hyde_query("Nghỉ hưu non bị trừ bao nhiêu?")
    assert out.startswith("Nghỉ hưu non bị trừ bao nhiêu?\n")
    assert "Tỷ lệ hưởng" in out  # văn phong luật được ghép vào


def test_hyde_ollama_loi_fallback_cau_goc(monkeypatch):
    monkeypatch.setattr(api.config, "HYDE_ENABLED", True)
    def _boom(p):
        raise RuntimeError("ollama down")
    monkeypatch.setattr(api, "_call_ollama", _boom)
    assert _hyde_query("abc") == "abc"


def test_hyde_cau_gia_rong_tra_cau_goc(monkeypatch):
    monkeypatch.setattr(api.config, "HYDE_ENABLED", True)
    monkeypatch.setattr(api, "_call_ollama", lambda p: "   ")
    assert _hyde_query("abc") == "abc"


def test_dong_dau_chi_toan_trich_dan_don_bi_bo_khi_than_bai_con_trich_dan():
    ans = "[1][2][3][4][5][6][7][8][9][10]\nĐược hưởng 75% lương [2]."
    assert api._collapse_citation_dumps(ans) == "Được hưởng 75% lương [2]."


def test_dong_don_duy_nhat_mang_trich_dan_thi_giu_3_khoi_dau():
    ans = "[1][2][3][4][5]\nĐược hưởng 75% lương."
    assert api._collapse_citation_dumps(ans) == "[1][2][3]\nĐược hưởng 75% lương."


def test_chuoi_don_giua_cau_cat_con_3_va_cau_van_doc_duoc():
    ans = "Theo [1], [2], [3], [4], [5] và [8], bạn được nghỉ."
    assert api._collapse_citation_dumps(ans) == "Theo [1], [2], [3], bạn được nghỉ."


def test_toi_da_3_trich_dan_lien_nhau_giu_nguyen():
    ans = "[4][5] Công ty phải bồi thường [1], [2] và [3]."
    assert api._collapse_citation_dumps(ans) == ans


def test_nam_trong_ngoac_khong_bi_coi_la_chuoi_don():
    ans = "Áp dụng các năm [2025], [2026], [2027], [2028] [1]."
    assert api._collapse_citation_dumps(ans) == ans


def test_cited_doc_ids_slug_tran_duoc_tinh_la_trich_dan():
    assert api._cited_doc_ids("Theo [65-2020-nd-cp] thi...") == {"65-2020-nd-cp"}


def test_cited_doc_ids_article_id_khong_sinh_slug_thua():
    assert api._cited_doc_ids("xem 41-2024-qh15_dieu-70.") == {"41-2024-qh15"}


def test_cited_doc_ids_trich_dan_da_resolve_khong_sinh_slug_thua():
    assert api._cited_doc_ids("(Điều 3, 25-2008-qh12)") == {"25-2008-qh12"}


def test_cited_doc_ids_bat_slug_viet_hoa():
    from app.serving.api import _cited_doc_ids
    assert _cited_doc_ids("Theo [65-2020-NĐ-CP] thì...") == {"65-2020-nd-cp"}


_R = "Chưa tìm thấy quy định cụ thể trong dữ liệu"


def test_dong_tu_choi_tron_o_cuoi_bi_bo_khi_da_tra_loi_co_trich_dan():
    ans = f"HĐ xác định thời hạn chỉ ký tối đa 2 lần [1].\n\n{_R}"
    assert api._drop_bare_refusal(ans) == "HĐ xác định thời hạn chỉ ký tối đa 2 lần [1]."


def test_bien_the_tron_ngoac_cham_ngoai_phan_va_N_dinh_kem_deu_bi_bo():
    for tail in (f"[{_R}]", f"{_R}.", f"{_R} [ngoài phần ].", f"[2] {_R}", f"{_R}   "):
        assert api._drop_bare_refusal(f"Được nghỉ 6 tháng [2].\n{tail}") == "Được nghỉ 6 tháng [2]."


def test_cau_hoi_nhieu_y_tu_choi_co_neu_y_thieu_duoc_giu():
    ans = f"1. Mức hưởng là 75% [1].\n2. {_R} về việc rút tiền ký quỹ khi doanh nghiệp giải thể."
    assert api._drop_bare_refusal(ans) == ans


def test_tu_choi_tron_giu_khi_khong_con_trich_dan_nao():
    ans = f"Luật không nói rõ trường hợp này.\n{_R}"
    assert api._drop_bare_refusal(ans) == ans


def test_tu_choi_toan_phan_giu_nguyen():
    assert api._drop_bare_refusal(_R) == _R


def test_tu_choi_tron_giua_dong_co_noi_dung_khac_thi_chi_cat_cum_tu_choi():
    ans = f"Theo [3] được hưởng trợ cấp. {_R}"
    assert api._drop_bare_refusal(ans) == "Theo [3] được hưởng trợ cấp."


def test_tu_choi_tron_la_cau_tra_loi_cua_y_co_tieu_de_duoc_giu():
    xuong_dong = f"1. Về mức hưởng: 75% lương [1].\n2. Về tiền ký quỹ:\n{_R}"
    cung_dong = f"1. Về mức hưởng: 75% lương [1].\n2. Về tiền ký quỹ: {_R}."
    assert api._drop_bare_refusal(xuong_dong) == xuong_dong
    assert api._drop_bare_refusal(cung_dong) == cung_dong


@pytest.mark.parametrize("tail, kept", [
    (" về X. Tuy nhiên, theo [1], nam nghỉ hưu khi đủ 60 tuổi.", " về X. Tuy nhiên, theo [1], nam nghỉ hưu khi đủ 60 tuổi."),
    (" về X [2]. Tuy nhiên, theo [1], đủ 60 tuổi [3].", " về X. Tuy nhiên, theo [1], đủ 60 tuổi [3]."),
    (" về X [1][2].", " về X."),
    (" về X [2]. **Tuy nhiên**, đủ 60 tuổi [1].", " về X. **Tuy nhiên**, đủ 60 tuổi [1]."),
    (" về X. [1][2]", " về X. "),
    (" về mức 1.800.000 đồng [1].", " về mức 1.800.000 đồng."),
])
def test_go_trich_dan_chi_trong_cau_tu_choi(tail, kept):
    """Loi that (2026-12-28): cau tra loi that dung cung dong bi go mat [N]."""
    out = api._strip_refusal_citations(api._REFUSAL + tail)
    assert out.replace(" .", ".") == api._REFUSAL + kept
