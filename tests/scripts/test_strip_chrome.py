"""Regression: vbpl.vn them tab 'Lich su' vao tab bar + chen banner cookie
'Tuan theo Luat Bao ve du lieu ca nhan so 91/2025/QH15...' o dau trang.

Marker tab-bar cu khong con khop -> _strip_page_chrome tra nguyen trang
(con banner) -> _parse_so_hieu vo nham '91/2025/QH15' tu banner thay vi so
hieu that cua van ban. Hau qua: Luat BHXH 41/2024 ingest nham doc_id
91-2025-qh15, retrieval sup. Test nay ghim ca 2 lop: strip chrome + so hieu.
"""
from app.extraction.vbpl_parser import _strip_page_chrome, parse_vbpl_content

# Mo phong text da render cua trang vbpl.vn HIEN TAI: banner cookie (co
# 'so 91/2025/QH15') -> breadcrumb -> tab bar CO 'Lich su' -> noi dung that
# (so hieu that '41/2024/QH15' + Dieu 1). Sidecar Thuoc tinh de rong (dung
# truong hop crawl tab Thuoc tinh that bai -> phai suy tu noi dung).
_PAGE = """Tuân theo Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15, Bộ Tư pháp sử dụng cookie cần thiết để vận hành hệ thống.

Đồng ý
Từ chối
Trang chủ
>
Văn bản hợp nhất số 19/VBHN-VPQH 2026
Nội dung
Thuộc tính
Lược đồ
Lịch sử
Văn bản gốc
Tải về

LUẬT

BẢO HIỂM XÃ HỘI

Luật Bảo hiểm xã hội số 41/2024/QH15 ngày 29 tháng 6 năm 2024 của Quốc hội, có hiệu lực kể từ ngày 01 tháng 7 năm 2025.

Điều 1. Phạm vi điều chỉnh
Luật này quy định về bảo hiểm xã hội.

Điều 2. Đối tượng áp dụng
Áp dụng với người lao động.
"""


def test_strip_removes_cookie_banner_with_new_tab_bar():
    out = _strip_page_chrome(_PAGE)
    assert "Tuân theo Luật Bảo vệ dữ liệu cá nhân" not in out, (
        "banner cookie phai bi cat khi tab bar co them tab 'Lich su'"
    )
    assert "Điều 1. Phạm vi điều chỉnh" in out


def test_so_hieu_is_document_own_not_cookie_banner():
    # Truyen _PAGE THO (khong pre-strip): parse_vbpl_content phai tu cat
    # chrome -> ingest & embed (deu goi ham nay) dong bo doc_id.
    doc = parse_vbpl_content(_PAGE, "")
    assert (doc.so, doc.nam, doc.ma_hieu) == ("41", "2024", "QH15"), (
        f"phai lay so hieu that 41/2024/QH15, khong phai banner, "
        f"nhan duoc {doc.so}/{doc.nam}/{doc.ma_hieu}"
    )


# --- bug #2: sidecar Thuoc tinh rong -> body-parse vo nham so hieu van ban
# DUOC DAN CHIEU. Fix: so hieu AUTHORITATIVE tu URL slug curated. ----------

def test_so_hieu_from_slug_decree_and_consolidated():
    from scripts.fetch_bhxh_corpus import so_hieu_from_slug

    # Nghi dinh thuong: chi 1 cum so hieu.
    assert so_hieu_from_slug("nghi-dinh-so-12-2022-nd-cp-quy-dinh-xu-phat") == (
        "12", "2022", "nd-cp",
    )
    # Van ban hop nhat: 2 cum ("so-19-vbhn-vpqh-2026" + "so-41-2024-qh15")
    # -> cum luat nen (41-2024-qh15) la cai dung (khop gold eval).
    assert so_hieu_from_slug(
        "van-ban-hop-nhat-so-19-vbhn-vpqh-2026-hop-nhat-luat-bao-hiem-xa-hoi-so-41-2024-qh15"
    ) == ("41", "2024", "qh15")
    assert so_hieu_from_slug("khong-co-so-hieu") is None


def test_so_hieu_hint_overrides_body_cross_reference():
    # Body mo dau bang so hieu van ban DUOC DAN CHIEU (118/2021), KHONG phai
    # so hieu that cua van ban. Hint tu slug phai thang.
    body = (
        "Nội dung\nThuộc tính\nLược đồ\nLịch sử\nVăn bản gốc\nTải về\n"
        "Xử phạt theo quy định tại khoản 1 Điều 8 Nghị định số 118/2021/NĐ-CP.\n"
        "Điều 1. Phạm vi điều chỉnh\nNghị định này quy định xử phạt.\n"
    )
    doc = parse_vbpl_content(body, "", so_hieu_hint=("12", "2022", "nd-cp"))
    assert (doc.so, doc.nam, doc.ma_hieu) == ("12", "2022", "nd-cp")
    assert doc.parsed.doc_id == "12-2022-nd-cp"  # article_id prefix dung
