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
# Ten/so hieu van ban ("Nghi dinh 293/2025/ND-CP", "Luat BHXH 2024", "BLLD 2019") chua nam nhung KHONG phai
# thoi diem su viec -> bo truoc khi loc. Tu giua loai van ban va nam phai la chu, khong phai tu chi thoi gian/hanh dong.
_DOC_KIND = r"(?:bộ luật|luật|nghị định|nghị quyết|thông tư|quyết định|BLLĐ|NĐ|TT|QĐ|NQ)"
_NAME_WORD = r"(?!(?:năm|tháng|ngày|hồi|lúc|từ|kể|vào|trước|sau|khi|thì|mà|tôi|em|mình|có|được|là|và|đến|nghỉ)\b)[^\W\d_]+"
_DOC_REF_RE = re.compile(
    r"\b\d+/(?:19|20)\d{2}/[^\W_][\w-]*"
    rf"|\b{_DOC_KIND}\s+(?:số\s+)?\d+/(?:19|20)\d{{2}}\b"
    rf"|\b{_DOC_KIND}(?:\s+{_NAME_WORD}){{0,5}}\s+(?:năm\s+)?(?:19|20)\d{{2}}\b",
    re.IGNORECASE,
)
# Dau hieu su viec truoc moc du lieu (tien-2016): "trước năm 199x", che do 176-HĐBT (nghi viec truoc 1995).
# Chi dung lam luoi an toan khi LLM khong chot duoc moc -> tra nam de api kiem coverage va tu choi (nhom E).
_BEFORE_COVERAGE_RE = re.compile(r"trước\s+(?:năm\s+)?((?:19|20)\d{2})|176[-\s]?HĐBT", re.IGNORECASE)


def _before_coverage_year(question: str) -> int | None:
    m = _BEFORE_COVERAGE_RE.search(question)
    if not m:
        return None
    return int(m.group(1)) - 1 if m.group(1) else 1994


_STR_OR_NULL = {"type": ["string", "null"]}
SCHEMA = {"type": "object", "properties": {"ngay": _STR_OR_NULL, "su_kien": _STR_OR_NULL},
          "required": ["ngay", "su_kien"]}

_PROMPT = """Hôm nay là {today}. Tìm thời điểm mà câu hỏi pháp luật dưới đây cần áp dụng.
Quy tắc:
1. Lấy thời điểm của sự kiện TRỰC TIẾP làm phát sinh quyền lợi/nghĩa vụ được hỏi (nghỉ hưu, sinh con, tai nạn, ký/chấm dứt hợp đồng) — KHÔNG phải năm bắt đầu đóng hay năm sinh. Lấy ĐÚNG tháng/năm mà câu hỏi gắn với sự kiện đó; KHÔNG tự cộng/trừ thời gian điều trị/chờ đợi, KHÔNG lùi về mốc sớm nhất. Chế độ thai sản → lấy NGÀY SINH CON (kể cả "dự kiến sinh"), bỏ qua các mốc chuẩn bị/trung gian (làm IVF, chuyển phôi, sảy thai, nghỉ việc).
2. Nếu câu hỏi gắn với MỘT thời điểm quá khứ cụ thể có nêu rõ tháng/năm (thủ tục, tranh chấp lao động, ký/chấm dứt hợp đồng, ngày lễ/nghỉ lễ, tham gia/đăng ký BHYT, cấp thẻ, đổi nơi khám chữa bệnh, đăng ký hộ khẩu) mà không có sự kiện hưởng nào muộn hơn, LẤY CHÍNH thời điểm đó — ĐỪNG trả null, ĐỪNG quy về hôm nay.
3. Sự kiện đã lâu (vd trước năm 2000, "trước năm 1995") vẫn trả về đúng năm đó, KHÔNG quy về hiện tại.
4. Năm nằm trong tên hoặc số hiệu văn bản (Nghị định 293/2025/NĐ-CP, Luật BHXH 2024, Bộ luật Lao động 2019) KHÔNG phải thời điểm áp dụng.
Trả JSON {{"ngay": ..., "su_kien": ...}}. "ngay" là "YYYY-MM-DD", "YYYY-MM", "YYYY" (tùy độ chính xác câu hỏi nêu) hoặc null nếu không xác định được. "su_kien" là tên sự kiện ngắn hoặc null.
Ví dụ:
- "đóng từ 2010, nghỉ hưu 6/2025" -> {{"ngay": "2025-06", "su_kien": "nghỉ hưu"}}
- "đi làm từ năm 1995, tháng 8/2020 đủ tuổi xin nghỉ hưu" -> {{"ngay": "2020-08", "su_kien": "nghỉ hưu"}}
- "ngày 2/7/2025 tôi sinh con" -> {{"ngay": "2025-07-02", "su_kien": "sinh con"}}
- "điều trị vô sinh nhiều tháng, đến tháng 5/2025 thì sinh bé" -> {{"ngay": "2025-05", "su_kien": "sinh con"}}
- "làm IVF 6/2025, nghỉ sảy thai 8/2025, dự kiến sinh con 9/2026, hỏi chế độ thai sản" -> {{"ngay": "2026-09", "su_kien": "sinh con"}}
- "dịp lễ 2/9/2018 công ty không cho nghỉ thêm ngày liền kề, hỏi hồi đó quy định sao" -> {{"ngay": "2018-09-02", "su_kien": "nghỉ lễ"}}
- "tháng 11/2020 xưởng ký hợp đồng mùa vụ với nhóm thợ, hỏi loại hợp đồng" -> {{"ngay": "2020-11", "su_kien": "ký hợp đồng"}}
- "đóng BHYT đầu tháng 7/2023, hỏi dùng CCCD thay thẻ BHYT khi đi khám" -> {{"ngay": "2023-07", "su_kien": "tham gia BHYT"}}
- "nghỉ việc theo Quyết định 176-HĐBT trước năm 1995, hỏi trợ cấp một lần" -> {{"ngay": "1994", "su_kien": "nghỉ việc"}}
- "năm 2023 công ty chấm dứt hợp đồng với tôi" -> {{"ngay": "2023", "su_kien": "chấm dứt hợp đồng"}}
- "mức lương tối thiểu vùng I theo Nghị định 293/2025 là bao nhiêu" -> {{"ngay": null, "su_kien": null}}
Câu hỏi: {question}"""


@dataclass(frozen=True)
class ApplicableDate:
    value: int
    source: str
    su_kien: str | None = None
    year: int | None = None
    requested: int | None = None  # ngay nguoi hoi neu > hom nay (value bi ke ve hom nay)


def mentions_time(question: str) -> bool:
    return bool(_TIME_RE.search(_DOC_REF_RE.sub(" ", question)))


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
    pre = _before_coverage_year(question)
    default = (ApplicableDate(pre * 10000 + 1231, "uoc_luong", year=pre)
               if pre is not None else ApplicableDate(today, "mac_dinh"))
    if not mentions_time(question):
        return default
    try:
        data = json.loads(call_json(_PROMPT.format(today=fmt_vn(today), question=question), SCHEMA))
        value, source, year = _parse(data["ngay"], today)
        if value > today:
            if pre is not None:
                return ApplicableDate(pre * 10000 + 1231, "uoc_luong", data.get("su_kien"), pre)
            return ApplicableDate(today, "tuong_lai", data.get("su_kien"), requested=value)
        return ApplicableDate(value, source, data.get("su_kien"), year)
    except Exception:
        return default
