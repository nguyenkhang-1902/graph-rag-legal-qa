"""Tach dieu luat sua doi thanh ban va (spec 004 FR-013). Quy tac/regex, KHONG LLM:
van ban sua doi viet theo mau ky thuat lap phap co dinh; cau khong khop -> unparsed.
Moi dong huong dan trong nguon deu phai co patch hoac nam trong unparsed (khong mat am tham)."""
import re
from dataclasses import dataclass, field

from app.temporal.amendment_phrases import chapter_target_reason, is_phrase_command, parse_phrase_command
from app.temporal.amendment_targets import Target, parse_targets

_VERB = r"(?:Sửa đổi|Bổ sung|Bãi bỏ|Thay|Bỏ)"
_MARK = r"^(?:\d+\.|[a-zđ]\))\s+"
_INSTR_RE = re.compile(rf"{_MARK}{_VERB}")
_TOP_RE = re.compile(r"^(\d+)\.\s+(.*)")
_SUB_RE = re.compile(rf"^[a-zđ]\)\s+(?={_VERB})")
_CONTAINER_RE = re.compile(r"một số|sau đây:?\s*$")
_DIEU_RE = re.compile(r"[Đđ]iều (\d+[a-z]?)")
_KHOAN_CTX_RE = re.compile(r"khoản (\d+[a-z]?)\s+Điều")
_INLINE_RE = re.compile(r'như sau:\s*(?=["“])')  # noi dung trich dan nam cung dong lenh
_SEG_RE = re.compile(r"^(Bãi bỏ|Bỏ|Sửa đổi, bổ sung|Sửa đổi|Bổ sung) (.+)$")
_QUOTED_RE = re.compile(r'["“](.*)', re.S)
_CLOSE_RE = re.compile(r'["”]\s*[.;,]*\s*$')
_LABEL = {"k": r"{v}\.\s", "d": r"{v}\)\s", "a": r"Điều {v}\.", "h": r"Điều {v}\."}
_SIBLING = {"k": r"\d+[a-z]?\.\s", "d": r"[a-zđ]\)\s", "a": r"Điều \S+\.", "h": r"Điều \S+\."}
_REPEAL = {"d": "repeal_point", "k": "repeal_clause", "a": "repeal_article"}
_REPLACE = {"d": "replace_point", "k": "replace_clause", "a": "replace_article", "h": "replace_heading"}
_INSERT = {"d": "insert_point", "k": "insert_clause", "a": "insert_article"}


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
    muc: str = field(default="", compare=False)  # vi tri lenh trong Dieu sua doi: "1" hoac "1.d"


@dataclass
class ParseResult:
    patches: list[Patch] = field(default_factory=list)
    unparsed: list[str] = field(default_factory=list)
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (so muc, tieu de) khong co dich trong ban do


def _norm(line: str) -> str:
    return re.sub(_MARK, "", line).strip()


def _quoted(body: str) -> str | None:
    m = _QUOTED_RE.search(body)
    # thieu ngoac dong trong nguon (Dieu 10, 31 luat 51/2024) -> lay den het muc
    return _CLOSE_RE.sub("", m.group(1).strip()).strip() if m else None


def _unquote(chunk: str) -> str:
    """Moi doan co the co cap ngoac rieng (46/2014: “1. ...” “7. ...)."""
    c = chunk.strip().lstrip('“"').strip()
    if c.count("”") > c.count("“") or c.count('"') % 2:
        c = _CLOSE_RE.sub("", c).strip()
    return c


def _split_body(quoted: str | None, labels: list[tuple], renumbered: bool = False) -> list[str] | None:
    """Chia noi dung trong ngoac kep theo tung dich; khong chia khop dung N dich -> None.
    renumbered: lenh co bai bo cung tieu de -> nguon co the danh lai chu cai diem (46/2014 Dieu 21)."""
    if quoted is None:
        return None
    if len(labels) == 1:
        return None if _has_extra(quoted.split("\n"), labels[0][0]) else [quoted]
    for strict in (True, False) if renumbered else (True,):
        chunks: list[list[str]] = []
        for line in quoted.split("\n"):
            if len(chunks) < len(labels):
                kind, val = labels[len(chunks)]
                # chu diem chi duoc noi long khi khong the nam trong than mot khoan/Dieu dung truoc
                loose = not strict and kind == "d" and (not chunks or labels[len(chunks) - 1][0] == "d")
                v = "[a-zđ]" if loose else re.escape(val)
                if re.match("^" + _LABEL[kind].format(v=v), line.lstrip('“"')):
                    chunks.append([])
            if chunks:
                chunks[-1].append(line)
            elif line.strip():
                break  # noi dung truoc dich dau tien -> khong chia duoc
        if len(chunks) == len(labels) and not _has_extra(chunks[-1], labels[-1][0]):
            return [_unquote("\n".join(c)) for c in chunks]
    return None


