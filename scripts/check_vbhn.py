"""Doi chieu phien ban con hieu luc trong kho v2 voi van ban hop nhat (SC-008)."""
import json
import re
from pathlib import Path

import chromadb

from app import config
from app.extraction.vbpl_parser import parse_vbpl_content
from app.ingest import _all_articles
from app.temporal.dates import OPEN_END
from app.temporal.manifest import load_manifest
from app.temporal.versions import _VBPL_NOISE, snapshot_from_article
from scripts.fetch_bhxh_corpus import _slug_from_url, fetch_vbpl_document, so_hieu_from_slug

BUILD_REPORT = Path("data/build_report.json")
_QUOTES = str.maketrans("", "", '"“”„‟')


def _normalise(text: str) -> str:
    lines = (l for l in text.splitlines() if not l.strip().startswith(_VBPL_NOISE))
    return re.sub(r"\s+", " ", "\n".join(lines).translate(_QUOTES)).strip()


def compare(current: dict[str, str], vbhn: dict[str, str]) -> dict:
    lech = [k for k, v in vbhn.items() if _normalise(current.get(k, "")) != _normalise(v)]
    khop = len(vbhn) - len(lech)
    return {"khop": khop, "lech": lech, "ti_le": khop / len(vbhn) if vbhn else 0.0}


def _vbhn_articles(url: str) -> dict[str, str]:
    slug = _slug_from_url(url)
    noi_dung, thuoc_tinh = fetch_vbpl_document(url)
    doc = parse_vbpl_content(noi_dung, thuoc_tinh, so_hieu_hint=so_hieu_from_slug(slug))
    return {str(a.so_dieu): snapshot_from_article(a, doc.parsed.doc_id).render() for a in _all_articles(doc.parsed)}


def _current_articles(doc_id: str) -> dict[str, str]:
    col = chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIR).get_collection(config.CHROMA_COLLECTION_NAME)
    got = col.get(where={"$and": [{"doc_id": doc_id}, {"den": OPEN_END}]}, include=["documents", "metadatas"])
    return {m["so_dieu"]: d for m, d in zip(got["metadatas"], got["documents"])}


def main() -> None:
    report = json.loads(BUILD_REPORT.read_text(encoding="utf-8")) if BUILD_REPORT.exists() else {}
    report["vbhn"] = {}
    entries = [e for e in load_manifest() if e.vai_tro == "vbhn_kiem"]
    if not entries:
        print("Khong co muc vbhn_kiem trong manifest -> SC-008 khong do duoc.")
    for e in entries:
        res = compare(_current_articles(e.kiem_cho), _vbhn_articles(e.url))
        report["vbhn"][e.kiem_cho] = res
        print(e.kiem_cho, res["khop"], "khop", len(res["lech"]), "lech", f"ti_le={res['ti_le']:.3f}", res["lech"])
    BUILD_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
