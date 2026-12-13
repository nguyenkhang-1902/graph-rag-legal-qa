import json

import scripts.judge_refusals as jr

R = "Chưa tìm thấy quy định cụ thể trong dữ liệu"


def test_load_items_lay_tu_choi_co_neu_y_va_khu_trung(tmp_path):
    convs = tmp_path / "c.json"
    convs.write_text(json.dumps({"conversations": [{"id": "HT01", "luot": [{"user": "câu hỏi đầy đủ"}]}]}), encoding="utf-8")
    row = {"id": "HT01#1", "q": "cắt", "answer": f"Được nghỉ 5 lần khám thai (Điều 51, x).\n\n{R} về thời gian nghỉ."}
    full_refusal = {"id": "HT01#1", "q": "cắt", "answer": f"{R} về mức phạt."}
    res = tmp_path / "r.json"
    res.write_text(json.dumps({"a": [row, full_refusal], "b": [row]}), encoding="utf-8")
    items = jr.load_items([str(res)], str(convs))
    assert [(i["key"], i["question"], i["topic"]) for i in items] == [("HT01#1|thời gian nghỉ", "câu hỏi đầy đủ", "thời gian nghỉ")]


def test_run_panel_tuan_tu_theo_model_cache_va_bo_qua_loi(tmp_path, monkeypatch):
    monkeypatch.setattr(jr, "_CACHE", tmp_path / "c.jsonl")
    items = [{"key": "k1"}, {"key": "k2"}]
    order = []

    def ask(judge, it):
        order.append((judge, it["key"]))
        if judge == "b" and it["key"] == "k2":
            raise TimeoutError
        return "answered"

    votes = jr.run_panel(items, ["a", "b"], ask=ask, unload=lambda: order.append("unload"))
    assert order == ["unload", ("a", "k1"), ("a", "k2"), "unload", ("b", "k1"), ("b", "k2"), "unload"]
    assert votes == {"k1": {"a": "answered", "b": "answered"}, "k2": {"a": "answered"}}
    order.clear()
    jr.run_panel(items, ["a", "b"], ask=lambda j, it: order.append((j, it["key"])) or "not_answered", unload=lambda: None)
    assert order == [("b", "k2")]  # chi cham lai muc loi


def test_majority_kappa_va_nli_vs_panel():
    assert jr.majority({"a": "answered", "b": "answered", "c": "not_answered"}) == "answered"
    assert jr.majority({"a": "answered", "b": "not_answered"}) is None
    assert jr.cohen_kappa(["x", "y", "x", "y"], ["x", "y", "x", "y"]) == 1.0
    gold = {"k1": "answered", "k2": "not_answered", "k3": "answered"}
    row = jr.nli_vs_panel({"k1": 0.9, "k2": 0.6, "k3": 0.2}, gold, thresholds=(0.5,))[0]
    assert (row["tp"], row["fp"], row["fn"], row["precision"], row["recall"]) == (1, 1, 1, 0.5, 0.5)
