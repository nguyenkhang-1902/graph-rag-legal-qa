# -*- coding: utf-8 -*-
"""Che thông tin cá nhân trong tin nhắn trước mọi bước khác của `/chat`.

Một chiều: không giữ bảng khôi phục. Các mẫu ở đây nhận ra số giấy tờ để gắn đúng nhãn; số nào chúng bỏ qua
thì `pii_strict` che nốt, trừ khi chắc chắn là tiền, ngày, tuổi, số hiệu luật... Lý do chọn, số đo và giới hạn:
docs/che-thong-tin-ca-nhan.md.
"""
from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

from app.retrieval.lay_terms import fold_accents
from app.serving.pii_strict import find_addresses, find_passports, find_plates, find_spoken, find_unsure

# Kể cả kiểu né máy quét: "ten @ gmail . com", "ten[at]congty.vn", "ten a còng gmail chấm com".
_EMAIL_RE = re.compile(
    r"[\w.%+-]{1,64}(?: ?@ ?| ?[\[(](?:at|a)[\])] ?| (?:a còng|a cong|a móc|a moc) )[\w-]+(?:(?: ?\.(?! [A-ZĐ]) ?| (?:chấm|cham|dot) | ?[\[(]dot[\])] ?)[\w-]{2,})+",
)
_BHYT_RE = re.compile(r"(?<![\w-])(?!MB )(?:[A-Z]{2}[ .-]?|[A-Za-z]{2})\d[ .-]?\d\d[ .-]?\d\d[ .-]?\d{3}[ .-]?\d{5}(?!\d)")
_SEP = r"[\s.,()/-]{0,3}"
# Không bắt đầu ở giữa một số tiền tách nhóm: "098.500.000" trong "1.098.500.000".
_START = r"(?<!\d)" + "".join(rf"(?<!(?<!\d)\d{{{n}}}[.,](?=\d{{3}}(?!\d)))" for n in (1, 2, 3))
_PHONE_RE = re.compile(
    rf"(?<!\+){_START}(?:\(?\+84\)? ?(?:\(0\))?|84(?=(?:[ -]?\d){{9}}(?!\d))|\(?0){_SEP}"
    rf"(?:3{_SEP}[2-9]|5{_SEP}[25689]|7{_SEP}[06-9]|8{_SEP}[1-9]|9{_SEP}\d|2{_SEP}\d{_SEP}\d)"
    rf"(?:{_SEP}\d){{7}}(?!\d)"
)
_INTL_PHONE_RE = re.compile(r"\(?\+\d{1,3}\)?(?:[ .()-]{0,3}\d){7,12}(?!\d)")
# Con số khác đứng ngay sau, không phải nhóm cuối của dãy: "145/2020", "08/12/2025", "278k", "45 tuổi".
# Đơn vị viết liền thì nhận hết; viết rời thì bỏ các chữ dễ nhầm ("789 k biết", "789 đóng").
_OTHER_NUMBER = (
    r"\d{1,3}/(?:\d\d?/)?(?:19|20)\d\d"
    r"|\d{1,3}(?:[.,]\d{1,3}){0,3}(?:(?:k|d|tr\d*|ty\d*|cu)(?![a-z])| ?(?:%|(?:tuoi|trieu|nghin|ngan(?! hang))(?![a-z])))"
)
# Dãy tách nhóm (từ 6 chữ số) hoặc dãy liền.
_NUMBER_RE = re.compile(
    rf"{_START}(?:(?=(?:\d(?:[ .-]{{0,3}}|,)){{6}})\d{{1,7}}"
    rf"(?:(?:[ .-]{{1,3}}|,)(?!{_OTHER_NUMBER})\d{{1,7}}){{1,18}}|\d{{6,}}(?:-\d{{3}})?)(?!\d)"
)

