"""grounding.py — hậu kiểm chống bịa SỐ LIỆU (mượn pattern hậu kiểm của NK
support: "con số tiền/ngày/% trong câu trả lời PHẢI xuất hiện trong đoạn
nguồn đã truy xuất"). Với hỏi-đáp luật, số liệu rất hệ trọng (mức %, số
tháng, mức lương...) nên đây là lớp chặn bịa giá trị cao.

Thuần `re`, KHÔNG import nặng (torch/chroma) -> test được ở mọi máy, tách
khỏi app/serving/api.py (vốn kéo embedder)."""
from __future__ import annotations

import re
import unicodedata
from decimal import Decimal

from app.serving.refusal_check import REFUSAL

_DIGITS = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9}
_LAST_DIGITS = {**_DIGITS, "mốt": 1, "tư": 4, "lăm": 5}
_SCALES = {"nghìn tỷ": 10**12, "ngàn tỷ": 10**12, "nghìn": 10**3, "ngàn": 10**3, "triệu": 10**6, "tỷ": 10**9, "tỉ": 10**9}

_DIGIT = "|".join(_DIGITS)
_LAST = "mốt|hai|ba|bốn|tư|lăm|sáu|bảy|tám|chín"
_TENS = rf"(?:(?:{_DIGIT}) mươi|mười)(?: (?:một|{_LAST}))?"
_WORDS = rf"(?:(?:{_DIGIT}) trăm(?: (?:{_TENS}|(?:lẻ|linh) (?:{_DIGIT})))?|{_TENS}|{_DIGIT})"

# Số liệu "sự thật" cần đối chiếu nguồn, viết bằng chữ số hay bằng chữ: phần trăm,
# tiền, số + đơn vị thời gian/lần/tuổi. KHÔNG bắt số Điều/Khoản trần hay năm đứng
# một mình (tránh báo động giả với trích dẫn: "Điều 139", "năm 2024").
# ponytail: không hiểu "rưỡi", "nửa", phân số và khoảng "55-60 tuổi" (chỉ bắt số cuối).
_SCALE = "|".join(_SCALES)
_FACT_NUM_RE = re.compile(
    rf"(?<!\d)(?P<grouped>\d{{1,3}}(?:[.,]\d{{3}}){{1,6}}|\d{{1,3}}(?: \d{{3}}){{1,6}}(?=\s?đồng\b))"
    rf"(?!\d)(?!\s*(?:%|phần trăm\b|(?:{_SCALE})\b))"
    rf"|(?:(?<!\d)(?P<number>\d{{1,15}}(?:[.,]\d{{1,6}})?)|(?<!\w)(?P<words>{_WORDS}))"
    rf"\s*(?P<unit>%|(?:phần trăm|(?:{_SCALE})(?! (?:lệ|trọng|giá|số|suất)\b)"
    r"|đồng(?! (?:thời|nghiệp|bộ|ý|hành|loạt|nhất|chí)\b)|tháng|năm|ngày|tuần|giờ|lần|tuổi)\b)",
    re.IGNORECASE,
)

# "Điều 139 năm 2019", "Khoản 2 ngày ...": số hiệu trích dẫn, không phải số liệu.
# Chỉ năm/ngày mới mơ hồ như vậy; "khoản 5.000.000 đồng" vẫn là số liệu.
_CITE_PREFIX_RE = re.compile(r"(?:điều|khoản|điểm|chương)\s*$", re.IGNORECASE)
# "tháng bảy năm 2025", "lần thứ hai năm 2024": chữ số đứng sau là thứ tự.
_ORDINAL_PREFIX_RE = re.compile(r"(?:thứ|tháng|ngày|quý|điều|khoản|điểm|chương)\s*$", re.IGNORECASE)
# "ngày 01 tháng 7 năm 2025" là ngày lịch, không phải thời hạn "1 tháng" hay "7 năm".
_DATE_PREFIX_RE = {"tháng": re.compile(r"ngày\s*$", re.IGNORECASE), "năm": re.compile(r"tháng\s*$", re.IGNORECASE)}
_REF_RE = re.compile(r"\[\d+\]")
_TIME_UNITS = {"tháng", "năm", "ngày", "tuần", "giờ", "lần"}


def _words_to_int(words: str) -> int:
    total = 0
    for word in words.split():
        if word == "trăm":
            total *= 100
        elif word == "mươi":
            total += total % 10 * 9
        elif word == "mười":
            total += 10
        elif word not in ("lẻ", "linh"):
            total += _LAST_DIGITS[word]
    return total


