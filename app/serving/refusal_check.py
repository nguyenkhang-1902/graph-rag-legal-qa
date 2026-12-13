"""app/serving/refusal_check.py: bo cau tu choi "Chua tim thay ... ve <y>" khi phan
tra loi PHIA TRUOC no da noi ve <y> (7b tu mau thuan).

Cach lam: NLI (premise = tung cau tra loi phia truoc, hypothesis = "Có quy định về
<y>.") -> lay xac suat entailment LON NHAT qua cac cau (cau ngan NLI chinh xac hon ca
doan). >= nguong -> y da duoc tra loi -> bo cau tu choi. Model chay CPU, lazy-load,
cache o cap module (cung so bay voi reranker.py)."""
from __future__ import annotations

import logging
import re

from app import config

logger = logging.getLogger(__name__)

REFUSAL = "Chưa tìm thấy quy định cụ thể trong dữ liệu"
TOPICAL_REFUSAL_RE = re.compile(
    r"[\[(\"'*]*" + re.escape(REFUSAL) + r"\s+về\s+(?P<topic>[^\n.]+?)\s*[.\])\"'*]*(?=\n|$)",
    re.IGNORECASE,
)
_CITES_RE = re.compile(r"\[\d{1,2}\]|\(Điều [^)]*\)")
_SENT_SPLIT_RE = re.compile(r"(?<=[.!?:;])\s+|\n+")

_model = None


def hypothesis(topic: str) -> str:
    return f"Có quy định về {topic.strip()}."


def premise_sentences(text: str) -> list[str]:
    clean = re.sub(r"\s+([.,;:])", r"\1", _CITES_RE.sub("", text))
    return [s.strip(" -*•\t") for s in _SENT_SPLIT_RE.split(clean) if len(s.strip()) > 15]


def _get_model():
    global _model
    if _model is None:
        import app.retrieval.embedder  # noqa: F401  (side effect: HF_HUB_OFFLINE)
        from transformers import pipeline

        logger.info("tai NLI %r (cpu)", config.REFUSAL_NLI_MODEL)
        _model = pipeline("text-classification", model=config.REFUSAL_NLI_MODEL, device="cpu", top_k=None)
    return _model


def entailment_prob(premises: list[str], hyp: str) -> float:
    """Xac suat entailment lon nhat cua hyp qua cac premise (0 neu khong co premise)."""
    if not premises:
        return 0.0
    outs = _get_model()([{"text": p, "text_pair": hyp} for p in premises], truncation=True)
    return max(next(s["score"] for s in out if s["label"].lower() == "entailment") for out in outs)


def drop_answered_refusals(answer: str, entails=entailment_prob, threshold: float | None = None) -> str:
    """Bo tung cau tu choi co neu y ma phan phia truoc DA tra loi y do. Cau tu choi
    khong co phan tra loi phia truoc (tu choi toan phan) giu nguyen."""
    thr = config.REFUSAL_NLI_THRESHOLD if threshold is None else threshold
    original = answer
    for m in reversed(list(TOPICAL_REFUSAL_RE.finditer(answer))):
        premises = premise_sentences(answer[: m.start()])
        if premises and entails(premises, hypothesis(m.group("topic"))) >= thr:
            line_start = answer.rfind("\n", 0, m.start()) + 1
            only_cites = not _CITES_RE.sub("", answer[line_start: m.start()]).strip(" ,;.")
            answer = answer[: line_start if only_cites else m.start()] + answer[m.end():]
    return original if answer == original else re.sub(r"\n{3,}", "\n\n", answer).strip()
