# -*- coding: utf-8 -*-
"""Thêm dấu lại cho câu hỏi gõ không dấu, trước mọi bước khác của `/chat`.

Câu không dấu có vector rất xa văn bản luật nên rơi dưới SIMILARITY_THRESHOLD.
Mỗi chữ không dấu có vài cách bỏ dấu ("nam" -> nam/năm/nằm...); chọn dãy chữ hay đi
liền nhau nhất theo số lần xuất hiện trong kho luật (Viterbi trên cặp từ). Không gọi
model, và chỉ chọn trong các chữ bỏ dấu ra đúng chữ người dùng gõ nên không đổi được
chữ hay số. Vẫn có thể chọn SAI DẤU: xem số đo ở docs/cau-hoi-khong-dau.md.
"""
from __future__ import annotations

import logging
import math
import re
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache

from app import config
from app.retrieval.embedder import get_chroma_collection
from app.retrieval.lay_terms import LAY_TERMS, fold_accents

logger = logging.getLogger(__name__)

_WORD_RE = re.compile(r"[^\W\d_]+")
_TOKEN_RE = re.compile(r"\w+")
# Hình dạng một âm tiết tiếng Việt đã bỏ dấu: loại viết tắt (bhxh, tncn, nđ) khỏi phép đếm.
_SYLLABLE_RE = re.compile(
    r"(?:ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdghklmnprstvx])?[aeiouy]{1,3}(?:ng|nh|ch|[cmnpt])?"
)
# Từ có nguyên âm mà không phải âm tiết tiếng Việt ("take", "minimum"): nhiều từ như vậy là câu tiếng nước ngoài.
_VOWEL_RE = re.compile(r"[aeiou]")
_MAX_FOREIGN_RATIO = 0.3

_START = "<s>"
# Tỉ trọng cặp từ / từ đơn: cặp từ quyết định, từ đơn chỉ đỡ khi kho chưa từng có cặp đó.
_PAIR_WEIGHT, _WORD_WEIGHT = 0.8, 0.2
# Lời hỏi đời thường mà văn bản luật không có. Mỗi cụm (và mỗi cụm LAY_TERMS) tính như xuất hiện 50 lần trong kho.
_PHRASE_WEIGHT = 50
_EVERYDAY = """
bao nhiêu|bao nhiêu tiền|bao nhiêu ngày|bao nhiêu tháng|bao nhiêu năm|được bao nhiêu|là bao nhiêu|bao lâu|được bao lâu|trong bao lâu
bao giờ
khi nào|thế nào|như thế nào|ra sao|làm sao|tại sao|vì sao|là gì|gồm những gì
có được không|có phải không|có đúng không|được không ạ|phải không ạ|thì sao ạ
tôi muốn hỏi|cho tôi hỏi|cho em hỏi|cho mình hỏi|xin hỏi|hỏi giúp|nhờ tư vấn|em cảm ơn|tôi cảm ơn
tôi có được|tôi bị|tôi đang làm|của tôi|em bị|em có được|mình có được|anh chị ơi|mọi người ơi
vợ tôi|chồng tôi|con tôi|bố tôi|mẹ tôi|bố mẹ|vợ em|chồng em|công ty tôi|công ty em|sếp tôi|sếp em
năm nay|hiện nay|hôm nay|tháng này|bây giờ|dạo này|hôm qua|vừa rồi|mấy ngày|mấy tháng|mấy năm
muốn nghỉ|đòi nghỉ|xin nghỉ|đã nghỉ|bị nợ lương|chưa trả|không trả|không cho|bắt làm
tôi là nam|em là nam|tôi là nữ|em là nữ
lao động nam|lao động nam sinh năm 1965|nam sinh năm 1965|nam 60 tuổi|nam đóng|nam nghỉ hưu
làm ngày lễ|nghỉ lễ|ngày lễ tết|ngày lễ thì|ngày lễ được
cần làm gì|phải làm gì|nên làm|có cần|thì được|như vậy|vậy thì|rồi mà|rồi thì|lúc đó
""".strip().replace("\n", "|").split("|")


def _has_accent(word: str) -> bool:
    return fold_accents(word) != word.lower()


