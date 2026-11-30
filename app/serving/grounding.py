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
