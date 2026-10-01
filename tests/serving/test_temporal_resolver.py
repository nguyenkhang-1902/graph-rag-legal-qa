"""Tests cho Temporal Resolver (GĐ2) - CHI logic thuan (_temporal_warnings,
_today) voi fake Neo4j client, khong can DB that."""
from app.serving import api


class _FakeClient:
    """Neo4j client gia: .run() tra ve cac row da dinh san (bo qua query)."""

    def __init__(self, rows):
        self._rows = rows

    def run(self, _query, **_kw):
        return self._rows


def _warn(rows, today="2026-10-01"):
    return api._temporal_warnings(_FakeClient(rows), {"d"}, today)


def test_future_effective_warns_not_yet():
    rows = [{"doc_id": "x", "so_hieu": "162/2026/NĐ-CP",
             "hieu_luc": "2026-12-01", "het_hieu_luc": None, "trang_thai": "active"}]
    w = _warn(rows)
    assert len(w) == 1 and w[0]["kind"] == "not_yet"
    assert "CHƯA" in w[0]["message"]


def test_past_expiry_warns_expired():
    rows = [{"doc_id": "x", "so_hieu": "12/2022/NĐ-CP",
             "hieu_luc": "2022-01-17", "het_hieu_luc": "2026-09-10", "trang_thai": "active"}]
    w = _warn(rows)
    assert len(w) == 1 and w[0]["kind"] == "expired"


def test_current_active_no_warning():
    rows = [{"doc_id": "x", "so_hieu": "41/2024/QH15",
             "hieu_luc": "2025-07-01", "het_hieu_luc": None, "trang_thai": "active"}]
    assert _warn(rows) == []


def test_superseded_status_warns():
    rows = [{"doc_id": "x", "so_hieu": "38/2013/QH13",
             "hieu_luc": "2015-01-01", "het_hieu_luc": None, "trang_thai": "superseded"}]
    w = _warn(rows)
    assert len(w) == 1 and w[0]["kind"] == "superseded"


def test_empty_doc_ids_skips_query():
    # doc_ids rong -> tra [] ngay, khong cham client.
    assert api._temporal_warnings(_FakeClient([]), set(), "2026-10-01") == []


def test_today_honors_config_override(monkeypatch):
    monkeypatch.setattr(api.config, "TEMPORAL_TODAY", "2025-01-01")
    assert api._today() == "2025-01-01"
    monkeypatch.setattr(api.config, "TEMPORAL_TODAY", "")
    assert api._today() != "2025-01-01"  # roi ve ngay thuc