def _has_extra(chunk: list[str], kind: str) -> bool:
    """Them mot dich cung cap sau dich cuoi (vd '5.' sau khoan 4) -> nguon co nhieu dich hon tieu de."""
    return any(re.match(_SIBLING[kind], line.lstrip('“"')) for line in chunk[1:])


def _segment(verb: str, text: str, dieu: str | None, khoan: str | None) -> list[tuple] | None:
    """Mot ve cua tieu de ghep bang ';' -> [(action, dich, after)]."""
    if verb != "Bổ sung":
        targets = parse_targets(text, dieu, khoan)
        table = _REPEAL if verb in ("Bãi bỏ", "Bỏ") else _REPLACE
        return targets and [(table.get(t.kind), t, None) for t in targets]
    tgt, _, after = text.partition(" vào sau ")
    if after:
        anchor = parse_targets(after, dieu)
        if not anchor or len(anchor) != 1:
            return None
        a = anchor[0]
        targets = parse_targets(tgt, a.dieu, a.khoan)
        if not targets or any(t.kind != a.kind for t in targets):
            return None
        first = a.leaf
    else:
        targets, first = parse_targets(tgt, dieu, khoan), None
        if not targets:
            return None
    afters = [first] + [t.leaf for t in targets[:-1]]
    return [(_INSERT.get(t.kind), t, af) for t, af in zip(targets, afters)]


def _patches_for(h: str, body: str, ctx: str | None, khoan: str | None) -> list[dict] | None:
    if is_phrase_command(h):
        return parse_phrase_command(h, ctx, khoan)
    segs = []
    for seg in (s.strip() for s in h.split(";")):
        m = _SEG_RE.match(seg[:1].upper() + seg[1:])
        if not m:
            return None
        segs.append((m.group(1), m.group(2)))
    ctxs, nxt = [], ctx  # ve khong neu Dieu lay Dieu cua ve sau ("khoan 1; bo sung khoan 7 Dieu 2")
    for _, text in reversed(segs):
        nxt = (_DIEU_RE.findall(text) or [nxt])[-1]
        ctxs.insert(0, nxt)
    ops: list[tuple[str, Target, str | None]] = []
    for (verb, text), d in zip(segs, ctxs):
        got = _segment(verb, text, d, khoan)
        if not got or any(action is None for action, _, _ in got):
            return None
        ops += got
    repeals = [action.startswith("repeal") for action, _, _ in ops]
    labels = [(t.kind, t.leaf) for (_, t, _), rep in zip(ops, repeals) if not rep]
    texts = iter((_split_body(_quoted(body), labels, any(repeals)) or []) if labels else [])
    out = []
    for (action, t, after), rep in zip(ops, repeals):
        txt = "" if rep else next(texts, None)
        if txt is None:
            return None  # rao dem dich: thieu noi dung cho mot dich -> ca tieu de vao unparsed
        if action == "replace_heading":
            txt = re.sub(r"^Điều\s+\S+?\.\s*", "", txt)
        out.append(dict(action=action, so_dieu=t.dieu, so_khoan=t.khoan, diem=t.diem, after=after, new_text=txt))
    return out


def _parse_one(header: str, body: str, ctx: str | None, base: dict, out: ParseResult,
               khoan: str | None = None) -> None:
    head = header.strip()
    if m := _INLINE_RE.search(head):
        head, body = head[:m.end()].rstrip(), head[m.end():] + "\n" + body
    h = head.removesuffix(":").removesuffix(" như sau").strip(" .;")
    if reason := chapter_target_reason(h):
        out.unparsed.append(f"{header} [{reason}]")
        return
    found = _patches_for(h, body, ctx, khoan)
    if not found:
        out.unparsed.append(header)
        return
    for kw in found:
        out.patches.append(Patch(**{**base, "so_khoan": None, "diem": None, "new_text": "",
                                    "after": None, "old_phrase": None, **kw}))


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


