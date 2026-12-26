"""Khoa so hieu van ban de so khop moi kieu viet: '158/2025/NĐ-CP', 'nđ 158/2025', '158-2025-nd-cp'.

Khoa = (so bo so 0 dau, nam, ho loai van ban | None). Ho loai lay tu hau to (NĐ-CP -> nd, QH15 -> qh,
TT-BLĐTBXH -> tt); khong co hau to thi doan tu tien to ('nghị định', 'nđ'...); khong doan duoc -> None.
"""
from __future__ import annotations

import re

_NUM_YEAR = re.compile(r"(?<!\d)(\d{1,4})\s*[/\-_]\s*((?:19|20)\d{2})(?!\d)(?:\s*[/\-_]\s*([a-z]+))?")
_PREFIX_FAMILY = (
    ("nghị định", "nd"), ("nghị quyết", "nq"), ("thông tư", "tt"), ("quyết định", "qd"),
    ("bộ luật", "qh"), ("luật", "qh"), ("nđ", "nd"), ("nq", "nq"), ("tt", "tt"), ("qđ", "qd"),
)

Khoa = tuple[str, str, "str | None"]


def khoa_so_hieu(text: str) -> Khoa | None:
    low = (text or "").lower()
    m = _NUM_YEAR.search(low.replace("đ", "d"))
    if not m:
        return None
    so, nam, suffix = m.groups()
    family = _family_from_suffix(suffix) if suffix else _family_from_prefix(low[: m.start()])
    return so.lstrip("0") or "0", nam, family


def _family_from_suffix(suffix: str) -> str:
    return "qh" if suffix.startswith("qh") else suffix


def _family_from_prefix(before: str) -> str | None:
    words = before.strip()
    for word, family in _PREFIX_FAMILY:
        if re.search(rf"(?:^|\s){word}(?:\s+số)?$", words):
            return family
    return None


def cung_van_ban(a: Khoa, b: Khoa) -> bool:
    """Hai khoa cung van ban; ho loai None khop moi ho (nguoi ghi chi viet '158/2025')."""
    return a[:2] == b[:2] and (a[2] is None or b[2] is None or a[2] == b[2])