_BANK = (
    r"(?:vietcom|techcom|vietin|agri|sacom|exim|sea|lp|vp|tp|hd|mb) bank|[a-z]{0,12}bank"
    r"|vietcom|techcom|bidv|vcb|tcb|mb|acb|vib|shb|ocb|msb|scb"
)
_CONTEXT = (
    r"(?<![a-z])(?:(?P<CCCD>cccd|can cuoc(?: cong dan)?|dinh danh)"
    r"|(?P<CMND>cmnd|cmt|cmtnd|chung minh(?: nhan dan| thu)?)"
    r"|(?P<MST>mst|ma so thue|ma thue)|(?P<BHYT>bhyt|bao hiem y te)|(?P<BHXH>bhxh|so so|bao hiem(?: xa hoi)?)"
    rf"|(?P<STK>stk|tk|tai khoan|so the)|(?P<BANK>{_BANK})|(?P<ANY_BANK>ngan hang)"
    r"|(?P<SDT>sdt|dt|dien thoai|di dong|zalo|lien he))(?![a-z])"
)
_CONTEXT_RE = re.compile(_CONTEXT)
# Từ ngữ cảnh đứng ngay sau số, trừ khi nó là của số kế tiếp.
_CONTEXT_AFTER_RE = re.compile(r"\s*(?:\(|la\s)\s*(?:(?:so|ma|the) )*" + _CONTEXT + r"(?![ :]*[\d\[])")
_BANK_AFTER_RE = re.compile(
    rf"[\s,-]*(?:(?:o|cua|tai|nh|ngan hang) )?(?P<BANK>{_BANK})(?![a-z])(?! (?:cho )?vay)"
)
_DAY, _MONTH = r"(?:0?[1-9]|[12]\d|3[01])", r"(?:0?[1-9]|1[0-2])"
_LEADING_DATE_RE = re.compile(
    rf"(?:{_DAY}[./-]{_MONTH}[./-]|(?<=/)|(?<=nam ))(?:19|20)\d\d(?!\d)|(?:{_DAY}[./]{_MONTH}(?: - |, ?| )){{2}}"
)
# Không phải mã số: "điều 50 51 52", "tháng 1 2 3", "5.310.000 4.730.000".
_SMALL_NUMBERS_RE = re.compile(r"(?<![a-z])(?:dieu|khoan|diem|thang|muc) ?(?P<list>\d{1,2}(?:[ ,.-]{1,3}\d{1,2})+)(?!\d)")
_AMOUNT_LIST_RE = re.compile(r"[1-9]\d{0,2}(?:[.,]\d{3})+(?:[ -]{1,3}[1-9]\d{0,2}(?:[.,]\d{3})+)+(?!\d)")
_CONTEXT_WINDOW = 45
_LEADING_AMOUNT_RE = re.compile(r"[1-9]\d{0,2}(?:[.,]\d{3}){2,}(?=[ -]|\. )")
_UNIT_AFTER = r" ?(?:nam|thang|tuan|ngay|gio|lan|nguoi)(?![a-z])"
# Chữ được phép chen giữa từ chỉ giấy tờ và số mà vẫn tính là "đứng sát".
_FILLER_RE = re.compile(
    r"(?:[^a-z\d]|(?<![a-z])(?:so|ma|cua|toi|em|minh|anh|chi|vo|chong|la|cu|moi|ca nhan|cong ty"
    rf"|ngan hang|{_BANK})(?![a-z]))*"
)
# Xét trên chữ còn dấu: bỏ dấu thì "nhận"/"nhân", "đóng"/"động", "bán"/"bạn" lẫn nhau.
# Dạng không dấu chỉ có những từ ít nhầm.
_MONEY_WORD_RE = re.compile(
    r"(?<!\w)(?:lương|luong|thu nhập|thu nhap|doanh thu|mức|muc|trợ cấp|tro cap|số tiền|so tien|tiết kiệm|tiet kiem"
    r"|(?<!xác )(?<!chứng )nhận|(?<!ca )(?<!xac )(?<!chung )nhan(?! vien)|đóng|(?<!hop )(?<!lao )dong"
    r"|vay|nợ|thưởng|bán|mua|trả(?! lời)|phạt|cọc|coc|thuế|thue|tổng(?! đài))(?!\w)",
    re.IGNORECASE,
)
_MONEY_AFTER_RE = re.compile(
    r"(?:k|\s*(?:vnđ|vnd|đồng(?! (?:thời|nghiệp|ý))|đ|tr|triệu|trieu|tỷ|tỉ)"
    r"|\s+(?:là\s+)?(?:tiền|lương|thu nhập|doanh thu)(?!\s*\d))(?!\w)",
    re.IGNORECASE,
)
_RANGE_RE = re.compile(r" *(?:đồng|đ|vnd)?[ ,/-]*(?:và|hoặc|hay|đến|tới|lên|xuống|va|hoac|den|len)? *", re.IGNORECASE)
_LIST_SEPARATOR_RE = re.compile(r"\s*(?:[,;/-]|va|hoac|hay)?\s*")

