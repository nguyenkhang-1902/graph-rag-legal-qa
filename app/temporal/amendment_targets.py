"""Doc danh sach dich trong tieu de lenh sua doi (spec 004 FR-013), vd
"diem c khoan 1 va diem b khoan 2 Dieu 65" -> (c,1,65), (b,2,65).
Rao dem dich: moi so/chu duoc neu phai thanh mot dich hoac la cha cua it nhat mot dich;
tu la, cha mo ho, dich thieu Dieu -> None (nguoi goi dua vao unparsed, khong doan)."""
import re
from dataclasses import dataclass

_LEVEL = {"d": 0, "k": 1, "h": 1, "a": 2}
_SLOT = {"d": "diem", "k": "khoan", "a": "dieu"}
_KW = {"điểm": "d", "khoản": "k", "điều": "a"}
_NUM = re.compile(r"^\d+[a-z]?$")
_ID = {"d": re.compile(r"^[a-zđ]$"), "k": _NUM, "a": _NUM, "h": _NUM}
_FILLER = {"và", "các"}
# "... của Luật X" cuoi cau; neu sau "của" con dich ("... và khoản 3 Điều 4") thi giu lai -> tu la -> None
_DOC_REF = re.compile(r"\s+của\s+(?!.*(?:[Đđ]iều|khoản|điểm)\s+(?:\d|[a-zđ]\b)).*$")


@dataclass
class Target:
    kind: str  # d=diem, k=khoan, a=Dieu, h=ten Dieu
    diem: str | None = None
    khoan: str | None = None
    dieu: str | None = None

    @property
    def leaf(self) -> str | None:
        return getattr(self, _SLOT.get(self.kind, "dieu"))


def _groups(text: str) -> list[list] | None:
    words = re.findall(r"[^\s,;.:]+", _DOC_REF.sub("", text))
    groups: list[list] = []
    i = 0
    while i < len(words):
        w = words[i].lower()
        if w == "tên" and i + 1 < len(words) and words[i + 1].lower() == "điều":
            groups.append(["h", []])
            i += 1
        elif w in _KW:
            groups.append([_KW[w], []])
        elif w not in _FILLER:
            if not groups or not _ID[groups[-1][0]].match(w):
                return None
            groups[-1][1].append(w)
        i += 1
    return groups


def parse_targets(text: str, dieu: str | None = None, khoan: str | None = None) -> list[Target] | None:
    groups = _groups(text)
    if not groups:
        return None
    items: list[Target] = []
    for kind, ids in groups:
        if kind == "h":
            items += [Target("h", dieu=x) for x in ids] or [Target("h")]
            continue
        if not ids:
            return None
        slot = _SLOT[kind]
        children = [t for t in items if _LEVEL[t.kind] < _LEVEL[kind] and getattr(t, slot) is None]
        if children:
            if len(ids) != 1:
                return None
            for t in children:
                setattr(t, slot, ids[0])
        else:
            items += [Target(kind, **{slot: x}) for x in ids]
    for t in items:
        t.dieu = t.dieu or dieu
        if t.kind == "d":
            t.khoan = t.khoan or khoan
    if any(t.dieu is None or (t.kind == "d" and t.khoan is None) for t in items):
        return None
    return items
