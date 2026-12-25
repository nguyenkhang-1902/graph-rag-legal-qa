import json

from app.temporal import raw_overrides
from scripts import backfill_clause_embeddings

SLUG = "luat-bao-hiem-xa-hoi-so-41-2024-qh15"
RAW = "Chương I\n\nĐiều 1. Tên điều\n\n1. Hội đồng có trách nhiệm giúp Chính phủ,\n\n2. Khoản hai đầy đủ.\n"


def test_backfill_clause_embeddings_reads_patched_text(tmp_path, monkeypatch):
    raw_dir, ov_dir = tmp_path / "raw", tmp_path / "ov"
    raw_dir.mkdir()
    ov_dir.mkdir()
    (raw_dir / f"{SLUG}.txt").write_text(RAW, encoding="utf-8")
    rule = {"tim": "giúp Chính phủ,\n", "thay": "giúp Chính phủ, Thủ tướng Chính phủ chỉ đạo.\n"}
    (ov_dir / f"{SLUG}.json").write_text(json.dumps([rule]), encoding="utf-8")
    monkeypatch.setattr(raw_overrides, "OVERRIDE_DIR", ov_dir)
    monkeypatch.setattr(backfill_clause_embeddings, "_BHXH_RAW_DIR", raw_dir)
    texts = [t for t, _ in backfill_clause_embeddings.collect_clauses().values()]
    assert any("Thủ tướng Chính phủ chỉ đạo" in t for t in texts)
