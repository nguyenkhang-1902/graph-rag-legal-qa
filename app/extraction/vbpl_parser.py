"""vbpl_parser.py (BHXH-P1-T2): adapter tu text da render cua trang chi
tiet vbpl.vn (CSDL quoc gia ve phap luat) sang `ParsedDocument` cua
`structure_parser.py`, cong them metadata van ban (so hieu, nam, ma hieu,
ngay hieu luc/het hieu luc).

Input KHONG phai HTML tho (xem Ruling 1, task-2-brief.md): crawler (T5,
Playwright) render trang roi lay text cua 2 tab:
  - `noi_dung_text`: tab "Noi dung" - toan van van ban, dung format ma
    `structure_parser.parse_document()` da ky vong (Chuong -> Dieu ->
    Khoan). Xem tests/fixtures/bhxh/vbpl-source-notes.md.
  - `thuoc_tinh_text`: tab "Thuoc tinh" - bang metadata dang nhan->gia
    tri ("So hieu", "Ngay co hieu luc", "Ngay het hieu luc", ...). Dinh
    dang chinh xac cua text sau khi Playwright render CHUA duoc xac minh
    voi corpus that (chua co crawler That, T5) - ham parse metadata o day
    du chiu duoc mot vai bien the pho bien ("Nhan: gia tri" tren cung
    dong, hoac "Nhan" roi gia tri o dong ke tiep khi render dang bang).

Constitution Dieu 1 (khong LLM o day - rule-based/regex) va "khong doan
bua": neu khong tim thay ngay hieu luc/het hieu luc o dau ca, tra ve
`None` - KHONG suy doan.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass

from app.extraction.doc_identity import build_doc_identity
from app.extraction.structure_parser import ParsedDocument, parse_document

logger = logging.getLogger(__name__)

# "Luat Bao hiem xa hoi so 41/2024/QH15" / "So hieu: 41/2024/QH15" ->
# (so="41", nam="2024", ma_hieu="QH15"). Ma hieu co the co gach ngang
# (vd "102/2017/NĐ-CP") nen cho phep chu + so + gach ngang.
_SO_HIEU_RE = re.compile(r"[Ss][ốôo]\s+(\d+)/(\d{4})/([A-Za-zĐđ0-9\-]+)")

# "ngay DD thang MM nam YYYY" (co dau tieng Viet, khong phan biet hoa/thuong).
_DATE_LONG_RE = re.compile(
    r"ng[àa]y\s+(\d{1,2})\s+th[áa]ng\s+(\d{1,2})\s+n[ăa]m\s+(\d{4})",
    re.IGNORECASE,
)
# "DD/MM/YYYY".
_DATE_SLASH_RE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")

_NGAY_HIEU_LUC_LABEL = "Ngày có hiệu lực"
_NGAY_HET_HIEU_LUC_LABEL = "Ngày hết hiệu lực"
_HIEU_LUC_ANCHOR_RE = re.compile(r"hi[ệe]u\s+l[ựu]c", re.IGNORECASE)

# Tab bar cua trang chi tiet vbpl.vn, xuat hien 2 lan (nav tren cung + ngay
# truoc noi dung tab dang mo); noi dung THAT nam sau lan CUOI. Cac tab o
# GIUA ("Lịch sử"... ) la optional qua regex, khong vo lai moi lan site them
# tab (bug 2026-11: them "Lịch sử" khien marker chuoi cu khong khop -> chrome
# + banner cookie "...số 91/2025/QH15..." o dau trang khong bi cat -> so hieu
# bi lay nham tu banner). O trong parse_vbpl_content (chokepoint chung cho
# CA ingest LAN embed) nen ca 2 duong parse cho ra doc_id nhat quan.
_TAB_BAR_RE = re.compile(
    r"Nội dung\nThuộc tính\nLược đồ\n(?:[^\n]+\n)*?Văn bản gốc\nTải về"
)


def _strip_page_chrome(body_text: str) -> str:
    """Cat bo "chrome" (banner cookie, breadcrumb, menu, tab bar, bang tom
    tat "Ngày có hiệu lực: --/Ngày cập nhật: ...") truoc noi dung THAT. Cat
    tai lan CUOI cua tab bar. Khong tim thay marker (trang doi cau truc hoac
    text da cat san) -> tra `body_text` nguyen ven, khong doan bua."""
    matches = list(_TAB_BAR_RE.finditer(body_text))
    if not matches:
        return body_text
    return body_text[matches[-1].end() :]


# Phan duoi van ban (cau thong qua + chu ky, "Noi nhan", footer trang + muc luc)
# khong thuoc Dieu nao. Khong cat thi no dinh vao Dieu cuoi, va phu luc mau hop
# dong ("Điều 5. Cam kết...", NĐ 188/2025) de len Dieu that cung so. Marker phai
# dung dau dong; \s+ vi vbpl co NBSP giua chu (74/2025 "Luật này\xa0được").
_DOCUMENT_END_RE = re.compile(
    r"(?m)^[^\S\n]*(?:Nơi\s+nhận:|(?:Bộ\s+)?[Ll]uật\s+này\s+(?:đã\s+)?được\s+Quốc\s+hội|TM\.\s+CHÍNH\s+PHỦ"
    r"|KT\.\s+BỘ\s+TRƯỞNG|BỘ\s+TRƯỞNG[^\S\n]*$|CƠ\s+SỞ\s+DỮ\s+LIỆU\s+QUỐC\s+GIA\s+VỀ\s+PHÁP\s+LUẬT)"
)


_ARTICLE_NO_RE = re.compile(r"(?m)^[^\S\n]*Điều\s+(\d+)\.")


def _strip_document_end(body_text: str) -> str:
    match = _DOCUMENT_END_RE.search(body_text)
    if not match:
        return body_text
    kept, tail = body_text[: match.start()], body_text[match.start() :]
    # Muc luc/phu luc chi lap lai so <= Dieu cuoi; so LON hon = marker trung giua than -> mat dieu that
    last_kept = max(map(int, _ARTICLE_NO_RE.findall(kept)), default=0)
    dropped = sorted({int(n) for n in _ARTICLE_NO_RE.findall(tail) if int(n) > last_kept})
    if dropped:
        logger.warning(
            "Cat phan duoi van ban tai %r lam mat Điều %s (sau Điều %d) - marker trung giua than van ban?",
            match.group(0).strip(), ", ".join(map(str, dropped)), last_kept,
        )
    return kept

# Cac nhan metadata KHAC co the xuat hien tren bang "Thuoc tinh"
# (vbpl-source-notes.md) - dung de CHAN cua so quet cua mot nhan lai
# gia tri cua nhan KE TIEP. Khong day du 100% (dinh dang that chua duoc
# xac minh - xem module docstring) nhung it nhat 2 nhan ngay (chinh no
# quan tam) luon nam trong danh sach nay nen khong the tran vao nhau.
_KNOWN_METADATA_LABELS = (
    "Số hiệu",
    "Loại văn bản",
    "Ngày ký xác thực",
    _NGAY_HIEU_LUC_LABEL,
    _NGAY_HET_HIEU_LUC_LABEL,
    "Cơ quan ban hành",
    "Người ký",
    "Ngành",
    "Lĩnh vực",
)

# Cua so ky tu quet sau mot nhan/anchor de tim ngay - du dai cho "ngay DD
# thang MM nam YYYY" hoac "DD/MM/YYYY" nam tren cung dong hoac dong ke tiep
# (bang thuoc tinh render dang "Nhan\nGia tri"). Day CHI la GIOI HAN TRAN
# (an toan khi khong co nhan nao khac o gan) - _extract_labeled_date con
# chan som hon o vi tri nhan KE TIEP neu tim thay, de khong bao gio doc
# nham gia tri cua truong khac (xem review round 1: cua so co dinh tung
# tran qua nhan ke tiep va lam "muon" nham ngay).
_LABEL_WINDOW = 60


@dataclass
class VbplDoc:
    """Ket qua adapter: `ParsedDocument` (T008) + metadata van ban rut ra
    tu 2 tab cua trang chi tiet vbpl.vn. `ngay_hieu_luc`/`ngay_het_hieu_luc`
    la `None` khi khong tim thay - khong bao gio doan bua."""

    parsed: ParsedDocument
    so: str
    nam: str
    ma_hieu: str
    ngay_hieu_luc: str | None
    ngay_het_hieu_luc: str | None


def _normalize_date(text: str) -> str | None:
    """"ngay DD thang MM nam YYYY" hoac "DD/MM/YYYY" (o bat ky dau trong
    `text`) -> ISO "YYYY-MM-DD". `None` neu khong tim thay dang nao."""
    if not text:
        return None
    match = _DATE_LONG_RE.search(text)
    if match:
        day, month, year = match.groups()
        return f"{year}-{int(month):02d}-{int(day):02d}"
    match = _DATE_SLASH_RE.search(text)
    if match:
        day, month, year = match.groups()
        return f"{year}-{int(month):02d}-{int(day):02d}"
    return None


def _extract_labeled_date(text: str, label: str) -> str | None:
    """Tim `label` (vd "Ngay co hieu luc") trong `text`, roi chuan hoa ngay
    trong PHAN GIUA `label` do va NHAN KE TIEP (bat ky nhan nao khac trong
    _KNOWN_METADATA_LABELS xuat hien sau no), gioi han tran boi
    _LABEL_WINDOW. Chan cung o vi tri nhan ke tiep la BAT BUOC: neu khong,
    gia tri rong/"--" cua `label` co the "muon" nham ngay cua truong KHAC
    nam ngay sau no trong text (xem review round 1 - day chinh la loi da
    sua, KHONG doan bua gia tri cho mot truong dang thieu).

    Dung cho `thuoc_tinh_text` dang bang nhan->gia tri; dinh dang render
    cu the chua duoc xac minh nen chi dua vao khoang cach ky tu, khong
    dua vao dau phan cach co dinh (":" / tab / xuong dong)."""
    if not text:
        return None
    idx = text.find(label)
    if idx == -1:
        return None
    start = idx + len(label)
    end = start + _LABEL_WINDOW
    for other_label in _KNOWN_METADATA_LABELS:
        if other_label == label:
            continue
        other_idx = text.find(other_label, start)
        if other_idx != -1:
            end = min(end, other_idx)
    window = text[start:end]
    return _normalize_date(window)


def _extract_ngay_hieu_luc(noi_dung_text: str, thuoc_tinh_text: str) -> str | None:
    """Uu tien `thuoc_tinh_text` ("Ngay co hieu luc"); neu khong co, roi
    thu cau mo dau trong `noi_dung_text` (vd "... co hieu luc ke tu ngay
    01 thang 7 nam 2025")."""
    from_thuoc_tinh = _extract_labeled_date(thuoc_tinh_text, _NGAY_HIEU_LUC_LABEL)
    if from_thuoc_tinh is not None:
        return from_thuoc_tinh

    anchor = _HIEU_LUC_ANCHOR_RE.search(noi_dung_text or "")
    if anchor is None:
        return None
    window = noi_dung_text[anchor.end() : anchor.end() + _LABEL_WINDOW]
    return _normalize_date(window)


def _extract_ngay_het_hieu_luc(thuoc_tinh_text: str) -> str | None:
    """Chi tu `thuoc_tinh_text` ("Ngay het hieu luc") - khong co nguon nao
    khac dang tin cay cho ngay het hieu luc. Gia tri "--" (van ban con
    hieu luc) chuan hoa tu nhien thanh `None` vi khong khop dang ngay nao."""
    return _extract_labeled_date(thuoc_tinh_text, _NGAY_HET_HIEU_LUC_LABEL)


def _parse_so_hieu(noi_dung_text: str, thuoc_tinh_text: str) -> tuple[str, str, str]:
    """Rut so/nam/ma_hieu tu "so hieu" dang "41/2024/QH15", uu tien
    `thuoc_tinh_text` (nguon metadata co cau truc) roi den `noi_dung_text`
    (cau mo dau van ban). Tra ("", "", "") neu khong tim thay o dau ca."""
    for text in (thuoc_tinh_text, noi_dung_text):
        if not text:
            continue
        match = _SO_HIEU_RE.search(text)
        if match:
            so, nam, ma_hieu = match.groups()
            return so, nam, ma_hieu
    return "", "", ""


def parse_vbpl_content(
    noi_dung_text: str,
    thuoc_tinh_text: str = "",
    *,
    so_hieu_hint: tuple[str, str, str] | None = None,
) -> VbplDoc:
    """Parse text da render cua trang chi tiet vbpl.vn thanh `VbplDoc`.

    `noi_dung_text`: text tab "Noi dung" (bat buoc) - dua qua
    `structure_parser.parse_document()` khong doi.
    `thuoc_tinh_text`: text tab "Thuoc tinh" (tuy chon, mac dinh rong) -
    nguon uu tien cho `so`/`nam`/`ma_hieu` va ngay hieu luc/het hieu luc.
    `so_hieu_hint`: (so, nam, ma_hieu) AUTHORITATIVE tu danh muc curated (vd
    rut tu URL slug, xem fetch_bhxh_corpus.so_hieu_from_slug). Khi co, no
    THANG tat ca: tab Thuoc tinh co the crawl that bai (rong) va body co the
    mo dau bang so hieu van ban DUOC DAN CHIEU (cross-ref/"Can cu") -> doan
    body sai doc_id. Hint loai bo ca hai rui ro cho corpus curated.
    """
    # Cat chrome truoc moi buoc parse: dam bao _parse_so_hieu khong vo nham
    # so hieu tu banner cookie, va ca ingest LAN embed (deu goi ham nay) cho
    # cung doc_id. Idempotent: text da sach -> khong tim thay marker -> no-op.
    noi_dung_text = _strip_document_end(_strip_page_chrome(noi_dung_text))
    noi_dung_text = re.sub(r"(?m)^(\s*)Điêu(?=\s+\d)", r"\1Điều", noi_dung_text)  # loi go vbpl (41/2024 Đ38)
    if so_hieu_hint is not None:
        so, nam, ma_hieu = so_hieu_hint
    else:
        so, nam, ma_hieu = _parse_so_hieu(noi_dung_text, thuoc_tinh_text)
    ngay_hieu_luc = _extract_ngay_hieu_luc(noi_dung_text, thuoc_tinh_text)
    ngay_het_hieu_luc = _extract_ngay_het_hieu_luc(thuoc_tinh_text)

    # doc_id SLUGIFIED (qua build_doc_identity - MOT noi duy nhat tinh doc_id
    # tu so hieu, dung CHUNG voi reference_extractor va app/ingest.py). Truoc
    # day dung "{so}-{nam}-{ma_hieu}" chua slugify -> article_id un-slugified
    # (vd "158-2025-NĐ-CP_dieu-5") KHONG khop target-id ma reference_extractor
    # sinh ra (build_doc_identity -> "158-2025-nd-cp_dieu-5") => cross-doc
    # REFERENCES treo, multi-hop khong chay (giai quyet Ruling 4 o P2).
    fallback_doc_id = (
        build_doc_identity(so, nam, ma_hieu).doc_id if so else ""
    )
    parsed = parse_document(noi_dung_text, fallback_doc_id=fallback_doc_id)

    return VbplDoc(
        parsed=parsed,
        so=so,
        nam=nam,
        ma_hieu=ma_hieu,
        ngay_hieu_luc=ngay_hieu_luc,
        ngay_het_hieu_luc=ngay_het_hieu_luc,
    )
