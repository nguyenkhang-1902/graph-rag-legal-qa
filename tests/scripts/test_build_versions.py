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
    assert r.doc_meta[BASE_ID]["thay_boi"] == r.doc_meta[AMEND_ID]["so_hieu"]  # I4
    assert r.doc_meta[AMEND_ID]["thay_boi"] == ""


def test_build_corpus_version_step_raises_on_errors(monkeypatch, tmp_path):
    import scripts.build_corpus as bc
    bad = SimpleNamespace(versions=[], errors=["x: thieu ngay hieu luc"], unparsed=[], suspect_amending=[], skipped_targets=[],
                          amending_article_ids=[], doc_meta={})
    monkeypatch.setattr(bc, "build_all_versions", lambda *a, **k: bad)
    monkeypatch.setattr(bc, "load_manifest", lambda: [])
    monkeypatch.setattr(bc, "BUILD_REPORT", tmp_path / "report.json")
    with pytest.raises(SystemExit):
        bc._compute_versions()
    assert json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))["errors"] == bad.errors


MULTI_TXT = """Luật sửa đổi Luật Bảo hiểm y tế số 51/2024/QH15
Nội dung
QUỐC HỘI
Luật số: 51/2024/QH15

Điều 1. Sửa đổi, bổ sung một số luật có liên quan

1. Sửa đổi, bổ sung khoản 2 Điều 2 của Luật Bảo hiểm y tế số 25/2008/QH12 như sau:

"2. Mức đóng theo mức tham chiếu.".

2. Bãi bỏ khoản 2 Điều 17 của Luật Người cao tuổi số 39/2009/QH12.

3. Bãi bỏ Điều 5 của Luật Phí và lệ phí số 97/2015/QH13.
"""


def test_multi_law_article_routes_items_and_records_skipped_targets(raw_dir, tmp_path):
    (raw_dir / f"{AMEND_SLUG}.txt").write_text(MULTI_TXT, encoding="utf-8")
    rs = rows()
    rs[1]["sua_doi"] = {"1": {"1": BASE_ID, "2": "39-2009-qh12"}}
    r = build_all_versions(raw_dir, manifest(tmp_path, rs))
    assert r.errors == [] and r.unparsed == [] and r.suspect_amending == []
    assert [(v.tu, v.den) for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"] == [
        (20090701, 20250101), (20250101, OPEN_END)]
    assert [(s["item"], s["target"], s["reason"]) for s in r.skipped_targets] == [
        ("2", "39-2009-qh12", "dich khong co trong kho"), ("3", None, "muc khong khai bao dich")]
    assert all(s["source_article_id"] == f"{AMEND_ID}_dieu-1" and s["header"] for s in r.skipped_targets)


def test_manifest_rejects_malformed_sua_doi(tmp_path):
    with pytest.raises(ValueError, match="sua_doi"):
        manifest(tmp_path, [{"url": url(AMEND_SLUG), "che_do": ["y_te"], "sua_doi": {"1": ["x"]}}])


def _repeal_amending(raw_dir, tmp_path, instruction):
    slug = "luat-sua-doi-so-99-2026-qh16"
    (raw_dir / f"{slug}.txt").write_text(
        "Luật sửa đổi\nNội dung\nQUỐC HỘI\nLuật số: 99/2026/QH16\n\n"
        f"Điều 1. Sửa đổi, bổ sung một số điều\n\n1. {instruction}\n", encoding="utf-8")
    rs = rows() + [{"url": url(slug), "che_do": ["y_te"], "ngay_hieu_luc": "2026-01-01", "sua_doi": {"1": AMEND_ID}}]
    return build_all_versions(raw_dir, manifest(tmp_path, rs))


