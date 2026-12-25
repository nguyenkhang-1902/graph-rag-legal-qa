"""Loc, khu trung va chia bo cau hoi thoi diem (spec 004 §7) thanh dev/test.

    python -m scripts.split_temporal_eval [--soan P] [--that P] [--out-dir D]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from scripts.check_change_catalog import DEFAULT_PATH, in_force, load_catalog, norm_so_hieu
from scripts.eval_temporal import _target_dates

DATA = Path("data/eval")
OUT_DIR = DATA / "temporal"
LOAI_MOC = {"A": "khong_neu", "B": "ro_rang", "C": "nhieu_moc", "D": "chi_nam", "E": "ngoai_vung",
            "G1": "sap_hieu_luc", "G2": "sap_hieu_luc"}
WINDOW_MONTHS = 24
# 6 am tiet ~ 3 tu tieng Viet: 4 am tiet bat ca thuat ngu thuong ngay (research.md, T018)
NGRAM = 6
# dev = 55: 35 soan A-E + 5 soan G + 15 that A-E; nhom A10 B15 C11 D9 E5 G1 3 G2 2
# that D = 0: nguoi hoi that hau nhu luon neu thang (T018, 2026-12-17); 3 suat chuyen sang B2 + C1
DEV_THAT = {"A": 3, "B": 7, "C": 4, "D": 0, "E": 1, "G1": 0, "G2": 0}
DEV_GROUP = {"A": 10, "B": 15, "C": 11, "D": 9, "E": 5, "G1": 3, "G2": 2}
MIN_CO_F = 10


def _words(text: str) -> list[str]:
    return re.findall(r"\w+", unicodedata.normalize("NFC", text or "").lower())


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


def _check_format(item: dict) -> list[str]:
    errs = []
    for key in ("id", "nguon", "nhom", "cau_hoi", "ngay_ap_dung_dung"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            errs.append(f"dinh_dang: thiếu hoặc sai trường {key}")
    if not isinstance(item.get("co_F"), bool):
        errs.append("dinh_dang: thiếu hoặc sai trường co_F")
    if item.get("nguon") not in ("soan", "that"):
        errs.append(f"dinh_dang: nguon phải là soan hoặc that, không phải {item.get('nguon')!r}")
    elif item["nguon"] == "that" and not item.get("url_nguon"):
        errs.append("dinh_dang: câu thật phải có url_nguon")
    gold = item.get("gold_dieu")
    if not isinstance(gold, list) or not all(
            isinstance(g, dict) and isinstance(g.get("so_hieu"), str) and isinstance(g.get("dieu"), int) for g in gold):
        errs.append("dinh_dang: gold_dieu phải là danh sách {so_hieu, dieu nguyên}")
    d = item.get("ngay_ap_dung_dung")
    if isinstance(d, str) and d != "hom_nay" and not (re.fullmatch(r"\d{4}", d) or _valid_iso(d)):
        errs.append(f"dinh_dang: ngay_ap_dung_dung không hợp lệ: {d!r}")
    return errs


def _valid_iso(d: str) -> bool:
    try:
        date.fromisoformat(d)
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", d))
    except ValueError:
        return False


def _side_keys(part: dict | None) -> set[tuple[str, int]]:
    if not part:
        return set()
    key = norm_so_hieu(part["so_hieu"])
    return {(key, part["dieu"])} | {(key, x["dieu"]) for x in part.get("dieu_phu") or []}


def _check_group_g(item: dict, row: dict) -> list[str]:
    errs = []
    if not (row.get("sap_hieu_luc") is True or row.get("phien_ban_ke_tiep")):
        errs.append(f"nhom_g_dong: dòng {row['ma']} không có sap_hieu_luc hoặc phien_ban_ke_tiep")
    if item["ngay_ap_dung_dung"] != "hom_nay":
        errs.append("nhom_g_ngay: ngay_ap_dung_dung phải là hom_nay")
    if (item.get("ky_vong") or {}).get("canh_bao_sap_hieu_luc") is not True:
        errs.append("nhom_g_ky_vong: ky_vong.canh_bao_sap_hieu_luc phải là true")
    if row.get("loai") != "bai_bo" and not item.get("dau_hieu_luu_y"):
        errs.append("nhom_g_dau_hieu: dau_hieu_luu_y phải khác rỗng (trừ dòng bai_bo)")
    return errs


def validate_item(item: dict, catalog: dict) -> list[str]:
    """Moi loi co dang 'ma_loi: mo ta'; ma_loi co dinh theo tung quy tac."""
    if not isinstance(item, dict) or (errs := _check_format(item)):
        return errs if isinstance(item, dict) else ["dinh_dang: câu không phải đối tượng JSON"]
    errors: list[str] = []
    nhom, ma = item["nhom"], item.get("ma_thay_doi")
    if nhom not in LOAI_MOC or item.get("loai_moc") != LOAI_MOC[nhom]:
        return [f"nhom_loai_moc: nhóm {nhom!r} không khớp loai_moc {item.get('loai_moc')!r}"]
    row = next((r for r in catalog["thay_doi"] if r["ma"] == ma), None)
    if row is None and nhom != "E":
        return [f"ma_khong_co: ma_thay_doi {ma!r} không có trong danh mục"]
    dates = _target_dates(item, catalog)
    if nhom == "E":
        if any(d >= catalog["moc_du_lieu_som_nhat"] for d in dates):
            errors.append("nhom_e_ngay: ngày phải trước moc_du_lieu_som_nhat")
        if item["gold_dieu"]:
            errors.append("nhom_e_gold: gold_dieu phải rỗng")
    else:
        applying = ("moi" if row.get("phien_ban_ke_tiep") else "cu") if nhom[0] == "G" else None
        sides = _side_keys(row.get(applying)) if applying else _side_keys(row.get("cu")) | _side_keys(row.get("moi"))
        for g in item["gold_dieu"]:
            if (norm_so_hieu(g["so_hieu"]), g["dieu"]) not in sides:
                where = f"phía đang áp dụng ({applying}) của" if applying else "cu/moi của"
                errors.append(f"gold_ngoai_danh_muc: {g['so_hieu']} Điều {g['dieu']} không thuộc {where} {ma}")
            elif not any(in_force(catalog, g["so_hieu"], g["dieu"], d) for d in dates):
                errors.append(f"gold_sai_thoi_ky: {g['so_hieu']} Điều {g['dieu']} không có hiệu lực tại {item['ngay_ap_dung_dung']}")
        errors += _check_group_g(item, row) if nhom[0] == "G" else (
            ["nhom_sap_hieu_luc: nhóm A–E không được dùng dòng sap_hieu_luc"] if row.get("sap_hieu_luc") else [])
        changed, today = _change_date(row), date.fromisoformat(catalog["hom_nay"])
        if nhom == "A" and not _months_before(today, WINDOW_MONTHS) <= changed <= today:
            errors.append(f"nhom_a_cua_so: ngày đổi {changed} ngoài {WINDOW_MONTHS} tháng trước hom_nay")
        if nhom == "D" and str(changed.year) != item["ngay_ap_dung_dung"]:
            errors.append(f"nhom_d_nam: ngày đổi {changed} không nằm trong năm {item['ngay_ap_dung_dung']}")
        if nhom == "D" and (changed.month, changed.day) == (1, 1):
            errors.append(f"nhom_d_dau_nam: ngày đổi {changed} là đầu năm nên chỉ nêu năm không gây mơ hồ")
    # cau that viet truoc khi co danh muc nen khong the chep tu danh muc
    if row and item["nguon"] != "that":
        # tung truong rieng de cum n-gram khong bac qua ranh gioi
        source = {g for part in (row.get("tom_tat_cu"), row.get("tom_tat_moi"), row.get("chu_de")) for g in _ngrams(part)}
        if source & _ngrams(item["cau_hoi"]):
            errors.append(f"ro_tu_ngu: câu hỏi chứa cụm {NGRAM} âm tiết trùng danh mục")
    return errors


def dedupe(items: list[dict]) -> list[dict]:
    seen_q, seen_k, kept = set(), set(), []
    for it in items:
        q = " ".join(_words(it["cau_hoi"]))
        k = (it["nguon"], it.get("ma_thay_doi"), it["nhom"], it["ngay_ap_dung_dung"])
        if q in seen_q or (it.get("ma_thay_doi") and k in seen_k):
            continue
        seen_q.add(q), seen_k.add(k), kept.append(it)
    return kept


def split(items: list[dict], seed: int = 42) -> tuple[list[dict], list[dict]]:
    dup = sorted(i for i, n in Counter(it["id"] for it in items).items() if n > 1)
    if dup:
        raise ValueError(f"Trùng id câu hỏi: {', '.join(dup)}")
    # thu tu co dinh theo id: bo 1 cau chi lam 1 cau ke tiep vao thay, khong xao lai ca dev
    def rank(i: dict) -> str:
        return hashlib.sha256(f"{seed}:{i['id']}".encode()).hexdigest()

    dev: list[dict] = []
    for g in LOAI_MOC:
        for src, n in (("that", DEV_THAT[g]), ("soan", DEV_GROUP[g] - DEV_THAT[g])):
            pool = sorted((i for i in items if i["nhom"] == g and i["nguon"] == src), key=rank)
            if len(pool) < n:
                raise ValueError(f"Không đủ câu cho dev: nhóm {g} nguồn {src} cần {n}, chỉ có {len(pool)}")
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
        dropped.update(e.split(":")[0] for e in errs)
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
        (args.out_dir / f"temporal_{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    print(f"Tổng {len(items)} câu, giữ {len(kept)}; dev {len(dev)}, test {len(test)}")
    for reason, n in dropped.items():
        print(f"  loại {n}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
