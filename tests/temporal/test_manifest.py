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
