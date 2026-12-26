import hashlib
import json
import re
from pathlib import Path

import pytest

from scripts.product_eval import run_eval
from scripts.product_eval import score as s

KHO = {"van_ban": [
    {"doc_id": "41-2024-qh15", "so_hieu": "41/2024/QH15", "dieu": ["64", "65"]},
    {"doc_id": "158-2025-nd-cp", "so_hieu": "158/2025/NĐ-CP", "dieu": ["5"]},
]}


def _item(**over):
    base = {
        "id": "TQ001", "nguon": "that", "chu_de": "huu_tri_tu_tuat", "pham_vi": "trong", "trang_thai": "nhap",
        "url": "https://baohiemxahoi.gov.vn/hoidap/x", "ngay_dang": "2025-09-01",
        "cau_hoi": "Đóng BHXH 16 năm có được lương hưu không?",
        "van_ban_can_cu": [{"so_hieu": "41/2024/QH15"}, {"so_hieu": "158/2025/NĐ-CP"}],
        "y_bat_buoc": ["15 năm | mười lăm năm", "tuổi nghỉ hưu"],
        "dau_hieu_sai": ["đủ 20 năm"],
        "dieu_gold": [{"so_hieu": "41/2024/QH15", "dieu": 64}, {"so_hieu": "158/2025/NĐ-CP", "dieu": 5}],
    }
    base.update(over)
    return base


def _resp(answer, cited=()):
    return {"answer": answer, "cited_article_ids": list(cited), "temporal_warnings": []}


GOOD = _resp("Đủ 15 năm đóng BHXH và đủ tuổi nghỉ hưu thì được hưởng lương hưu [1][2].",
             ["41-2024-qh15_dieu-64", "158-2025-nd-cp_dieu-5@20250701"])


def test_full_answer_scores_everything():
    r = s.score(_item(), GOOD, KHO)
    assert r["ky_vong"] == "tra_loi" and r["duoc_phu"]
    assert (r["gold_trich"], r["gold_tong"]) == (2, 2)
    assert r["trich_du_gold"] and r["du_y"] and not r["tu_choi"]


def test_partial_citation():
    r = s.score(_item(), _resp(GOOD["answer"], ["41-2024-qh15_dieu-64", "41-2024-qh15_dieu-65"]), KHO)
    assert (r["gold_trich"], r["gold_tong"]) == (1, 2) and not r["trich_du_gold"]


def test_alternative_phrasing_of_required_point_accepted():
    r = s.score(_item(), _resp("Mười lăm năm đóng và đủ TUỔI  nghỉ hưu.", GOOD["cited_article_ids"]), KHO)
    assert r["du_y"]


def test_missing_required_point():
    r = s.score(_item(), _resp("Đủ 15 năm đóng thì được.", GOOD["cited_article_ids"]), KHO)
    assert not r["du_y"] and r["y_thieu"] == ["tuổi nghỉ hưu"]


def test_wrong_law_marker_fails_required_points():
    ans = GOOD["answer"] + " Trước đây phải đủ 20 năm."
    r = s.score(_item(), _resp(ans, GOOD["cited_article_ids"]), KHO)
    assert not r["du_y"] and r["dau_hieu_sai_gap"] == ["đủ 20 năm"]


def test_wrong_law_marker_inside_code_generated_note_ignored():
    note = "Quy định cũ: đủ 20 năm (đã hết hiệu lực)."
    resp = _resp(GOOD["answer"] + "\n" + note, GOOD["cited_article_ids"])
    resp["temporal_warnings"] = [{"message": note}]
    assert s.score(_item(), resp, KHO)["du_y"]


@pytest.mark.parametrize("answer", [
    "Chưa tìm thấy quy định cụ thể trong dữ liệu",
    "  Chưa tìm thấy quy định cụ thể trong dữ liệu về trường hợp này.",
    "Không tìm thấy điều luật liên quan trong dữ liệu đã ingest.",
])
def test_refusal_forms_detected(answer):
    assert s.is_refusal(answer)


@pytest.mark.parametrize("answer", [
    "Đủ 15 năm thì được hưởng [1].\n2. Về trợ cấp: Chưa tìm thấy quy định cụ thể trong dữ liệu",
    "Không có quy định bắt buộc phải đóng thêm [1].",
])
def test_answers_that_only_mention_refusal_words_are_not_refusals(answer):
    assert not s.is_refusal(answer)


def test_refusal_on_covered_question_is_wrongful():
    r = s.score(_item(), _resp("Chưa tìm thấy quy định cụ thể trong dữ liệu"), KHO)
    assert r["tu_choi"] and r["tu_choi_oan"] and not r["du_y"] and r["gold_trich"] == 0


