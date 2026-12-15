"""Quet raw vbpl tim khoan/diem bi cut (loi nguon) va Dieu co tieu de dinh cau dan. Chi bao cao, khong sua.

    python -m scripts.scan_truncated_clauses [thu_muc_raw]
"""
import re
import sys
from pathlib import Path

from app.temporal.raw_overrides import read_raw_text

_CLAUSE_START = re.compile(r"^(\d+[a-z]?\.|[a-zđ]\))\s")
_NEW_BLOCK = re.compile(r"^(\d+[a-z]?\.|[a-zđ]\))\s|^Đi[êề]u\s+\d|^(Chương|Mục)\s")
_OPEN_ENDING = re.compile(r"(,|[a-zà-ỹ0-9])$")
_ARTICLE_HEAD = re.compile(r"^Đi[êề]u\s+\d+[a-z]?\.\s+(.+)$")


def find_suspect_lines(text: str) -> list[tuple[int, str, str]]:
    """(so dong, loai, dong): 'cut' = khoan/diem ket thuc bang dau phay/chu ma dong ke la khoan/diem/Dieu moi;
    'tieu_de_dinh_cau_dan' = dong 'Dieu N. X' ngay sau do lai la dong X giong het."""
    lines = [(i + 1, l.strip()) for i, l in enumerate(text.splitlines()) if l.strip()]
    found = []
    for (no, line), (_, nxt) in zip(lines, lines[1:]):
        if _CLAUSE_START.match(line) and _OPEN_ENDING.search(line) and _NEW_BLOCK.match(nxt):
            found.append((no, "cut", line))
        head = _ARTICLE_HEAD.match(line)
        if head and head.group(1) == nxt:
            found.append((no, "tieu_de_dinh_cau_dan", line))
    return found


def main(raw_dir: str = "data/raw/bhxh") -> None:
    total = 0
    for path in sorted(p for p in Path(raw_dir).glob("*.txt") if not p.name.endswith(".tt.txt")):
        hits = find_suspect_lines(read_raw_text(path))
        total += len(hits)
        print(f"== {path.stem}: {len(hits)}")
        for no, kind, line in hits:
            print(f"  [{kind}] dong {no}: {line[:140]}")
    print(f"TONG {total}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