_LENGTHS = {"CCCD": (9, 12), "MST": (10, 13), "BHXH": (10,), "BHYT": (10,)}
_MIN_LENGTH = {"STK": 6, "BANK": 6, "ANY_BANK": 6, "BHXH": 10, "BHYT": 10}
_LABELS = {"SDT": "SĐT", "BANK": "STK", "ANY_BANK": "STK"}
_BANKS = ("BANK", "ANY_BANK")


@lru_cache(maxsize=4096)
def _fold_char(char: str) -> str:
    if char in "–—−‑_":
        return "-"
    return " " if unicodedata.category(char) in ("Cf", "Zs") else (fold_accents(char) + " ")[0]


def _digits(raw: str) -> str:
    return re.sub(r"\D", "", raw)


def _is_date(raw: str) -> bool:
    if _LEADING_DATE_RE.match(raw):
        return True
    groups = re.findall(r"\d+", raw)
    years = [g for g in groups if re.fullmatch(r"(?:19|20)\d\d", g)]
    return bool(years) and all(g in years or len(g) <= 2 and int(g) <= 31 for g in groups)


def _is_money(raw: str, following: str, money_word: bool, round_limit: int = 10) -> bool:
    """`round_limit`: số tròn nghìn dài tới đâu thì vẫn là tiền dù không có từ tiền."""
    digits = _digits(raw)
    if digits[0] == "0" or len(digits) > 12:
        return False
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", raw) or _MONEY_AFTER_RE.match(following):
        return True
    if digits.endswith("000"):
        return money_word or len(digits) <= round_limit
    return money_word and len(digits) <= 9  # số lẻ từ 10 chữ số: mã BHXH, MST, STK chứ không phải tiền


def _cut_to_length(raw: str, kind: str, following: str) -> str:
    """Bỏ các nhóm thừa phía sau: '123 456 789 45' là CMND 9 số rồi tới tuổi."""
    zero = raw[0] == "0"
    lengths = _LENGTHS.get(kind, ())
    if kind == "CMND":
        lengths = (9, 12) if zero else (9,)
    elif kind == "SDT":
        lengths = (10,) if zero else (9,)
    ends = [m.end() for m in re.finditer(r"\d+", raw) if len(_digits(raw[:m.end()])) in lengths]
    if ends:
        return raw[:ends[-1]]
    if re.match(_UNIT_AFTER, following):
        return re.sub(r"(?<=\d)[ .,-]{1,3}\d{1,2}$", "", raw)
    return raw


def _money_word_before(text: str, window: int, start: int, ranges: bool = True) -> bool:
    """Từ tiền đứng trước một số khác là của số đó, trừ khi hai số nối nhau ("từ A đến B")."""
    before = text[window:start]
    last = re.split(r"\d(?:[., ]?\d){5,}|\d(?:%| ?(?:k|tr|triệu|trieu|tỷ|ngàn|nghìn|đồng|vnđ|vnd|đ)\d*(?!\w))", before)[-1]
    return bool(_MONEY_WORD_RE.search(before if ranges and _RANGE_RE.fullmatch(last) else last))


