# -*- coding: utf-8 -*-
"""Che thông tin cá nhân trong tin nhắn trước mọi bước khác của `/chat`.

Một chiều: không giữ bảng khôi phục. Dãy số trần chỉ bị che khi có từ ngữ cảnh
đứng gần (lương, ngày tháng phải còn nguyên để bot trả lời). Lý do chọn, số đo và
giới hạn: docs/che-thong-tin-ca-nhan.md.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

from app.retrieval.lay_terms import fold_accents

_EMAIL_RE = re.compile(r"[\w.%+-]{1,64}@[\w-]+(?:\.[\w-]+)+")
_BHYT_RE = re.compile(r"(?<!\w)(?:[A-Z]{2}[ -]?|[A-Za-z]{2})\d(?:[ -]?\d){12}(?!\d)")
_SEP = r"[\s.()-]{0,3}"
_PHONE_RE = re.compile(
    rf"(?<![\d+])(?<!\d\.)(?:\(?\+?84\)?(?:\(0\))?|\(?0){_SEP}"
    rf"(?:3{_SEP}[2-9]|5{_SEP}[25689]|7{_SEP}[06-9]|8{_SEP}[1-9]|9{_SEP}\d|2{_SEP}\d{_SEP}\d)"
    rf"(?:{_SEP}\d){{7}}(?!\d)"
)
# Dãy tách nhóm (từ 9 chữ số) hoặc dãy liền.
_NUMBER_RE = re.compile(
    r"(?<!\d)(?<!\d\.)(?:(?=(?:\d[ \xa0.-]{0,3}){9})\d{2,6}(?:[ \xa0.-]{1,3}\d{2,6}){1,6}|\d{6,19}(?:-\d{3})?)(?!\d)"
)
_CONTEXT = (
    r"(?<![a-z])(?:(?P<CCCD>cccd|can cuoc|dinh danh)|(?P<CMND>cmnd|cmt|cmtnd|chung minh)"
    r"|(?P<MST>mst|ma so thue|ma thue)|(?P<BHYT>bhyt|bao hiem y te)|(?P<BHXH>bhxh|so so|bao hiem(?: xa hoi)?)"
    r"|(?P<STK>stk|tk|tai khoan|so the|ngan hang|[a-z]{0,12}bank|bidv|vcb|tcb|acb)"
    r"|(?P<SDT>sdt|dt|dien thoai|di dong|zalo|lien he))(?![a-z])"
)
_CONTEXT_RE = re.compile(_CONTEXT)
_CONTEXT_AFTER_RE = re.compile(r"\s*(?:\(|la\s)\s*(?:(?:so|ma|the) )*" + _CONTEXT)
_CONTEXT_WINDOW = 45
_LIST_SEPARATOR_RE = re.compile(r"\s*(?:[,;/]|va|hoac|hay)\s*")
_CURRENCY_RE = re.compile(r"\s*(?:vnđ|vnd|đồng(?! (?:thời|nghiệp|ý))|đ)(?!\w)", re.IGNORECASE)


@lru_cache(maxsize=4096)
def _fold_char(char: str) -> str:
    return (fold_accents(char) + " ")[0]


def _is_date(raw: str) -> bool:
    groups = re.findall(r"\d+", raw)
    years = [g for g in groups if re.fullmatch(r"(?:19|20)\d\d", g)]
    return bool(years) and all(g in years or len(g) <= 2 for g in groups)


def _is_money(raw: str, following: str) -> bool:
    digits = re.sub(r"\D", "", raw)
    if digits[0] == "0" or len(digits) > 10:
        return False
    return digits.endswith("000") or bool(_CURRENCY_RE.match(following))


def _numbers_with_context(text: str, folded: str):
    prev_end, prev_kind = 0, None
    for m in _NUMBER_RE.finditer(folded):
        before = folded[max(prev_end, m.start() - _CONTEXT_WINDOW):m.start()]
        hit = None
        for hit in _CONTEXT_RE.finditer(before):
            pass  # giữ từ ngữ cảnh gần dãy số nhất
        # Có ngoặc vuông ở giữa = từ ngữ cảnh đó đã thuộc về một nhãn che trước.
        if hit and re.search(r"[\[\]]", before[hit.end():]):
            hit = None
        hit = hit or _CONTEXT_AFTER_RE.match(folded, m.end())
        if hit:
            kind = hit.lastgroup
        elif prev_kind and _LIST_SEPARATOR_RE.fullmatch(folded[prev_end:m.start()]):
            kind = prev_kind
        else:
            continue
        if len(re.sub(r"\D", "", m.group())) < (6 if kind == "STK" else 9):
            continue
        if _is_date(m.group()) or _is_money(m.group(), text[m.end():m.end() + 12]):
            continue
        prev_end, prev_kind = m.end(), kind
        yield *m.span(), "SĐT" if kind == "SDT" else kind


def mask_pii(text: str) -> str:
    """Thay email, SĐT, CCCD, CMND, STK, MST, mã BHXH, thẻ BHYT bằng nhãn `[LOẠI]`."""
    # NFC rồi bỏ dấu từng ký tự: `folded` dài đúng bằng `nfc` nên vị trí khớp nhau.
    nfc = unicodedata.normalize("NFC", text)
    folded = "".join(map(_fold_char, nfc))
    spans = [(*m.span(), "EMAIL") for m in _EMAIL_RE.finditer(nfc)]
    spans += [(*m.span(), "BHYT") for m in _BHYT_RE.finditer(nfc)]
    spans += _numbers_with_context(nfc, folded)
    spans += [(*m.span(), "SĐT") for m in _PHONE_RE.finditer(folded) if not _is_date(m.group())]

    chosen: list[tuple[int, int, str]] = []
    for start, end, label in spans:  # loại đứng trước thắng khi chồng lấn
        if all(end <= s or e <= start for s, e, _ in chosen):
            chosen.append((start, end, label))
    for start, end, label in sorted(chosen, reverse=True):
        nfc = f"{nfc[:start]}[{label}]{nfc[end:]}"
    return nfc if chosen else text