def _unquoted_verb_lines(lines: list[str]) -> list[int]:
    """Dong dau bang dong tu o ngoai ngoac kep dang mo (ngoac cong va thang, nhu _unquote)."""
    out, depth = [], 0
    for i, l in enumerate(lines):
        if i and depth == 0 and re.match(_VERB, l):
            out.append(i)
        depth = max(0, depth + l.count("“") - l.count("”"))
        if l.count('"') % 2:
            depth = 0 if depth else 1
    return out


def parse_amendment_article(text: str, *, source_article_id: str, target_doc_id: str, effective: int,
                            target_by_item: dict[str, str | dict[str, str]] | None = None,
                            effective_by_item: dict[str, int] | None = None) -> ParseResult:
    """target_by_item: Dieu sua nhieu van ban - so muc cap 1 -> doc_id dich; muc khong co -> skipped.
    Gia tri la dict {chu diem -> doc_id} khi cac diem cua muc nham nhieu van ban (84/2025 Dieu 62 khoan 1).
    effective_by_item: so muc cap 1 -> ngay hieu luc rieng (uu tien hon `effective`)."""
    base = {"target_doc_id": target_doc_id, "source_article_id": source_article_id, "effective": effective}
    out = ParseResult()
    lines = text.split("\n")
    handled: set[int] = set()
    tops = _starts_top(lines)
    if not tops and target_by_item is None:  # Dieu co lenh khong danh so, moi dong dong dau la mot muc (73/2025 Dieu 40)
        tops = _unquoted_verb_lines(lines)
    for a, b in zip(tops, tops[1:] + [len(lines)]):
        handled.add(a)
        m_top = _TOP_RE.match(lines[a])
        item_base = {**base, "muc": m_top.group(1) if m_top else ""}
        if effective_by_item and m_top and m_top.group(1) in effective_by_item:
            item_base = {**base, "effective": effective_by_item[m_top.group(1)]}
        if target_by_item is not None:
            n = m_top.group(1)
            if n not in target_by_item:
                out.skipped.append((n, _norm(lines[a])))
                handled.update(range(a, b))
                continue
            if isinstance(target_by_item[n], str):
                item_base = {**item_base, "target_doc_id": target_by_item[n]}
        subs = [i for i in range(a + 1, b) if _SUB_RE.match(lines[i])]
        if subs and _CONTAINER_RE.search(lines[a]):
            ctx = (_DIEU_RE.search(lines[a]) or [None, None])[1]
            khoan = (_KHOAN_CTX_RE.search(lines[a]) or [None, None])[1]
            for s, e in zip(subs, subs[1:] + [b]):
                handled.add(s)
                sub_base = {**item_base, "muc": f"{item_base['muc']}.{lines[s][0]}"}
                if target_by_item is not None and isinstance(by_point := target_by_item[m_top.group(1)], dict):
                    if lines[s][0] not in by_point:
                        out.skipped.append((f"{m_top.group(1)}.{lines[s][0]}", _norm(lines[s])))
                        continue
                    sub_base = {**sub_base, "target_doc_id": by_point[lines[s][0]]}
                _parse_one(_norm(lines[s]), "\n".join(lines[s + 1:e]), ctx, sub_base, out, khoan)
        elif target_by_item is not None and isinstance(target_by_item[m_top.group(1)], dict):
            out.unparsed.append(f"{_norm(lines[a])} [muc khai bao dich theo diem nhung khong co diem de chon]")
        else:
            _parse_one(_norm(lines[a]), "\n".join(lines[a + 1:b]), None, item_base, out)
    for i, line in enumerate(lines):
        if i not in handled and _INSTR_RE.match(line):
            out.unparsed.append(_norm(line))
    if not (out.patches or out.unparsed or out.skipped) and any(l.strip() for l in lines[1:]):
        out.unparsed.append(f"{lines[0].strip()} [khong nhan dien duoc lenh sua doi nao trong Dieu]")  # FR-015
    return out
