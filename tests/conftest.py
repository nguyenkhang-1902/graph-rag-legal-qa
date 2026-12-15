import pytest

from app import config


@pytest.fixture(autouse=True)
def _no_calc_router(monkeypatch):
    """Router bo tinh goi LLM that qua HTTP - tat mac dinh de test hermetic;
    test can thi tu bat lai."""
    monkeypatch.setattr(config, "CALC_TOOLS_ENABLED", False)


@pytest.fixture(autouse=True)
def _no_raw_overrides(monkeypatch, tmp_path_factory):
    """Fixture dung chung slug voi van ban that nhung la ban cat ngan - dung ap override that len chung."""
    from app.temporal import raw_overrides

    monkeypatch.setattr(raw_overrides, "OVERRIDE_DIR", tmp_path_factory.getbasetemp() / "no-overrides")
