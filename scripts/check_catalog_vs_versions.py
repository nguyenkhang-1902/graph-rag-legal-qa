"""SC-010: ranh gioi phien ban Dieu trong kho v2 phai KHOP 100% danh muc thay doi da duyet.

Danh muc ghi ngay CUOI con hieu luc (BAO GOM); kho dung `den` LOAI TRU (open-ended = 99991231):
  - Dieu `cu`  : co phien ban voi den == hieu_luc_den + 1 ngay
  - Dieu `moi` : co phien ban voi tu  == hieu_luc_tu
  - Dieu `moi` cua dong bai_bo CUNG Dieu voi cu: khong kiem (Dieu chi bi dong); cu/moi cung Dieu: chi can mot moc dung
  - phien_ban_ke_tiep: ban `moi` dong tai moi.hieu_luc_den + 1 ngay, ban ke tiep bat dau tai hieu_luc_tu
  - dieu_phu: moi Dieu phu cua cu/moi duoc kiem cung moc voi ben cua no
  - van ban (hieu_luc_van_ban): min(tu) == ngay bat dau (hoac ngoai_le_dieu som hon),
    max(den) == hieu_luc_den + 1 ngay (con hieu luc -> 99991231)

    python -m scripts.check_catalog_vs_versions
"""
from __future__ import annotations

import sys
from collections import defaultdict
from datetime import date, timedelta

from app.temporal.manifest import chi_nap_dieu_sua_doi_ids

from scripts.check_change_catalog import (
    DEFAULT_PATH, LOAI, NEEDS_CU, NEEDS_MOI, check_catalog, load_catalog, norm_so_hieu,
)

OPEN_ENDED = 99991231


def _int(d: date) -> int:
    return d.year * 10000 + d.month * 100 + d.day


def _iso(s: str) -> date:
    return date.fromisoformat(s)


def _article_id(part: dict) -> str:
    return f"{norm_so_hieu(part['so_hieu'])}_dieu-{part['dieu']}"


def _whole_article(row: dict, side: str) -> bool:
    """Ben khong co khoan = ca Dieu doi (kiem phien ban cuoi/dau); co khoan hoac sua_khoan =
    Dieu van tiep tuc nen chi can MOT phien ban co moc dung."""
    return row.get("loai") != "sua_khoan" and not (row.get(side) or {}).get("khoan")


def _check_point(ma: str, label: str, aid: str, versions_by_article: dict[str, list[dict]],
                 field: str, expected: int, strict: bool) -> list[str]:
    """field 'den': ban cuoi (strict) hoac mot ban bat ky co den == expected; 'tu' tuong tu voi ban dau."""
    if aid not in versions_by_article:
        return [f"{ma}: Điều {label} {aid} không có trong kho (kỳ vọng phiên bản {field}={expected})"]
    found = sorted(v[field] for v in versions_by_article[aid])
    if (found[-1 if field == "den" else 0] != expected) if strict else (expected not in found):
        return [f"{ma}: Điều {label} {aid} kỳ vọng {field}={expected}, kho có {field}={found}"]
    return []


def _check_row(row: dict, versions_by_article: dict[str, list[dict]]) -> list[str]:
    errors = []
    ma, loai = row.get("ma"), row.get("loai")
    if loai not in LOAI:
        return [f"{ma}: loai không hợp lệ: {loai!r}"]
    for side, needed in (("cu", NEEDS_CU), ("moi", NEEDS_MOI)):
        if loai in needed and not row.get(side):
            errors.append(f"{ma}: loai {loai} bắt buộc có '{side}' nhưng danh mục thiếu")
    cu, moi, nxt = row.get("cu"), row.get("moi"), row.get("phien_ban_ke_tiep")
    same_article = bool(cu and moi) and _article_id(cu) == _article_id(moi)  # Dieu van tiep tuc -> khong co moc dau/cuoi
    strict_cu = _whole_article(row, "cu") and not same_article
    strict_moi = _whole_article(row, "moi") and not same_article and not nxt
    if cu:
        expected = _int(_iso(cu["hieu_luc_den"]) + timedelta(days=1))
        errors += _check_point(ma, "cũ", _article_id(cu), versions_by_article, "den", expected, strict_cu)
    skip_moi = loai == "bai_bo" and same_article  # bai bo: Dieu chi bi dong, khong co ban moi bat dau
    if moi and not skip_moi:
        errors += _check_point(ma, "mới", _article_id(moi), versions_by_article, "tu", _int(_iso(moi["hieu_luc_tu"])), strict_moi)
    if moi and nxt and not moi.get("hieu_luc_den"):
        errors.append(f"{ma}: phien_ban_ke_tiep cần moi.hieu_luc_den nhưng danh mục thiếu")
    elif moi and nxt:
        expected = _int(_iso(moi["hieu_luc_den"]) + timedelta(days=1))
        errors += _check_point(ma, "mới", _article_id(moi), versions_by_article, "den", expected, False)
        errors += _check_point(ma, "kế tiếp", _article_id(nxt), versions_by_article, "tu", _int(_iso(nxt["hieu_luc_tu"])), False)
    for side, field, part in (("cu", "den", cu), ("moi", "tu", None if skip_moi else moi)):
        for extra in (part or {}).get("dieu_phu") or []:
            date_key = "hieu_luc_den" if side == "cu" else "hieu_luc_tu"
            expected = _int(_iso(part[date_key]) + (timedelta(days=1) if side == "cu" else timedelta(0)))
            aid = _article_id({"so_hieu": part["so_hieu"], "dieu": extra["dieu"]})
            errors += _check_point(ma, f"phụ ({side})", aid, versions_by_article, field, expected, False)
    return errors


