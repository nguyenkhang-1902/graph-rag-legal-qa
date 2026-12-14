"""Ghep phien ban Dieu tu ban va (spec 004 FR-014). Moi moc ngay hieu luc cua ban va
-> dong phien ban dang mo, mo phien ban moi. Khong xoa noi dung cu (FR-005)."""
import re
from dataclasses import dataclass, field, replace
from itertools import groupby

from app.temporal.amendments import Patch
from app.temporal.dates import OPEN_END

_VBPL_NOISE = "Điều khoản được sửa đổi, bổ sung"
_NUM_PREFIX = re.compile(r"^\s*\d+[a-z]?\.\s*")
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


def _clean(text: str) -> str:
    return "\n".join(l for l in text.replace(_VBPL_NOISE, "").splitlines() if l.strip()).strip()


def snapshot_from_article(article, doc_id: str) -> ArticleSnapshot:
    heading = article.full_text.split("\n", 1)[0].strip()
    clauses = {str(c.so_khoan): _clean(c.noi_dung) for c in article.clauses}
    intro = "" if clauses else _clean(article.full_text.split("\n", 1)[1] if "\n" in article.full_text else "")
    return ArticleSnapshot(article.article_id, doc_id, str(article.so_dieu), heading, clauses, intro)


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


def _insert_after(d: dict[str, str], after: str | None, key: str, value: str) -> dict[str, str]:
    items = list(d.items())
    idx = next((i + 1 for i, (k, _) in enumerate(items) if k == after), len(items))
    return dict(items[:idx] + [(key, value)] + items[idx:])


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
            if k in c:
                c[k] = c[k].replace(p.old_phrase, p.new_text)
        if not p.so_khoan:
            snap = replace(snap, heading=snap.heading.replace(p.old_phrase, p.new_text),
                           intro=snap.intro.replace(p.old_phrase, p.new_text))
    return replace(snap, clauses=c)


def _version(aid: str, doc_id: str, snap: ArticleSnapshot, tu: int, den: int, src: str | None) -> Version:
    return Version(f"{aid}@{tu}", aid, doc_id, snap.so_dieu, tu, den, "sua_doi" if src else "goc",
                   snap.render(), src.split("_dieu-")[0] if src else "", src or "")


def build_versions(snapshots, spans, patches, article_start=None):
    article_start = article_start or {}
    by_id = {s.article_id: s for s in snapshots.values()}
    key = lambda p: f"{p.target_doc_id}_dieu-{p.so_dieu}"
    errors = [f"ban va tro toi Dieu khong ton tai: {key(p)} ({p.source_article_id})"
              for p in patches if p.action != "insert_article" and key(p) not in by_id]
    plist: dict[str, list[Patch]] = {}
    for p in sorted(patches, key=lambda p: (key(p), p.effective)):
        plist.setdefault(key(p), []).append(p)
    inserted = {aid for aid, ps in plist.items() if aid not in by_id and ps[0].action == "insert_article"}

    versions: list[Version] = []
    for aid in sorted(set(by_id) | inserted):
        doc_id = aid.split("_dieu-")[0]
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
            if eff > tu:
                versions.append(_version(aid, doc_id, cur, tu, eff, src))
            for p in group:
                cur = apply_patch(cur, p) if cur is not None else None
            tu, src = eff, group[0].source_article_id
        if cur is not None and tu < span.den:
            versions.append(_version(aid, doc_id, cur, tu, span.den, src))
    return versions, errors
