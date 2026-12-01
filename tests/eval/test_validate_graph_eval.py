"""Tests cho scripts/validate_graph_eval.py, _load_graph_questions (ablation) va
schema bo data/eval/bhxh_graph_set.json. KHONG chay retrieval that."""
import json
from pathlib import Path

from scripts.eval_bhxh_ablation import _load_graph_questions
from scripts.validate_graph_eval import _decide_label, _first_rank

GRAPH_SET_PATH = Path("data/eval/bhxh_graph_set.json")


def test_first_rank_one_indexed():
    assert _first_rank(["a", "g", "b"], {"g"}) == 2


def test_first_rank_returns_earliest_gold():
    assert _first_rank(["x", "g2", "g1"], {"g1", "g2"}) == 2


def test_first_rank_none_when_absent():
    assert _first_rank(["a", "b"], {"g"}) is None
    assert _first_rank([], {"g"}) is None


def test_decide_label_dense_hit():
    assert _decide_label(3, None) == "dense_hit"
    assert _decide_label(1, 2) == "dense_hit"


def test_decide_label_graph_rescued():
    assert _decide_label(None, 4) == "graph_rescued"


def test_decide_label_miss():
    assert _decide_label(None, None) == "miss"


def test_load_graph_questions_shape():
    qs = _load_graph_questions()
    assert len(qs) > 0
    for q in qs:
        assert {"question", "gold", "loai"} <= q.keys()
        assert isinstance(q["gold"], list) and q["gold"]


def test_graph_set_schema_valid_and_nonempty():
    qs = json.loads(GRAPH_SET_PATH.read_text(encoding="utf-8"))["questions"]
    assert len(qs) > 0
    for q in qs:
        assert q["question"].strip()
        assert isinstance(q["gold_article_ids"], list) and q["gold_article_ids"]
        assert all("_dieu-" in g for g in q["gold_article_ids"])
        assert q["loai"] in {"multi_hop", "term_definition"}
