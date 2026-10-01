"""Tests cho resolver discover_vbpl - CHI cac ham THUAN (khong chay mang/
Playwright): parse metadata ket qua + import module. Phan click/search that
duoc xac minh bang chay tay end-to-end (co mang), khong o unit test."""
from scripts.discover_vbpl import parse_result_meta


def test_parse_result_meta_full():
    # Text that trich tu khoi <li> ket qua vbpl.vn (search "145/2020/NĐ-CP").
    text = (
        "Nghị định số 145/2020/NĐ-CP Quy định chi tiết ... quan hệ lao động "
        "PDF Lược đồ Tải về Trạng thái: Hết hiệu lực một phần "
        "Ngày ban hành: 14/12/2020 Ngày hiệu lực: 01/02/2021 Cơ quan..."
    )
    meta = parse_result_meta(text)
    assert meta["trang_thai"] == "Hết hiệu lực một phần"
    assert meta["ngay_ban_hanh"] == "14/12/2020"
    assert meta["ngay_hieu_luc"] == "01/02/2021"


def test_parse_result_meta_missing_fields_returns_none():
    meta = parse_result_meta("Nghị định vu vơ không có metadata")
    assert meta == {
        "trang_thai": None,
        "ngay_ban_hanh": None,
        "ngay_hieu_luc": None,
    }


def test_discover_vbpl_imports():
    import scripts.discover_vbpl as dv

    assert hasattr(dv, "search_vbpl") and hasattr(dv, "main")


def test_looks_like_so_hieu():
    from scripts.discover_vbpl import looks_like_so_hieu
    assert looks_like_so_hieu("145/2020/NĐ-CP")
    assert looks_like_so_hieu("41/2024/QH15")
    assert looks_like_so_hieu("60/2025/TT-BYT")
    assert not looks_like_so_hieu("lương tối thiểu vùng")
    assert not looks_like_so_hieu("Nghị định 145")


def test_politeness_constants_sane():
    # Politeness (tranh vbpl chan IP): phai co delay giua cac search + retry
    # co backoff cho load trang. Test khoa gia tri hop ly (khong test mang).
    from scripts.discover_vbpl import (
        SEARCH_DELAY_SECONDS,
        _LOAD_BACKOFF_SECONDS,
        _LOAD_RETRIES,
    )
    assert SEARCH_DELAY_SECONDS >= 1.0, "delay giua cac search phai du de khong bi chan"
    assert _LOAD_RETRIES >= 1 and _LOAD_BACKOFF_SECONDS >= 1.0


def test_keyword_from_slug_extracts_description():
    from scripts.discover_vbpl import keyword_from_slug
    slug = "thong-tu-so-20-2023-tt-bldtbxh-quy-dinh-muc-dieu-chinh-tien-luong-va-thu-nhap"
    kw = keyword_from_slug(slug)
    assert kw.startswith("quy dinh muc dieu chinh")
    assert "20" not in kw and "tt-bldtbxh" not in kw  # da bo phan dinh danh


def test_suggest_replacements_filters_current_and_excludes_old(monkeypatch):
    import scripts.discover_vbpl as dv
    fake = [
        {"title": "Thông tư số 20/2023/TT-BLĐTBXH ...", "trang_thai": "Hết hiệu lực toàn bộ", "url": "u0", "ngay_hieu_luc": "2024-01-01"},
        {"title": "Thông tư số 36/2021/TT-BLĐTBXH ...", "trang_thai": "Còn hiệu lực", "url": "u1", "ngay_hieu_luc": "2022-01-01"},
        {"title": "Thông tư số 99/2099/TT-X ...", "trang_thai": "Còn hiệu lực", "url": "u2", "ngay_hieu_luc": "2099-01-01"},
    ]
    monkeypatch.setattr(dv, "search_vbpl", lambda *a, **k: fake)
    out = dv.suggest_replacements("dieu chinh tien luong", exclude_so_hieu="20/2023/TT-BLĐTBXH")
    urls = {h["url"] for h in out}
    assert urls == {"u1", "u2"}  # bo cai het hieu luc; giu cai con hieu luc khac so hieu
