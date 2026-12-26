"""Anh chup danh sach van ban dang co trong kho (spec 007 T003) + tra cuu `co_trong_kho`.

Tao lai (can van ban tho da crawl, data/raw/ khong commit):
    python -m scripts.product_eval.kho_snapshot --raw-dir data/raw/bhxh
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

from app.extraction.doc_identity import build_doc_identity, so_hieu_from_slug
from scripts.product_eval.so_hieu import cung_van_ban, khoa_so_hieu

DEFAULT_OUT = Path("data/eval/product/kho_van_ban.json")
DEFAULT_RAW = Path("data/raw/bhxh")
CATALOG = Path("data/eval/temporal_change_catalog.json")


def build_snapshot(manifest, catalog: dict, versions, doc_meta: dict) -> dict:
    articles: dict[str, set[str]] = {}
    for v in versions:
        articles.setdefault(v.doc_id, set()).add(str(v.so_dieu))
    docs = {}
    for entry in manifest:
        if entry.vai_tro != "goc":
            continue
        parts = so_hieu_from_slug(entry.url)
        if parts is None:
            raise ValueError(f"không rút được số hiệu từ URL {entry.url}")
        ident = build_doc_identity(*parts)
        if ident.doc_id in docs:
            continue
        cat = _catalog_row(catalog, ident.doc_id)
        docs[ident.doc_id] = {
            "doc_id": ident.doc_id,
            "so_hieu": (cat or {}).get("so_hieu") or doc_meta.get(ident.doc_id, {}).get("so_hieu") or ident.so_hieu,
            "ten": (cat or {}).get("ten"),
            "hieu_luc_tu": entry.ngay_hieu_luc or (cat or {}).get("hieu_luc_tu"),
            "hieu_luc_den": entry.ngay_het_hieu_luc or (cat or {}).get("hieu_luc_den"),
            "chi_nap_dieu_sua_doi": entry.chi_nap_dieu_sua_doi,
            "dieu": sorted(articles.get(ident.doc_id, ()), key=_article_order),
        }
    rows = sorted(docs.values(), key=lambda d: d["doc_id"])
    return {
        "_huong_dan": "Sinh tự động, không sửa tay. Tạo lại: python -m scripts.product_eval.kho_snapshot --raw-dir <data/raw/bhxh>",
        "so_van_ban": len(rows),
        "van_ban": rows,
    }


def _catalog_row(catalog: dict, doc_id: str) -> dict | None:
    key = khoa_so_hieu(doc_id)
    return next((r for r in catalog.get("hieu_luc_van_ban", []) if khoa_so_hieu(r["so_hieu"]) == key), None)


def _article_order(so_dieu: str):
    m = re.match(r"(\d+)(.*)", so_dieu)
    return (int(m.group(1)), m.group(2)) if m else (10**9, so_dieu)


def load_snapshot(path: Path = DEFAULT_OUT) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _default_snapshot() -> dict:
    return load_snapshot(DEFAULT_OUT)


def tim_van_ban(so_hieu: str, kho: dict | None = None) -> dict | None:
    key = khoa_so_hieu(so_hieu)
    if key is None:
        return None
    kho = kho if kho is not None else _default_snapshot()
    return next((d for d in kho["van_ban"] if cung_van_ban(key, khoa_so_hieu(d["doc_id"]))), None)


def co_trong_kho(so_hieu: str, dieu: int | str | None = None, kho: dict | None = None) -> bool:
    doc = tim_van_ban(so_hieu, kho)
    if doc is None:
        return False
    if dieu is None:
        return not doc.get("chi_nap_dieu_sua_doi")  # luat chi nap Dieu sua doi: noi dung rieng khong co trong kho
    if doc.get("dieu") is None:
        raise ValueError(f"ảnh chụp kho không có danh sách Điều của {doc['doc_id']} - tạo lại kèm --raw-dir")
    return str(dieu) in doc["dieu"]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    if not args.raw_dir.is_dir() or not any(args.raw_dir.glob("*.txt")):
        print(f"không thấy văn bản thô ở {args.raw_dir} - cần thư mục đã crawl để lấy danh sách Điều")
        return 2

    from app.temporal.manifest import load_manifest
    from scripts.build_versions import build_all_versions

    manifest = load_manifest()
    result = build_all_versions(args.raw_dir, manifest)
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    snap = build_snapshot(manifest, catalog, result.versions, result.doc_meta)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(snap, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    empty = [d["doc_id"] for d in snap["van_ban"] if not d["dieu"]]
    print(f"{snap['so_van_ban']} văn bản -> {args.out}" + (f"; không có Điều: {empty}" if empty else ""))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
