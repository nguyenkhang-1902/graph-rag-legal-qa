"""Dung phien ban Dieu (spec 004) tu raw corpus + manifest. Khong dung Neo4j/Chroma/mang."""
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

from app.extraction.doc_identity import build_doc_identity
from app.extraction.vbpl_parser import parse_vbpl_content
from app.ingest import _all_articles
from app.temporal.amendments import parse_amendment_article
from app.temporal.dates import OPEN_END, to_int
from app.temporal.manifest import ManifestEntry
from app.temporal.raw_overrides import read_raw_text
from app.temporal.validate import validate_versions
from app.temporal.versions import DocSpan, build_versions, snapshot_from_article
from scripts.fetch_bhxh_corpus import _slug_from_url, so_hieu_from_slug

_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_AMENDING_HEAD = re.compile(r"^(Sửa đổi, bổ sung|Bãi bỏ)")


@dataclass
class BuildResult:
    versions: list = field(default_factory=list)
    spans: dict = field(default_factory=dict)
    doc_meta: dict = field(default_factory=dict)
    amending_article_ids: list = field(default_factory=list)
    unparsed: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    suspect_amending: list = field(default_factory=list)
    skipped_targets: list = field(default_factory=list)  # muc cua Dieu sua nhieu van ban ma dich ngoai kho


def _to_int(value, doc_id, errors):
    if not value:
        return None
    if not _ISO.match(value):
        errors.append(f"{doc_id}: ngay khong hop le {value}")
        return None
    return to_int(value)


def _in_scope(target: dict, spans: dict) -> dict:
    """Giu muc (hoac diem trong muc) co van ban dich nam trong kho."""
    out = {}
    for n, t in target.items():
        if isinstance(t, dict):
            if kept := {k: v for k, v in t.items() if v in spans}:
                out[n] = kept
        elif t in spans:
            out[n] = t
    return out


def _read_doc(raw_dir: Path, entry: ManifestEntry, errors):
    slug = _slug_from_url(entry.url)
    txt, tt = raw_dir / f"{slug}.txt", raw_dir / f"{slug}.tt.txt"
    if not txt.exists():
        errors.append(f"{slug}: thieu file raw")
        return None
    return parse_vbpl_content(
        read_raw_text(txt),
        tt.read_text(encoding="utf-8") if tt.exists() else "",
        so_hieu_hint=so_hieu_from_slug(slug),
    )


_REPEAL_OF = {"replace_clause": "repeal_clause", "insert_clause": "repeal_clause",
              "replace_point": "repeal_point", "insert_point": "repeal_point",
              "replace_article": "repeal_article", "insert_article": "repeal_article"}


def _repeal_amendments(hits: list, patches: list, res: BuildResult) -> dict:
    """Lenh bai bo nham vao mot Dieu sua doi (53/2026 bai bo diem d khoan 1 Dieu 139 Luat 41/2024): phan van
    ban ma muc do da dua vao het hieu luc tu ngay bai bo, KHONG khoi phuc ban cu (cach hieu C, chot 2026-12-16).
    Muc chua lenh khong the dao nguoc (sua cum tu...) -> giu ghi vao skipped_targets nhu truoc.
    Tra ve {id(lenh goc) -> lenh bai bo}."""
    out = {}
    for h in hits:
        aid = f"{h.target_doc_id}_dieu-{h.so_dieu}"
        prefix = {"repeal_article": "", "repeal_clause": h.so_khoan,
                  "repeal_point": f"{h.so_khoan}.{h.diem}"}.get(h.action)
        src = [] if prefix is None else [
            p for p in patches if p.source_article_id == aid
            and (prefix == "" or p.muc == prefix or p.muc.startswith(prefix + "."))]
        if not src or any(p.action not in _REPEAL_OF for p in src):
            res.skipped_targets.append({
                "source_article_id": h.source_article_id, "item": None, "target": aid,
                "header": f"{h.action} khoan {h.so_khoan} diem {h.diem}", "reason": "dich la Dieu sua doi"})
            continue
        for p in src:  # nhieu lenh bai bo cung trung mot lenh goc -> chi giu ngay som nhat
            if id(p) not in out or h.effective < out[id(p)].effective:
                out[id(p)] = replace(p, action=_REPEAL_OF[p.action], new_text="", after=None, old_phrase=None,
                                     source_article_id=h.source_article_id, effective=h.effective, muc=h.muc)
    return out


