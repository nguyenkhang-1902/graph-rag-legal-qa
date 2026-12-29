"""Bo tinh tat dinh (thue TNCN, tuoi nghi huu) goi qua tool calling.

LLM 7b doc dung Dieu luat nhung TINH nhieu buoc sai (vd lan "trung thuong >20
trieu" vao cau hoi luong 20 trieu). Nen: LLM chi DINH TUYEN (chon ham + trich
tham so), code Python tinh, ket qua dua vao prompt de LLM DIEN GIAI.

Router goi endpoint OpenAI-compatible (`/v1/chat/completions`): mac dinh la
Ollama local; doi sang LLM cloud chi can doi CALC_ROUTER_BASE_URL/MODEL/API_KEY.
"""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass

import httpx

from app import config
from app.retrieval.lay_terms import fold_accents
from app.temporal.dates import OPEN_END

logger = logging.getLogger(__name__)

# --- Thue TNCN (Luat 109/2025/QH15) -----------------------------------------
PERSONAL_DEDUCTION = 15_500_000  # Dieu 10 k1a
DEPENDENT_DEDUCTION = 6_200_000  # Dieu 10 k1b
# Dieu 9: bieu luy tien tung phan theo THANG (tran bac, thue suat %)
MONTHLY_BRACKETS = [(10_000_000, 5), (30_000_000, 10), (60_000_000, 20), (100_000_000, 30), (None, 35)]
# Phan nguoi lao dong dong: 8% BHXH (Dieu 33 Luat BHXH 2024) + 1,5% BHYT + 1% BHTN.
# ponytail: chua ap tran dong BH (20 lan muc tham chieu) vi muc 2026 chua kiem -
# luong vuot nguong chi CANH BAO (BH thuc dong thap hon -> thue thuc te cao hon).
INSURANCE_CAP_INCOME = 20 * 2_340_000  # luong co so 2,34tr (01/07/2024) - xac minh khi doi
EMPLOYEE_INSURANCE = [("BHXH", 8), ("BHYT", 1.5), ("BHTN", 1)]
TAX_SOURCES = ["109-2025-qh15_dieu-9", "109-2025-qh15_dieu-10", "109-2025-qh15_dieu-8", "41-2024-qh15_dieu-33"]

# --- Tuoi nghi huu (Dieu 169 BLLD 2019, Dieu 4 ND 135/2020) -----------------
RETIREMENT_SOURCES = ["135-2020-nd-cp_dieu-4", "45-2019-qh14_dieu-169"]

# Khoang ngay (YYYYMMDD) cong thuc con dung: Luat 109/2025 hieu luc 01/07/2026; ND 135/2020 tu 01/01/2021.
TAX_VALID = (20260701, OPEN_END)
RETIREMENT_VALID = (20210101, OPEN_END)
_VALID_RANGE = {"tinh_thue_tncn": TAX_VALID, "tinh_tuoi_nghi_huu": RETIREMENT_VALID}


@dataclass
class CalcResult:
    text: str
    source_article_ids: list[str]


def _vnd(x: int) -> str:
    return f"{x:,}".replace(",", ".") + " đồng"


def personal_income_tax(monthly_income: int, dependents: int = 0) -> CalcResult:
    # LLM 7b hay tu tinh lai buoc trung gian -> dua DU moi con so de no chep, khong suy.
    parts = [(name, rate, round(monthly_income * rate / 100)) for name, rate in EMPLOYEE_INSURANCE]
    insurance = sum(p for _, _, p in parts)
    dependent_total = dependents * DEPENDENT_DEDUCTION
    deductions = PERSONAL_DEDUCTION + dependent_total
    taxable = max(0, monthly_income - insurance - deductions)

    tax, lower, steps = 0, 0, []
    for cap, rate in MONTHLY_BRACKETS:
        if taxable <= lower:
            break
        part = (taxable if cap is None else min(taxable, cap)) - lower
        part_tax = part * rate // 100
        tax += part_tax
        steps.append(f"   {_vnd(part)} x {rate}% = {_vnd(part_tax)}")
        lower = cap or taxable

    conclusion = (
        f"Phải nộp thuế TNCN {_vnd(tax)}/tháng." if tax
        else "KHÔNG phải nộp thuế TNCN (thu nhập tính thuế bằng 0)."
    )
    over_cap = monthly_income > INSURANCE_CAP_INCOME
    if over_cap:
        conclusion += " (ƯỚC TÍNH - thuế thực tế có thể CAO HƠN, xem cảnh báo)"
    lines = [
        f"KẾT LUẬN: {conclusion}",
        "Các bước tính:",
        f"1. Thu nhập tháng: {_vnd(monthly_income)}",
        "2. Trừ bảo hiểm bắt buộc người lao động đóng (ước tính): "
        + "; ".join(f"{name} {str(rate).replace('.', ',')}% = {_vnd(p)}" for name, rate, p in parts)
        + f"; tổng = {_vnd(insurance)}",
        f"3. Trừ giảm trừ gia cảnh: bản thân {_vnd(PERSONAL_DEDUCTION)} + {dependents} người phụ thuộc "
        f"x {_vnd(DEPENDENT_DEDUCTION)} = {_vnd(dependent_total)}; tổng = {_vnd(deductions)}",
        f"4. Thu nhập tính thuế = {_vnd(monthly_income)} - {_vnd(insurance)} - {_vnd(deductions)} = {_vnd(taxable)}",
    ]
    if tax:
        lines += ["5. Thuế theo biểu lũy tiến từng phần:", *steps, f"   Tổng thuế = {_vnd(tax)}/tháng"]
    lines.append(
        "Giả định: cả thu nhập là tiền lương chịu thuế, bảo hiểm tính trên toàn bộ lương; "
        "chưa trừ các khoản được miễn thuế (vd phụ cấp ăn ca)."
    )
    if over_cap:
        lines.append(
            f"CẢNH BÁO: lương trên {_vnd(INSURANCE_CAP_INCOME)} vượt mức trần đóng BHXH/BHYT "
            "(20 lần mức tham chiếu) nên bảo hiểm thực đóng THẤP HƠN mức ở bước 2, "
            "thu nhập tính thuế và thuế thực tế sẽ CAO HƠN kết quả này."
        )
    return CalcResult("\n".join(lines), TAX_SOURCES)


