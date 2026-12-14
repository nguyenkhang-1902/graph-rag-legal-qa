"""Tach dieu luat sua doi thanh ban va (spec 004 FR-013). Quy tac/regex, KHONG LLM:
van ban sua doi viet theo mau ky thuat lap phap co dinh; cau khong khop -> unparsed.
Moi dong huong dan trong nguon deu phai co patch hoac nam trong unparsed (khong mat am tham)."""
import re
from dataclasses import dataclass, field

_VERB = r"(?:Sửa đổi|Bổ sung|Bãi bỏ|Thay)"
_MARK = r"^(?:\d+\.|[a-zđ]\))\s+"
_INSTR_RE = re.compile(rf"{_MARK}{_VERB}")
_TOP_RE = re.compile(r"^(\d+)\.\s+(.*)")
_SUB_RE = re.compile(rf"^[a-zđ]\)\s+(?={_VERB})")
_CONTAINER_RE = re.compile(r"một số|sau đây:?\s*$")
_DIEU_RE = re.compile(r"Điều (\d+[a-z]?)")
_PHRASE_RE = re.compile(r'^(?:Thay thế|Thay) cụm từ ["“](.+?)["”] bằng cụm từ ["“](.+?)["”] (?:tại|ở) (.+)')
_INSERT_RE = re.compile(r"^Bổ sung (khoản|điểm|Điều) (.+?) vào sau (?:khoản|điểm|Điều) (\S+?)(?:\s+(.*))?$")
_REPLACE_RE = re.compile(r"^Sửa đổi(?:, bổ sung)? ((?:các )?(?:Điều|khoản|điểm) .+)$")
_QUOTED_RE = re.compile(r'["“](.*)', re.S)
_CLOSE_RE = re.compile(r'["”]\s*[.;,]*\s*$')
_STOP = {"và", "khoản", "điểm", "Điều", "các", ""}
_KIND = {"khoản": "k", "điểm": "d", "Điều": "a"}
_LABEL = {"k": r"{v}\.\s", "d": r"{v}\)\s", "a": r"Điều {v}\."}


@dataclass(frozen=True)
class Patch:
    action: str
    target_doc_id: str
    so_dieu: str
    so_khoan: str | None
    diem: str | None
    new_text: str
    after: str | None
    old_phrase: str | None
    source_article_id: str
    effective: int


@dataclass
class ParseResult:
    patches: list[Patch] = field(default_factory=list)
    unparsed: list[str] = field(default_factory=list)


def _norm(line: str) -> str:
    return re.sub(_MARK, "", line).strip()


def _expand(prefix: str, dieu: str) -> list[tuple]:
    diem = re.search(r"điểm ([a-zđ])\b", prefix)
    m = re.search(r"khoản", prefix)
    khoans = re.findall(r"\b\d+[a-z]?\b", prefix[m.start():]) if m else []
    return [(diem and diem.group(1), k, dieu) for k in khoans or [None]]


def _locs(text: str, ctx: str | None) -> list[tuple]:
    """(diem, khoan, dieu) cho moi dich danh ten trong cau, ke ca 'khoan 3 va khoan 4 Dieu 8'."""
    out, pos = [], 0
    for m in _DIEU_RE.finditer(text):
        out += _expand(text[pos:m.start()], m.group(1))
        pos = m.end()
    if ctx and re.search(r"khoản|điểm", text[pos:]):
        out += _expand(text[pos:], ctx)
    return out


def _quoted(body: str) -> str | None:
    m = _QUOTED_RE.search(body)
    # thieu ngoac dong trong nguon (Dieu 10, 31 luat 51/2024) -> lay den het muc
    return _CLOSE_RE.sub("", m.group(1).strip()).strip() if m else None


def _split_body(quoted: str | None, labels: list[tuple]) -> list[str] | None:
    """Chia noi dung trong ngoac kep theo tung dich; khong chia khop dung dich -> None."""
    if quoted is None:
        return None
    if len(labels) == 1:
        return [quoted]
    chunks: list[list[str]] = []
    for line in quoted.split("\n"):
        if len(chunks) < len(labels):
            kind, val = labels[len(chunks)]
            if re.match("^" + _LABEL[kind].format(v=re.escape(val)), line):
                chunks.append([])
        if chunks:
            chunks[-1].append(line)
    return ["\n".join(c).strip() for c in chunks] if len(chunks) == len(labels) else None


