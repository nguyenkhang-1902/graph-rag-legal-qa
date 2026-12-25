"""Ghep phien ban Dieu tu ban va (spec 004 FR-014). Moi moc ngay hieu luc cua ban va
-> dong phien ban dang mo, mo phien ban moi. Khong xoa noi dung cu (FR-005)."""
import re
from dataclasses import dataclass, field, replace
from itertools import groupby

from app.temporal.amendments import Patch
from app.temporal.dates import OPEN_END

_VBPL_NOISE = "Điều khoản được"
_NUM_PREFIX = re.compile(r"^\s*\d+[a-z]?\.\s*")
_CLAUSE_LINE = re.compile(r"^(\d+[a-z]?)\.\s")
_ARTICLE_HEAD = re.compile(r"^\s*Điều\s+\d+[a-z]?\.\s*(.*)$")


@dataclass
class ArticleSnapshot:
    article_id: str
    doc_id: str
    so_dieu: str
    heading: str
    clauses: dict[str, str] = field(default_factory=dict)
    intro: str = ""

    def render(self) -> str:
        lines = [f"Điều {self.so_dieu}. {self.heading}".rstrip()]
        if self.intro:
            lines.append(self.intro)
        lines += [f"{k}. {v}" for k, v in self.clauses.items()]
        return "\n".join(lines)


@dataclass(frozen=True)
class DocSpan:
    doc_id: str
    tu: int
    den: int


@dataclass(frozen=True)
class Version:
    version_id: str
    article_id: str
    doc_id: str
    so_dieu: str
    tu: int
    den: int
    nguon: str
    text: str
    sua_doi_boi: str = ""
    sua_doi_tu_dieu: str = ""
    dong_boi: str = ""  # doc_id van ban bai bo Dieu (dong phien ban ma khong co ban ke tiep)


def _clean(text: str) -> str:
    return "\n".join(l for l in text.splitlines() if l.strip() and not l.strip().startswith(_VBPL_NOISE)).strip()


def snapshot_from_article(article, doc_id: str) -> ArticleSnapshot:
    head, _, body = article.full_text.partition("\n")
    heading, body = head.strip(), _clean(body)
    if article.clauses:
        clauses = {str(c.so_khoan): _clean(c.noi_dung) for c in article.clauses}
        return ArticleSnapshot(article.article_id, doc_id, str(article.so_dieu), heading, clauses)
    intro, clauses, key = [], {}, None
    for line in body.splitlines():
        m = _CLAUSE_LINE.match(line)
        if m:
            key = m.group(1)
            clauses[key] = line[m.end():]
        elif key:
            clauses[key] += "\n" + line
        else:
            intro.append(line)
    return ArticleSnapshot(article.article_id, doc_id, str(article.so_dieu), heading, clauses, "\n".join(intro))


def _replace_point(text: str, diem: str, new: str | None) -> str:
    lines, out, skip = text.split("\n"), [], False
    for line in lines:
        if re.match(rf"^{diem}\)\s", line):
            skip = True
            if new is not None:
                out.append(new)
            continue
        if skip and re.match(r"^[a-zđ]\)\s", line):
            skip = False
        if not skip:
            out.append(line)
    return "\n".join(out)


def _point_block(text: str, diem: str) -> tuple[list[str], int, int]:
    """Dong cua mot diem trong khoan: [start, end) (cung quy tac voi _replace_point)."""
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if re.match(rf"^{diem}\)\s", l)), len(lines))
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^[a-zđ]\)\s", lines[i])), len(lines))
    return lines, start, end


def _insert_after(d: dict[str, str], after: str | None, key: str, value: str) -> dict[str, str]:
    items = list(d.items())
    idx = next((i + 1 for i, (k, _) in enumerate(items) if k == after), len(items))
    return dict(items[:idx] + [(key, value)] + items[idx:])


def _phrase_pattern(p: Patch) -> str:
    cap = lambda x: x[:1].upper() + x[1:]
    return "|".join(map(re.escape, {p.old_phrase, cap(p.old_phrase)}))


