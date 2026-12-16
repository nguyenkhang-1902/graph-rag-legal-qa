"""build_corpus.py: MOT lenh xay lai TOAN BO corpus - idempotent + tu verify.

Bien quy trinh 5 script roi (chay tay, phu thuoc thu tu, don tay) thanh MOT
lenh tin cay. Moi lan chay cho ra CUNG mot trang thai sach.

Cac buoc (tu dong, dung thu tu):
  0. GUARD  - chi chay khi TEMPORAL_ENABLED=true (kho v2, `.env.v2`) - khong bao gio xoa kho v1.
  1. CRAWL  - neu --refresh HOAC data/raw/bhxh trong: fetch_bhxh_corpus persist
              .txt + sidecar tu vbpl.vn. Nguoc lai dung .txt da co (offline, nhanh).
  2. VERSIONS (thuan) - build_all_versions tu .txt -> kiem toan ven. Loi -> dung, kho cu NGUYEN VEN.
  3. WIPE   - xoa sach graph (Document/Chapter/Article/Clause/Term + moi canh)
              + Chroma collection. (Corpus la lao dong-BHXH, khong con Zalo.)
  4. INGEST - doc .txt + sidecar -> ingest_vbpl_doc -> Neo4j; ghi Version + embed Chroma.
  5. REFS   - extract_bhxh_references (alias cross-doc) -> canh REFERENCES.
  6. TERMS  - extract_bhxh_terms (rule-based) -> Term + DEFINES + USES_TERM
              (WIPE xoa chung, buoc nay tao lai; traversal dung REFERENCES|DEFINES).
  7. RECONCILE - Chroma count PHAI == so phien ban. Lech -> loi.

CACH DUNG (kho v2):
    set -a; source .env.v2; set +a; python -m scripts.build_corpus            # rebuild tu .txt da co
    set -a; source .env.v2; set +a; python -m scripts.build_corpus --refresh  # crawl lai tu vbpl.vn (~10 phut)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import chromadb

from app import config
from app.graph_store.neo4j_client import Neo4jClient
from app.graph_store.upsert import mark_amending_articles, upsert_version_amends, upsert_versions
from app.temporal.manifest import load_manifest
from app.temporal.raw_overrides import read_raw_text
from scripts.build_versions import build_all_versions
from scripts.embed_versions import embed_versions
from scripts.extract_bhxh_references import _noidung_files, extract_bhxh_references
from scripts.extract_bhxh_terms import extract_bhxh_terms
from scripts.fetch_bhxh_corpus import (
    BHXH_CORPUS_URLS,
    _slug_from_url,
    fetch_bhxh_corpus,
    ingest_vbpl_doc,
    so_hieu_from_slug,
)

RAW_DIR = Path("data/raw/bhxh")
BUILD_REPORT = Path("data/build_report.json")


def _wipe(client: Neo4jClient) -> None:
    # Xoa moi node cua corpus theo lo (tranh transaction qua lon).
    client.run(
        "MATCH (n) CALL (n) { DETACH DELETE n } IN TRANSACTIONS OF 1000 ROWS"
    )
    cli = chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIR)
    try:
        cli.delete_collection(config.CHROMA_COLLECTION_NAME)
    except Exception:  # noqa: BLE001 - collection co the chua ton tai
        pass
    cli.get_or_create_collection(
        config.CHROMA_COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )


def _ingest_from_disk(client: Neo4jClient) -> tuple[int, list[str]]:
    ok, missing = 0, []
    chi_dieu_by_url = {e.url: set(e.sua_doi) for e in load_manifest() if e.chi_nap_dieu_sua_doi}
    for entry in BHXH_CORPUS_URLS:
        slug = _slug_from_url(entry["url"])
        txt = RAW_DIR / f"{slug}.txt"
        if not txt.exists():
            missing.append(slug)
            continue
        tt = RAW_DIR / f"{slug}.tt.txt"
        ingest_vbpl_doc(
            client,
            read_raw_text(txt),
            entry["che_do"],
            tt.read_text(encoding="utf-8") if tt.exists() else "",
            ngay_hieu_luc_override=entry.get("ngay_hieu_luc"),
            ngay_het_hieu_luc_override=entry.get("ngay_het_hieu_luc"),
            so_hieu_hint=so_hieu_from_slug(_slug_from_url(entry["url"])),
            chi_dieu=chi_dieu_by_url.get(entry["url"]),
        )
        ok += 1
    return ok, missing


_NOT_V2 = ("build_corpus XOA SACH kho dang tro toi -> chi chay voi kho v2: "
           "set -a; source .env.v2; set +a; python -m scripts.build_corpus (can TEMPORAL_ENABLED=true).")


def _require_temporal_store() -> None:
    if not config.TEMPORAL_ENABLED:
        raise SystemExit(_NOT_V2)


def _compute_versions():
    """Dung + kiem toan ven phien ban tu .txt (thuan, khong dung kho). Loi -> SystemExit truoc khi WIPE."""
    result = build_all_versions(RAW_DIR, load_manifest())
    BUILD_REPORT.write_text(json.dumps({
        "versions": len(result.versions), "errors": result.errors, "unparsed": result.unparsed,
        "suspect_amending": result.suspect_amending, "skipped_targets": result.skipped_targets},
        ensure_ascii=False, indent=2), encoding="utf-8")
    if result.errors:
        raise SystemExit(f"TOAN VEN LOI ({len(result.errors)}) - xem {BUILD_REPORT}; kho cu KHONG bi dong toi.")
    return result


def _write_versions(client: Neo4jClient, result) -> None:
    upsert_versions(client, result.versions)
    upsert_version_amends(client, result.versions)
    mark_amending_articles(client, result.amending_article_ids)
    embed_versions(result.versions, result.doc_meta)


def main() -> None:
    _require_temporal_store()
    parser = argparse.ArgumentParser(description="Xay lai corpus (idempotent).")
    parser.add_argument(
        "--refresh", action="store_true",
        help="Crawl lai .txt tu vbpl.vn (neu khong: dung .txt da co tren dia).",
    )
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    have_txt = any(
        p for p in RAW_DIR.glob("*.txt") if not p.name.endswith(".tt.txt")
    )

    if args.refresh or not have_txt:
        print(f"[build] 1/7 CRAWL {len(BHXH_CORPUS_URLS)} van ban -> {RAW_DIR}...")
        fetch_bhxh_corpus([e["url"] for e in BHXH_CORPUS_URLS], RAW_DIR)
    else:
        print("[build] 1/7 CRAWL bo qua (dung .txt da co; --refresh de crawl lai).")

    print("[build] 2/7 VERSIONS dung phien ban + kiem toan ven (chua dong toi kho)...")
    result = _compute_versions()
    n_vec = len(result.versions)

    with Neo4jClient() as client:
        client.ensure_constraints_and_indexes()

        print("[build] 3/7 WIPE graph + Chroma...")
        _wipe(client)

        print("[build] 4/7 INGEST tu dia -> Neo4j + ghi phien ban/embed Chroma...")
        ok, missing = _ingest_from_disk(client)
        print(f"        {ok} van ban ingested; {len(missing)} thieu file: {missing}")
        _write_versions(client, result)

        paths = _noidung_files(RAW_DIR)

        print("[build] 5/7 REFERENCES (alias cross-doc)...")
        n_ref = extract_bhxh_references(paths, client)

        print("[build] 6/7 TERMS (Term + DEFINES + USES_TERM)...")
        n_def, n_use = extract_bhxh_terms(paths, client)
        print(f"        {n_def} DEFINES, {n_use} USES_TERM")

        print("[build] 7/7 RECONCILE...")
        real = client.run(
            "MATCH (a:Article) WHERE coalesce(a.is_external,false)=false "
            "RETURN count(a) AS n"
        )[0]["n"]
        docs = client.run(
            "MATCH (d:Document) WHERE d.che_do IS NOT NULL RETURN count(d) AS n"
        )[0]["n"]
    chroma = (
        chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIR)
        .get_or_create_collection(config.CHROMA_COLLECTION_NAME)
        .count()
    )

    print("\n=== KET QUA BUILD ===")
    print(f"  Document (che_do): {docs}")
    print(f"  Article that:      {real}")
    print(f"  Chroma vector:     {chroma}  ({n_vec} phien ban embed lan nay)")
    print(f"  Phien ban sua_doi: {sum(1 for v in result.versions if v.sua_doi_boi)}")
    print(f"  unparsed:          {len(result.unparsed)}")
    print(f"  suspect_amending:  {len(result.suspect_amending)}")
    print(f"  skipped_targets:   {len(result.skipped_targets)} (dich ngoai kho, xem {BUILD_REPORT})")
    print(f"  REFERENCES:        {n_ref}")
    if chroma != len(result.versions):
        raise SystemExit(
            f"!! RECONCILE FAIL: Chroma ({chroma}) != so phien ban ({len(result.versions)}). "
            "Build KHONG sach - kiem tra lai."
        )
    print("  RECONCILE OK: Chroma == so phien ban. Build SACH.")
    if result.unparsed or result.suspect_amending:
        print("  BẢN DỰNG CHƯA HOÀN CHỈNH: con dong sua doi chua parse / dieu nghi sua doi chua khai bao.")


if __name__ == "__main__":
    main()
