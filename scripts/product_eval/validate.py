"""Kiem bo cau hoi danh gia: dung schema, dung cua so ngay, khong chua thong tin dinh danh.

    python -m scripts.product_eval.validate data/eval/product/<file>.json
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from scripts.product_eval import schema as s
from scripts.product_eval.so_hieu import cung_van_ban, khoa_so_hieu

_PHONE = re.compile(r"(?<![\d.])(?:\+?84[\s.\-]?|0)(?:[35789]\d(?:[\s.\-]?\d){7}|2\d(?:[\s.\-]?\d){8})(?!\d|[.,]\d)")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_ID_NUMBER = re.compile(r"(?<![\d./,])\d{9,}(?![\d/]|[.,]\d)")
_NAME_INTRO = re.compile(
    r"(?:^|[\s,.;:(])(?:tôi tên(?: là)?|tôi là|em là|họ(?: và)? tên|ông|bà|anh|chị|em)[\s:]+(\S+(?:\s+\S+){1,4})", re.IGNORECASE)
_ADDRESS_AFTER = re.compile(r",?\s*(?:trú tại|thường trú|tạm trú|địa chỉ|sinh năm)\b", re.IGNORECASE)
_LABELLED_ID = re.compile(
    r"(?:cccd|cmnd|căn cước|định danh|mã số(?: bhxh| bảo hiểm xã hội)?|số sổ(?: bhxh)?|sổ bhxh)\s*(?:số|là)?\s*:?\s*((?:\d[\s.\-]?){8,}\d)",
    re.IGNORECASE)


def find_pii(text: str) -> list[str]:
    text = text or ""
    hits = [m.group(0).strip() for rx in (_PHONE, _EMAIL, _ID_NUMBER) for m in rx.finditer(text)]
    hits += [m.group(1).strip() for m in _LABELLED_ID.finditer(text)]
    for m in _NAME_INTRO.finditer(text):
        name = _leading_capitalized(m.group(1).split())
        if len(name) >= 2:
            hits.append(" ".join(name))
    hits += _names_followed_by_address(text)
    return list(dict.fromkeys(hits))


def _is_name_word(w: str) -> bool:
    return w.isalpha() and w[:1].isupper() and (w[1:].islower() or w.isupper())


def _leading_capitalized(words: list[str]) -> list[str]:
    out = []
    for w in words:
        w = w.strip(",.;:()")
        if not _is_name_word(w):
            break
        out.append(w)
    return out


def _names_followed_by_address(text: str) -> list[str]:
    """'Nguyễn Văn An, trú tại ...': ≥3 chữ viết hoa liền nhau ngay trước từ chỉ địa chỉ."""
    hits = []
    for m in _ADDRESS_AFTER.finditer(text):
        name = _leading_capitalized(text[: m.start()].split()[::-1][:5])
        if len(name) >= 3:
            hits.append(" ".join(reversed(name)))
    return hits


def validate_item(item: dict) -> list[str]:
    errs = [f"thiếu trường {k}" for k in s.BAT_BUOC if k not in item]
    errs += [f"trường lạ {k}" for k in item if k not in s.BAT_BUOC + s.BAT_BUOC_CAU_THAT + s.TUY_CHON]
    errs += _check_enums(item)
    if item.get("nguon") == "that":
        errs += _check_real_source(item)
    errs += _check_basis(item)
    errs += _check_pii(item)
    if len(item.get("tom_tat_tra_loi") or "") > s.TOM_TAT_TOI_DA:
        errs.append(f"tom_tat_tra_loi dài quá {s.TOM_TAT_TOI_DA} ký tự (không chép nguyên văn câu trả lời)")
    return errs


def _check_enums(item: dict) -> list[str]:
    errs = []
    for key, allowed in (("nguon", s.NGUON), ("pham_vi", s.PHAM_VI), ("trang_thai", s.TRANG_THAI)):
        if key in item and item[key] not in allowed:
            errs.append(f"{key} = {item[key]!r} không thuộc {allowed}")
    topic = item.get("chu_de")
    if topic is None:
        if item.get("pham_vi") == "trong" and "chu_de" in item:
            errs.append("chu_de bắt buộc với câu trong phạm vi")
    elif topic not in s.CHU_DE:
        errs.append(f"chu_de = {topic!r} không thuộc danh sách 11 chủ đề")
    if (sub := item.get("chu_de_phu")) is not None and sub not in s.CHU_DE:
        errs.append(f"chu_de_phu = {sub!r} không thuộc danh sách 11 chủ đề")
    if "cau_hoi" in item and not str(item["cau_hoi"]).strip():
        errs.append("cau_hoi rỗng")
    return errs


def _check_real_source(item: dict) -> list[str]:
    errs = [f"câu thật thiếu {k}" for k in s.BAT_BUOC_CAU_THAT if not item.get(k)]
    raw = item.get("ngay_dang")
    if not raw:
        return errs
    try:
        posted = date.fromisoformat(raw)
    except (TypeError, ValueError):
        return errs + [f"ngay_dang {raw!r} không đúng dạng YYYY-MM-DD"]
    if posted < s.CUA_SO_TU and not str(item.get("quy_dinh_khong_doi") or "").strip():
        errs.append(f"ngay_dang {raw} trước {s.CUA_SO_TU.isoformat()} mà không có quy_dinh_khong_doi kèm lý do")
    return errs


def _check_shapes(item: dict) -> list[str]:
    errs = []
    for key in ("van_ban_can_cu", "dieu_gold"):
        val = item.get(key)
        if val is not None and not (isinstance(val, list) and all(isinstance(x, dict) for x in val)):
            errs.append(f"{key} phải là danh sách đối tượng {{so_hieu, ...}}")
    for key in ("y_bat_buoc", "dau_hieu_sai"):
        val = item.get(key)
        if val is not None and not (isinstance(val, list) and all(isinstance(x, str) for x in val)):
            errs.append(f"{key} phải là danh sách chuỗi")
    if not errs:
        for y in item.get("y_bat_buoc") or []:
            if any(not alt.strip() for alt in y.split("|")):
                errs.append(f"y_bat_buoc {y!r} có phương án rỗng quanh dấu |")
    return errs


def _check_basis(item: dict) -> list[str]:
    errs = _check_shapes(item)
    if errs:
        return errs
    keys = []
    for doc in item.get("van_ban_can_cu") or []:
        errs += [f"van_ban_can_cu: trường lạ {k}" for k in doc if k not in s.TRUONG_VAN_BAN]
        key = khoa_so_hieu(doc.get("so_hieu", ""))
        if key is None:
            errs.append(f"van_ban_can_cu: so_hieu {doc.get('so_hieu')!r} không chuẩn hóa được")
        else:
            keys.append(key)
    for gold in item.get("dieu_gold") or []:
        key = khoa_so_hieu(gold.get("so_hieu", ""))
        if key is None:
            errs.append(f"dieu_gold: so_hieu {gold.get('so_hieu')!r} không chuẩn hóa được")
        elif not any(cung_van_ban(key, k) for k in keys):
            errs.append(f"dieu_gold: {gold.get('so_hieu')} không nằm trong van_ban_can_cu")
        if not isinstance(gold.get("dieu"), int):
            errs.append(f"dieu_gold: dieu phải là số nguyên, đang là {gold.get('dieu')!r}")
    if item.get("pham_vi") == "trong":
        lo, hi = s.SO_Y_BAT_BUOC
        if not item.get("van_ban_can_cu"):
            errs.append("câu trong phạm vi phải có van_ban_can_cu")
        if not lo <= len(item.get("y_bat_buoc") or []) <= hi:
            errs.append(f"y_bat_buoc phải có {lo}–{hi} ý với câu trong phạm vi")
    return errs


def _check_pii(item: dict) -> list[str]:
    lists = [x for k in ("y_bat_buoc", "dau_hieu_sai") if isinstance(item.get(k), list) for x in item[k]]
    names = [d.get("ten") for d in item.get("van_ban_can_cu") or [] if isinstance(d, dict)]
    texts = [item.get(k) for k in ("cau_hoi", "tom_tat_tra_loi", "ghi_chu", "quy_dinh_khong_doi")] + lists + names
    hits = [h for t in texts if isinstance(t, str) for h in find_pii(t)]
    return [f"có thông tin định danh: {h!r}" for h in hits]


def validate_items(items: list[dict]) -> list[str]:
    counts = Counter(i.get("id") for i in items)
    errs = [f"{i}: id trùng ({n} lần)" for i, n in counts.items() if n > 1]
    for item in items:
        errs += [f"{item.get('id', '?')}: {e}" for e in validate_item(item)]
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("cách dùng: python -m scripts.product_eval.validate <file.json>")
        return 2
    items = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    errs = validate_items(items)
    for e in errs:
        print(e)
    bad = {e.split(":", 1)[0] for e in errs}
    print(f"{len(bad)}/{len(items)} câu có lỗi, {len(errs)} lỗi")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