def required_retirement_months(gender: str, year: int) -> int:
    """Tuoi nghi huu (tinh bang THANG) ap dung cho nguoi nghi huu trong `year`."""
    if gender == "nam":
        return 720 if year <= 2020 else min(720 + 3 * (year - 2020), 744)
    return 660 if year <= 2020 else min(660 + 4 * (year - 2020), 720)


def retirement_date(gender: str, birth_year: int, birth_month: int) -> tuple[int, int, int]:
    """(nam, thang du tuoi nghi huu, tuoi bang thang): thang dau tien ma tuoi
    >= tuoi nghi huu cua chinh nam do (lo trinh tang dan theo nam nghi huu)."""
    for year in range(birth_year + 50, birth_year + 70):
        required = required_retirement_months(gender, year)
        for month in range(1, 13):
            if (year - birth_year) * 12 + (month - birth_month) >= required:
                return year, month, required
    raise ValueError("ngoai lo trinh")


def _age_text(months: int) -> str:
    y, m = divmod(months, 12)
    return f"{y} tuổi" + (f" {m} tháng" if m else "")


def retirement_age(gender: str, birth_year: int, birth_month: int | None = None) -> CalcResult:
    label = "nam" if gender == "nam" else "nữ"
    head = "(Tuổi nghỉ hưu trong điều kiện lao động bình thường, theo lộ trình.)"

    def line(month: int) -> str:
        y, m, req = retirement_date(gender, birth_year, month)
        return f"sinh tháng {month}/{birth_year}: tuổi nghỉ hưu {_age_text(req)}, đủ tuổi nghỉ hưu vào tháng {m}/{y}"

    if birth_month:
        body = f"KẾT LUẬN: Lao động {label} {line(birth_month)}."
    else:
        ages = [retirement_date(gender, birth_year, m)[2] for m in (1, 12)]
        span = _age_text(ages[0]) if ages[0] == ages[1] else f"từ {_age_text(ages[0])} đến {_age_text(ages[1])} tùy tháng sinh"
        body = "\n".join(
            [f"KẾT LUẬN: Lao động {label} sinh năm {birth_year} có tuổi nghỉ hưu {span}.", "Chi tiết theo tháng sinh:"]
            + [f"- {line(m)}" for m in range(1, 13)]
        )
    note = (
        "Lộ trình: từ 2021 nam 60 tuổi 3 tháng, mỗi năm +3 tháng đến 62 tuổi (2028); "
        "nữ 55 tuổi 4 tháng, mỗi năm +4 tháng đến 60 tuổi (2035). "
        "Chưa xét trường hợp được nghỉ hưu sớm (nghề nặng nhọc, độc hại, suy giảm khả năng lao động)."
    )
    return CalcResult("\n".join([body, head, note]), RETIREMENT_SOURCES)


