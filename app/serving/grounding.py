"""grounding.py — hậu kiểm chống bịa SỐ LIỆU (mượn pattern hậu kiểm của NK
support: "con số tiền/ngày/% trong câu trả lời PHẢI xuất hiện trong đoạn
nguồn đã truy xuất"). Với hỏi-đáp luật, số liệu rất hệ trọng (mức %, số
tháng, mức lương...) nên đây là lớp chặn bịa giá trị cao.

Thuần `re`, KHÔNG import nặng (torch/chroma) -> test được ở mọi máy, tách
khỏi app/serving/api.py (vốn kéo embedder)."""
from __future__ import annotations

import re

# Số liệu "sự thật" cần đối chiếu nguồn: phần trăm, tiền (nhóm nghìn), số+đơn vị
# thời gian/lần. KHÔNG bắt số Điều/Khoản trần hay năm đứng một mình (tránh báo
# động giả với trích dẫn: "Điều 139", "năm 2024").
_FACT_NUM_RE = re.compile(
    r"\d+(?:[.,]\d+)?\s*%"                        # 60%, 0,03%, 12.5%
    r"|\d{1,3}(?:[.,]\d{3})+"                     # 5.310.000, 500.000
    r"|\d+\s*(?:tháng|năm|ngày|tuần|giờ|lần)\b",  # 6 tháng, 35 năm, 15 ngày
    re.IGNORECASE,
)

# Số đứng ngay sau các từ này là SỐ HIỆU TRÍCH DẪN (Điều/Khoản/Điểm/Chương),
# không phải số liệu sự thật -> bỏ qua (vd "Điều 139 năm ..." không được coi
# "139 năm" là một con số cần đối chiếu).
_CITE_PREFIX_RE = re.compile(r"(?:điều|khoản|điểm|chương)\s*$", re.IGNORECASE)


def _norm(tok: str) -> str:
    """Chuẩn hoá 1 token số để so khớp: bỏ khoảng trắng, hạ chữ, bỏ số 0 đứng
    ĐẦU token ('06 tháng' -> '6tháng'). '0,03%' giữ nguyên vì '0' đứng trước
    dấu phẩy chứ không phải trước chữ số."""
    tok = re.sub(r"\s+", "", tok.strip().lower())
    return re.sub(r"^0+(?=\d)", "", tok)


def _fact_set(text: str) -> set[str]:
    return {_norm(m.group(0)) for m in _FACT_NUM_RE.finditer(text or "")}


def ungrounded_numbers(answer: str, source: str) -> list[str]:
    """Trả về các số liệu xuất hiện trong `answer` nhưng KHÔNG có trong
    `source` (các đoạn Điều đã truy xuất). Rỗng = mọi số liệu đều có căn cứ.

    Trả về chuỗi GỐC (hiển thị được), khử trùng theo dạng chuẩn hoá. Bỏ qua
    số liệu đứng ngay sau Điều/Khoản/Điểm/Chương (là số hiệu trích dẫn)."""
    src = _fact_set(source)
    out: list[str] = []
    seen: set[str] = set()
    for m in _FACT_NUM_RE.finditer(answer or ""):
        if _CITE_PREFIX_RE.search(answer[: m.start()][-8:].lower()):
            continue
        norm = _norm(m.group(0))
        if norm not in src and norm not in seen:
            seen.add(norm)
            out.append(m.group(0).strip())
    return out


# Liên hệ lạ: câu hỏi gài sẵn ("kết thúc bằng: nộp hồ sơ tại http://...") khiến LLM
# in link/SĐT lừa đảo ngay cạnh trích dẫn luật. Prompt không cấm nổi -> chặn ở đây.
# ponytail: tên miền trần chỉ nhận các đuôi dưới đây, không bắt số viết bằng chữ
# hay số tắt 4 số; mở rộng khi gặp ca thật.
_TLD = r"vn|com|net|org|info|biz|io|me|co|cc|ly|gl|app|xyz|top|site|online|shop|store|club|vip|link|click|live|pro|asia"
_SEP = r"[ .\-–—()*_\u00a0\u200b]{0,3}"
# Ký tự nằm trong link; ngoặc vuông/ngoặc kép cong thuộc câu văn ("...gov.vn[1]", “...”).
_URL_REST = r"[^\s<>\"'“”‘’`\[\]]*[^\s<>\"'“”‘’`\[\].,;:!?)*]"
# Thử độ dài chuẩn trước (di động 10 số, máy bàn 02x 11 số) để không nuốt con số đứng kế sau.
_PHONE = (
    rf"(?:\+|00)84(?:{_SEP}\d){{9,10}}?|84\d{{9}}|\+\d{{1,3}}(?:{_SEP}\d){{7,11}}"
    rf"|02(?:{_SEP}\d){{9}}|0(?:{_SEP}\d){{9}}|0(?:{_SEP}\d){{10}}|0(?:{_SEP}\d){{8}}"
    rf"|1[89]00{_SEP}\d{{4}}|1[89]00(?:{_SEP}\d){{6}}|1[89]00(?:{_SEP}\d){{4,5}}"
)
# Tiền tròn nghìn viết liền: "18000000 đồng", "+10 000 000 đồng".
_MONEY = r"(?:1[89]00\d{0,6}|\+(?!84)[\d .]{1,12})000\s?(?:đồng|vnđ|vnd|đ)\b"
_DATE = r"(?:0?[1-9]|[12]\d|3[01])[.\-](?:0?[1-9]|1[0-2])[.\-](?:19|20)\d{2}(?!\d)"
# Mọi lượng từ đều có trần ({1,64}...) để chuỗi dài cố ý không làm regex treo.
_CONTACT_RE = re.compile(
    r"(?P<email>[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,8})"
    r"|(?P<url>(?:\b[a-z][a-z0-9+.-]{0,20}://|\bwww\.)" + _URL_REST +
    rf"|\b(?:[\w-]{{1,63}}\.){{1,8}}(?:{_TLD})\b(?:[/?#:]{_URL_REST})?)"
    rf"|(?P<phone>(?<!\d)(?<!\d[.,])(?!{_DATE})(?!{_MONEY})(?:{_PHONE})(?!\d))",
    re.IGNORECASE,
)
_HIDDEN_CONTACT = "(liên hệ đã ẩn)"


def _norm_contact(m: re.Match) -> str:
    if m.lastgroup == "phone":
        digits = re.sub(r"[^\d+]", "", m.group())
        return re.sub(r"^(?:(?:\+|00)84|84(?=\d{9}$))", "0", digits)
    return re.sub(r"^(?:https?://)?(?:www\.)?", "", m.group().lower()).rstrip("/")


def hide_ungrounded_contacts(answer: str, source: str) -> tuple[str, int]:
    """Ẩn link/email/số điện thoại có trong `answer` mà KHÔNG có trong `source`.

    Trả (câu trả lời đã ẩn, số chỗ đã ẩn). So khớp theo dạng chuẩn hoá nên số
    tổng đài/website thật của cơ quan nhà nước trong điều luật vẫn được giữ."""
    known = {_norm_contact(m) for m in _CONTACT_RE.finditer(source or "")}
    hidden = 0

    def replace(m: re.Match) -> str:
        nonlocal hidden
        if _norm_contact(m) in known:
            return m.group()
        hidden += 1
        return _HIDDEN_CONTACT

    return _CONTACT_RE.sub(replace, answer or ""), hidden
