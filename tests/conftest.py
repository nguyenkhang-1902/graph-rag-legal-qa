import pytest

from app import config


@pytest.fixture(autouse=True)
def _no_calc_router(monkeypatch):
    """Router bo tinh goi LLM that qua HTTP - tat mac dinh de test hermetic;
    test can thi tu bat lai."""
    monkeypatch.setattr(config, "CALC_TOOLS_ENABLED", False)
