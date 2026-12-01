"""Tests cho BHXH term extraction: `extract_bhxh_terms.py` - trich xuat canh
DEFINES/USES_TERM cho corpus BHXH da fetch, cho graph traversal
(`REFERENCES|DEFINES`) hoat dong day du.

Regression: `build_corpus.py` WIPE xoa Term+DEFINES nhung KHONG co buoc tao
lai (extract_terms cu chi doc .md mot-Dieu-mot-file, khong hop .txt BHXH
nhieu-Dieu) -> rebuild cho ra Term=0, DEFINES=0, traversal degrade ve
REFERENCES-only. Test nay ghim: (1) DEFINES duoc tao cho Dieu dinh nghia,
(2) article_id gan DEFINES phai la id HINT-tu-slug (khop Article da ingest/
embed - neu lech, Cypher MATCH truot -> 0 DEFINES im lang).

Cung pattern voi test_bhxh_references.py: engine THAT cho parse/extract
(parse_vbpl_content, extract_definitions_rule_based), client la MagicMock.
"""
from pathlib import Path
from unittest.mock import MagicMock

import scripts.extract_bhxh_terms as extract_bhxh_terms_module
from scripts.extract_bhxh_terms import extract_bhxh_terms

FIXTURE = (
    Path(__file__).resolve().parent.parent
    / "fixtures"
    / "bhxh"
    / "luat-bhxh-2024-excerpt.txt"
)

# Fixture goc (Dieu 1-2) khong co dinh nghia - them Dieu 3 "Giai thich tu
# ngu" tong hop (trigger "giai thich tu ngu" + "duoc hieu nhu sau" + muc
# danh so "N. <term> la <def>") de co mot term biet truoc.
_SYNTHETIC_DEFINITION = (
    "\nĐiều 3. Giải thích từ ngữ\n"
    "Trong Luật này, các từ ngữ dưới đây được hiểu như sau:\n"
    "1. Thời gian đóng bảo hiểm xã hội là thời gian được tính từ khi người "
    "lao động bắt đầu đóng bảo hiểm xã hội đến khi dừng đóng.\n"
)

# Slug curated (= ten file) -> so_hieu_from_slug suy ra ("41","2024","qh15")
# -> doc_id "41-2024-qh15", article_id "41-2024-qh15_dieu-3". Day la id HINT
# ma ingest/embed cung dung - DEFINES phai gan vao id nay.
_SLUG = "luat-bao-hiem-xa-hoi-so-41-2024-qh15"


def _write_fixture_pair(tmp_path: Path, slug: str = _SLUG) -> Path:
    noi_dung_text = FIXTURE.read_text(encoding="utf-8") + _SYNTHETIC_DEFINITION
    noi_dung_path = tmp_path / f"{slug}.txt"
    noi_dung_path.write_text(noi_dung_text, encoding="utf-8")
    # Sidecar thuoc_tinh RONG - tai hien dung bug #2 (crawl Thuoc tinh that
    # bai): so hieu phai den tu HINT slug, khong phai body/sidecar.
    (tmp_path / f"{slug}.tt.txt").write_text("", encoding="utf-8")
    return noi_dung_path


def test_extract_bhxh_terms_creates_defines_with_hint_article_id(tmp_path, monkeypatch):
    noi_dung_path = _write_fixture_pair(tmp_path)
    client = MagicMock()
    captured: list[list[dict]] = []
    monkeypatch.setattr(
        extract_bhxh_terms_module,
        "upsert_definitions",
        lambda _client, rows: captured.append(list(rows)),
    )
    monkeypatch.setattr(
        extract_bhxh_terms_module, "upsert_term_usages", lambda _client, rows: None
    )

    n_def, _n_use = extract_bhxh_terms([noi_dung_path], client)

    all_rows = [r for batch in captured for r in batch]
    assert n_def == len(all_rows) >= 1, "phai trich duoc it nhat 1 DEFINES"
    dieu_3_rows = [r for r in all_rows if r["article_id"].endswith("_dieu-3")]
    assert len(dieu_3_rows) == 1, (
        f"DEFINES phai gan vao Dieu 3 (Dieu dinh nghia), nhan: "
        f"{[r['article_id'] for r in all_rows]}"
    )
    row = dieu_3_rows[0]
    assert row["article_id"] == "41-2024-qh15_dieu-3", (
        f"article_id phai la id HINT-tu-slug (khop ingest/embed), "
        f"nhan {row['article_id']!r}"
    )
    assert "Thời gian đóng bảo hiểm xã hội" in row["ten_thuat_ngu"]
    assert row["term_id"] and row["dinh_nghia"]


def test_extract_bhxh_terms_no_trigger_yields_no_defines(tmp_path, monkeypatch):
    # File chi Dieu 1-2 (khong co trigger "giai thich tu ngu") -> 0 DEFINES,
    # khong false positive tren danh sach danh so thong thuong (Dieu 2 co muc
    # "1. ... 2. ...").
    noi_dung_text = FIXTURE.read_text(encoding="utf-8")
    p = tmp_path / f"{_SLUG}.txt"
    p.write_text(noi_dung_text, encoding="utf-8")
    (tmp_path / f"{_SLUG}.tt.txt").write_text("", encoding="utf-8")
    client = MagicMock()
    monkeypatch.setattr(
        extract_bhxh_terms_module, "upsert_definitions", lambda _c, rows: None
    )
    monkeypatch.setattr(
        extract_bhxh_terms_module, "upsert_term_usages", lambda _c, rows: None
    )

    n_def, _n_use = extract_bhxh_terms([p], client)

    assert n_def == 0


def test_extract_bhxh_terms_article_does_not_use_its_own_defined_term(
    tmp_path, monkeypatch
):
    # Pass 2 self-exclusion: ten thuat ngu XUAT HIEN trong chinh cau dinh
    # nghia o Dieu 3 ("1. Thoi gian dong... la ...") -> extract_term_usages
    # se match no trong full_text Dieu 3, nhung buoc loai tru PHAI drop no
    # (Article tu dinh nghia term khong tinh la "dung lai" chinh no). Neu
    # mat nhanh loai tru, Dieu 3 se co USES_TERM tro chinh Term no DEFINES.
    from app.extraction.slugify import slugify_doc_name

    noi_dung_path = _write_fixture_pair(tmp_path)
    client = MagicMock()
    usage_batches: list[list[dict]] = []
    monkeypatch.setattr(
        extract_bhxh_terms_module, "upsert_definitions", lambda _c, rows: None
    )
    monkeypatch.setattr(
        extract_bhxh_terms_module,
        "upsert_term_usages",
        lambda _c, rows: usage_batches.append(list(rows)),
    )

    extract_bhxh_terms([noi_dung_path], client)

    own_term_id = slugify_doc_name("Thời gian đóng bảo hiểm xã hội")
    usage_rows = [r for batch in usage_batches for r in batch]
    self_use = [
        r
        for r in usage_rows
        if r["article_id"].endswith("_dieu-3") and r["term_id"] == own_term_id
    ]
    assert self_use == [], (
        f"Dieu 3 KHONG duoc co USES_TERM tro term no tu dinh nghia, nhan: {self_use}"
    )