# --- Router: LLM chon ham + trich tham so -----------------------------------
TOOLS = [
    {"type": "function", "function": {
        "name": "tinh_thue_tncn",
        "description": "Tính thuế thu nhập cá nhân phải nộp mỗi tháng từ tiền lương, tiền công của người lao động.",
        "parameters": {"type": "object", "properties": {
            "thu_nhap_trieu": {"type": "number", "description": "Số tiền lương/thu nhập người hỏi nêu, đơn vị triệu đồng, giữ NGUYÊN con số"},
            "ky": {"type": "string", "enum": ["thang", "nam"], "description": "Con số đó tính theo tháng hay cả năm. Mặc định thang"},
            "so_nguoi_phu_thuoc": {"type": "integer", "description": "Số người phụ thuộc (con, bố mẹ...). Mặc định 0"},
        }, "required": ["thu_nhap_trieu"]}}},
    {"type": "function", "function": {
        "name": "tinh_tuoi_nghi_huu",
        "description": "Tính tuổi nghỉ hưu và thời điểm nghỉ hưu theo lộ trình của MỘT người lao động cụ thể.",
        "parameters": {"type": "object", "properties": {
            "gioi_tinh": {"type": "string", "enum": ["nam", "nu"]},
            "nam_sinh": {"type": "integer"},
            "thang_sinh": {"type": "integer", "description": "Tháng sinh 1-12 nếu biết"},
        }, "required": ["gioi_tinh", "nam_sinh"]}}},
]
_ROUTER_SYSTEM = (
    "Bạn là bộ định tuyến. Nếu câu hỏi cần TÍNH thuế TNCN từ lương hoặc TÍNH tuổi/thời điểm "
    "nghỉ hưu của một người cụ thể thì gọi đúng hàm với tham số lấy từ câu hỏi. "
    "Nếu không thì trả lời đúng một chữ: KHONG."
)
# Cong loc re: chi cau co dau hieu moi ton 1 call router (~4-5s).
_GATE_RE = re.compile(r"\b(thue|tncn|huu)\b")


def _dispatch(name: str, args: dict, question: str) -> CalcResult | None:
    """Kiem tham so LLM tra ve (trust boundary) - sai/thieu -> None (luong thuong)."""
    try:
        if name == "tinh_thue_tncn":
            income = float(args["thu_nhap_trieu"])
            period = args.get("ky") or "thang"
            if period not in ("thang", "nam"):
                return None
            if period == "nam":
                income /= 12
            dependents = int(args.get("so_nguoi_phu_thuoc") or 0)
            if not (0 < income <= 10_000) or not (0 <= dependents <= 20):
                return None
            return personal_income_tax(round(income * 1_000_000), dependents)
        if name == "tinh_tuoi_nghi_huu":
            gender = fold_accents(str(args["gioi_tinh"]).strip().lower())
            year = int(args["nam_sinh"])
            month = int(args["thang_sinh"]) if args.get("thang_sinh") else None
            # Nam sinh PHAI co trong cau hoi: LLM hay tu suy tu "62 tuoi" -> keo
            # cau hoi muc luong huu sang bo tinh tuoi huu, day mat Dieu dung.
            if str(year) not in question:
                return None
            if gender not in ("nam", "nu") or not (1940 <= year <= 2010) or (month and not 1 <= month <= 12):
                return None
            return retirement_age(gender, year, month)
    except (KeyError, TypeError, ValueError):
        return None
    return None


class CalcUnavailable(Exception):
    """Cau hoi co the can tinh nhung router hong - KHAC voi None (khong can tinh)."""


def route_calculation(question: str, as_of: int | None = None) -> CalcResult | None:
    """Tra ket qua tinh neu cau hoi can tinh, nguoc lai None. Router hong (timeout,
    JSON hong) -> CalcUnavailable: ben goi van tra loi, nhung phai bao cho nguoi dung.
    `as_of` ngoai khoang hieu luc cua ham tinh -> None (cong thuc khong ap dung)."""
    if not config.CALC_TOOLS_ENABLED or not _GATE_RE.search(fold_accents(question.lower())):
        return None
    headers = {"Authorization": f"Bearer {config.CALC_ROUTER_API_KEY}"} if config.CALC_ROUTER_API_KEY else {}
    try:
        response = httpx.post(
            f"{config.CALC_ROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json={
                "model": config.CALC_ROUTER_MODEL,
                "temperature": 0,
                "tools": TOOLS,
                "messages": [
                    {"role": "system", "content": _ROUTER_SYSTEM},
                    {"role": "user", "content": question},
                ],
            },
            timeout=60,
        )
        response.raise_for_status()
        calls = response.json()["choices"][0]["message"].get("tool_calls") or []
        if not calls:
            return None
        fn = calls[0]["function"]
        args = fn["arguments"]
        low, high = _VALID_RANGE.get(fn["name"], (0, OPEN_END))
        if as_of is not None and not low <= as_of <= high:
            return None
        return _dispatch(fn["name"], json.loads(args) if isinstance(args, str) else args, question)
    except Exception as exc:
        # KHONG log noi dung loi: httpx co the in nguyen header Authorization ra thong bao.
        status = getattr(getattr(exc, "response", None), "status_code", "khong co")
        logger.warning("router tinh toan hong (%s, HTTP %s) - LLM khong co ket qua tinh san",
                       type(exc).__name__, status)
        raise CalcUnavailable from exc
