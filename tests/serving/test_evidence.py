"""Tests cho app/serving/evidence.py — nhãn căn cứ (thuần)."""
from app.serving.evidence import (
    CAN_KIEM_CHUNG,
    CHUA_DU_CAN_CU,
    CO_CAN_CU,
    evidence_label,
)

_FULLTEXT = [{"article_id": "a1", "is_external": False, "is_preview": False}]


def _lbl(**kw):
    base = dict(hallucinated=[], ungrounded=[], temporal_warnings=[], citation_path=_FULLTEXT)
    base.update(kw)
    return evidence_label(**base)


def test_green_fulltext_no_flags():
    assert _lbl() == CO_CAN_CU


def test_red_when_hallucinated():
    assert _lbl(hallucinated=["41-2024-qh15"]) == CHUA_DU_CAN_CU


def test_red_when_no_internal_source():
    # chi co external (khong noi dung) / hoac rong -> chua du can cu
    assert _lbl(citation_path=[{"article_id": "x", "is_external": True, "is_preview": False}]) == CHUA_DU_CAN_CU
    assert _lbl(citation_path=[]) == CHUA_DU_CAN_CU


def test_yellow_when_ungrounded_or_temporal():
    assert _lbl(ungrounded=["75%"]) == CAN_KIEM_CHUNG
    assert _lbl(temporal_warnings=[{"message": "het hieu luc"}]) == CAN_KIEM_CHUNG


def test_yellow_when_only_preview():
    assert _lbl(citation_path=[{"article_id": "a1", "is_external": False, "is_preview": True}]) == CAN_KIEM_CHUNG


def test_red_outranks_yellow():
    # vua hallucinated vua ungrounded -> lay muc yeu nhat = do
    assert _lbl(hallucinated=["x"], ungrounded=["75%"]) == CHUA_DU_CAN_CU
