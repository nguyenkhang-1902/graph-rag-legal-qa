"""Loc, khu trung va chia bo cau hoi thoi diem (spec 004 §7) thanh dev/test.

    python -m scripts.split_temporal_eval [--soan P] [--that P] [--out-dir D]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from scripts.check_change_catalog import DEFAULT_PATH, in_force, load_catalog
from scripts.eval_temporal import _target_dates

DATA = Path("data/eval")
OUT_DIR = DATA / "temporal"
LOAI_MOC = {"A": "khong_neu", "B": "ro_rang", "C": "nhieu_moc", "D": "chi_nam", "E": "ngoai_vung"}
WINDOW_MONTHS = 24
NGRAM = 4
# dev = 50: 35 soan + 15 that; nhom A10 B15 C11 D9 E5 (chia 15 cau "that" theo ti le, phan con lai la "soan")
DEV_THAT = {"A": 3, "B": 5, "C": 3, "D": 3, "E": 1}
DEV_GROUP = {"A": 10, "B": 15, "C": 11, "D": 9, "E": 5}
MIN_CO_F = 10


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", (text or "").lower())


def _ngrams(text: str) -> set[tuple[str, ...]]:
    w = _words(text)
    return {tuple(w[i:i + NGRAM]) for i in range(len(w) - NGRAM + 1)}


def _change_date(row: dict) -> date:
    if row.get("moi"):
        return date.fromisoformat(row["moi"]["hieu_luc_tu"])
    return date.fromisoformat(row["cu"]["hieu_luc_den"]) + timedelta(days=1)


def _months_before(d: date, months: int) -> date:
    y, m = divmod(d.year * 12 + d.month - 1 - months, 12)
    return date(y, m + 1, min(d.day, 28))


def validate_item(item: dict, catalog: dict) -> list[str]:
    errors: list[str] = []
    nhom, ma = item.get("nhom"), item.get("ma_thay_doi")
    if nhom not in LOAI_MOC or item.get("loai_moc") != LOAI_MOC[nhom]:
        return [f"nhóm {nhom!r} không khớp loai_moc {item.get('loai_moc')!r}"]
    row = next((r for r in catalog["thay_doi"] if r["ma"] == ma), None)
    if row is None and nhom != "E":
        return [f"ma_thay_doi {ma!r} không có trong danh mục"]
    dates = _target_dates(item, catalog)
    if nhom == "E":
        if any(d >= catalog["moc_du_lieu_som_nhat"] for d in dates):
            errors.append("nhóm E: ngày phải trước moc_du_lieu_som_nhat")
        if item.get("gold_dieu"):
            errors.append("nhóm E: gold_dieu phải rỗng")
    else:
        for g in item.get("gold_dieu") or []:
            if not any(in_force(catalog, g["so_hieu"], g["dieu"], d) for d in dates):
                errors.append(f"gold {g['so_hieu']} Điều {g['dieu']} không có hiệu lực tại {item['ngay_ap_dung_dung']}")
        changed = _change_date(row)
        if nhom == "A" and not _months_before(date.fromisoformat(catalog["hom_nay"]), WINDOW_MONTHS) <= changed <= date.fromisoformat(catalog["hom_nay"]):
            errors.append(f"nhóm A: ngày đổi {changed} ngoài {WINDOW_MONTHS} tháng trước hom_nay")
        if nhom == "D" and str(changed.year) != item["ngay_ap_dung_dung"]:
            errors.append(f"nhóm D: ngày đổi {changed} không nằm trong năm {item['ngay_ap_dung_dung']}")
    if row:
        # tung truong rieng de cum 4 tu khong bac qua ranh gioi
        source = {g for part in (row.get("tom_tat_cu"), row.get("tom_tat_moi"), row.get("chu_de")) for g in _ngrams(part)}
        if source & _ngrams(item.get("cau_hoi", "")):
            errors.append(f"rò từ ngữ: câu hỏi chứa cụm {NGRAM} từ trùng danh mục")
    return errors


def dedupe(items: list[dict]) -> list[dict]:
    seen_q, seen_k, kept = set(), set(), []
    for it in items:
        q = " ".join(_words(it["cau_hoi"]))
        k = (it.get("ma_thay_doi"), it["nhom"], it["ngay_ap_dung_dung"])
        if q in seen_q or (it.get("ma_thay_doi") and k in seen_k):
            continue
        seen_q.add(q), seen_k.add(k), kept.append(it)
    return kept


def split(items: list[dict], seed: int = 42) -> tuple[list[dict], list[dict]]:
    rng = random.Random(seed)
    dev: list[dict] = []
    for g in LOAI_MOC:
        for src, n in (("that", DEV_THAT[g]), ("soan", DEV_GROUP[g] - DEV_THAT[g])):
            pool = sorted((i for i in items if i["nhom"] == g and i["nguon"] == src), key=lambda i: i["id"])
            if len(pool) < n:
                raise ValueError(f"Không đủ câu cho dev: nhóm {g} nguồn {src} cần {n}, chỉ có {len(pool)}")
            rng.shuffle(pool)
            dev += pool[:n]
    ids = {i["id"] for i in dev}
    rest = sorted((i for i in items if i["id"] not in ids), key=lambda i: i["id"])
    for out in [d for d in dev if not d["co_F"]]:
        if sum(d["co_F"] for d in dev) >= MIN_CO_F:
            break
        swap = next((t for t in rest if t["co_F"] and t["nhom"] == out["nhom"] and t["nguon"] == out["nguon"]), None)
        if swap:
            dev[dev.index(out)], rest[rest.index(swap)] = swap, out
    if sum(d["co_F"] for d in dev) < MIN_CO_F:
        raise ValueError(f"Không đủ câu co_F để dev có ≥ {MIN_CO_F} câu co_F")
    return sorted(dev, key=lambda i: i["id"]), rest


def _read(path: Path) -> list[dict]:
    if not path.exists():
        raise SystemExit(f"Không tìm thấy file câu hỏi: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--soan", type=Path, default=DATA / "temporal_questions_soan.json")
    ap.add_argument("--that", type=Path, default=DATA / "temporal_questions_that.json")
    ap.add_argument("--catalog", type=Path, default=DEFAULT_PATH)
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = ap.parse_args(argv)
    if not args.catalog.exists():
        raise SystemExit(f"Không tìm thấy danh mục: {args.catalog}")
    catalog = load_catalog(args.catalog)
    items = _read(args.soan) + _read(args.that)
    dropped: Counter[str] = Counter()
    valid = []
    for it in items:
        errs = validate_item(it, catalog)
        dropped.update(e.split(":")[0] for e in errs[:1])
        if not errs:
            valid.append(it)
    kept = dedupe(valid)
    dropped["trùng lặp"] += len(valid) - len(kept)
    try:
        dev, test = split(kept)
    except ValueError as e:
        raise SystemExit(str(e))
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for name, data in (("dev", dev), ("test", test)):
        (args.out_dir / f"temporal_{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Tổng {len(items)} câu, giữ {len(kept)}; dev {len(dev)}, test {len(test)}")
    for reason, n in dropped.items():
        print(f"  loại {n}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
