"""Danh muc nguon van ban (file du lieu, nguoi duyet sua duoc) - spec 004 FR-010."""
import json
from dataclasses import dataclass, field, fields
from pathlib import Path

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
    sua_doi: dict[str, str] = field(default_factory=dict)
    kiem_cho: str | None = None


_KEYS = {f.name for f in fields(ManifestEntry)}


def load_manifest(path: Path = MANIFEST_PATH) -> list[ManifestEntry]:
    rows = json.loads(Path(path).read_text(encoding="utf-8"))
    out = []
    for row in rows:
        unknown = set(row) - _KEYS
        if unknown:
            raise ValueError(f"manifest: khoa khong hop le {sorted(unknown)} tai {row.get('url')}")
        out.append(ManifestEntry(**row))
    return out
