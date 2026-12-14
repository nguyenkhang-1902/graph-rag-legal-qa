"""Tach dieu luat sua doi thanh ban va (spec 004 FR-013). Quy tac/regex, KHONG LLM:
van ban sua doi viet theo mau ky thuat lap phap co dinh; cau khong khop -> unparsed."""
import re
from dataclasses import dataclass, field

_VERB = r"(?:Sửa đổi|Bổ sung|Bãi bỏ|Thay thế|Thay cụm từ)"
_ITEM_RE = re.compile(r"^(\d+)\.\s+", re.M)
_SUB_RE = re.compile(rf"^([a-zđ])\)\s+(?={_VERB})", re.M)
_NUM = r"(\d+[a-z]?)"
_OF_DIEU = rf"(?:\s+(?:của\s+)?Điều\s+{_NUM})?"
_CONTAINER_RE = re.compile(rf"một số (?:khoản|điểm)(?: của)? Điều {_NUM}")
_LOC_RE = re.compile(rf"(?:điểm ([a-zđ]) )?(?:khoản {_NUM} )?(?:của )?Điều {_NUM}")
_PATTERNS = [
    ("insert_article", re.compile(rf"^Bổ sung Điều {_NUM} vào sau Điều {_NUM}")),
    ("insert_point", re.compile(rf"^Bổ sung điểm ([a-zđ]) vào sau điểm ([a-zđ]) khoản {_NUM}{_OF_DIEU}")),
    ("insert_clause", re.compile(rf"^Bổ sung khoản {_NUM} vào sau khoản {_NUM}{_OF_DIEU}")),
    ("replace_point", re.compile(rf"^Sửa đổi(?:, bổ sung)? điểm ([a-zđ]) khoản {_NUM}{_OF_DIEU}")),
    ("replace_clause", re.compile(rf"^Sửa đổi(?:, bổ sung)? khoản {_NUM}{_OF_DIEU}")),
    ("replace_article", re.compile(rf"^Sửa đổi(?:, bổ sung)? Điều {_NUM}")),
]
_REPEAL_RE = re.compile(r"^Bãi bỏ (.+)")
_PHRASE_RE = re.compile(r'^(?:Thay thế|Thay) cụm từ ["“](.+?)["”] bằng cụm từ ["“](.+?)["”] (?:tại|ở) (.+)')
_QUOTED_RE = re.compile(r'["“](.*)["”]', re.S)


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


def _outside_quotes(text: str, pos: int) -> bool:
    # Noi dung moi nam trong ngoac kep co the co dong "1. ..." - khong duoc coi la muc huong dan moi.
    before = text[:pos]
    return before.count('"') % 2 == 0 and before.count("“") <= before.count("”")


def _split(text: str, rx: re.Pattern) -> list[str]:
    starts = [m.start() for m in rx.finditer(text) if _outside_quotes(text, m.start())]
    return [text[a:b].strip() for a, b in zip(starts, starts[1:] + [len(text)])]


def _quoted(body: str) -> str | None:
    m = _QUOTED_RE.search(body)
    return m.group(1).strip() if m else None


def _parse_one(chunk: str, ctx_dieu: str | None, base: dict, out: ParseResult) -> None:
    header, _, body = chunk.partition("\n")
    header = re.sub(r"^(?:\d+\.|[a-zđ]\))\s+", "", header).strip()
    mk = lambda **kw: out.patches.append(Patch(**{**base, "so_khoan": None, "diem": None,
                                                  "new_text": "", "after": None, "old_phrase": None, **kw}))
    if m := _PHRASE_RE.match(header):
        for diem, khoan, dieu in _LOC_RE.findall(m.group(3)):
            mk(action="replace_phrase", so_dieu=dieu, so_khoan=khoan or None, diem=diem or None,
               old_phrase=m.group(1), new_text=m.group(2))
        return
    if m := _REPEAL_RE.match(header):
        locs = _LOC_RE.findall(m.group(1))
        if not locs:
            out.unparsed.append(header)
        for diem, khoan, dieu in locs:
            action = "repeal_point" if diem else "repeal_clause" if khoan else "repeal_article"
            mk(action=action, so_dieu=dieu, so_khoan=khoan or None, diem=diem or None)
        return
    for action, rx in _PATTERNS:
        if m := rx.match(header):
            new_text = _quoted(body)
            if new_text is None:
                break
            g = m.groups()
            if action == "insert_article":
                mk(action=action, so_dieu=g[0], after=g[1], new_text=new_text)
            elif action == "insert_point":
                mk(action=action, so_dieu=g[3] or ctx_dieu, so_khoan=g[2], diem=g[0], after=g[1], new_text=new_text)
            elif action == "insert_clause":
                mk(action=action, so_dieu=g[2] or ctx_dieu, so_khoan=g[0], after=g[1], new_text=new_text)
            elif action == "replace_point":
                mk(action=action, so_dieu=g[2] or ctx_dieu, so_khoan=g[1], diem=g[0], new_text=new_text)
            elif action == "replace_clause":
                mk(action=action, so_dieu=g[1] or ctx_dieu, so_khoan=g[0], new_text=new_text)
            else:
                mk(action=action, so_dieu=g[0], new_text=new_text)
            return
    out.unparsed.append(header)


def parse_amendment_article(text: str, *, source_article_id: str, target_doc_id: str, effective: int) -> ParseResult:
    base = {"target_doc_id": target_doc_id, "source_article_id": source_article_id, "effective": effective}
    out = ParseResult()
    for item in _split(text, _ITEM_RE):
        header = item.partition("\n")[0]
        container = _CONTAINER_RE.search(header)
        subs = _split(item.partition("\n")[2], _SUB_RE) if container else []
        if container and subs:
            for sub in subs:
                _parse_one(sub, container.group(1), base, out)
        else:
            _parse_one(item, None, base, out)
    return out