def _numbers_with_context(text: str, folded: str):
    pos = prev_end = 0
    phone_ends = [m.end() for m in _PHONE_RE.finditer(folded)]
    small = {m.start("list"): m.end("list") for m in _SMALL_NUMBERS_RE.finditer(folded)}
    prev_kind = None
    while m := _NUMBER_RE.search(folded, pos):
        start, pos = m.span()
        if start in small:
            pos = small[start]
            continue
        if amounts := _AMOUNT_LIST_RE.match(folded, start):
            pos = amounts.end()
            continue
        if date := _LEADING_DATE_RE.match(folded, start):
            pos = date.end()
            continue
        # Không nhìn qua số đã che hay nhãn có sẵn: từ ngữ cảnh ở đó đã có chủ.
        phone_end = max((e for e in phone_ends if e <= start), default=0)
        window = max(prev_end, phone_end, start - _CONTEXT_WINDOW, folded.rfind("]", 0, start) + 1)
        hits = list(_CONTEXT_RE.finditer(folded, window, start))
        after = _CONTEXT_AFTER_RE.match(folded, pos)
        if not after and len(_digits(m.group())) >= 9:
            after = _BANK_AFTER_RE.match(folded, pos)
        near = [h for h in hits if _FILLER_RE.fullmatch(folded, h.end(), start)] or ([after] if after else [])
        near_id = [h for h in near if h.lastgroup not in _BANKS]
        in_list = False
        if hits or near:
            kind = (near_id or hits or near)[-1].lastgroup
        elif prev_kind and _LIST_SEPARATOR_RE.fullmatch(folded, prev_end, start) and not _PHONE_RE.match(folded, start):
            kind, in_list = prev_kind, True
        else:
            continue
        amount = not near_id and _LEADING_AMOUNT_RE.match(m.group())
        raw = amount.group() if amount else _cut_to_length(m.group(), kind, folded[pos:pos + 12])
        pos = end = start + len(raw)
        size = len(_digits(raw))
        loose = in_list or (not near_id and not raw.isdigit())
        if size < (9 if loose else _MIN_LENGTH.get(kind, 9)) or _is_date(raw):
            continue
        # Tên ngân hàng không tách số khỏi từ tiền ("vay Vietcombank 500000000"), từ chỉ giấy tờ thì có.
        money_from = window if kind in _BANKS or not hits else hits[-1].end()
        certain = (near_id and (size >= 9 or not _MONEY_AFTER_RE.match(text, end))) or (in_list and size >= 10)
        money_word = _money_word_before(text, money_from, start, ranges=kind != "BANK")
        if not certain and _is_money(raw, text[end:end + 20], money_word, 8 if kind == "BANK" else 10):
            continue
        prev_end = end
        prev_kind = kind
        yield start, end, _LABELS.get(kind, kind)


def _bare_numbers(text: str, folded: str):
    prev_end = 0
    for m in _NUMBER_RE.finditer(folded):
        start = m.start()
        # Không có từ ngữ cảnh: chỉ nhận dãy liền, hoặc dãy tách nhóm kiểu "001 099 ...".
        if not re.match(r"\d{9}|0\d\d", m.group()) or _is_date(m.group()):
            continue
        raw = _cut_to_length(m.group(), "", folded[m.end():m.end() + 12])
        end = start + len(raw)
        window = max(prev_end, start - _CONTEXT_WINDOW, folded.rfind("]", 0, start) + 1)
        if len(_digits(raw)) < 9 or _is_money(raw, text[end:end + 20], _money_word_before(text, window, start), 12):
            continue
        prev_end = end
        yield start, end, "CCCD" if raw[0] == "0" and len(_digits(raw)) == 12 else "ID"


def _find_all(regex: re.Pattern, text: str, label: str):
    pos = 0
    while m := regex.search(text, pos):
        if label == "SĐT" and _is_date(m.group()):
            pos = m.start() + 1  # "08/12/2025, 09..." giống SĐT nhưng số thật nằm phía sau
            continue
        pos = m.end()
        yield *m.span(), label


def mask_pii(text: str) -> str:
    """Thay số giấy tờ, email, địa chỉ và mọi dãy số không chắc an toàn bằng nhãn `[LOẠI]`."""
    nfc = unicodedata.normalize("NFC", text)
    # Bỏ dấu từng ký tự: `folded` dài đúng bằng `nfc` nên vị trí khớp nhau.
    folded = "".join(map(_fold_char, nfc))
    masked, spans = nfc, []
    for find in (
        lambda: _find_all(_EMAIL_RE, masked, "EMAIL"),
        lambda: _find_all(_BHYT_RE, masked, "BHYT"),
        lambda: find_passports(masked, folded),
        lambda: find_plates(masked, folded),
        lambda: find_addresses(masked, folded),
        lambda: _find_all(_INTL_PHONE_RE, folded, "SĐT"),
        lambda: _numbers_with_context(masked, folded),
        lambda: _find_all(_PHONE_RE, folded, "SĐT"),
        lambda: _bare_numbers(masked, folded),
        lambda: find_spoken(masked, folded),
        lambda: find_unsure(masked, folded),
    ):
        # Bôi kín chỗ đã nhận (giữ nguyên độ dài) để mẫu sau không khớp chồng lên.
        for start, end, label in list(find()):
            spans.append((start, end, label))
            masked, folded = (f"{t[:start]}{']' * (end - start)}{t[end:]}" for t in (masked, folded))
    for start, end, label in sorted(spans, reverse=True):
        nfc = f"{nfc[:start]}[{label}]{nfc[end:]}"
    return nfc if spans else text
