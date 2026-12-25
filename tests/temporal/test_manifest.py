import json
import pytest
from app.temporal.manifest import load_manifest


def test_load_minimal_and_full(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps([
        {"url": "u1", "che_do": ["y_te"]},
        {"url": "u2", "che_do": [], "vai_tro": "goc", "sua_doi": {"1": "25-2008-qh12"},
         "ngay_hieu_luc": "2025-07-01"},
    ]), encoding="utf-8")
    a, b = load_manifest(p)
    assert a.vai_tro == "goc" and a.sua_doi == {}
    assert b.sua_doi == {"1": "25-2008-qh12"} and b.ngay_hieu_luc == "2025-07-01"


def test_unknown_key_rejected(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps([{"url": "u", "che_do": [], "typo_key": 1}]), encoding="utf-8")
    with pytest.raises(ValueError, match="typo_key"):
        load_manifest(p)


def test_repo_manifest_loads():
    entries = load_manifest()
    assert len(entries) >= 24 and all(e.url.startswith("https://vbpl.vn/") for e in entries)


def test_repo_manifest_flags_law_53_as_delegating_repeal_to_government():
    flagged = [e.url for e in load_manifest() if e.bai_bo_giao_chinh_phu]
    assert len(flagged) == 1 and "so-53-2026-qh16" in flagged[0]


def test_repeal_to_gov_ids_real_manifest():
    from app.temporal.manifest import repeal_to_gov_ids
    assert repeal_to_gov_ids() == {"53-2026-qh16"}


def test_repeal_to_gov_ids_unparsable_url_raises():
    from app.temporal.manifest import ManifestEntry, repeal_to_gov_ids
    with pytest.raises(ValueError, match="https://vbpl.vn/x"):
        repeal_to_gov_ids([ManifestEntry(url="https://vbpl.vn/x", che_do=[], bai_bo_giao_chinh_phu=True)])


def test_chi_nap_dieu_sua_doi_key_and_repo_flags(tmp_path):
    p = tmp_path / "m.json"
    p.write_text(json.dumps([{"url": "u", "che_do": [], "chi_nap_dieu_sua_doi": True}]), encoding="utf-8")
    assert load_manifest(p)[0].chi_nap_dieu_sua_doi is True
    flagged = [e.url for e in load_manifest() if e.chi_nap_dieu_sua_doi]
    assert len(flagged) == 4
    for n in ("113-2025", "73-2025", "142-2025", "84-2025"):
        assert any(f"so-{n}-qh15" in u for u in flagged)


def test_chi_nap_dieu_sua_doi_ids_real_manifest():
    from app.temporal.manifest import chi_nap_dieu_sua_doi_ids
    assert chi_nap_dieu_sua_doi_ids() == {"113-2025-qh15", "73-2025-qh15", "142-2025-qh15", "84-2025-qh15"}