def test_out_of_scope_refusal_is_correct():
    item = _item(pham_vi="ngoai", chu_de=None, van_ban_can_cu=[], y_bat_buoc=[], dieu_gold=[], dau_hieu_sai=[])
    assert s.score(item, _resp("Không tìm thấy điều luật liên quan trong dữ liệu đã ingest."), KHO)["tu_choi_dung"] is True
    assert s.score(item, _resp("Theo luật đất đai thì [1]..."), KHO)["tu_choi_dung"] is False


def test_uncovered_question_expects_refusal():
    item = _item(van_ban_can_cu=[{"so_hieu": "41/2024/QH15"}, {"so_hieu": "111/2013/TT-BTC"}])
    r = s.score(item, _resp("Chưa tìm thấy quy định cụ thể trong dữ liệu"), KHO)
    assert r["ky_vong"] == "tu_choi" and not r["duoc_phu"] and r["tu_choi_dung"]
    assert r["gold_tong"] == 0, "câu không được phủ không tính vào chỉ số trích dẫn"


def test_refusal_strings_match_the_api():
    src = Path("app/serving/api.py").read_text(encoding="utf-8")
    for text in s.REFUSAL_STARTS:
        assert re.search(re.escape(json.dumps(text, ensure_ascii=False)), src), text


def _rows():
    rows = []
    for i in range(10):
        r = s.score(_item(id=f"T{i}", nguon="that"), GOOD if i < 5 else _resp("sai"), KHO)
        rows.append(r)
    for i in range(10):
        rows.append(s.score(_item(id=f"S{i}", nguon="soan"), GOOD if i < 8 else _resp("sai"), KHO))
    return rows


def test_aggregate_reports_n_and_interval_per_split():
    agg = s.aggregate(_rows())
    tong = agg["tong"]["du_y"]
    assert tong["k"] == 13 and tong["n"] == 20 and len(tong["ci95"]) == 2
    assert agg["theo_nguon"]["that"]["du_y"]["k"] == 5 and agg["theo_nguon"]["soan"]["du_y"]["k"] == 8
    assert agg["theo_chu_de"]["huu_tri_tu_tuat"]["du_y"]["n"] == 20
    assert agg["tong"]["gold_trich"]["n"] == 40, "tỉ lệ Điều gold tính trên số Điều, không phải số câu"


def test_inflated_synthetic_score_flagged():
    agg = s.aggregate(_rows())
    assert sorted(agg["nghi_diem_ao"]) == ["du_y", "gold_trich", "trich_du_gold"]


def test_no_flag_when_gap_small_or_one_side_empty():
    rows = [r for r in _rows() if r["nguon"] == "soan"]
    assert s.aggregate(rows)["nghi_diem_ao"] == []


def _write_set(tmp_path, name, items):
    (tmp_path / "kho.json").write_text(json.dumps(KHO), encoding="utf-8")
    p = tmp_path / f"product_{name}.json"
    p.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
    return p


def test_test_set_requires_matching_sha256(tmp_path):
    p = _write_set(tmp_path, "test", [_item()])
    with pytest.raises(SystemExit, match="sha256"):
        run_eval.load_items("test", tmp_path)
    (tmp_path / "product_test.sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest() + "\n")
    assert run_eval.load_items("test", tmp_path)[0]["id"] == "TQ001"
    p.write_text(p.read_text(encoding="utf-8").replace("16 năm", "17 năm"), encoding="utf-8")
    with pytest.raises(SystemExit, match="sha256"):
        run_eval.load_items("test", tmp_path)


def test_run_uses_cache_on_resume(tmp_path, monkeypatch):
    _write_set(tmp_path, "dev", [_item(id="A"), _item(id="B")])
    calls = []
    monkeypatch.setattr(run_eval, "call_chat", lambda q, api: calls.append(q) or GOOD)
    cache = tmp_path / "c.jsonl"
    argv = ["--set", "dev", "--data-dir", str(tmp_path), "--cache", str(cache), "--kho", str(tmp_path / "kho.json"),
            "--out", str(tmp_path / "r.json")]
    assert run_eval.main(argv) == 0 and len(calls) == 2
    assert run_eval.main(argv + ["--resume"]) == 0 and len(calls) == 2
    assert run_eval.main(argv) == 0 and len(calls) == 4, "không --resume thì gọi lại"
    rep = json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))
    assert rep["tong"]["du_y"]["k"] == 2