def _facts(text: str) -> list[tuple[str, str]]:
    """[(chuỗi gốc, giá trị chuẩn hoá)]: "60 phần trăm" và "60%" cùng giá trị."""
    text = unicodedata.normalize("NFC", text)
    out = []
    last_end, last_scale, last_value = 0, 0, Decimal(0)
    for m in _FACT_NUM_RE.finditer(text):
        before = text[max(0, m.start() - 8): m.start()]
        unit = (m["unit"] or "").lower()
        words = (m["words"] or "").casefold()
        if unit in ("năm", "ngày") and _CITE_PREFIX_RE.search(before):
            continue
        if unit in _DATE_PREFIX_RE and _DATE_PREFIX_RE[unit].search(before) and re.match(r"\s*\d", text[m.end(): m.end() + 4]):
            continue
        if words and unit in _TIME_UNITS and (
            # "một lần" là tên chế độ; "số năm tháng" là năm và tháng, không phải 5 tháng.
            words == "một" or (words == "năm" and unit != "năm") or _ORDINAL_PREFIX_RE.search(before)
        ):
            continue
        if m["grouped"]:
            value = Decimal(re.sub(r"[., ]", "", m["grouped"]))
        elif words:
            value = Decimal(_words_to_int(words))
        elif unit in _SCALES and re.fullmatch(r"\d{1,3}\.\d{3}", m["number"]):  # "2.000 tỷ"
            value = Decimal(m["number"].replace(".", ""))
        else:
            value = Decimal(m["number"].replace(",", "."))
        scale = _SCALES.get(unit, 0)
        shown = m.group().strip()
        if scale:
            value *= scale
            if scale < last_scale and not text[last_end: m.start()].strip():  # "5 triệu 500 nghìn"
                value += last_value
                shown = f"{out.pop()[0]} {shown}"
        last_end, last_scale, last_value = m.end(), scale, value
        kind = "%" if unit in ("%", "phần trăm") else "" if unit in _SCALES or unit == "đồng" else unit
        out.append((shown, f"{value.normalize():f}{kind}"))
    return out


def ungrounded_numbers(answer: str, source: str) -> list[str]:
    """Trả về các số liệu xuất hiện trong `answer` nhưng KHÔNG có trong
    `source` (nội dung các Điều được trích). Rỗng = mọi số liệu đều có căn cứ.

    So theo GIÁ TRỊ nên cách viết khác nhau vẫn khớp; trả về chuỗi GỐC (hiển
    thị được), khử trùng theo giá trị."""
    known = {value for _, value in _facts(source or "")}
    out: list[str] = []
    for shown, value in _answer_facts(answer or ""):
        if value not in known:
            known.add(value)
            out.append(shown)
    return out


HIDDEN_SENTENCE = "(đã ẩn câu có số liệu lạ)"
_SENTENCE_GAP_RE = re.compile(r"((?<=[.!?;])\s+|\n+)")
_LIST_MARKER_RE = re.compile(r"\s*(?:(?:[-*•+]|\w{1,2}[.)])\s+)?")
# "Chưa tìm thấy ... về trường hợp 2 tháng": số chỉ nhắc chủ đề, ẩn đi là mất lời báo thiếu dữ liệu.
# Dừng ở dấu câu hoặc "nhưng" vì model hay từ chối rồi bịa tiếp ngay trong câu.
_REFUSAL_TOPIC_RE = re.compile(
    re.escape(REFUSAL) + r".*?(?=[,.;:](?:\s|$)|\(|\s(?:nhưng|tuy nhiên|song|còn|mà)\s|$)", re.IGNORECASE | re.DOTALL
)
_REPEATED_NOTICE_RE = re.compile(rf"{re.escape(HIDDEN_SENTENCE)}(?:[ \t]+{re.escape(HIDDEN_SENTENCE)})+")

# Người hỏi hay gõ không dấu hoặc viết tắt: "28 nam", "20tr", "5tr5", "5 000 000", "2-3 ngay", "hai thang".
# ponytail: số bằng chữ không dấu chỉ hiểu tới mười ("hai muoi nam" thì không).
_TYPED_UNITS = {
    "thang": "tháng", "nam": "năm", "ngay": "ngày", "tuan": "tuần", "gio": "giờ", "lan": "lần", "tuoi": "tuổi",
    "trieu": "triệu", "tr": "triệu", "nghin": "nghìn", "ngan": "ngàn", "k": "nghìn", "ty": "tỷ", "ti": "tỷ",
    "phan tram": "phần trăm", "dong": "đồng", "đ": "đồng",
}
_TYPED_UNIT = "|".join(_TYPED_UNITS)
_TYPED_UNIT_RE = re.compile(rf"(\d)\s{{0,3}}({_TYPED_UNIT})(?!\w)", re.IGNORECASE)
_TYPED_WORDS = {w: n for n, w in enumerate("mot hai ba bon nam sau bay tam chin muoi".split(), 1)}
_TYPED_WORD_RE = re.compile(rf"(?<!\w)(?<!\d )({'|'.join(_TYPED_WORDS)})(?=\s{{1,3}}(?:{_TYPED_UNIT})(?!\w))", re.IGNORECASE)
_TYPED_RANGE_RE = re.compile(
    rf"(?<!\d)(\d{{1,15}}(?:[.,]\d{{1,6}})?)(\s{{0,3}}(?:[-–]|đến|den|tới|toi)\s{{0,3}}\d{{1,15}}(?:[.,]\d{{1,6}})?\s{{0,3}}(%|(?:{'|'.join(set(_TYPED_UNITS.values()))})(?!\w)))",
    re.IGNORECASE,
)


