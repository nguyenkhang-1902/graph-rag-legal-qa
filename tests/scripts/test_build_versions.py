import json
from types import SimpleNamespace

import pytest

from app.temporal.dates import OPEN_END
from app.temporal.manifest import load_manifest
from scripts.build_versions import build_all_versions

BASE_SLUG = "luat-bao-hiem-y-te-so-25-2008-qh12"
AMEND_SLUG = "luat-bao-hiem-y-te-sua-doi-so-51-2024-qh15"
BASE_ID, AMEND_ID = "25-2008-qh12", "51-2024-qh15"

BASE_TXT = """Luật Bảo hiểm y tế số 25/2008/QH12
Nội dung
QUỐC HỘI
Luật số: 25/2008/QH12

Chương I
NHỮNG QUY ĐỊNH CHUNG

Điều 1. Phạm vi điều chỉnh

Luật này quy định về bảo hiểm y tế.

Điều 2. Giải thích từ ngữ

1. Bảo hiểm y tế là hình thức bảo hiểm bắt buộc.

2. Mức đóng theo tiền lương cơ sở.
"""

AMEND_TXT = """Luật sửa đổi Luật Bảo hiểm y tế số 51/2024/QH15
Nội dung
QUỐC HỘI
Luật số: 51/2024/QH15

Điều 1. Sửa đổi, bổ sung một số điều của Luật Bảo hiểm y tế

1. Sửa đổi, bổ sung khoản 2 Điều 2 như sau:

"2. Mức đóng theo mức tham chiếu.".
"""


def tt(date):
    return f"Ngày ban hành\n01/01/2000\n\nNgày có hiệu lực\n{date}\n\nTình trạng hiệu lực\nCòn hiệu lực\n\nNgày hết hiệu lực\n--\n"


def url(slug):
    return f"https://vbpl.vn/van-ban/chi-tiet/{slug}--abc"


@pytest.fixture
def raw_dir(tmp_path):
    d = tmp_path / "raw"
    d.mkdir()
    (d / f"{BASE_SLUG}.txt").write_text(BASE_TXT, encoding="utf-8")
    (d / f"{BASE_SLUG}.tt.txt").write_text(tt("01/07/2009"), encoding="utf-8")
    (d / f"{AMEND_SLUG}.txt").write_text(AMEND_TXT, encoding="utf-8")
    return d


def manifest(tmp_path, rows):
    p = tmp_path / "m.json"
    p.write_text(json.dumps(rows), encoding="utf-8")
    return load_manifest(p)


def rows(amend_date="2025-01-01"):
    return [
        {"url": url(BASE_SLUG), "che_do": ["y_te"]},
        {"url": url(AMEND_SLUG), "che_do": ["y_te"], "ngay_hieu_luc": amend_date,
         "sua_doi": {"1": BASE_ID}},
    ]


def test_amended_article_splits_and_amending_article_excluded(raw_dir, tmp_path):
    r = build_all_versions(raw_dir, manifest(tmp_path, rows()))
    assert r.errors == [] and r.unparsed == [] and r.suspect_amending == []
    by = {}
    for v in r.versions:
        by.setdefault(v.article_id, []).append(v)
    assert len(r.versions) == 3
    assert [(v.tu, v.den) for v in by[f"{BASE_ID}_dieu-2"]] == [(20090701, 20250101), (20250101, OPEN_END)]
    assert "tham chiếu" in by[f"{BASE_ID}_dieu-2"][1].text
    assert not any(v.doc_id == AMEND_ID for v in r.versions)
    assert r.amending_article_ids == [f"{AMEND_ID}_dieu-1"]
    assert r.doc_meta[BASE_ID]["so_hieu"] == "25/2008/QH12"
    assert r.doc_meta[BASE_ID]["thay_cho"] == ""


def test_missing_effective_date_is_error(raw_dir, tmp_path):
    r = build_all_versions(raw_dir, manifest(tmp_path, rows(amend_date=None)[:1] + [
        {"url": url(AMEND_SLUG), "che_do": ["y_te"], "sua_doi": {"1": BASE_ID}}]))
    assert any("thieu ngay hieu luc" in e for e in r.errors)


def test_malformed_date_is_error(raw_dir, tmp_path):
    r = build_all_versions(raw_dir, manifest(tmp_path, rows(amend_date="1/1/2025")))
    assert any("ngay khong hop le 1/1/2025" in e for e in r.errors)


def test_suspect_amending_when_not_in_sua_doi(raw_dir, tmp_path):
    rs = rows()
    rs[1].pop("sua_doi")
    r = build_all_versions(raw_dir, manifest(tmp_path, rs))
    assert r.suspect_amending == [f"{AMEND_ID}_dieu-1"]


def test_thay_the_boi_closes_span_and_sets_thay_cho(raw_dir, tmp_path):
    rs = [{**rows()[0], "thay_the_boi": AMEND_ID},
          {"url": url(AMEND_SLUG), "che_do": ["y_te"], "ngay_hieu_luc": "2025-01-01"}]
    r = build_all_versions(raw_dir, manifest(tmp_path, rs))
    assert r.spans[BASE_ID].den == 20250101
    assert r.doc_meta[AMEND_ID]["thay_cho"] == BASE_ID


def test_build_corpus_version_step_raises_on_errors(monkeypatch, tmp_path):
    import scripts.build_corpus as bc
    bad = SimpleNamespace(versions=[], errors=["x: thieu ngay hieu luc"], unparsed=[], suspect_amending=[],
                          amending_article_ids=[], doc_meta={})
    monkeypatch.setattr(bc, "build_all_versions", lambda *a, **k: bad)
    monkeypatch.setattr(bc, "load_manifest", lambda: [])
    monkeypatch.setattr(bc, "BUILD_REPORT", tmp_path / "report.json")
    with pytest.raises(SystemExit):
        bc._build_versions_step(object())
    assert json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))["errors"] == bad.errors
