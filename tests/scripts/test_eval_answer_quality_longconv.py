import json

from scripts.eval_answer_quality import _load_longconv


def _turn(user, loai, gold, assistant="a"):
    return {"user": user, "loai": loai, "phu_thuoc_luot": [], "cau_doc_lap": f"ref {user}",
            "gold": gold, "assistant": assistant}


def test_load_longconv_lich_su_tham_chieu_nhom_loai_bo_xa_giao(tmp_path):
    conv = {"id": "HT01", "luot": [
        _turn("q1", "mo_dau", ["g1"], "a1"),
        _turn("q2", "hoi_tiep", ["g2"], "a2"),
        _turn("q3", "ngoai_pham_vi", [], "a3"),
        _turn("q4", "quay_lai", ["g1"], "a4"),
        _turn("cảm ơn", "xa_giao", [], "a5"),
    ]}
    p = tmp_path / "lc.json"
    p.write_text(json.dumps({"conversations": [conv]}), encoding="utf-8")

    by_kind, oos = _load_longconv(str(p))

    assert set(by_kind) == {"mo_dau", "hoi_tiep", "quay_lai"}
    q4 = by_kind["quay_lai"][0]
    assert q4["id"] == "HT01#4" and q4["ref"] == "ref q4" and q4["gold"] == ["g1"]
    # lich su = 3 luot truoc (ke ca luot ngoai pham vi), dung cau tra loi tham chieu
    assert [m["content"] for m in q4["history"]] == ["q1", "a1", "q2", "a2", "q3", "a3"]
    assert by_kind["mo_dau"][0]["history"] == []
    assert [r["q"] for r in oos] == ["q3"] and len(oos[0]["history"]) == 4