def build_all_versions(raw_dir: Path, manifest: list[ManifestEntry]) -> BuildResult:
    res = BuildResult()
    docs = []  # (entry, doc, doc_id, tu)
    for entry in (e for e in manifest if e.vai_tro == "goc"):
        doc = _read_doc(raw_dir, entry, res.errors)
        if doc is None:
            continue
        doc_id = doc.parsed.doc_id
        tu = _to_int(entry.ngay_hieu_luc or doc.ngay_hieu_luc, doc_id, res.errors)
        if tu is None:
            if not entry.ngay_hieu_luc and not doc.ngay_hieu_luc:
                res.errors.append(f"{doc_id}: thieu ngay hieu luc")
            continue
        res.spans[doc_id] = DocSpan(doc_id, tu, OPEN_END)
        so_hieu = build_doc_identity(doc.so, doc.nam, doc.ma_hieu).so_hieu or doc_id
        res.doc_meta[doc_id] = {"so_hieu": so_hieu, "thay_cho": "", "thay_boi": ""}
        docs.append((entry, doc, doc_id, tu))

    for entry, doc, doc_id, tu in docs:
        if entry.thay_the_boi:
            repl = res.spans.get(entry.thay_the_boi)
            if repl is None:
                res.errors.append(f"{doc_id}: van ban thay the khong co trong danh muc {entry.thay_the_boi}")
                continue
            den = repl.tu
            res.doc_meta[entry.thay_the_boi]["thay_cho"] = doc_id
            res.doc_meta[doc_id]["thay_boi"] = res.doc_meta[entry.thay_the_boi]["so_hieu"]
        else:
            den = _to_int(entry.ngay_het_hieu_luc or doc.ngay_het_hieu_luc, doc_id, res.errors) or OPEN_END
        res.spans[doc_id] = DocSpan(doc_id, tu, den)

    snapshots, patches, article_start = {}, [], {}
    for entry, doc, doc_id, tu in docs:
        for so_dieu, d in entry.ngay_hieu_luc_dieu.items():
            if (v := _to_int(d, doc_id, res.errors)) is not None:
                article_start[f"{doc_id}_dieu-{so_dieu}"] = v
        for article in _all_articles(doc.parsed):
            so_dieu = str(article.so_dieu)
            if so_dieu in entry.sua_doi:
                eff = _to_int(entry.ngay_hieu_luc_dieu.get(so_dieu), doc_id, []) or tu
                target = entry.sua_doi[so_dieu]
                by_item = _in_scope(target, res.spans) if isinstance(target, dict) else None
                eff_items = {k: v for k, d in entry.ngay_hieu_luc_khoan.get(so_dieu, {}).items()
                             if (v := _to_int(d, doc_id, res.errors)) is not None}
                parsed = parse_amendment_article(
                    article.full_text, source_article_id=article.article_id,
                    target_doc_id="" if by_item is not None else target, effective=eff, target_by_item=by_item,
                    effective_by_item=eff_items)
                patches += parsed.patches
                for item, header in parsed.skipped:
                    t = target.get(item) if "." not in item else None
                    res.skipped_targets.append({
                        "source_article_id": article.article_id, "item": item, "target": t, "header": header,
                        "reason": "dich khong co trong kho" if t else
                        ("diem khong khai bao dich" if "." in item else "muc khong khai bao dich")})
                res.unparsed += [{"source_article_id": article.article_id, "text": t} for t in parsed.unparsed]
                res.amending_article_ids.append(article.article_id)
                continue
            if _AMENDING_HEAD.match(article.full_text.split("\n", 1)[0].strip()):
                res.suspect_amending.append(article.article_id)
            if entry.chi_nap_dieu_sua_doi:
                continue
            snapshots[article.article_id] = snapshot_from_article(article, doc_id)

    amending = set(res.amending_article_ids)
    hits = [p for p in patches if f"{p.target_doc_id}_dieu-{p.so_dieu}" in amending]
    hit_ids = {id(p) for p in hits}
    repeals = _repeal_amendments(hits, patches, res)
    # bai bo truoc/cung ngay lenh goc co hieu luc -> lenh goc khong bao gio ap dung
    by_id = {id(p): p for p in patches}
    void = {i for i, r in repeals.items() if r.effective <= by_id[i].effective}
    patches = [p for p in patches if id(p) not in hit_ids | void] + [r for i, r in repeals.items() if i not in void]
    res.versions, errs = build_versions(snapshots, res.spans, patches, article_start)
    res.errors += errs + validate_versions(res.versions, res.spans)
    return res
