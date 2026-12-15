"""Ghi de co kiem soat len raw text vbpl bi loi nguon (cut/mat chu). data/raw bi gitignore nen ban va nam o data/raw_overrides/<slug>.json."""
import json
from pathlib import Path

OVERRIDE_DIR = Path(__file__).resolve().parents[2] / "data" / "raw_overrides"


def apply_overrides(text: str, rules: list[dict], label: str = "") -> str:
    for rule in rules:
        found = text.count(rule["tim"])
        if found != 1:
            raise ValueError(f"{label}: override khop {found} lan (can dung 1): {rule['tim'][:60]!r}")
        text = text.replace(rule["tim"], rule["thay"])
    return text


def read_raw_text(txt_path: Path, override_dir: Path | None = None) -> str:
    text = txt_path.read_text(encoding="utf-8")
    rule_file = (override_dir or OVERRIDE_DIR) / f"{txt_path.stem}.json"
    if not rule_file.exists():
        return text
    return apply_overrides(text, json.loads(rule_file.read_text(encoding="utf-8")), txt_path.stem)