def _check_doc(doc: dict, versions_by_article: dict[str, list[dict]]) -> list[str]:
    slug = norm_so_hieu(doc["so_hieu"])
    versions = [v for aid, vs in versions_by_article.items() if aid.startswith(f"{slug}_dieu-") for v in vs]
    if not versions:
        return [f"Văn bản {doc['so_hieu']}: không có phiên bản nào trong kho"]
    starts = [_iso(doc["hieu_luc_tu"])] + [_iso(e["hieu_luc_tu"]) for e in doc.get("ngoai_le_dieu") or []]
    exp_tu = _int(min(starts))
    exp_den = _int(_iso(doc["hieu_luc_den"]) + timedelta(days=1)) if doc.get("hieu_luc_den") else OPEN_ENDED
    got_tu, got_den = min(v["tu"] for v in versions), max(v["den"] for v in versions)
    errors = []
    if got_tu != exp_tu:
        errors.append(f"Văn bản {doc['so_hieu']}: tu nhỏ nhất kỳ vọng {exp_tu}, kho có {got_tu}")
    if got_den != exp_den:
        errors.append(f"Văn bản {doc['so_hieu']}: den lớn nhất kỳ vọng {exp_den}, kho có {got_den}")
    return errors


def compare(catalog: dict, versions_by_article: dict[str, list[dict]]) -> list[str]:
    # luat ngoai linh vuc chi nap Dieu sua doi: khong co phien ban toan van de doi chieu hieu luc ca van ban
    skip = chi_nap_dieu_sua_doi_ids()
    errors = [e for doc in catalog.get("hieu_luc_van_ban", []) if norm_so_hieu(doc["so_hieu"]) not in skip
              for e in _check_doc(doc, versions_by_article)]
    for row in catalog.get("thay_doi", []):
        errors += _check_row(row, versions_by_article)
    return errors


def _load_versions() -> dict[str, list[dict]]:
    import chromadb

    from app import config

    col = chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIR).get_collection(config.CHROMA_COLLECTION_NAME)
    by_article = defaultdict(list)
    for m in col.get(include=["metadatas"])["metadatas"]:
        by_article[m["article_id"]].append({"tu": int(m["tu"]), "den": int(m["den"])})
    return by_article


def main(argv: list[str]) -> int:
    catalog = load_catalog(argv[0] if argv else DEFAULT_PATH)
    total = len(catalog["hieu_luc_van_ban"]) + len(catalog["thay_doi"])
    if total == 0:
        print("LỖI  Danh mục chưa có dòng nào đã duyệt (nguoi_duyet) - không có gì để kiểm, KHÔNG tính là đạt.")
        return 1
    errors = [f"cấu trúc danh mục: {e}" for e in check_catalog(catalog)]
    if errors:
        for e in errors:
            print(f"LỖI  {e}")
        return 1
    errors = compare(catalog, _load_versions())
    for e in errors:
        print(f"LỖI  {e}")
    # ponytail: moi dong co the sinh >1 loi nen % chi la xap xi; du cho cong 100%
    pct = 100 * max(total - len(errors), 0) / total
    print(f"{'ĐẠT' if not errors else 'KHÔNG ĐẠT'}: khớp {pct:.1f}% ({total} dòng đã duyệt, {len(errors)} lỗi).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