def _sub_phrase(text: str, p: Patch) -> str:
    """Cum tu trong lenh viet thuong; nguon viet hoa khi dung dau cau (25/2008 Dieu 29 khoan 3).
    Bai bo (new_text rong): don khoang trang thua de khong de lai '  ' o cho cum tu bi xoa."""
    cap = lambda x: x[:1].upper() + x[1:]
    out = re.sub(_phrase_pattern(p), lambda m: p.new_text if m.group() == p.old_phrase else cap(p.new_text), text)
    return out if p.new_text else re.sub(r"[ \t]+$", "", re.sub(r"(?<=\S)[ \t]{2,}", " ", out), flags=re.M)


def _phrase_missing(snap: ArticleSnapshot, p: Patch) -> bool:
    """FR-015: cum tu can thay/bai bo phai co o dich, khong duoc im lang bo qua."""
    if p.action not in ("replace_phrase", "replace_phrase_heading"):
        return False
    if p.action == "replace_phrase_heading":
        haystack = [snap.heading]
    elif p.so_khoan and p.diem:
        lines, a, b = _point_block(snap.clauses.get(p.so_khoan, ""), p.diem)
        haystack = ["\n".join(lines[a:b])]
    elif p.so_khoan:
        haystack = [snap.clauses.get(p.so_khoan, "")]
    else:
        haystack = [snap.heading, snap.intro, *snap.clauses.values()]
    return not any(re.search(_phrase_pattern(p), t) for t in haystack)


def apply_patch(snap: ArticleSnapshot, p: Patch) -> ArticleSnapshot | None:
    c = dict(snap.clauses)
    if p.action == "repeal_article":
        return None
    if p.action == "replace_article":
        new = ArticleSnapshot(snap.article_id, snap.doc_id, snap.so_dieu, snap.heading)
        head, _, body = p.new_text.partition("\n")
        m = _ARTICLE_HEAD.match(head)
        new.heading = m.group(1) if m else snap.heading
        parts = re.split(r"\n(?=\d+[a-z]?\.\s)", "\n" + body)
        for part in filter(None, (x.strip() for x in parts)):
            k = re.match(r"(\d+[a-z]?)\.", part)
            if k:
                new.clauses[k.group(1)] = _NUM_PREFIX.sub("", part, count=1)
            else:
                new.intro = part
        return new
    if p.action == "replace_clause":
        c[p.so_khoan] = _NUM_PREFIX.sub("", p.new_text, count=1)
    elif p.action == "insert_clause":
        c = _insert_after(c, p.after, p.so_khoan, _NUM_PREFIX.sub("", p.new_text, count=1))
    elif p.action == "repeal_clause":
        c.pop(p.so_khoan, None)
    elif p.action in ("replace_point", "repeal_point"):
        c[p.so_khoan] = _replace_point(c.get(p.so_khoan, ""), p.diem, p.new_text if p.action == "replace_point" else None)
    elif p.action == "insert_point":
        body = c.get(p.so_khoan, "")
        lines = body.split("\n")
        idx = max((i for i, l in enumerate(lines) if l.startswith(f"{p.after})")), default=len(lines) - 1)
        lines.insert(idx + 1, p.new_text)
        c[p.so_khoan] = "\n".join(lines)
    elif p.action == "replace_phrase":
        keys = [p.so_khoan] if p.so_khoan else list(c)
        for k in keys:
            if k in c and p.diem:
                lines, a, b = _point_block(c[k], p.diem)
                c[k] = "\n".join(lines[:a] + _sub_phrase("\n".join(lines[a:b]), p).split("\n") + lines[b:])
            elif k in c:
                c[k] = _sub_phrase(c[k], p)
        if not p.so_khoan:
            snap = replace(snap, heading=_sub_phrase(snap.heading, p), intro=_sub_phrase(snap.intro, p))
    elif p.action == "replace_phrase_heading":
        snap = replace(snap, heading=_sub_phrase(snap.heading, p))
    elif p.action == "replace_heading":
        snap = replace(snap, heading=p.new_text)
    return replace(snap, clauses=c)


def _version(aid: str, doc_id: str, snap: ArticleSnapshot, tu: int, den: int, src: str | None,
             closer: str = "") -> Version:
    return Version(f"{aid}@{tu}", aid, doc_id, snap.so_dieu, tu, den, "sua_doi" if src else "goc",
                   snap.render(), src.split("_dieu-")[0] if src else "", src or "", closer)


