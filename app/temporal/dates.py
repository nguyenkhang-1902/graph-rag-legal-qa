"""Ngay luu dang so nguyen YYYYMMDD de Chroma loc khoang duoc ($lte/$gt chi nhan so)."""
import calendar
from datetime import date

OPEN_END = 99991231


def to_int(iso: str) -> int:
    return int(iso[:10].replace("-", ""))


def to_iso(d: int) -> str:
    s = str(d)
    return f"{s[:4]}-{s[4:6]}-{s[6:8]}"


def fmt_vn(d: int) -> str:
    s = str(d)
    return f"{s[6:8]}/{s[4:6]}/{s[:4]}"


def add_months(d: int, months: int) -> int:
    y, m, day = d // 10000, d // 100 % 100, d % 100
    total = y * 12 + (m - 1) + months
    y, m = divmod(total, 12)
    m += 1
    day = min(day, calendar.monthrange(y, m)[1])
    return y * 10000 + m * 100 + day


def today_int(today_iso: str) -> int:
    return to_int(today_iso or date.today().isoformat())