def _parse_one(header: str, body: str, ctx: str | None, base: dict, out: ParseResult) -> None:
    def add(**kw):
        out.patches.append(Patch(**{**base, "so_khoan": None, "diem": None, "new_text": "",
                                    "after": None, "old_phrase": None, **kw}))

    h = header.strip().removesuffix(":").removesuffix(" như sau").strip(" .")
    if m := _PHRASE_RE.match(h):
        locs = _locs(m.group(3), ctx)
        for diem, khoan, dieu in locs:
            add(action="replace_phrase", so_dieu=dieu, so_khoan=khoan, diem=diem,
                old_phrase=m.group(1), new_text=m.group(2))
        if locs:
            return
    elif m := re.match(r"^Bãi bỏ (.+)", h):
        locs = _locs(m.group(1), ctx)
        for diem, khoan, dieu in locs:
            add(action="repeal_point" if diem else "repeal_clause" if khoan else "repeal_article",
                so_dieu=dieu, so_khoan=khoan, diem=diem)
        if locs:
            return
    elif m := _INSERT_RE.match(h):
        kind = _KIND[m.group(1)]
        targets = [t for t in re.split(r"[,\s]+", m.group(2)) if t not in _STOP]
        rest = m.group(4) or ""
        dieu = targets[0] if kind == "a" else (_DIEU_RE.search(rest) and _DIEU_RE.search(rest).group(1)) or ctx
        khoan = (re.search(r"khoản (\S+)", rest) or [None, None])[1]
        texts = _split_body(_quoted(body), [(kind, t) for t in targets])
        if texts and dieu and (kind != "d" or khoan):
            afters = [m.group(3)] + targets[:-1]
            for t, a, txt in zip(targets, afters, texts):
                add(action={"k": "insert_clause", "d": "insert_point", "a": "insert_article"}[kind],
                    so_dieu=t if kind == "a" else dieu, so_khoan=t if kind == "k" else khoan,
                    diem=t if kind == "d" else None, after=a, new_text=txt)
            return
    elif m := _REPLACE_RE.match(h):
        locs = _locs(m.group(1), ctx)
        labels = [("d", d) if d else ("k", k) if k else ("a", a) for d, k, a in locs]
        texts = _split_body(_quoted(body), labels) if locs else None
        if texts:
            for (diem, khoan, dieu), txt in zip(locs, texts):
                add(action="replace_point" if diem else "replace_clause" if khoan else "replace_article",
                    so_dieu=dieu, so_khoan=khoan, diem=diem, new_text=txt)
            return
    out.unparsed.append(header)


def _starts_top(lines: list[str]) -> list[int]:
    """Muc cap 1: dong 'N. <dong tu>' hoac 'N.' dung so thu tu ke tiep (khong dung chan le dau ngoac kep)."""
    parsed = [(i, int(m.group(1)), bool(re.match(_VERB, m.group(2))))
              for i, l in enumerate(lines) if (m := _TOP_RE.match(l))]
    verb_nums = [(i, n) for i, n, v in parsed if v]
    out, expected = [], 1
    for i, n, is_verb in parsed:
        later = [vn for vi, vn in verb_nums if vi > i]
        if is_verb or (n == expected and (not later or later[0] > n)):
            out.append(i)
            expected = n + 1
    return out


def parse_amendment_article(text: str, *, source_article_id: str, target_doc_id: str, effective: int) -> ParseResult:
    base = {"target_doc_id": target_doc_id, "source_article_id": source_article_id, "effective": effective}
    out = ParseResult()
    lines = text.split("\n")
    handled: set[int] = set()
    tops = _starts_top(lines)
    for a, b in zip(tops, tops[1:] + [len(lines)]):
        handled.add(a)
        subs = [i for i in range(a + 1, b) if _SUB_RE.match(lines[i])]
        if subs and _CONTAINER_RE.search(lines[a]):
            ctx = (_DIEU_RE.search(lines[a]) or [None, None])[1]
            for s, e in zip(subs, subs[1:] + [b]):
                handled.add(s)
                _parse_one(_norm(lines[s]), "\n".join(lines[s + 1:e]), ctx, base, out)
        else:
            _parse_one(_norm(lines[a]), "\n".join(lines[a + 1:b]), None, base, out)
    for i, line in enumerate(lines):
        if i not in handled and _INSTR_RE.match(line):
            out.unparsed.append(_norm(line))
    return out