def _target_missing(cur: ArticleSnapshot, p: Patch) -> str | None:
    need = {"replace_clause", "repeal_clause", "replace_point", "repeal_point", "insert_point"}
    if p.action in need and p.so_khoan not in cur.clauses:
        return p.so_khoan
    if p.action == "insert_clause" and p.after and p.after not in cur.clauses:
        return p.after
    return None


def build_versions(snapshots, spans, patches, article_start=None):
    article_start = article_start or {}
    by_id = {s.article_id: s for s in snapshots.values()}
    key = lambda p: f"{p.target_doc_id}_dieu-{p.so_dieu}"
    plist: dict[str, list[Patch]] = {}
    for p in sorted(patches, key=lambda p: (key(p), p.effective)):
        plist.setdefault(key(p), []).append(p)
    inserted = {aid for aid, ps in plist.items() if aid not in by_id and ps[0].action == "insert_article"}
    errors = [f"ban va tro toi Dieu khong ton tai: {key(p)} ({p.source_article_id})"
              for p in patches if p.action != "insert_article" and key(p) not in by_id.keys() | inserted]

    versions: list[Version] = []
    for aid in sorted(set(by_id) | inserted):
        doc_id = aid.split("_dieu-")[0]
        if doc_id not in spans:
            if (msg := f"thieu DocSpan cho van ban: {doc_id}") not in errors:
                errors.append(msg)
            continue
        span = spans[doc_id]
        ps = plist.get(aid, [])
        if aid in by_id:
            cur, tu, src = by_id[aid], article_start.get(aid, span.tu), None
        else:
            first, ps = ps[0], ps[1:]
            cur = apply_patch(ArticleSnapshot(aid, doc_id, first.so_dieu, ""), replace(first, action="replace_article"))
            tu, src = first.effective, first.source_article_id
        for eff, group in groupby(ps, key=lambda p: p.effective):
            group = list(group)
            if cur is None or eff >= span.den:
                break
            before, nxt, applied = cur.render(), cur, False
            for p in group:
                if nxt is None:
                    break
                if (k := _target_missing(nxt, p)) is not None:
                    errors.append(f"ban va tro toi khoan khong ton tai: {aid} khoan {k} ({p.source_article_id})")
                    continue
                if p.action in ("replace_point", "repeal_point") and not re.search(
                        rf"^{p.diem}\)\s", nxt.clauses[p.so_khoan], re.M):
                    errors.append(f"ban va tro toi diem khong ton tai: {aid} khoan {p.so_khoan} diem {p.diem}"
                                  f" ({p.source_article_id})")
                    continue
                if p.action == "insert_point" and re.search(rf"^{p.diem}\)\s", nxt.clauses[p.so_khoan], re.M):
                    errors.append(f"ban va bo sung diem da ton tai: {aid} khoan {p.so_khoan} diem {p.diem}"
                                  f" ({p.source_article_id})")
                    continue
                if p.action == "insert_clause" and p.so_khoan in nxt.clauses:
                    errors.append(f"ban va bo sung khoan da ton tai: {aid} khoan {p.so_khoan} ({p.source_article_id})")
                    continue
                if _phrase_missing(nxt, p):
                    errors.append(f"ban va cum tu khong tim thay: {aid} khoan {p.so_khoan} '{p.old_phrase}'"
                                  f" ({p.source_article_id})")
                    continue
                nxt, applied = apply_patch(nxt, p), True
            if nxt is not None and nxt.render() == before:
                if applied:
                    errors.append(f"ban va khong thay doi noi dung: {aid} ({group[0].source_article_id})")
                continue
            if eff > tu:
                closer = group[0].source_article_id.split("_dieu-")[0] if nxt is None else ""
                versions.append(_version(aid, doc_id, cur, tu, eff, src, closer))
            cur, tu, src = nxt, eff, group[0].source_article_id
        if cur is not None and tu < span.den:
            versions.append(_version(aid, doc_id, cur, tu, span.den, src))
    return versions, errors
