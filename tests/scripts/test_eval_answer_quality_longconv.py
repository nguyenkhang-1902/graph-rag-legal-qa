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


def test_chat_cached_resume_khong_goi_lai_llm_va_bo_dong_ghi_do(tmp_path, monkeypatch):
    import scripts.eval_answer_quality as ev

    cache = tmp_path / "c.jsonl"
    monkeypatch.setattr(ev, "_CACHE_PATH", cache)
    monkeypatch.setattr(ev, "_cache", {})
    calls = []

    def fake_chat(req):
        calls.append(req.question)
        if req.question == "boom":
            raise TimeoutError("ollama")
        return {"answer": "a", "citation_path": [{"article_id": "d_dieu-1", "text": "dai"}],
                "cited_article_ids": ["d_dieu-1"], "hallucinated_citations": [],
                "ungrounded_numbers": [], "evidence_label": "x", "standalone_question": "s"}

    monkeypatch.setattr(ev, "chat", fake_chat)
    hist = [{"role": "user", "content": "h"}]
    r1 = ev._chat_cached("q", hist)
    assert ev._chat_cached("q", hist) == r1 and calls == ["q"]
    assert r1["citation_path"] == [{"article_id": "d_dieu-1"}]
    ev._chat_cached("q", [])  # lich su khac -> key khac
    assert calls == ["q", "q"]
    try:
        ev._chat_cached("boom", [])
    except TimeoutError:
        pass
    with cache.open("a", encoding="utf-8") as f:
        f.write('{"key": "cut')  # dong ghi do khi bi kill

    monkeypatch.setattr(ev, "_cache", {})
    ev._load_cache()
    assert len(ev._cache) == 2  # loi khong bi cache, dong do bi bo qua
    assert ev._chat_cached("q", hist) == r1 and calls == ["q", "q", "boom"]


def test_longconv_ids_chi_cham_luot_trong_danh_sach(tmp_path, monkeypatch):
    import sys
    import scripts.eval_answer_quality as ev

    conv = {"id": "HT01", "luot": [_turn("q1", "mo_dau", ["g1"]), _turn("q2", "hoi_tiep", ["g2"]),
                                   _turn("q3", "ngoai_pham_vi", [])]}
    data = tmp_path / "lc.json"
    data.write_text(json.dumps({"conversations": [conv]}), encoding="utf-8")
    ids = tmp_path / "ids.json"
    ids.write_text(json.dumps(["HT01#2"]), encoding="utf-8")
    real_load = ev._load_longconv
    monkeypatch.setattr(ev, "_load_longconv", lambda _p: real_load(str(data)))
    monkeypatch.setattr(ev, "_CACHE_PATH", tmp_path / "c.jsonl")
    monkeypatch.setattr(ev, "_cache", {})
    monkeypatch.setattr(ev, "Path", lambda p: tmp_path / "out.json" if str(p).endswith(".eval_answer_quality.json") else type(tmp_path)(p))
    asked = []
    monkeypatch.setattr(ev, "chat", lambda req: asked.append(req.question) or {
        "answer": "a [1]", "citation_path": [{"article_id": "g2"}], "cited_article_ids": ["g2"],
        "hallucinated_citations": [], "ungrounded_numbers": [], "evidence_label": "x", "standalone_question": "s"})
    monkeypatch.setattr(sys, "argv", ["x", "--sets", "longconv", "--ids", str(ids)])
    ev.main()
    assert asked == ["q2"]


def test_so_da_an_van_tinh_la_so_khong_can_cu(tmp_path, monkeypatch):
    """An cau co so la khong duoc lam diem 'so lieu khong can cu' dep len."""
    import scripts.eval_answer_quality as ev

    monkeypatch.setattr(ev, "_CACHE_PATH", tmp_path / "c.jsonl")
    monkeypatch.setattr(ev, "_cache", {})
    monkeypatch.setattr(ev, "chat", lambda req: {
        "answer": "a", "citation_path": [], "cited_article_ids": [], "hallucinated_citations": [],
        "ungrounded_numbers": [], "hidden_numbers": ["71%"], "evidence_label": "x", "standalone_question": "s"})
    r = ev._score([{"q": "q", "gold": ["g"], "parts": [], "history": []}])
    assert r["n_ungrounded"] == 1 and r["detail"][0]["ungrounded"] == ["71%"]
