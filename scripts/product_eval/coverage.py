"""Do phu kho tren bo cau hoi da gan nhan (spec 007 FR-006/007, T009). Khong goi model.

    python -m scripts.product_eval.coverage data/eval/product/cau_that.json [cau_soan.json] [--chi-da-duyet]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from scripts.product_eval.kho_snapshot import DEFAULT_OUT as KHO_PATH, co_trong_kho, load_snapshot
from scripts.product_eval.so_hieu import khoa_so_hieu
from scripts.product_eval.stats import ty_le
from scripts.product_eval.validate import validate_items

NGUONG_TONG = Fraction(3, 100)
NGUONG_CHU_DE = Fraction(1, 5)
LO_TOI_DA = 5


def compute(items: list[dict], kho: dict, chi_da_duyet: bool = False) -> dict:
    pool = [i for i in items if not chi_da_duyet or i.get("trang_thai") == "da_duyet"]
    trong = [i for i in pool if i.get("pham_vi") == "trong"]
    n_topic = Counter(i["chu_de"] for i in trong)
    covered, missing = Counter(), {}
    for item in trong:
        absent = {_key(d["so_hieu"]): d for d in item.get("van_ban_can_cu") or [] if not co_trong_kho(d["so_hieu"], kho=kho)}
        if not absent:
            covered[item["chu_de"]] += 1
        for key, doc in absent.items():
            m = missing.setdefault(key, {"so_hieu": doc["so_hieu"], "ten": doc.get("ten"), "cau": [], "chu_de": Counter(), "hieu_luc": []})
            m["cau"].append(item["id"])
            m["chu_de"][item["chu_de"]] += 1
            m["hieu_luc"].append(doc.get("con_hieu_luc"))
    thieu = sorted((_rank(key, m, len(trong), n_topic) for key, m in _merge_unknown_family(missing).items()),
                   key=lambda r: (-r["so_cau_can"], r["khoa"]))
    return {
        "chi_da_duyet": chi_da_duyet,
        "so_cau": {"tong": len(pool), "trong_pham_vi": len(trong), "ngoai_pham_vi": len(pool) - len(trong)},
        "nguong": {"ty_le_tong": float(NGUONG_TONG), "ty_le_chu_de": float(NGUONG_CHU_DE), "lo_toi_da": LO_TOI_DA},
        "do_phu": {
            "tong": ty_le(sum(covered.values()), len(trong)),
            "theo_chu_de": {t: ty_le(covered[t], n) for t, n in sorted(n_topic.items())},
        },
        "van_ban_thieu": thieu,
        "lo_de_xuat": [r["so_hieu"] for r in thieu if r["ung_vien"]][:LO_TOI_DA],
    }


def _key(so_hieu: str) -> str:
    so, nam, family = khoa_so_hieu(so_hieu)
    return f"{so}-{nam}-{family or '?'}"


def _merge_unknown_family(missing: dict) -> dict:
    """'159/2025' (khong ro loai) gop vao '159/2025/NĐ-CP' neu chi co dung mot van ban cung so-nam."""
    out = {k: v for k, v in missing.items() if not k.endswith("-?")}
    for key, m in missing.items():
        if not key.endswith("-?"):
            continue
        same = [k for k in out if k.rsplit("-", 1)[0] == key[:-2]]
        if len(same) == 1:
            t = out[same[0]]
            t["cau"] += m["cau"]
            t["chu_de"] += m["chu_de"]
            t["hieu_luc"] += m["hieu_luc"]
        else:
            out[key] = m
    return out


def _rank(key: str, m: dict, n_trong: int, n_topic: Counter) -> dict:
    need = len(dict.fromkeys(m["cau"]))
    topic, topic_need = max(m["chu_de"].items(), key=lambda kv: (Fraction(kv[1], n_topic[kv[0]]), kv[0]))
    share_all, share_topic = Fraction(need, n_trong), Fraction(topic_need, n_topic[topic])
    meets = share_all >= NGUONG_TONG or share_topic >= NGUONG_CHU_DE
    valid, why_valid = _validity(m["hieu_luc"])
    reason = "dưới ngưỡng" if not meets else why_valid
    return {
        "khoa": key, "so_hieu": m["so_hieu"], "ten": m["ten"], "so_cau_can": need,
        "ty_le_tong": float(share_all), "chu_de_cao_nhat": topic, "ty_le_chu_de_cao_nhat": float(share_topic),
        "con_hieu_luc": valid, "ung_vien": bool(meets and valid), "ly_do": "" if meets and valid else reason,
        "cau": sorted(dict.fromkeys(m["cau"])),
    }


def _validity(labels: list) -> tuple[bool | None, str]:
    known = {x for x in labels if x is not None}
    if known == {True, False}:
        return None, "nhãn hiệu lực mâu thuẫn giữa các câu"
    if known == {False}:
        return False, "hết hiệu lực"
    if known == {True}:
        return True, ""
    return None, "chưa rõ hiệu lực (nhãn thiếu con_hieu_luc)"


def to_markdown(rep: dict) -> str:
    tong = rep["do_phu"]["tong"]
    lines = [
        "# Báo cáo độ phủ kho" + (" (chỉ lõi vàng đã duyệt)" if rep["chi_da_duyet"] else ""),
        "",
        f"- Câu trong phạm vi: **{rep['so_cau']['trong_pham_vi']}** (ngoài phạm vi: {rep['so_cau']['ngoai_pham_vi']}, không tính).",
        f"- Độ phủ tổng: **{_pct(tong)}** ({tong['k']}/{tong['n']}), khoảng tin cậy 95%: {_ci(tong)}.",
        f"- Ngưỡng ứng viên: ≥{rep['nguong']['ty_le_tong']:.0%} câu trong phạm vi hoặc ≥{rep['nguong']['ty_le_chu_de']:.0%} câu một chủ đề, và còn hiệu lực.",
        "",
        "## Theo chủ đề",
        "",
        "| Chủ đề | Được phủ | Tỉ lệ | Khoảng tin cậy 95% |",
        "|---|---|---|---|",
    ]
    lines += [f"| {t} | {r['k']}/{r['n']} | {_pct(r)} | {_ci(r)} |" for t, r in rep["do_phu"]["theo_chu_de"].items()]
    lines += ["", "## Văn bản thiếu (xếp theo số câu cần)", "",
              "| Văn bản | Số câu cần | % tổng | Chủ đề cần nhất | Ứng viên | Lý do |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['so_hieu']}{' — ' + r['ten'] if r['ten'] else ''} | {r['so_cau_can']} | {r['ty_le_tong']:.1%} | "
              f"{r['chu_de_cao_nhat']} ({r['ty_le_chu_de_cao_nhat']:.0%}) | {'✅' if r['ung_vien'] else '—'} | {r['ly_do']} |"
              for r in rep["van_ban_thieu"]]
    lines += ["", f"**Lô đề xuất (≤{rep['nguong']['lo_toi_da']} ứng viên):** " + (", ".join(rep["lo_de_xuat"]) or "chưa có"), ""]
    return "\n".join(lines)


def _pct(r: dict) -> str:
    return "—" if r["ty_le"] is None else f"{r['ty_le']:.1%}"


def _ci(r: dict) -> str:
    return f"{r['ci95'][0]:.1%}–{r['ci95'][1]:.1%}"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--kho", type=Path, default=KHO_PATH)
    ap.add_argument("--chi-da-duyet", action="store_true")
    ap.add_argument("--out-dir", type=Path, default=Path("data/eval/product"))
    args = ap.parse_args(argv)
    items = [i for f in args.files for i in json.loads(f.read_text(encoding="utf-8"))]
    errs = validate_items(items)
    if errs:
        print("\n".join(errs) + f"\n-> dừng: {len(errs)} lỗi nhãn, sửa rồi chạy lại")
        return 1
    rep = compute(items, load_snapshot(args.kho), args.chi_da_duyet)
    stem = "coverage_report" + ("_da_duyet" if args.chi_da_duyet else "")
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / f"{stem}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (args.out_dir / f"{stem}.md").write_text(to_markdown(rep), encoding="utf-8")
    t = rep["do_phu"]["tong"]
    print(f"độ phủ {_pct(t)} ({t['k']}/{t['n']}), {len(rep['van_ban_thieu'])} văn bản thiếu -> {args.out_dir / stem}.json|.md")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
