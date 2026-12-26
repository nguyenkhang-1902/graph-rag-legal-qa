"""Cham tu dong mot phan hoi /chat theo spec 007 FR-012, tong hop theo FR-013.

Chi so (moi chi so bao cao kem n + Wilson 95%):
- gold_trich     : so Dieu gold duoc trich / tong Dieu gold (tinh tren DIEU, cau duoc phu)
- trich_du_gold  : cau trich du moi Dieu gold / cau duoc phu
- du_y           : cau co du y bat buoc va khong chua dau hieu sai / cau duoc phu
- tu_choi_dung   : cau tu choi / cau ky vong tu choi (ngoai pham vi hoac khong duoc phu)
- tu_choi_oan    : cau tu choi / cau duoc phu (cang thap cang tot)
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from fractions import Fraction

from scripts.eval_temporal import SUSPECT_GAP, _model_text, _parse_citation
from scripts.product_eval.kho_snapshot import co_trong_kho
from scripts.product_eval.so_hieu import cung_van_ban, khoa_so_hieu
from scripts.product_eval.stats import ty_le

REFUSAL_STARTS = (
    "Chưa tìm thấy quy định cụ thể trong dữ liệu",
    "Không tìm thấy điều luật liên quan trong dữ liệu đã ingest.",
)
METRICS = ("gold_trich", "trich_du_gold", "du_y", "tu_choi_dung", "tu_choi_oan")
LOWER_IS_BETTER = {"tu_choi_oan"}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text or "").lower()).strip()


def is_refusal(answer: str) -> bool:
    head = _norm(answer)
    return any(head.startswith(_norm(r).rstrip(".")) for r in REFUSAL_STARTS)


def score(item: dict, response: dict, kho: dict) -> dict:
    answer = response.get("answer") or ""
    refused = is_refusal(answer)
    covered = item.get("pham_vi") == "trong" and all(
        co_trong_kho(d["so_hieu"], kho=kho) for d in item.get("van_ban_can_cu") or [])
    row = {
        "id": item["id"], "chu_de": item.get("chu_de"), "nguon": item.get("nguon"), "trang_thai": item.get("trang_thai"),
        "ky_vong": "tra_loi" if covered else "tu_choi", "duoc_phu": covered, "tu_choi": refused,
        "tu_choi_dung": None, "tu_choi_oan": None, "gold_trich": 0, "gold_tong": 0,
        "trich_du_gold": None, "du_y": None, "y_thieu": [], "dau_hieu_sai_gap": [],
    }
    if not covered:
        row["tu_choi_dung"] = refused
        return row
    cited = [(khoa_so_hieu(doc), dieu) for doc, dieu in filter(None, map(_parse_citation, response.get("cited_article_ids") or []))]
    hits = [any(k and cung_van_ban(khoa_so_hieu(g["so_hieu"]), k) and d == g["dieu"] for k, d in cited)
            for g in item.get("dieu_gold") or []]
    text = _norm(_model_text(answer, response))
    row["y_thieu"] = [y for y in item.get("y_bat_buoc") or [] if not any(_norm(a) in text for a in y.split("|") if a.strip())]
    row["dau_hieu_sai_gap"] = [m for m in item.get("dau_hieu_sai") or [] if _norm(m) in text]
    row.update(
        tu_choi_oan=refused, gold_trich=sum(hits), gold_tong=len(hits),
        trich_du_gold=all(hits) if hits else None,
        du_y=not refused and not row["y_thieu"] and not row["dau_hieu_sai_gap"],
    )
    return row


def _summary(rows: list[dict]) -> dict:
    out = {}
    for m in METRICS:
        if m == "gold_trich":
            k, n = sum(r["gold_trich"] for r in rows), sum(r["gold_tong"] for r in rows)
        else:
            vals = [r[m] for r in rows if r[m] is not None]
            k, n = sum(vals), len(vals)
        out[m] = ty_le(k, n)
    return out


def aggregate(rows: list[dict]) -> dict:
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        topic = r["chu_de"] or "ngoai_pham_vi"
        groups["theo_nguon"][r["nguon"]].append(r)
        groups["theo_chu_de"][topic].append(r)
        groups["theo_chu_de_nguon"][f"{topic}|{r['nguon']}"].append(r)
    out = {"so_cau": len(rows), "tong": _summary(rows)}
    for name, by in groups.items():
        out[name] = {key: _summary(rs) for key, rs in sorted(by.items())}
    out["nghi_diem_ao"] = _inflated(out.get("theo_nguon", {}))
    return out


def _inflated(by_source: dict) -> list[str]:
    soan, that = by_source.get("soan"), by_source.get("that")
    if not soan or not that:
        return []
    flagged = []
    for m in METRICS:
        if m in LOWER_IS_BETTER or soan[m]["ty_le"] is None or that[m]["ty_le"] is None:
            continue
        if (Fraction(soan[m]["k"], soan[m]["n"]) - Fraction(that[m]["k"], that[m]["n"])) * 100 > SUSPECT_GAP:
            flagged.append(m)
    return flagged