def needs_reaccent(question: str) -> bool:
    """Câu có âm tiết tiếng Việt nhưng phần lớn không mang dấu."""
    # Nhãn che như [ĐỊA CHỈ] có dấu sẵn, không phải chữ người dùng gõ.
    every = _WORD_RE.findall(re.sub(r"\[[^\]a-z]*\]", " ", unicodedata.normalize("NFC", question)))
    words = [w for w in every if _SYLLABLE_RE.fullmatch(fold_accents(w))]
    foreign = [w for w in every if _VOWEL_RE.search(f := fold_accents(w)) and not _SYLLABLE_RE.fullmatch(f)]
    if len(foreign) > _MAX_FOREIGN_RATIO * len(every):
        return False
    return bool(words) and sum(map(_has_accent, words)) / len(words) < config.REACCENT_MAX_ACCENTED_RATIO


def _tokens(text: str) -> list[str]:
    """Từ viết thường; mỗi chữ số thành 0 để "nam 61 tuổi" và "nam 60 tuổi" đếm chung."""
    return [re.sub(r"\d", "0", t.lower()) for t in _TOKEN_RE.findall(unicodedata.normalize("NFC", text))]


@lru_cache(maxsize=1)
def _word_counts() -> tuple[Counter, Counter, dict[str, set[str]]]:
    """(số lần mỗi từ, số lần mỗi cặp từ liền nhau, chữ không dấu -> các chữ có dấu) của kho."""
    words, pairs, forms = Counter(), Counter(), defaultdict(set)
    documents = get_chroma_collection().get(include=["documents"])["documents"]
    lay_terms = [term for keys, terms in LAY_TERMS.items() for term in (*keys, *terms)]
    for texts, weight in ((documents, 1), (lay_terms + _EVERYDAY, _PHRASE_WEIGHT)):
        for text in texts:
            tokens = _tokens(text)
            for token in tokens:
                words[token] += weight
            for pair in zip([_START, *tokens], tokens):
                pairs[pair] += weight
    for word in words:
        forms[fold_accents(word)].add(word)
    return words, pairs, dict(forms)


def _best_accents(tokens: list[str]) -> list[str]:
    words, pairs, forms = _word_counts()
    total = sum(words.values())

    def score(previous: str, word: str) -> float:
        by_pair = pairs[previous, word] / max(words[previous], 1)
        return math.log(_PAIR_WEIGHT * by_pair + _WORD_WEIGHT * (words[word] + 0.1) / total)

    # Mỗi bước chỉ giữ (chữ, bước trước): chép cả dãy thì câu dài gấp đôi chạy lâu gấp bốn.
    best: dict[str, tuple[float, tuple | None]] = {_START: (0.0, None)}
    for token in tokens:
        # Từ đã có dấu là chữ người dùng gõ đúng ý: không chọn lại.
        choices = {token} if _has_accent(token) else forms.get(token, {token})
        step = {}
        for word in sorted(choices):  # ngang điểm thì luôn ra cùng một chữ
            previous = max(best, key=lambda p: best[p][0] + score(p, word))
            step[word] = (best[previous][0] + score(previous, word), (word, best[previous][1]))
        best = step
    path, chosen = max(best.values(), key=lambda b: b[0])[1], []
    while path:
        word, path = path
        chosen.append(word)
    return chosen[::-1]


def _with_case_of(original: str, word: str) -> str:
    if word == original.lower() or any(c.isdigit() for c in original):
        return original
    return "".join(w.upper() if o.isupper() else w for o, w in zip(original, word))


def reaccent(question: str) -> str:
    """Câu hỏi đã thêm dấu; tắt cờ, câu đã có dấu hoặc không đọc được kho -> trả nguyên câu gốc."""
    if not config.REACCENT_ENABLED or not needs_reaccent(question):
        return question
    text = unicodedata.normalize("NFC", question)
    try:
        chosen = iter(_best_accents(_tokens(text)))
    except Exception as exc:
        # Chỉ ghi loại lỗi: nội dung lỗi có thể kèm câu hỏi của người dùng (hiến pháp Điều 10).
        logger.warning("reaccent failed (%s); keeping the original question", type(exc).__name__)
        return question
    mixed_case = not text.isupper()

    def restore(match: re.Match) -> str:
        original, word = match.group(), next(chosen)
        # "OT", "VAT" giữa câu thường là viết tắt, không phải chữ thiếu dấu.
        if mixed_case and original.isupper() and len(original) in (2, 3):
            return original
        return _with_case_of(original, word)

    return _TOKEN_RE.sub(restore, text)
