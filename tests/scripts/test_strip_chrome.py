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
