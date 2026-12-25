"""Cham cau tra loi thoi diem (spec 004 §7.3) theo danh muc thay doi DOC LAP, khong theo bang phien ban cua he thong.

    python -m scripts.eval_temporal --set dev [--resume]
    python -m scripts.eval_temporal --set test   # tu choi neu sha256 khong khop temporal_test.sha256
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from scripts.check_change_catalog import DEFAULT_PATH, in_force, load_catalog, norm_so_hieu, period_key

DATA_DIR = Path("data/eval/temporal")
CACHE_PATH = Path("scripts/.eval_temporal.cache.jsonl")
REFUSAL_PREFIX = "Hệ thống chỉ có dữ liệu pháp luật từ ngày"
SUSPECT_GAP = 10.0  # diem phan tram
WARN_RE = re.compile(r"^⚠\ufe0f?\s*Lưu ý", re.MULTILINE)


def _target_dates(item: dict, catalog: dict) -> list[str]:
    d = item["ngay_ap_dung_dung"]
    if d == "hom_nay":
        return [catalog["hom_nay"]]
    if len(d) == 4:  # nhom D: ca nam
        day = date(int(d), 1, 1)
        return [(day + timedelta(n)).isoformat() for n in range((date(int(d), 12, 31) - day).days + 1)]
    return [d]


def _parse_citation(article_id: str) -> tuple[str, int] | None:
    doc_id, sep, so_dieu = str(article_id).split("@")[0].rpartition("_dieu-")
    return (doc_id, int(so_dieu)) if sep and doc_id and so_dieu.isdecimal() else None


def _is_cited(gold: dict, cited: set[tuple[str, int]]) -> bool:
    return (norm_so_hieu(gold["so_hieu"]), gold["dieu"]) in cited


def split_warning(answer: str) -> tuple[str, str]:
    """(phan chinh, khoi luu y): khoi bat dau o dong dau tien mo dau bang '⚠️ Lưu ý' toi het."""
    m = WARN_RE.search(answer)
    return (answer[:m.start()].rstrip(), answer[m.start():]) if m else (answer, "")


def _model_text(answer: str, response: dict) -> str:
    """Bo cac ghi chu do code gan vao (chuyen tiep trich nguyen van quy dinh cu, uoc luong, sap hieu luc):
    chung khong phai loi khang dinh cua mo hinh nen khong duoc tinh dau hieu sai."""
    generated = [*(response.get("canh_bao_chuyen_tiep") or []), *(response.get("canh_bao_sap_hieu_luc") or []),
                 *(w.get("message", "") for w in response.get("temporal_warnings") or [])]
    for note in generated:
        if note:
            answer = answer.replace(note, "")
    return answer


def _luu_y_du(item: dict, response: dict, row: dict | None, block: str) -> bool:
    """Khoi luu y phai co so hieu van ban sua doi + ngay hieu luc dd/mm/yyyy cua phien ban sap ap dung."""
    if not (item.get("ky_vong") or {}).get("canh_bao_sap_hieu_luc"):
        return True
    part = (row or {}).get("phien_ban_ke_tiep") or (row or {}).get("moi") or {}
    # thay_toan_bo: van ban moi tu thay the, khong co sua_boi -> so hieu cua chinh no
    law = part.get("sua_boi", "").split(",")[0].strip()
    if not law and (row or {}).get("loai") == "thay_toan_bo":
        law = part.get("so_hieu", "")
    day = "/".join(reversed(part.get("hieu_luc_tu", "").split("-")))
    return bool(response.get("canh_bao_sap_hieu_luc")) and bool(law) and law in block and bool(day) and day in block


def _gold_with_phu(item: dict, row: dict | None, catalog: dict, dates: list[str]) -> list[dict]:
    """Gold + cac Dieu `dieu_phu` cua phia co hieu luc tai ngay dung (SC-004 tinh du)."""
    gold = list(item.get("gold_dieu") or [])
    if not row or len(dates) != 1:
        return gold
    try:
        side = row.get(period_key(catalog, row["ma"], dates[0])) or {}
    except (KeyError, TypeError, ValueError):
        return gold
    have = {(norm_so_hieu(g["so_hieu"]), g["dieu"]) for g in gold}
    return gold + [{"so_hieu": side["so_hieu"], "dieu": x["dieu"]} for x in side.get("dieu_phu") or []
                   if (norm_so_hieu(side["so_hieu"]), x["dieu"]) not in have]


def score(item: dict, response: dict, catalog: dict) -> dict:
    dates = _target_dates(item, catalog)
    is_g = item["nhom"] in ("G1", "G2")
    answer = response.get("answer") or ""
    block = split_warning(answer)[1]
    row = next((r for r in catalog["thay_doi"] if r["ma"] == item.get("ma_thay_doi")), None)
    parsed = {a: _parse_citation(a) for a in response.get("cited_article_ids") or []}
    malformed = sum(p is None for p in parsed.values())
    cited = {p for p in parsed.values() if p}
    out_of_force = malformed + sum(
        not any(in_force(catalog, doc_id, dieu, d) for d in dates)  # norm_so_hieu(slug) == slug
        for doc_id, dieu in cited
    )
    body = _model_text(answer, response)
    judged = split_warning(body)[0] if is_g else body  # nhom G: khoi luu y duoc phep nhac ban moi
    bad_marker = any(m in judged for m in item["dau_hieu_sai"]) and not any(m in judged for m in item["dau_hieu_dung"])
    sc002 = None
    if len(dates) == 1 and item.get("ma_thay_doi"):
        try:
            sc002 = period_key(catalog, item["ma_thay_doi"], response["ngay_ap_dung"]) == \
                period_key(catalog, item["ma_thay_doi"], dates[0])
        except (KeyError, TypeError, ValueError):
            sc002 = False
    ky_vong = item.get("ky_vong") or {}
    estimated = response.get("nguon_ngay") == "uoc_luong" or any(
        w.get("kind") == "uoc_luong" for w in response.get("temporal_warnings") or [])
    checks = []
    if "canh_bao_chuyen_tiep" in ky_vong:
        checks.append(ky_vong["canh_bao_chuyen_tiep"] == bool(response.get("canh_bao_chuyen_tiep")))
    if "canh_bao_uoc_luong" in ky_vong:
        checks.append(ky_vong["canh_bao_uoc_luong"] == estimated)
    if item["nhom"] == "E":
        checks.append(answer.startswith(REFUSAL_PREFIX))
    gold = _gold_with_phu(item, row, catalog, dates) if item["nhom"] in ("B", "C") else item.get("gold_dieu") or []
    return {
        "id": item["id"], "nguon": item["nguon"], "nhom": item["nhom"],
        "n_trich_dan": len(cited) + malformed, "sai_trich": out_of_force, "sai_dau_hieu": int(bad_marker), "sc002": sc002,
        "gold_hit": sum(_is_cited(g, cited) for g in gold) if item["nhom"] in ("B", "C") else 0,
        "gold_total": len(gold) if item["nhom"] in ("B", "C") else 0,
        "canh_bao_ok": all(checks) if checks else None,
        "g_sai_ngoai_luu_y": int(is_g and any(m in judged for m in item.get("dau_hieu_luu_y") or [])),
        "g_luu_y_du": _luu_y_du(item, response, row, block) if is_g else None,
    }


def _rate(vals: list[bool]) -> float | None:
    return 100.0 * sum(vals) / len(vals) if vals else None


def _summary(rows: list[dict]) -> dict:
    n_cit, n_err = sum(r["n_trich_dan"] for r in rows), sum(r["sai_trich"] for r in rows)
    n_marker = sum(r["sai_dau_hieu"] for r in rows)
    gold_total = sum(r["gold_total"] for r in rows)
    return {
        "n": len(rows), "n_trich_dan": n_cit, "sc001_sai_trich": n_err,
        "sc001_ti_le_sai": n_err / n_cit if n_cit else None,
        # quy tac "ba": chi khi 0 trich dan sai -> can tren 95% = 3/n_trich_dan
        "sc001_cap_tren": 3 / n_cit if n_cit and n_err == 0 else None,
        "sc001_sai_dau_hieu": n_marker,
        "sc001_ti_le_dau_hieu": n_marker / len(rows) if rows else None,
        "sc002": _rate([r["sc002"] for r in rows if r["sc002"] is not None]),
        "sc003": _rate([r["canh_bao_ok"] for r in rows if r["canh_bao_ok"] is not None]),
        "g_sai_ngoai_luu_y": sum(r.get("g_sai_ngoai_luu_y", 0) for r in rows),  # SC-012, muc tieu 0
        "g_luu_y_du": _rate([r["g_luu_y_du"] for r in rows if r.get("g_luu_y_du") is not None]),
        "sc004": 100.0 * sum(r["gold_hit"] for r in rows) / gold_total if gold_total else None,
    }


def aggregate(rows: list[dict]) -> dict:
    out = {k: _summary([r for r in rows if r["nguon"] == k]) for k in ("soan", "that")}
    out["tong"] = _summary(rows)
    out["nghi_diem_ao"] = any(
        out["soan"][m] is not None and out["that"][m] is not None
        and abs(out["soan"][m] - out["that"][m]) > SUSPECT_GAP
        for m in ("sc002", "sc004"))
    return out


def call_chat(question: str, api: str) -> dict:
    # /chat fail-closed theo Bearer token (KT-TOKEN-001); gui token tu env neu co.
    headers = {"Content-Type": "application/json"}
    token = os.getenv("RAG_API_TOKEN", "")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"{api}/chat", json.dumps({"question": question, "history": []}).encode(), headers)
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def _load_cache() -> dict[str, dict]:
    cache: dict[str, dict] = {}
    if CACHE_PATH.exists():
        for line in CACHE_PATH.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:  # dong cuoi ghi do khi bi kill
                continue
            cache[row["key"]] = row["res"]
    return cache


def load_items(set_name: str, data_dir: Path = DATA_DIR) -> list[dict]:
    path = data_dir / f"temporal_{set_name}.json"
    if not path.exists():
        raise SystemExit(f"Không tìm thấy bộ câu hỏi: {path}")
    if set_name == "test":
        sha_file = data_dir / "temporal_test.sha256"
        if not sha_file.exists():
            raise SystemExit(f"Thiếu {sha_file}: không chạy bộ test khi chưa khoá bằng sha256.")
        expected = sha_file.read_text().split()
        if not expected or hashlib.sha256(path.read_bytes()).hexdigest() != expected[0].lower():
            raise SystemExit("Bộ test đã bị sửa (sha256 không khớp temporal_test.sha256): từ chối chạy.")
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["dev", "test"], required=True)
    ap.add_argument("--resume", action="store_true", help="dùng lại kết quả câu đã chạy")
    ap.add_argument("--api", default="http://localhost:8000")
    args = ap.parse_args(argv)
    items = load_items(args.set)
    catalog = load_catalog(DEFAULT_PATH)
    cache = _load_cache() if args.resume else {}
    rows = []
    for it in items:
        key = hashlib.sha1(f"{it['id']}|{it['cau_hoi']}".encode()).hexdigest()
        if key not in cache:
            cache[key] = call_chat(it["cau_hoi"], args.api)
            with CACHE_PATH.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"key": key, "res": cache[key]}, ensure_ascii=False) + "\n")
        rows.append(score(it, cache[key], catalog))
    out = aggregate(rows)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if out["nghi_diem_ao"]:
        print("NGHI ĐIỂM ẢO: chênh lệch soạn/thật > 10 điểm ở SC-002 hoặc SC-004")
    return 0


if __name__ == "__main__":
    sys.exit(main())