def test_repealing_an_amending_item_repeals_what_it_amended(raw_dir, tmp_path):
    # real case: 53/2026 "Bai bo cac diem d, d va e khoan 1 Dieu 139" hits 41/2024 Dieu 139 (amends 84/2015);
    # chot cach hieu C: noi dung muc do dua vao het hieu luc, khong khoi phuc ban goc
    r = _repeal_amending(raw_dir, tmp_path, "Bãi bỏ khoản 1 Điều 1.")
    assert r.errors == [] and r.unparsed == [] and r.skipped_targets == []
    vs = [v for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"]
    assert [(v.tu, v.den) for v in vs] == [(20090701, 20250101), (20250101, 20260101), (20260101, OPEN_END)]
    assert "tham chiếu" in vs[1].text
    assert "Mức đóng" not in vs[2].text and "hình thức bảo hiểm bắt buộc" in vs[2].text


def test_repeal_of_amending_item_without_matching_instruction_is_recorded(raw_dir, tmp_path):
    r = _repeal_amending(raw_dir, tmp_path, "Bãi bỏ khoản 5 Điều 1.")
    assert r.errors == [] and r.unparsed == []
    assert [(s["source_article_id"], s["target"], s["reason"]) for s in r.skipped_targets] == [
        ("99-2026-qh16_dieu-1", f"{AMEND_ID}_dieu-1", "dich la Dieu sua doi")]


def test_ngay_hieu_luc_khoan_beats_dieu_date(raw_dir, tmp_path):
    rs = rows()
    rs[1]["ngay_hieu_luc_dieu"] = {"1": "2025-03-01"}
    rs[1]["ngay_hieu_luc_khoan"] = {"1": {"1": "2025-02-01"}}
    r = build_all_versions(raw_dir, manifest(tmp_path, rs))
    assert r.errors == []
    assert [(v.tu, v.den) for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"] == [
        (20090701, 20250201), (20250201, OPEN_END)]


def test_ngay_hieu_luc_dieu_beats_document_date(raw_dir, tmp_path):
    rs = rows(amend_date="2025-06-01")
    rs[1]["ngay_hieu_luc_dieu"] = {"1": "2025-03-01"}
    r = build_all_versions(raw_dir, manifest(tmp_path, rs))
    assert [(v.tu, v.den) for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"] == [
        (20090701, 20250301), (20250301, OPEN_END)]


def test_flagged_law_only_amending_articles_enter_versions(raw_dir, tmp_path):
    (raw_dir / f"{AMEND_SLUG}.txt").write_text(
        AMEND_TXT + "\nĐiều 2. Quy định không liên quan\n\nNội dung lạc đề A.\n\n"
        "Điều 3. Quy định khác\n\nNội dung lạc đề B.\n", encoding="utf-8")
    rs = rows()
    rs[1]["chi_nap_dieu_sua_doi"] = True
    r = build_all_versions(raw_dir, manifest(tmp_path, rs))
    assert r.errors == []
    assert not any(v.doc_id == AMEND_ID for v in r.versions)
    assert len(r.versions) == 3
    assert "tham chiếu" in [v for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"][-1].text
    rs[1].pop("chi_nap_dieu_sua_doi")
    assert len(build_all_versions(raw_dir, manifest(tmp_path, rs)).versions) == 5


def test_repealing_one_point_of_an_amending_item_repeals_only_that_point(raw_dir, tmp_path):
    (raw_dir / f"{AMEND_SLUG}.txt").write_text(
        "Luật sửa đổi\nNội dung\nQUỐC HỘI\nLuật số: 51/2024/QH15\n\n"
        "Điều 1. Sửa đổi, bổ sung một số điều\n\n1. Sửa đổi một số điều như sau:\n\n"
        "a) Sửa đổi, bổ sung khoản 1 Điều 2 như sau:\n\n\"1. Bảo hiểm y tế mới.\";\n\n"
        "b) Sửa đổi, bổ sung khoản 2 Điều 2 như sau:\n\n\"2. Mức đóng theo mức tham chiếu.\".\n", encoding="utf-8")
    r = _repeal_amending(raw_dir, tmp_path, "Bãi bỏ điểm b khoản 1 Điều 1.")
    assert r.errors == [] and r.skipped_targets == []
    vs = [v for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"]
    assert [(v.tu, v.den) for v in vs] == [(20090701, 20250101), (20250101, 20260101), (20260101, OPEN_END)]
    assert "tham chiếu" in vs[1].text and "tham chiếu" not in vs[2].text


def test_repeal_of_amending_item_with_phrase_command_is_recorded_not_applied(raw_dir, tmp_path):
    (raw_dir / f"{AMEND_SLUG}.txt").write_text(
        "Luật sửa đổi\nNội dung\nQUỐC HỘI\nLuật số: 51/2024/QH15\n\n"
        "Điều 1. Sửa đổi, bổ sung một số điều\n\n"
        "1. Thay cụm từ \"tiền lương cơ sở\" bằng cụm từ \"mức tham chiếu\" tại khoản 2 Điều 2.\n", encoding="utf-8")
    r = _repeal_amending(raw_dir, tmp_path, "Bãi bỏ khoản 1 Điều 1.")
    assert [s["reason"] for s in r.skipped_targets] == ["dich la Dieu sua doi"]
    assert [(v.tu, v.den) for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"] == [
        (20090701, 20250101), (20250101, OPEN_END)]


def test_amending_item_repealed_before_it_takes_effect_never_applies(raw_dir, tmp_path):
    slug = "luat-sua-doi-so-99-2026-qh16"
    (raw_dir / f"{slug}.txt").write_text(
        "Luật sửa đổi\nNội dung\nQUỐC HỘI\nLuật số: 99/2026/QH16\n\n"
        "Điều 1. Sửa đổi, bổ sung một số điều\n\n1. Bãi bỏ khoản 1 Điều 1.\n", encoding="utf-8")
    rs = rows(amend_date="2027-01-01") + [
        {"url": url(slug), "che_do": ["y_te"], "ngay_hieu_luc": "2026-01-01", "sua_doi": {"1": AMEND_ID}}]
    r = build_all_versions(raw_dir, manifest(tmp_path, rs))
    assert r.errors == [] and r.skipped_targets == []
    vs = [v for v in r.versions if v.article_id == f"{BASE_ID}_dieu-2"]
    assert len(vs) == 1 and "tiền lương cơ sở" in vs[0].text and vs[0].den == OPEN_END
