"""Tests bao ve TINH TOAN VEN quy trinh build (khong chay Neo4j/Chroma/mang):
danh muc URL + import orchestrator. Cac bug quy trinh (slug trung, che_do sai,
import gay) bi bat o day truoc khi chay build that."""
from scripts.fetch_bhxh_corpus import BHXH_CORPUS_URLS, _slug_from_url


def test_corpus_urls_have_unique_slugs():
    # Slug trung -> 2 van ban ghi de nhau tren dia -> mat du lieu am tham.
    slugs = [_slug_from_url(e["url"]) for e in BHXH_CORPUS_URLS]
    assert len(slugs) == len(set(slugs)), "co slug trung trong BHXH_CORPUS_URLS"


def test_corpus_entries_wellformed():
    for e in BHXH_CORPUS_URLS:
        assert e["url"].startswith("https://vbpl.vn/van-ban/chi-tiet/")
        assert "--" in e["url"], "URL phai la dang slug--id day du"
        assert isinstance(e["che_do"], list) and e["che_do"], "che_do phai la list khong rong"


def test_build_corpus_imports():
    # Import orchestrator - bat loi import/cu phap som.
    import scripts.build_corpus as bc
    assert hasattr(bc, "main") and hasattr(bc, "_ingest_from_disk")


def test_ingest_from_disk_passes_chi_dieu_only_for_flagged_entries(tmp_path, monkeypatch):
    from unittest.mock import MagicMock
    from app.temporal.manifest import ManifestEntry
    import scripts.build_corpus as bc
    urls = [bc.BHXH_CORPUS_URLS[0]["url"], bc.BHXH_CORPUS_URLS[1]["url"]]
    for u in urls:
        (tmp_path / f"{_slug_from_url(u)}.txt").write_text("x", encoding="utf-8")
    monkeypatch.setattr(bc, "RAW_DIR", tmp_path)
    monkeypatch.setattr(bc, "BHXH_CORPUS_URLS", [{"url": u, "che_do": ["y_te"]} for u in urls])
    monkeypatch.setattr(bc, "load_manifest", lambda: [
        ManifestEntry(url=urls[0], che_do=["y_te"]),
        ManifestEntry(url=urls[1], che_do=["y_te"], chi_nap_dieu_sua_doi=True, sua_doi={"29": "x", "40": "y"})])
    ing = MagicMock()
    monkeypatch.setattr(bc, "ingest_vbpl_doc", ing)
    assert bc._ingest_from_disk(MagicMock())[0] == 2
    assert ing.call_args_list[0].kwargs["chi_dieu"] is None
    assert ing.call_args_list[1].kwargs["chi_dieu"] == {"29", "40"}
