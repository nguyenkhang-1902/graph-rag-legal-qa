import json
from types import SimpleNamespace as V

import pytest

from app.temporal.manifest import ManifestEntry
from scripts.product_eval import kho_snapshot as k

URL = "https://vbpl.vn/van-ban/chi-tiet/{}--1"


def _snapshot():
    manifest = [
        ManifestEntry(url=URL.format("nghi-dinh-so-158-2025-nd-cp"), che_do=["huu_tri"], ngay_hieu_luc="2025-07-01"),
        ManifestEntry(url=URL.format("luat-bao-hiem-xa-hoi-so-41-2024-qh15"), che_do=["huu_tri"], vai_tro="vbhn_kiem"),
        ManifestEntry(url=URL.format("luat-bao-hiem-xa-hoi-so-41-2024-qh15"), che_do=["huu_tri"], ngay_hieu_luc="2025-07-01"),
        ManifestEntry(url=URL.format("nghi-dinh-so-12-2022-nd-cp"), che_do=["tnld"], ngay_hieu_luc="2022-01-17",
                      ngay_het_hieu_luc="2026-09-10"),
    ]
    catalog = {"hieu_luc_van_ban": [
        {"so_hieu": "158/2025/NĐ-CP", "ten": "Nghị định 158/2025 hướng dẫn BHXH bắt buộc", "hieu_luc_tu": "2025-07-01"},
        {"so_hieu": "12/2022/NĐ-CP", "ten": "Nghị định 12/2022", "hieu_luc_tu": "2022-01-17", "hieu_luc_den": "2026-09-10"},
    ]}
    versions = [V(doc_id="158-2025-nd-cp", so_dieu=d) for d in ("2", "10", "1", "2")]
    versions += [V(doc_id="41-2024-qh15", so_dieu=d) for d in ("64", "1")]
    doc_meta = {"41-2024-qh15": {"so_hieu": "41/2024/QH15"}}
    return k.build_snapshot(manifest, catalog, versions, doc_meta)


def test_snapshot_lists_each_document_once_and_skips_check_copies():
    snap = _snapshot()
    assert [d["doc_id"] for d in snap["van_ban"]] == ["12-2022-nd-cp", "158-2025-nd-cp", "41-2024-qh15"]
    assert snap["so_van_ban"] == 3


def test_snapshot_fields():
    docs = {d["doc_id"]: d for d in _snapshot()["van_ban"]}
    nd = docs["158-2025-nd-cp"]
    assert nd["so_hieu"] == "158/2025/NĐ-CP" and nd["ten"].startswith("Nghị định 158/2025")
    assert nd["dieu"] == ["1", "2", "10"]
    assert docs["41-2024-qh15"]["so_hieu"] == "41/2024/QH15" and docs["41-2024-qh15"]["ten"] is None
    assert docs["41-2024-qh15"]["hieu_luc_tu"] == "2025-07-01"
    assert docs["12-2022-nd-cp"]["hieu_luc_den"] == "2026-09-10"
    assert docs["12-2022-nd-cp"]["dieu"] == []


@pytest.mark.parametrize("raw", ["158/2025/NĐ-CP", "nđ 158/2025", "158-2025-nd-cp", "Nghị định số 158/2025/NĐ-CP", "158/2025"])
def test_so_hieu_variants_match_one_document(raw):
    snap = _snapshot()
    assert k.co_trong_kho(raw, kho=snap)
    assert k.tim_van_ban(raw, kho=snap)["doc_id"] == "158-2025-nd-cp"


def test_article_level_lookup():
    snap = _snapshot()
    assert k.co_trong_kho("41/2024/QH15", 64, kho=snap)
    assert k.co_trong_kho("41/2024/QH15", "64", kho=snap)
    assert not k.co_trong_kho("41/2024/QH15", 65, kho=snap)


def test_missing_document_or_wrong_family():
    snap = _snapshot()
    assert not k.co_trong_kho("159/2025/NĐ-CP", kho=snap)
    assert not k.co_trong_kho("158/2025/TT-BYT", kho=snap)
    assert not k.co_trong_kho("không phải số hiệu", kho=snap)


def test_article_lookup_without_article_list_refuses():
    snap = _snapshot()
    for d in snap["van_ban"]:
        d["dieu"] = None
    with pytest.raises(ValueError):
        k.co_trong_kho("41/2024/QH15", 64, kho=snap)


def test_main_refuses_without_raw_corpus(tmp_path):
    assert k.main(["--raw-dir", str(tmp_path / "khong-co"), "--out", str(tmp_path / "o.json")]) == 2
    assert not (tmp_path / "o.json").exists()


def test_load_snapshot_roundtrip(tmp_path):
    p = tmp_path / "kho.json"
    p.write_text(json.dumps(_snapshot(), ensure_ascii=False), encoding="utf-8")
    assert k.co_trong_kho("158/2025/NĐ-CP", 10, kho=k.load_snapshot(p))


def test_amendment_only_law_is_not_a_present_document():
    snap = _snapshot()
    snap["van_ban"].append({"doc_id": "73-2025-qh15", "so_hieu": "73/2025/QH15", "chi_nap_dieu_sua_doi": True, "dieu": []})
    assert not k.co_trong_kho("73/2025/QH15", kho=snap)
