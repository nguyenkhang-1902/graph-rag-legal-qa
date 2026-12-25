"""Dong ngay ap dung, canh bao chuyen tiep / uoc luong, hau to trich dan theo phien ban."""
import difflib
import re
from datetime import date, timedelta

from app.temporal.applicable_date import ApplicableDate
from app.temporal.dates import OPEN_END, add_months, fmt_vn

_MAX_QUOTE = 400


def date_header(ad: ApplicableDate) -> str:
    if ad.source == "cau_hoi":
        return f"📅 Áp dụng quy định tại thời điểm {fmt_vn(ad.value)} (theo câu hỏi)."
    if ad.source == "uoc_luong":
        return f"📅 Áp dụng quy định năm {ad.year} (ước lượng theo mốc cuối năm vì câu hỏi chỉ nêu năm)."
    if ad.source == "tuong_lai":
        return (f"📅 Áp dụng quy định hiện hành (tại {fmt_vn(ad.value)}). Câu hỏi nêu thời điểm {fmt_vn(ad.requested)} — "
                "quy định chưa có hiệu lực (nếu có) chỉ nêu trong phần lưu ý.")
    return f"📅 Áp dụng quy định hiện hành (tại {fmt_vn(ad.value)})."


def _label(aid: str) -> str:
    return f"Điều {aid.rsplit('_dieu-', 1)[-1]}"


def _used_index(versions: list[dict], value: int) -> int | None:
    hits = [i for i, v in enumerate(versions) if v["tu"] <= value < v["den"]]
    return hits[-1] if hits else None


def _removed_lines(old_text: str, new_text: str) -> str:
    diff = difflib.ndiff(old_text.splitlines(), new_text.splitlines())
    return " ".join(line[2:].strip() for line in diff if line.startswith("- "))[:_MAX_QUOTE]


def transition_notes(cited: dict[str, list[dict]], ad: ApplicableDate, months: int) -> list[str]:
    if ad.source != "mac_dinh":
        return []
    window_start = add_months(ad.value, -months)
    notes = []
    for aid, versions in cited.items():
        i = _used_index(versions, ad.value)
        if i is None or versions[i]["tu"] <= window_start:
            continue
        used = versions[i]
        if i > 0:
            old = _removed_lines(versions[i - 1]["text"], used["text"]) or versions[i - 1]["text"][:_MAX_QUOTE]
            notes.append(
                f"⚠️ {_label(aid)} ({used['so_hieu']}) được sửa đổi, áp dụng từ {fmt_vn(used['tu'])}. "
                f"Nếu sự việc xảy ra trước ngày này, quy định cũ là: «{old}»."
            )
        elif used["thay_cho"]:
            notes.append(
                f"⚠️ Quy định này thuộc {used['so_hieu']}, áp dụng từ {fmt_vn(used['tu'])}. "
                f"Trước ngày này áp dụng văn bản {used['thay_cho']}. Hãy hỏi kèm thời điểm sự việc "
                "(vd \"tôi nghỉ việc năm 2024\") để được trả lời theo quy định khi đó."
            )
    return notes


def estimate_notes(cited: dict[str, list[dict]], ad: ApplicableDate) -> list[str]:
    if ad.source != "uoc_luong":
        return []
    lo, hi = ad.year * 10000, ad.year * 10000 + 1231
    changes = sorted({v["tu"] for vs in cited.values() for i, v in enumerate(vs) if (i or v["thay_cho"]) and lo <= v["tu"] <= hi})
    return [
        f"⚠️ Bạn chỉ nêu năm {ad.year}; quy định liên quan thay đổi ngày {fmt_vn(d)} "
        "nên kết quả có thể khác tuỳ sự việc xảy ra trước hay sau ngày đó."
        for d in changes
    ]


def version_suffix(v: dict, ad: ApplicableDate | None = None) -> str:
    if v["den"] != OPEN_END:
        last = date(v["den"] // 10000, v["den"] // 100 % 100, v["den"] % 100) - timedelta(days=1)
        return f" — bản hiệu lực đến {last:%d/%m/%Y}"
    if v.get("sua_doi_boi"):
        return f" — sửa đổi bởi {v['sua_doi_boi']}"
    return ""


def _so_hieu_of(doc_id: str) -> str:
    m = re.fullmatch(r"(\d+)-(\d{4})-(.+)", doc_id)
    return f"{m[1]}/{m[2]}/{re.sub('^ND-', 'NĐ-', m[3].upper())}" if m else doc_id


def _added_lines(old_text: str, new_text: str) -> str:
    diff = difflib.ndiff(old_text.splitlines(), new_text.splitlines())
    return " ".join(line[2:].strip() for line in diff if line.startswith("+ "))[:_MAX_QUOTE]


def upcoming_notes(cited: dict[str, list[dict]], today: int, repeal_to_gov: set[str]) -> list[str]:
    """Luat da ban hanh nhung chua hieu luc: chi nam trong khoi luu y, KHONG vao prompt (FR-037)."""
    notes = []
    for versions in cited.values():
        i = _used_index(versions, today)
        if i is None or versions[i]["den"] == OPEN_END:
            continue
        cur = versions[i]
        nxt = next((v for v in versions if v["tu"] == cur["den"]), None)
        if nxt:
            law = nxt.get("so_hieu_sua_doi") or _so_hieu_of(nxt["sua_doi_boi"])
            notes.append(f"⚠️ Lưu ý: Quy định này sẽ được sửa đổi theo {law} từ ngày {fmt_vn(nxt['tu'])}; "
                         f"theo quy định mới: «{_added_lines(cur['text'], nxt['text'])}».")
            continue
        closer = cur.get("dong_boi", "")
        if not closer and cur.get("thay_boi"):
            notes.append(f"⚠️ Lưu ý: Từ ngày {fmt_vn(cur['den'])}, {cur['so_hieu']} hết hiệu lực; "
                         f"quy định này sẽ được thay thế bởi {cur['thay_boi']}.")
            continue
        by = f" theo {_so_hieu_of(closer)}" if closer else ""
        tail = " và sẽ do Chính phủ quy định." if closer in repeal_to_gov else "."
        notes.append(f"⚠️ Lưu ý: Từ ngày {fmt_vn(cur['den'])}, quy định này được bãi bỏ khỏi Luật{by}{tail}")
    return notes
