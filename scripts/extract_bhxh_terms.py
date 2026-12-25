"""extract_bhxh_terms.py: trich xuat canh DEFINES/USES_TERM cho corpus BHXH
da fetch (`data/raw/bhxh/*.txt`), cho graph traversal (`REFERENCES|DEFINES`)
hoat dong day du.

Vi sao file RIENG (khong dung `scripts/extract_terms.py` cu): extract_terms
doc `.md` MOT-Dieu-MOT-file (corpus Zalo cu, qua discover_documents/
parse_file -> parsed.articles[0]). Corpus BHXH la `.txt` NHIEU-Dieu-mot-file
(parse_vbpl_content -> _all_articles). Mirror dung pattern
`extract_bhxh_references.py` da dung de adapt reference-extraction sang dinh
dang BHXH - CHI khac o engine extract (definitions/usages thay vi references).

CRITICAL: parse KEM `so_hieu_hint = so_hieu_from_slug(<ten file>)` - GIONG
HET embed_bhxh.py/ingest. article_id gan DEFINES phai KHOP article_id da
ingest; upsert_definitions dung `MATCH (a:Article {article_id})` nen id lech
(vd tu sidecar rong/body dan chieu van ban khac) -> MATCH truot -> 0 DEFINES
im lang (dung lop bug da fix o bug #2).

2-pass (xem extract_terms.py docstring): Pass 1 thu thap TOAN BO dinh nghia
truoc (Term+DEFINES), Pass 2 moi tinh USES_TERM voi day du known_terms -
tranh bo sot USES_TERM cho Article duyet TRUOC khi term no dung duoc dinh
nghia. Article TU dinh nghia term khong tinh la "dung lai" chinh no.

Khong batch (khac extract_terms.py): corpus BHXH ~1k Article, mot UNWIND du.
"""
from __future__ import annotations

from pathlib import Path

from app.extraction.term_extractor import (
    ExtractedDefinition,
    extract_definitions_rule_based,
    extract_term_usages_rule_based,
)
from app.extraction.vbpl_parser import parse_vbpl_content
from app.graph_store.neo4j_client import Neo4jClient
from app.graph_store.upsert import upsert_definitions, upsert_term_usages
from app.ingest import _all_articles
from app.temporal.raw_overrides import read_raw_text
from scripts.extract_bhxh_references import DEFAULT_DATA_DIR, _noidung_files
from scripts.fetch_bhxh_corpus import so_hieu_from_slug


def extract_bhxh_terms(
    paths: list[Path], client: Neo4jClient
) -> tuple[int, int]:
    """2-pass tren `paths` (file noi_dung BHXH): ghi Term+DEFINES (Pass 1)
    roi USES_TERM (Pass 2). Tra ve (so DEFINES, so USES_TERM).

    Doc sidecar `.tt.txt` + hint so hieu tu ten file (slug curated) -> parse
    -> moi Article -> extract dinh nghia/su dung. Giong extract_bhxh_references
    nhung chay 2-pass (USES_TERM can biet TOAN BO term truoc)."""
    # (article_id, full_text) cho ca hai pass - parse MOT LAN.
    articles: list[tuple[str, str]] = []
    for noi_dung_path in paths:
        noi_dung_text = read_raw_text(noi_dung_path)
        tt_path = noi_dung_path.with_name(noi_dung_path.stem + ".tt.txt")
        thuoc_tinh = tt_path.read_text(encoding="utf-8") if tt_path.exists() else ""
        hint = so_hieu_from_slug(noi_dung_path.stem)
        parsed = parse_vbpl_content(noi_dung_text, thuoc_tinh, so_hieu_hint=hint).parsed
        for article in _all_articles(parsed):
            articles.append((article.article_id, article.full_text))

    # Pass 1: thu thap dinh nghia toan corpus.
    definitions_by_article: dict[str, list[ExtractedDefinition]] = {}
    known_terms: dict[str, str] = {}  # term_id -> ten_thuat_ngu
    for article_id, full_text in articles:
        defs = extract_definitions_rule_based(full_text)
        if defs:
            definitions_by_article[article_id] = defs
            for d in defs:
                known_terms.setdefault(d.term_id, d.ten_thuat_ngu)

    definition_rows = [
        {
            "article_id": article_id,
            "term_id": d.term_id,
            "ten_thuat_ngu": d.ten_thuat_ngu,
            "dinh_nghia": d.dinh_nghia,
        }
        for article_id, defs in definitions_by_article.items()
        for d in defs
    ]
    upsert_definitions(client, definition_rows)

    # Pass 2: USES_TERM (loai tru term chinh Article do dinh nghia).
    usage_rows: list[dict] = []
    for article_id, full_text in articles:
        defined = {d.term_id for d in definitions_by_article.get(article_id, [])}
        for usage in extract_term_usages_rule_based(full_text, known_terms):
            if usage.term_id in defined:
                continue
            usage_rows.append({"article_id": article_id, "term_id": usage.term_id})
    upsert_term_usages(client, usage_rows)

    return len(definition_rows), len(usage_rows)


def main() -> None:
    paths = _noidung_files(DEFAULT_DATA_DIR)
    print(f"[extract_bhxh_terms] {len(paths)} file noi_dung trong {DEFAULT_DATA_DIR}")
    client = Neo4jClient()
    try:
        n_def, n_use = extract_bhxh_terms(paths, client)
        print(f"[extract_bhxh_terms] XONG: {n_def} DEFINES, {n_use} USES_TERM.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
