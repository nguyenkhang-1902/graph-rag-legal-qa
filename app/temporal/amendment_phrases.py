"""Lenh 'thay the / bai bo cum tu' (spec 004 FR-013), co the ghep nhieu doan bang ';':
  Bai bo cum tu "A" tai khoan 1 Dieu 16; cum tu "B" tai khoan 5 Dieu 17 cua Luat ...
Dong tu o dau cau duoc ke thua cho cac doan sau; doan sai mau -> None (nguoi goi dua vao unparsed)."""
import re

from app.temporal.amendment_targets import parse_targets

_CMD_RE = re.compile(r"^(?:Thay thế|Thay|Bãi bỏ|Bỏ) cụm từ ", re.I)
_SEG_RE = re.compile(r'^(?:(Thay thế|Thay|Bãi bỏ|Bỏ) )?cụm từ ["“](.+?)["”](?: bằng cụm từ ["“](.+?)["”])?'
                     r" (?:tại|ở) (.+)$", re.I | re.S)
_CHAPTER_RE = re.compile(r"\btên Chương\b")
CHAPTER_REASON = "dich la ten Chuong - ngoai mo hinh phien ban Dieu"


def is_phrase_command(head: str) -> bool:
    return bool(_CMD_RE.match(head))


def chapter_target_reason(head: str) -> str | None:
    return CHAPTER_REASON if is_phrase_command(head) and _CHAPTER_RE.search(head) else None


def _split_semicolons(text: str) -> list[str]:
    """Tach theo ';' ngoai ngoac kep (cum tu trich dan co the ket thuc bang ';')."""
    parts, buf, inside = [], [], False
    for ch in text:
        if ch == "“":
            inside = True
        elif ch == "”":
            inside = False
        elif ch == '"':
            inside = not inside
        elif ch == ";" and not inside:
            parts.append("".join(buf))
            buf = []
            continue
        buf.append(ch)
    return parts + ["".join(buf)]


def parse_phrase_command(head: str, dieu: str | None, khoan: str | None) -> list[dict] | None:
    out, verb = [], None
    for seg in (s.strip() for s in _split_semicolons(head)):
        if not seg:
            continue
        m = _SEG_RE.match(seg)
        if not m:
            return None
        verb = (m.group(1) or verb or "").lower()
        old, new = m.group(2), m.group(3)
        if (verb in ("bãi bỏ", "bỏ")) == (new is not None):  # bai bo khong co "bang"; thay the bat buoc co
            return None
        targets = parse_targets(m.group(4), dieu, khoan)
        if not targets:
            return None
        out += [dict(action="replace_phrase_heading" if t.kind == "h" else "replace_phrase",
                     so_dieu=t.dieu, so_khoan=t.khoan, diem=t.diem, old_phrase=old, new_text=new or "")
                for t in targets]
    return out or None