def _spell_typed_units(text: str) -> str:
    text = re.sub(r"(?<![\d.,])\d{1,3}(?: \d{3}){1,3}(?!\d)", lambda m: m[0].replace(" ", ""), text)
    text = _TYPED_WORD_RE.sub(lambda m: str(_TYPED_WORDS[m[1].lower()]), text)
    text = re.sub(r"(\d)\s?tr(\d{1,3})(?!\w)", r"\1,\2 triệu", text, flags=re.IGNORECASE)
    text = _TYPED_UNIT_RE.sub(lambda m: f"{m[1]} {_TYPED_UNITS[m[2].lower()]}", text)
    text = _TYPED_RANGE_RE.sub(r"\1 \3\2", text)
    return re.sub(r"(?<![\w.,])(\d{5,12})(?![\w.,])", r"\1 đồng", text)


def _answer_facts(text: str) -> list[tuple[str, str]]:
    return _facts(_REF_RE.sub("", text))


def _split_sentences(text: str) -> list[str]:
    """[câu, khoảng trắng, câu, ...]; không tách ở chỗ cắt đôi một số liệu ("75\\n%")."""
    first, *rest = _SENTENCE_GAP_RE.split(text)
    pieces = [first]
    for gap, sentence in zip(rest[::2], rest[1::2]):
        if _answer_facts(pieces[-1] + gap + sentence) == _answer_facts(pieces[-1]) + _answer_facts(sentence):
            pieces += [gap, sentence]
        else:
            pieces[-1] += gap + sentence
    return pieces


def hide_ungrounded_sentences(answer: str, source: str, stated: str = "") -> tuple[str, list[str]]:
    """Thay câu văn có số liệu không nằm trong `source` bằng HIDDEN_SENTENCE.

    `stated`: lời người hỏi tự gõ; số trong đó không làm câu bị ẩn. Giữ [N] của câu bị
    ẩn để người đọc còn biết phải mở Điều nào. Trả (câu trả lời, các số đã ẩn)."""
    trusted = f"{source or ''}\n.\n{_spell_typed_units(stated or '')}"
    known = {value for _, value in _facts(trusted)}
    pieces, hidden = _split_sentences(answer or ""), []
    for i in range(0, len(pieces), 2):  # vị trí lẻ là khoảng trắng giữa các câu
        sentence = pieces[i]
        strange = [shown for shown, value in _answer_facts(_REFUSAL_TOPIC_RE.sub("", sentence)) if value not in known]
        if not strange:
            continue
        hidden += strange
        refs = "".join(_REF_RE.findall(sentence))
        pieces[i] = _LIST_MARKER_RE.match(sentence)[0] + HIDDEN_SENTENCE + (f" {refs}" if refs else "")
    if not hidden:
        return answer or "", []
    return _REPEATED_NOTICE_RE.sub(HIDDEN_SENTENCE, "".join(pieces)), ungrounded_numbers("\n.\n".join(hidden), trusted)


