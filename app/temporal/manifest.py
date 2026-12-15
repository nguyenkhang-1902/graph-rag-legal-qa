"""Danh muc nguon van ban (file du lieu, nguoi duyet sua duoc) - spec 004 FR-010."""
import json
from dataclasses import dataclass, field, fields
from pathlib import Path

from app.extraction.doc_identity import build_doc_identity, so_hieu_from_slug

MANIFEST_PATH = Path("data/corpus_manifest.json")


@dataclass(frozen=True)
class ManifestEntry:
    url: str
    che_do: list[str]
    vai_tro: str = "goc"
    thay_the_boi: str | None = None
    ngay_hieu_luc: str | None = None
    ngay_het_hieu_luc: str | None = None
    ngay_hieu_luc_dieu: dict[str, str] = field(default_factory=dict)
    # so Dieu sua doi -> {so muc cap 1 (khoan) cua Dieu do -> ngay hieu luc rieng}; uu tien: khoan > Dieu > ca van ban
    ngay_hieu_luc_khoan: dict[str, dict[str, str]] = field(default_factory=dict)
    # so Dieu sua doi -> doc_id dich, hoac {so muc cap 1: doc_id} khi Dieu sua nhieu van ban,
    # hoac {so muc cap 1: {chu diem: doc_id}} khi cac diem cua mot muc nham nhieu van ban
    sua_doi: dict[str, str | dict[str, str | dict[str, str]]] = field(default_factory=dict)
    kiem_cho: str | None = None
    chi_nap_dieu_sua_doi: bool = False  # luat ngoai linh vuc: chi nap cac Dieu sua doi, bo toan van con lai
    bai_bo_giao_chinh_phu: bool = False  # van ban bai bo Dieu va giao Chinh phu quy dinh (FR-037)


_KEYS = {f.name for f in fields(ManifestEntry)}


def load_manifest(path: Path = MANIFEST_PATH) -> list[ManifestEntry]:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for row in rows:
        unknown = set(row) - _KEYS
        if unknown:
            raise ValueError(f"manifest: khoa khong hop le {sorted(unknown)} tai {row.get('url')}")
        for target in row.get("sua_doi", {}).values():
            leaf = lambda v: isinstance(v, str) or (isinstance(v, dict) and all(isinstance(x, str) for x in v.values()))
            if not leaf(target) and not (isinstance(target, dict) and all(leaf(v) for v in target.values())):
                raise ValueError(f"manifest: sua_doi phai la doc_id, {{so muc: doc_id}} hoac "
                                 f"{{so muc: {{chu diem: doc_id}}}} tai {row.get('url')}")
        out.append(ManifestEntry(**row))
    return out


def repeal_to_gov_ids(entries: list[ManifestEntry] | None = None) -> frozenset[str]:
    """doc_id cac van ban bai bo Dieu va giao Chinh phu quy dinh (FR-037); doc_id suy tu slug URL."""
    return _flagged_ids("bai_bo_giao_chinh_phu", entries)


def chi_nap_dieu_sua_doi_ids(entries: list[ManifestEntry] | None = None) -> frozenset[str]:
    """doc_id cac luat ngoai linh vuc chi nap Dieu sua doi (khong co phien ban toan van)."""
    return _flagged_ids("chi_nap_dieu_sua_doi", entries)


def _flagged_ids(flag: str, entries: list[ManifestEntry] | None) -> frozenset[str]:
    out = set()
    for e in load_manifest() if entries is None else entries:
        if getattr(e, flag):
            parts = so_hieu_from_slug(e.url)
            if parts is None:
                raise ValueError(f"manifest: khong rut duoc so hieu tu URL {e.url}")
            out.add(build_doc_identity(*parts).doc_id)
    return frozenset(out)
