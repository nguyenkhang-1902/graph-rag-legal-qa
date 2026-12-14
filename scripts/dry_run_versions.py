"""Dung phien ban trong bo nho tu manifest + data/raw/bhxh, bao cao SC-006/007/010. Khong dung Neo4j/Chroma.

    python -m scripts.dry_run_versions [--out data/dry_run_report.json]
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

from app.temporal.manifest import load_manifest
from scripts.build_versions import build_all_versions
from scripts.check_catalog_vs_versions import compare
from scripts.check_change_catalog import DEFAULT_PATH, load_catalog

RAW_DIR = Path("data/raw/bhxh")


def report_from(result, catalog: dict) -> dict:
    by_article = defaultdict(list)
    for v in result.versions:
        by_article[v.article_id].append({"tu": v.tu, "den": v.den})
    return {
        "versions": len(result.versions), "errors": result.errors, "unparsed": result.unparsed,
        "suspect_amending": result.suspect_amending, "skipped_targets": result.skipped_targets,
        "sc010": compare(catalog, by_article)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rep = report_from(build_all_versions(RAW_DIR, load_manifest()), load_catalog(DEFAULT_PATH))
    text = json.dumps(rep, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
