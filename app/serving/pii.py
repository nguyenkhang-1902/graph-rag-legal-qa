# -*- coding: utf-8 -*-
"""Che thông tin cá nhân trong tin nhắn trước mọi bước khác của `/chat`.

Một chiều: không giữ bảng khôi phục. Dãy số trần không bắt đầu bằng 0 chỉ bị che khi có
từ ngữ cảnh đứng gần (lương, ngày tháng phải còn nguyên để bot trả lời). Lý do chọn, số đo và
giới hạn: docs/che-thong-tin-ca-nhan.md.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

from app.retrieval.lay_terms import fold_accents

_EMAIL_RE = re.compile(r"[\w.%+-]{1,64}@[\w-]+(?:\.[\w-]+)+")
_BHYT_RE = re.compile(r"(?<!\w)(?:[A-Z]{2}[ -]?|[A-Za-z]{2})\d(?:[ -]?\d){12}(?!\d)")
_SEP = r"[\s.()/-]{0,3}"
_PHONE_RE = re.compile(
    rf"(?<![\d+])(?<!\d\.)(?:\(?\+84\)?(?:\(0\))?|84(?=(?: ?\d){{9}}(?!\d))|\(?0){_SEP}"
    rf"(?:3{_SEP}[2-9]|5{_SEP}[25689]|7{_SEP}[06-9]|8{_SEP}[1-9]|9{_SEP}\d|2{_SEP}\d{_SEP}\d)"
    rf"(?:{_SEP}\d){{7}}(?!\d)"
)
# Tiền không bắt đầu bằng 0 nên dãy dài bắt đầu bằng 0 che được mà không cần từ ngữ cảnh.
_CCCD_RE = re.compile(r"(?<!\d)(?<!\d\.)0\d\d(?:[ .-]?\d{3}){3}(?!\d)")
_LEADING_ZERO_RE = re.compile(r"(?<!\d)0\d{8,18}(?!\d)")
# Dãy tách nhóm (từ 9 chữ số) hoặc dãy liền.
_NUMBER_RE = re.compile(
    r"(?<!\d)(?<!\d\.)(?:(?=(?:\d[ .-]{0,3}){9})\d{2,6}(?:[ .-]{1,3}\d{2,6}){1,6}|\d{6,19}(?:-\d{3})?)(?!\d)"
)

_BANK = r"ngan hang|[a-z]{0,12}bank|bidv|vcb|tcb|acb"
_CONTEXT = (
    r"(?<![a-z])(?:(?P<CCCD>cccd|can cuoc(?: cong dan)?|dinh danh)"
    r"|(?P<CMND>cmnd|cmt|cmtnd|chung minh(?: nhan dan| thu)?)"
    r"|(?P<MST>mst|ma so thue|ma thue)|(?P<BHYT>bhyt|bao hiem y te)|(?P<BHXH>bhxh|so so|bao hiem(?: xa hoi)?)"
    rf"|(?P<STK>stk|tk|tai khoan|so the)|(?P<BANK>{_BANK})"
    r"|(?P<SDT>sdt|dt|dien thoai|di dong|zalo|lien he))(?![a-z])"
)
_CONTEXT_RE = re.compile(_CONTEXT)
_CONTEXT_AFTER_RE = re.compile(r"\s*(?:\(|la\s)\s*(?:(?:so|ma|the) )*" + _CONTEXT + r"(?![\s:]*[\d\[])")
_CONTEXT_WINDOW = 45
# Chữ được phép chen giữa từ chỉ giấy tờ và số mà vẫn tính là "đứng sát".
_FILLER_RE = re.compile(
    r"(?:[^a-z\d]|(?<![a-z])(?:so|ma|cua|toi|em|minh|anh|chi|vo|chong|la|cu|moi|ca nhan|cong ty"
    rf"|{_BANK})(?![a-z]))*"
)
# Xét trên chữ còn dấu: bỏ dấu thì "nhận"/"nhân", "đóng"/"động" lẫn nhau.
_MONEY_WORD_RE = re.compile(
    r"(?<!\w)(?:lương|luong|thu nhập|thu nhap|mức|muc|nhận|(?<!ca )nhan(?! vien)|đóng|(?<!hop )(?<!lao )dong"
    r"|trợ cấp|tro cap|số tiền|so tien)(?!\w)",
    re.IGNORECASE,
)
_CURRENCY_RE = re.compile(r"\s*(?:vnđ|vnd|đồng(?! (?:thời|nghiệp|ý))|đ)(?!\w)", re.IGNORECASE)
_LIST_SEPARATOR_RE = re.compile(r"\s*(?:[,;/-]|va|hoac|hay)?\s*")

_LENGTHS = {"CCCD": (9, 12), "CMND": (9, 12), "MST": (10, 13), "BHXH": (10,), "BHYT": (10,), "SDT": (9, 10)}
_MIN_LENGTH = {"STK": 6, "BANK": 6, "BHXH": 10, "BHYT": 10}
_LABELS = {"SDT": "SĐT", "BANK": "STK"}


@lru_cache(maxsize=4096)
def _fold_char(char: str) -> str:
    if char in "–—−‑_":
        return "-"
    return " " if char == "\xa0" else (fold_accents(char) + " ")[0]


def _digits(raw: str) -> str:
    return re.sub(r"\D", "", raw)


def _is_date(raw: str) -> bool:
    groups = re.findall(r"\d+", raw)
    years = [g for g in groups if re.fullmatch(r"(?:19|20)\d\d", g)]
    return bool(years) and all(g in years or len(g) <= 2 for g in groups)


def _is_money(raw: str, following: str, after_money_word: bool) -> bool:
    digits = _digits(raw)
    if digits[0] == "0":
        return False
    return (
        bool(re.fullmatch(r"\d{1,3}(?:\.\d{3})+", raw))
        or len(digits) <= 10 and (digits.endswith("000") or bool(_CURRENCY_RE.match(following)))
        or len(digits) <= 9 and after_money_word
    )


def _cut_to_length(raw: str, kind: str) -> str:
    """Bỏ các nhóm thừa phía sau: '123 456 789 45' là CMND 9 số rồi tới tuổi."""
    lengths = _LENGTHS.get(kind, ())
    if kind in ("CCCD", "CMND") and raw[0] != "0":
        lengths = (9,)  # số định danh 12 chữ số luôn bắt đầu bằng 0
    ends = [m.end() for m in re.finditer(r"\d+", raw) if len(_digits(raw[:m.end()])) in lengths]
    return raw[:ends[-1]] if ends else raw


def _numbers_with_context(text: str, folded: str):
    pos = prev_end = 0
    prev_kind = None
    while m := _NUMBER_RE.search(folded, pos):
        start, pos = m.span()
        # Không nhìn qua số đã che hay nhãn có sẵn: từ ngữ cảnh ở đó đã có chủ.
        window = max(prev_end, start - _CONTEXT_WINDOW, folded.rfind("]", 0, start) + 1)
        hits = list(_CONTEXT_RE.finditer(folded, window, start))
        after = _CONTEXT_AFTER_RE.match(folded, pos)
        near = [h for h in hits if _FILLER_RE.fullmatch(folded, h.end(), start)] or ([after] if after else [])
        near_id = [h for h in near if h.lastgroup != "BANK"]
        in_list = False
        if hits or near:
            kind = (near_id or hits or near)[-1].lastgroup
        elif prev_kind and _LIST_SEPARATOR_RE.fullmatch(folded, prev_end, start) and not _PHONE_RE.match(folded, start):
            kind, in_list = prev_kind, True
        else:
            continue
        raw = _cut_to_length(m.group(), kind)
        end = start + len(raw)
        size = len(_digits(raw))
        if size < (9 if in_list else _MIN_LENGTH.get(kind, 9)) or _is_date(raw):
            continue
        money_word = _MONEY_WORD_RE.search(text, hits[-1].end() if hits else window, start)
        certain = near_id or (in_list and size >= 10)
        if not certain and _is_money(raw, text[end:end + 12], bool(money_word)):
            continue
        pos = prev_end = end
        prev_kind = kind
        yield start, end, _LABELS.get(kind, kind)


def _find_all(regex: re.Pattern, text: str, label: str):
    return ((*m.span(), label) for m in regex.finditer(text) if not _is_date(m.group()))


def mask_pii(text: str) -> str:
    """Thay email, SĐT, CCCD, CMND, STK, MST, mã BHXH, thẻ BHYT và dãy số dài bắt đầu bằng 0
    bằng nhãn `[LOẠI]`."""
    nfc = unicodedata.normalize("NFC", text)
    # Bỏ dấu từng ký tự: `folded` dài đúng bằng `nfc` nên vị trí khớp nhau.
    folded = "".join(map(_fold_char, nfc))
    masked, spans = nfc, []
    for find in (
        lambda: _find_all(_EMAIL_RE, masked, "EMAIL"),
        lambda: _find_all(_BHYT_RE, masked, "BHYT"),
        lambda: _numbers_with_context(masked, folded),
        lambda: _find_all(_PHONE_RE, folded, "SĐT"),
        lambda: _find_all(_CCCD_RE, folded, "CCCD"),
        lambda: _find_all(_LEADING_ZERO_RE, folded, "ID"),
    ):
        # Bôi kín chỗ đã nhận (giữ nguyên độ dài) để mẫu sau không khớp chồng lên.
        for start, end, label in list(find()):
            spans.append((start, end, label))
            masked, folded = (f"{t[:start]}{']' * (end - start)}{t[end:]}" for t in (masked, folded))
    for start, end, label in sorted(spans, reverse=True):
        nfc = f"{nfc[:start]}[{label}]{nfc[end:]}"
    return nfc if spans else text
