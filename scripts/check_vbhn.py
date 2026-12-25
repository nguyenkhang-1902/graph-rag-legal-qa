"""Doi chieu phien ban dang hieu luc (tai ngay doi chieu) voi van ban hop nhat (SC-008).

    python -m scripts.check_vbhn [--ngay YYYY-MM-DD] [--offline]

Mac dinh doc kho Chroma v2 + tai VBHN tu vbpl; --offline dung data/raw + build_all_versions trong bo nho.
Ma thoat != 0 khi ti le < 0.95 hoac con Dieu lech chua co giai thich.
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path

from app.extraction.vbpl_parser import parse_vbpl_content
from app.ingest import _all_articles
from app.temporal.dates import today_int
from app.temporal.manifest import load_manifest
from app.temporal.raw_overrides import read_raw_text
from app.temporal.versions import _VBPL_NOISE, snapshot_from_article
from scripts.fetch_bhxh_corpus import _slug_from_url, so_hieu_from_slug

BUILD_REPORT = Path("data/build_report.json")
EXPLANATIONS = Path("data/eval/vbhn_lech_giai_thich.json")
RAW_DIR = Path("data/raw/bhxh")
MIN_RATIO = 0.95
_QUOTES = str.maketrans("", "", '"“”„‟')
_FOOTNOTE_MARK = re.compile(r"\[\d+\]")
_SECTION_DOT = re.compile(r"\b(Mục|Chương) (\d+|[IVXL]+)\.")
_PASSED_MARKER = "Luật này được Quốc hội"
_SITE_FOOTER = "CƠ SỞ DỮ LIỆU QUỐC GIA"
_MAX_SIGNATURE_LINES = 6
_END_MARK = re.compile(r"\./\.$")
_VBHN_CERTIFICATION = re.compile(r"(?m)^\s*VĂN PHÒNG QUỐC HỘI\s*$")


def _strip_site_trailer(lines: list[str]) -> list[str]:
    """Chi cat khoi duoi (cau 'Luat nay duoc Quoc hoi...' + chu ky + footer trang) khi footer nam sat ngay sau;
    marker giua Dieu khong co footer di kem thi giu nguyen de van bi so sanh."""
    stripped = [l.strip() for l in lines]
    for i, line in enumerate(stripped):
        if line.startswith(_PASSED_MARKER):
            footer = next((j for j in range(i + 1, len(stripped)) if stripped[j].startswith(_SITE_FOOTER)), None)
            if footer is not None and footer - i <= _MAX_SIGNATURE_LINES:
                return lines[:i]
    return lines


def _normalise(text: str) -> str:
    lines = _strip_site_trailer(unicodedata.normalize("NFC", text).splitlines())
    kept = [l for l in lines if not l.strip().startswith(_VBPL_NOISE)]
    flat = _FOOTNOTE_MARK.sub("", "\n".join(kept).translate(_QUOTES))
    return _END_MARK.sub(".", re.sub(r"\s+", " ", _SECTION_DOT.sub(r"\1 \2", flat)).strip())


def compare(current: dict[str, str], vbhn: dict[str, str], giai_thich: dict[str, str] | None = None) -> dict:
    lech = [k for k, v in vbhn.items() if _normalise(current.get(k, "")) != _normalise(v)]
    khop = len(vbhn) - len(lech)
    explained = giai_thich or {}
    return {
        "khop": khop, "lech": lech, "ti_le": khop / len(vbhn) if vbhn else 0.0,
        "lech_chua_giai_thich": [k for k in lech if k not in explained],
    }


def current_articles(items, date_int: int) -> dict[str, str]:
    """items: (metadata co so_dieu/tu/den, text). Lay phien ban dang hieu luc tai `date_int`: tu <= date < den."""
    return {m["so_dieu"]: text for m, text in items if m["tu"] <= date_int < m["den"]}


def vbhn_articles_from_text(noi_dung: str, thuoc_tinh: str, so_hieu_hint) -> dict[str, str]:
    body = _VBHN_CERTIFICATION.split(noi_dung, maxsplit=1)[0]
    doc = parse_vbpl_content(body, thuoc_tinh, so_hieu_hint=so_hieu_hint)
    return {str(a.so_dieu): snapshot_from_article(a, doc.parsed.doc_id).render() for a in _all_articles(doc.parsed)}


def _vbhn_articles(url: str, offline: bool) -> dict[str, str]:
    slug = _slug_from_url(url)
    if offline:
        tt = RAW_DIR / f"{slug}.tt.txt"
        noi_dung, thuoc_tinh = read_raw_text(RAW_DIR / f"{slug}.txt"), tt.read_text(encoding="utf-8") if tt.exists() else ""
    else:
        from scripts.fetch_bhxh_corpus import fetch_vbpl_document

        noi_dung, thuoc_tinh = fetch_vbpl_document(url)
    return vbhn_articles_from_text(noi_dung, thuoc_tinh, so_hieu_from_slug(slug))


def _chroma_items(doc_id: str):
    import chromadb

    from app import config

    col = chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIR).get_collection(config.CHROMA_COLLECTION_NAME)
    got = col.get(where={"doc_id": doc_id}, include=["documents", "metadatas"])
    return list(zip(got["metadatas"], got["documents"]))


def _offline_items(doc_id: str):
    from scripts.build_versions import build_all_versions

    result = build_all_versions(RAW_DIR, load_manifest())
    return [({"so_dieu": v.so_dieu, "tu": v.tu, "den": v.den}, v.text) for v in result.versions if v.doc_id == doc_id]


def exit_code(results: dict[str, dict]) -> int:
    ok = bool(results) and all(r["ti_le"] >= MIN_RATIO and not r["lech_chua_giai_thich"] for r in results.values())
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ngay", default="", help="ngay doi chieu YYYY-MM-DD (mac dinh: hom nay)")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args(argv)
    ngay = today_int(args.ngay)
    explanations = json.loads(EXPLANATIONS.read_text(encoding="utf-8")) if EXPLANATIONS.exists() else {}
    entries = [e for e in load_manifest() if e.vai_tro == "vbhn_kiem"]
    if not entries:
        print("Khong co muc vbhn_kiem trong manifest -> SC-008 khong do duoc.")
    results = {}
    for e in entries:
        items = _offline_items(e.kiem_cho) if args.offline else _chroma_items(e.kiem_cho)
        res = compare(current_articles(items, ngay), _vbhn_articles(e.url, args.offline), explanations.get(e.kiem_cho, {}))
        results[e.kiem_cho] = {"ngay_doi_chieu": ngay, **res}
        print(e.kiem_cho, ngay, res["khop"], "khop", len(res["lech"]), "lech", f"ti_le={res['ti_le']:.3f}",
              "chua_giai_thich=", res["lech_chua_giai_thich"])
    if not args.offline:
        report = json.loads(BUILD_REPORT.read_text(encoding="utf-8")) if BUILD_REPORT.exists() else {}
        report["vbhn"] = results
        BUILD_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return exit_code(results)


if __name__ == "__main__":
    raise SystemExit(main())