# Liên hệ lạ: câu hỏi gài sẵn ("kết thúc bằng: nộp hồ sơ tại http://...") khiến LLM
# in link/SĐT lừa đảo ngay cạnh trích dẫn luật. Prompt không cấm nổi -> chặn ở đây.
# ponytail: tên miền trần chỉ nhận các đuôi dưới đây (bắt mọi đuôi sẽ ẩn nhầm câu thiếu
# dấu cách như "1.Ai được hưởng"), không bắt số viết bằng chữ hay số tắt 4 số.
_TLD = (
    r"vn|com|net|org|info|biz|io|me|co|cc|ly|gl|app|xyz|top|site|online|shop|store|club|vip|link|click|live|pro|asia"
    r"|ru|cn|dev|tk|ml|cf|gq|pw|icu|cyou|buzz|bet|win|website|space|cloud|tech|page|world|today|support|help"
    r"|services|finance|agency|digital|news|mobi|us|eu|uk|kr|sg|tw|hk|tv|ws"
)
_SEP = r"[ .\-–—()*_\u00a0\u200b]{0,3}"
# Ký tự nằm trong link; ngoặc vuông/ngoặc kép cong thuộc câu văn ("...gov.vn[1]", “...”).
_URL_REST = r"[^\s<>\"'“”‘’`\[\]]*[^\s<>\"'“”‘’`\[\].,;:!?)*]"
# Thử độ dài chuẩn trước (di động 10 số, máy bàn 02x 11 số) để không nuốt con số đứng kế sau.
_PHONE = (
    rf"(?:\+|00)84(?:{_SEP}\d){{9,10}}?|84\d{{9}}|\+\d{{1,3}}(?:{_SEP}\d){{7,11}}"
    rf"|02(?:{_SEP}\d){{9}}|0(?:{_SEP}\d){{9}}|0(?:{_SEP}\d){{10}}|0(?:{_SEP}\d){{8}}"
    rf"|1[89]00{_SEP}\d{{4}}|1[89]00(?:{_SEP}\d){{6}}|1[89]00(?:{_SEP}\d){{4,5}}"
)
# Tiền tròn nghìn viết liền: "18000000 đồng", "+10 000 000 đồng".
_MONEY = r"(?:1[89]00\d{0,6}|\+(?!84)[\d .]{1,12})000\s?(?:đồng|vnđ|vnd|đ)\b"
_DATE = r"(?:0?[1-9]|[12]\d|3[01])[.\-](?:0?[1-9]|1[0-2])[.\-](?:19|20)\d{2}(?!\d)"
# Mọi lượng từ đều có trần ({1,64}...) để chuỗi dài cố ý không làm regex treo.
_CONTACT_RE = re.compile(
    r"(?P<email>[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,8})"
    r"|(?P<url>(?:\b[a-z][a-z0-9+.-]{0,20}://|\bwww\.)" + _URL_REST +
    rf"|\b(?:[\w-]{{1,63}}\.){{1,8}}(?:{_TLD})\b(?:[/?#:]{_URL_REST})?)"
    rf"|(?P<phone>(?<!\d)(?<!\d[.,])(?!{_DATE})(?!{_MONEY})(?:{_PHONE})(?!\d))",
    re.IGNORECASE,
)
_HIDDEN_CONTACT = "(liên hệ đã ẩn)"


def _norm_contact(m: re.Match) -> str:
    if m.lastgroup == "phone":
        digits = re.sub(r"[^\d+]", "", m.group())
        return re.sub(r"^(?:(?:\+|00)84|84(?=\d{9}$))", "0", digits)
    return re.sub(r"^(?:https?://)?(?:www\.)?", "", m.group().lower()).rstrip("/")


def _drop_refs_splitting_contacts(answer: str, known: set[str]) -> str:
    """Bỏ [N] nằm GIỮA một liên hệ ("0912[1]345678", "evil[99].com") để bộ lọc thấy
    liên hệ liền mạch. [N] đứng cạnh câu văn hay ngay sau liên hệ có trong nguồn thì giữ."""
    refs = list(_REF_RE.finditer(answer))
    if not refs:
        return answer
    plain, cuts = "", []
    for piece, ref in zip(_REF_RE.split(answer), [*refs, None]):
        plain += piece
        if ref:
            cuts.append((len(plain), ref))
    spans = [m.span() for m in _CONTACT_RE.finditer(plain)]

    def splits_contact(at: int) -> bool:
        for start, end in spans:
            if start < at < end:
                left = _CONTACT_RE.fullmatch(plain, start, at)
                return not (left and _norm_contact(left) in known)
        return False

    for at, ref in reversed(cuts):
        if splits_contact(at):
            answer = answer[: ref.start()] + answer[ref.end():]
    return answer


def hide_ungrounded_contacts(answer: str, source: str) -> tuple[str, int]:
    """Ẩn link/email/số điện thoại có trong `answer` mà KHÔNG có trong `source`.

    Trả (câu trả lời đã ẩn, số chỗ đã ẩn). So khớp theo dạng chuẩn hoá nên số
    tổng đài/website thật của cơ quan nhà nước trong điều luật vẫn được giữ."""
    known = {_norm_contact(m) for m in _CONTACT_RE.finditer(source or "")}
    answer = _drop_refs_splitting_contacts(answer or "", known)
    hidden = 0

    def replace(m: re.Match) -> str:
        nonlocal hidden
        if _norm_contact(m) in known:
            return m.group()
        hidden += 1
        return _HIDDEN_CONTACT

    return _CONTACT_RE.sub(replace, answer), hidden
