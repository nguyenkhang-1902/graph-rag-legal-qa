import json

from scripts.eval_router import route, summarize


def test_route_skips_llm_when_prefilter_misses_and_maps_errors():
    calls = []

    def call(prompt, schema):
        calls.append(prompt)
        return json.dumps({"loai": "doc_lap", "cac_y": ["a?", "b?"], "ho_so": ""})

    assert route("Nghỉ phép mấy ngày?", call) == "don" and calls == []
    assert route("A và B?", call) == "doc_lap"
    assert route("A và B?", lambda p, s: "rác") == "loi"


def test_summarize_counts_recall_and_misroute():
    rows = [
        {"gold_multi": True, "route": "doc_lap"},
        {"gold_multi": True, "route": "don"},
        {"gold_multi": False, "route": "don"},
        {"gold_multi": False, "route": "noi_tiep"},
    ]
    s = summarize(rows)
    assert s["accuracy"] == 0.5 and s["multi_recall"] == 0.5 and s["single_misrouted"] == 0.5