def test_limit_takes_first_items(tmp_path, monkeypatch):
    _write_set(tmp_path, "dev", [_item(id=str(i)) for i in range(4)])
    monkeypatch.setattr(run_eval, "call_chat", lambda q, api: GOOD)
    argv = ["--set", "dev", "--data-dir", str(tmp_path), "--cache", str(tmp_path / "c.jsonl"),
            "--kho", str(tmp_path / "kho.json"), "--out", str(tmp_path / "r.json"), "--limit", "3"]
    assert run_eval.main(argv) == 0
    assert json.loads((tmp_path / "r.json").read_text(encoding="utf-8"))["so_cau"] == 3


def test_limit_refused_on_test_set(tmp_path):
    with pytest.raises(SystemExit):
        run_eval.main(["--set", "test", "--data-dir", str(tmp_path), "--limit", "5"])


def test_right_document_wrong_article_is_not_a_gold_hit():
    resp = _resp(GOOD["answer"], ["41-2024-qh15_dieu-65", "158-2025-nd-cp_dieu-5"])
    assert s.score(_item(), resp, KHO)["gold_trich"] == 1


def test_refusal_that_repeats_the_required_phrases_is_not_a_full_answer():
    resp = _resp("Chưa tìm thấy quy định cụ thể trong dữ liệu về 15 năm và tuổi nghỉ hưu.", GOOD["cited_article_ids"])
    assert s.score(_item(), resp, KHO)["du_y"] is False


def test_more_wrongful_refusals_on_synthetic_is_not_inflation():
    refusal = _resp("Chưa tìm thấy quy định cụ thể trong dữ liệu")
    rows = [s.score(_item(id=f"T{i}", nguon="that"), GOOD, KHO) for i in range(10)]
    rows += [s.score(_item(id=f"S{i}", nguon="soan"), refusal if i < 5 else GOOD, KHO) for i in range(10)]
    assert "tu_choi_oan" not in s.aggregate(rows)["nghi_diem_ao"]


def test_aggregate_splits_by_topic_and_source_together():
    cell = s.aggregate(_rows())["theo_chu_de_nguon"]["huu_tri_tu_tuat|that"]["du_y"]
    assert cell["k"] == 5 and cell["n"] == 10 and len(cell["ci95"]) == 2


@pytest.mark.parametrize("that_ok, soan_ok", [(6, 7), (7, 8), (8, 9)])
def test_gap_of_exactly_ten_points_is_not_flagged(that_ok, soan_ok):
    rows = [s.score(_item(id=f"{src}{i}", nguon=src), GOOD if i < ok else _resp("sai"), KHO)
            for src, ok in (("that", that_ok), ("soan", soan_ok)) for i in range(10)]
    assert s.aggregate(rows)["nghi_diem_ao"] == []


def test_blank_alternative_never_matches():
    item = _item(y_bat_buoc=["15 năm |", "tuổi nghỉ hưu"])
    r = s.score(item, _resp("Đủ tuổi nghỉ hưu thì được.", GOOD["cited_article_ids"]), KHO)
    assert r["du_y"] is False


def test_resume_does_not_reuse_answers_from_another_store(tmp_path, monkeypatch):
    _write_set(tmp_path, "dev", [_item(id="A")])
    calls = []
    monkeypatch.setattr(run_eval, "call_chat", lambda q, api: calls.append(q) or GOOD)
    argv = ["--set", "dev", "--data-dir", str(tmp_path), "--cache", str(tmp_path / "c.jsonl"),
            "--kho", str(tmp_path / "kho.json"), "--out", str(tmp_path / "r.json"), "--resume"]
    run_eval.main(argv)
    kho2 = {"van_ban": KHO["van_ban"] + [{"doc_id": "374-2025-nd-cp", "so_hieu": "374/2025/NĐ-CP", "dieu": ["1"]}]}
    (tmp_path / "kho.json").write_text(json.dumps(kho2), encoding="utf-8")
    run_eval.main(argv)
    run_eval.main(argv + ["--nhan-he-thong", "model-moi"])
    assert len(calls) == 3


def test_run_refuses_invalid_items(tmp_path, monkeypatch):
    _write_set(tmp_path, "dev", [_item(dieu_gold=[{"so_hieu": "Luật BHXH", "dieu": 1}])])
    monkeypatch.setattr(run_eval, "call_chat", lambda q, api: pytest.fail("không được gọi bot"))
    argv = ["--set", "dev", "--data-dir", str(tmp_path), "--cache", str(tmp_path / "c.jsonl"),
            "--kho", str(tmp_path / "kho.json"), "--out", str(tmp_path / "r.json")]
    assert run_eval.main(argv) == 1
