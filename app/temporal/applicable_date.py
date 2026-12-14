"""Xac dinh ngay ap dung cua cau hoi: regex loc truoc, chi goi LLM khi co nhac thoi gian."""
import json
import re
from dataclasses import dataclass
from datetime import date
from typing import Callable

from app.temporal.dates import fmt_vn, to_int

_TIME_RE = re.compile(
    r"\b(19|20)\d{2}\b|\b\d{1,2}/\d{4}\b|(tháng|ngày)\s*\d|năm (ngoái|trước|nay|tới|sau)"
    r"|hồi (đó|trước|năm)|lúc (đó|ấy)|trước đây|(từ|kể từ) năm",
    re.IGNORECASE,
)
_STR_OR_NULL = {"type": ["string", "null"]}
SCHEMA = {"type": "object", "properties": {"ngay": _STR_OR_NULL, "su_kien": _STR_OR_NULL},
          "required": ["ngay", "su_kien"]}

_PROMPT = """Hôm nay là {today}. Tìm thời điểm mà câu hỏi pháp luật dưới đây cần áp dụng.
Quy tắc: lấy thời điểm phát sinh quyền lợi hoặc nghĩa vụ (nghỉ hưu, nghỉ việc, sinh con, tai nạn, ký/chấm dứt hợp đồng) — KHÔNG phải năm bắt đầu đóng hay năm sinh.
Trả JSON {{"ngay": ..., "su_kien": ...}}. "ngay" là "YYYY-MM-DD", "YYYY-MM", "YYYY" (tùy độ chính xác câu hỏi nêu) hoặc null nếu không xác định được. "su_kien" là tên sự kiện ngắn hoặc null.
Ví dụ:
- "đóng từ 2010, nghỉ hưu 6/2025" -> {{"ngay": "2025-06", "su_kien": "nghỉ hưu"}}
- "ngày 2/7/2025 tôi sinh con" -> {{"ngay": "2025-07-02", "su_kien": "sinh con"}}
- "năm 2023 công ty chấm dứt hợp đồng với tôi" -> {{"ngay": "2023", "su_kien": "chấm dứt hợp đồng"}}
Câu hỏi: {question}"""


@dataclass(frozen=True)
class ApplicableDate:
    value: int
    source: str
    su_kien: str | None = None
    year: int | None = None
    requested: int | None = None  # ngay nguoi hoi neu > hom nay (value bi ke ve hom nay)


def mentions_time(question: str) -> bool:
    return bool(_TIME_RE.search(question))


def _parse(raw: str, today: int) -> tuple[int, str, int | None]:
    low, high = 1990, today // 10000 + 10
    parts = [int(p) for p in raw.strip().split("-")]
    if not low <= parts[0] <= high:
        raise ValueError(raw)
    if len(parts) == 1:
        return parts[0] * 10000 + 1231, "uoc_luong", parts[0]
    day = parts[2] if len(parts) == 3 else 15
    if len(parts) > 3:
        raise ValueError(raw)
    return to_int(date(parts[0], parts[1], day).isoformat()), "cau_hoi", None


def resolve_applicable_date(question: str, call_json: Callable[[str, dict], str], today: int) -> ApplicableDate:
    default = ApplicableDate(today, "mac_dinh")
    if not mentions_time(question):
        return default
    try:
        data = json.loads(call_json(_PROMPT.format(today=fmt_vn(today), question=question), SCHEMA))
        value, source, year = _parse(data["ngay"], today)
        if value > today:
            return ApplicableDate(today, "tuong_lai", data.get("su_kien"), requested=value)
        return ApplicableDate(value, source, data.get("su_kien"), year)
    except Exception:
        return default
