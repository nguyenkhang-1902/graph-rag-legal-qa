"""Danh muc thay doi phap ly DOC LAP (spec 004 §7.3) - kiem cau truc + tra hieu luc.

Danh muc lap tu van ban chinh thuc (vbpl.vn), KHONG tu dau ra bo dung kho.
hieu_luc_den = ngay CUOI con hieu luc (BAO GOM); null = con hieu luc.

    python -m scripts.check_change_catalog [duong_dan]
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

DEFAULT_PATH = Path("data/eval/temporal_change_catalog.json")
LOAI = {"thay_toan_bo", "sua_khoan", "bo_sung", "bai_bo"}
NEEDS_CU = {"thay_toan_bo", "sua_khoan", "bai_bo"}
NEEDS_MOI = {"thay_toan_bo", "sua_khoan", "bo_sung"}
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def norm_so_hieu(s: str) -> str:
    """'145/2020/NĐ-CP' -> '145-2020-nd-cp' (cung quy tac check_corpus_freshness._so_hieu_norm)."""
    return s.strip().lower().replace("/", "-").replace("đ", "d")


def _parse(d) -> date | None:
    try:
        return date.fromisoformat(d) if isinstance(d, str) and _ISO.match(d) else None
    except ValueError:
        return None


def load_catalog(path) -> dict:
    """Doc danh muc, CHI giu dong da duyet (nguoi_duyet khac rong)."""
    cat = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("hieu_luc_van_ban", "thay_doi"):
        cat[key] = [r for r in cat.get(key, []) if str(r.get("nguoi_duyet") or "").strip()]
    return cat


def check_catalog(catalog: dict) -> list[str]:
    errors: list[str] = []

    def need_date(where: str, value, nullable: bool = False) -> date | None:
        d = _parse(value)
        if d is None and not (value is None and nullable):
            errors.append(f"{where}: ngày không đúng ISO YYYY-MM-DD: {value!r}")
        return d

    for key in ("hom_nay", "moc_du_lieu_som_nhat"):
        need_date(key, catalog.get(key))

    docs = set()
    for i, doc in enumerate(catalog.get("hieu_luc_van_ban", [])):
        sh = doc.get("so_hieu")
        where = f"hieu_luc_van_ban[{i}] {sh}"
        if not sh or not doc.get("nguon_kiem_chung"):
            errors.append(f"{where}: thiếu so_hieu/nguon_kiem_chung")
            continue
        if norm_so_hieu(sh) in docs:
            errors.append(f"{where}: so_hieu trùng")
        docs.add(norm_so_hieu(sh))
        tu = need_date(where + ".hieu_luc_tu", doc.get("hieu_luc_tu"))
        if tu and (den := need_date(where + ".hieu_luc_den", doc.get("hieu_luc_den"), True)) and den < tu:
            errors.append(f"{where}: hieu_luc_den trước hieu_luc_tu")
        for j, ex in enumerate(doc.get("ngoai_le_dieu") or []):
            if not isinstance(ex.get("dieu"), int):
                errors.append(f"{where}.ngoai_le_dieu[{j}]: dieu phải là số nguyên")
            need_date(f"{where}.ngoai_le_dieu[{j}].hieu_luc_tu", ex.get("hieu_luc_tu"))
            need_date(f"{where}.ngoai_le_dieu[{j}].hieu_luc_den", ex.get("hieu_luc_den"), True)

    seen = set()
    for i, row in enumerate(catalog.get("thay_doi", [])):
        ma = row.get("ma")
        where = f"thay_doi[{i}] {ma}"
        if not ma or ma in seen:
            errors.append(f"{where}: thiếu ma hoặc ma trùng")
        seen.add(ma)
        loai = row.get("loai")
        if loai not in LOAI:
            errors.append(f"{where}: loai không hợp lệ: {loai!r}")
            continue
        if not row.get("nguon_kiem_chung"):
            errors.append(f"{where}: thiếu nguon_kiem_chung")
        ends = {}
        for side, needed, date_key in (("cu", NEEDS_CU, "hieu_luc_den"), ("moi", NEEDS_MOI, "hieu_luc_tu")):
            if loai not in needed:
                continue
            part = row.get(side)
            if not isinstance(part, dict) or not part.get("so_hieu") or not isinstance(part.get("dieu"), int):
                errors.append(f"{where}: thiếu/sai '{side}' (cần so_hieu + dieu số nguyên)")
                continue
            if norm_so_hieu(part["so_hieu"]) not in docs:
                errors.append(f"{where}.{side}: văn bản {part['so_hieu']} không có trong hieu_luc_van_ban")
            ends[side] = need_date(f"{where}.{side}.{date_key}", part.get(date_key))
            marks = row.get(f"dau_hieu_{side}")
            if not isinstance(marks, list) or not marks or not all(isinstance(m, str) and m.strip() for m in marks):
                errors.append(f"{where}: thiếu dau_hieu_{side}")
        if ends.get("cu") and ends.get("moi") and ends["cu"] + timedelta(days=1) != ends["moi"]:
            errors.append(f"{where}: cu.hieu_luc_den phải là ngày liền trước moi.hieu_luc_tu")
    return errors


def in_force(catalog: dict, so_hieu: str, dieu: int, iso_date: str) -> bool:
    """Dieu `dieu` cua van ban `so_hieu` co hieu luc tai `iso_date` theo danh muc.

    thay_toan_bo / bo_sung (khong khoan): Dieu ben `moi` chi co hieu luc tu moi.hieu_luc_tu.
    sua_khoan / bo_sung co khoan: Dieu VAN TON TAI truoc ngay doi (True) - phan biet ban cu/moi
    cua khoan cham qua dau_hieu (spec §7.3), khong qua in_force."""
    d, key = date.fromisoformat(iso_date), norm_so_hieu(so_hieu)
    doc = next((x for x in catalog.get("hieu_luc_van_ban", []) if norm_so_hieu(x["so_hieu"]) == key), None)
    if doc is None:
        return False
    tu, den = doc["hieu_luc_tu"], doc.get("hieu_luc_den")
    for ex in doc.get("ngoai_le_dieu") or []:
        if ex.get("dieu") == dieu:
            tu, den = ex["hieu_luc_tu"], ex.get("hieu_luc_den", den)
    if d < date.fromisoformat(tu) or (den and d > date.fromisoformat(den)):
        return False
    for row in catalog.get("thay_doi", []):
        cu, moi, loai = row.get("cu") or {}, row.get("moi") or {}, row.get("loai")
        whole_cu = loai == "thay_toan_bo" or (loai == "bai_bo" and not cu.get("khoan"))
        if whole_cu and norm_so_hieu(cu.get("so_hieu", "")) == key and cu.get("dieu") == dieu:
            if d > date.fromisoformat(cu["hieu_luc_den"]):
                return False
        starts_moi = loai == "thay_toan_bo" or (loai == "bo_sung" and not moi.get("khoan"))
        if starts_moi and norm_so_hieu(moi.get("so_hieu", "")) == key and moi.get("dieu") == dieu \
                and d < date.fromisoformat(moi["hieu_luc_tu"]):
            return False
    return True


def period_key(catalog: dict, ma: str, iso_date: str) -> str:
    """'cu' | 'moi' - ben co hieu luc tai `iso_date` cua thay doi `ma`."""
    row = next((r for r in catalog["thay_doi"] if r["ma"] == ma), None)
    if row is None:
        raise ValueError(f"ma khong ton tai: {ma}")
    boundary = (date.fromisoformat(row["moi"]["hieu_luc_tu"]) if row.get("moi")
                else date.fromisoformat(row["cu"]["hieu_luc_den"]) + timedelta(days=1))
    return "moi" if date.fromisoformat(iso_date) >= boundary else "cu"


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else DEFAULT_PATH
    raw = json.loads(path.read_text(encoding="utf-8"))
    errors = check_catalog(raw)
    for e in errors:
        print(f"LỖI  {e}")
    pending = [r.get("ma") or r.get("so_hieu") for k in ("hieu_luc_van_ban", "thay_doi")
               for r in raw.get(k, []) if not str(r.get("nguoi_duyet") or "").strip()]
    if pending:
        print(f"CẢNH BÁO  {len(pending)} dòng chưa duyệt (nguoi_duyet rỗng) - chưa được dùng để soạn/chấm.")
    print(f"{len(raw.get('hieu_luc_van_ban', []))} văn bản, {len(raw.get('thay_doi', []))} thay đổi, "
          f"{len(errors)} lỗi cấu trúc.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
