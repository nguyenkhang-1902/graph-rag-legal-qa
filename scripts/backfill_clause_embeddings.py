# -*- coding: utf-8 -*-
"""backfill_clause_embeddings.py: embed từng KHOẢN bên cạnh vector cấp ĐIỀU.

VÌ SAO: entry_point.py (T028) đã thiết kế để dùng vector cấp Khoản
(`{article_id}#khoan-{n}`) gộp max với vector Điều — nhưng script backfill
chưa từng được viết nên Chroma hiện có 0 vector Khoản. Pilot ghi trong
entry_point.py: dùng similarity cao nhất từng Khoản ước +4.9đ% Recall@4 mà
KHÔNG đổi SIMILARITY_THRESHOLD, và vì gộp bằng max nên vector Điều làm sàn —
chỉ THÊM, không MẤT.

⚠️ ID PHẢI dùng dấu `#`: `{article_id}#khoan-{so_khoan}`. entry_point._article_id_of
tách theo `#` để quy về Điều cha; dùng `_khoan-` (như clause_id của parser) sẽ
khiến traversal không khớp Neo4j.

AN TOÀN: chỉ upsert id `#khoan-N` mới vào collection `legal_articles`, không
đụng 984 vector Điều. `--rollback` xóa mọi id chứa `#` để hoàn tác.

CÁCH DÙNG:
    python -m scripts.backfill_clause_embeddings              # dry-run (không ghi)
    python -m scripts.backfill_clause_embeddings --apply      # ghi thật
    python -m scripts.backfill_clause_embeddings --rollback   # xóa mọi vector Khoản
"""
from __future__ import annotations

import argparse
import logging
from pathlib import Path

from app.extraction.vbpl_parser import parse_vbpl_content
from app.ingest import _all_articles
from app.retrieval import embedder
from scripts.fetch_bhxh_corpus import so_hieu_from_slug
from app.temporal.raw_overrides import read_raw_text

logger = logging.getLogger(__name__)

_BHXH_RAW_DIR = Path("data/raw/bhxh")
_BATCH = 256  # VRAM 6GB: batch nhỏ, chỉ bge-m3 (~2.3GB) thường trú, không reranker


def collect_clauses() -> dict[str, tuple[str, dict]]:
    """Trả về {clause_vector_id: (noi_dung, metadata)} cho mọi Khoản có nội dung.

    clause_vector_id = f"{article_id}#khoan-{so_khoan}" (DÙNG `#`)."""
    paths = sorted(p for p in _BHXH_RAW_DIR.glob("*.txt") if not p.name.endswith(".tt.txt"))
    by_id: dict[str, tuple[str, dict]] = {}
    for path in paths:
        text = read_raw_text(path)
        tt_path = path.with_name(path.name[: -len(".txt")] + ".tt.txt")
        thuoc_tinh = tt_path.read_text(encoding="utf-8") if tt_path.exists() else ""
        hint = so_hieu_from_slug(path.name[: -len(".txt")])
        parsed = parse_vbpl_content(text, thuoc_tinh, so_hieu_hint=hint).parsed
        for article in _all_articles(parsed):
            if not article.full_text.strip():
                continue
            for clause in article.clauses or []:
                noi_dung = (clause.noi_dung or "").strip()
                if not noi_dung:
                    continue
                vid = f"{article.article_id}#khoan-{clause.so_khoan}"
                by_id[vid] = (
                    noi_dung,
                    {
                        "parent_article_id": article.article_id,
                        "so_dieu": article.so_dieu,
                        "so_khoan": str(clause.so_khoan),
                    },
                )
    return by_id


def rollback() -> int:
    """Xóa mọi vector id chứa `#` (vector Khoản) khỏi collection. Trả về số đã xóa."""
    col = embedder.get_chroma_collection()
    all_ids = col.get(include=[]).get("ids") or []
    clause_ids = [i for i in all_ids if "#" in i]
    if clause_ids:
        col.delete(ids=clause_ids)
    return len(clause_ids)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="ghi thật vào Chroma (mặc định: dry-run)")
    ap.add_argument("--rollback", action="store_true", help="xóa mọi vector Khoản rồi thoát")
    args = ap.parse_args()

    if args.rollback:
        n = rollback()
        print(f"Đã xóa {n} vector Khoản (id chứa '#').")
        return

    by_id = collect_clauses()
    ids = list(by_id.keys())
    print(f"Thu được {len(ids)} Khoản để embed (id dùng '#khoan-').")
    print("Ví dụ id:", ids[:3])

    if not args.apply:
        print("\n[DRY-RUN] chưa ghi gì. Chạy lại với --apply để embed + upsert thật.")
        return

    total = 0
    for start in range(0, len(ids), _BATCH):
        chunk = ids[start : start + _BATCH]
        embedder.upsert_embeddings(
            ids=chunk,
            texts=[by_id[i][0] for i in chunk],
            metadatas=[by_id[i][1] for i in chunk],
        )
        total += len(chunk)
        logger.info("upsert %d/%d Khoản", total, len(ids))
    print(f"Đã embed + upsert {total} vector Khoản vào collection.")


if __name__ == "__main__":
    main()
