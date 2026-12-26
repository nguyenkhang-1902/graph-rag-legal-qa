"""Chay bo de san pham qua /chat va cham diem (spec 007 T012).

    python -m scripts.product_eval.run_eval --set dev [--resume] [--limit 5]
    python -m scripts.product_eval.run_eval --set test --resume   # chi o moc; tu choi neu sha256 khong khop
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from scripts.eval_temporal import call_chat
from scripts.product_eval.kho_snapshot import DEFAULT_OUT as KHO_PATH, load_snapshot
from scripts.product_eval.score import aggregate, score
from scripts.product_eval.validate import validate_items

DATA_DIR = Path("data/eval/product")
CACHE_PATH = Path("scripts/.product_eval.cache.jsonl")


def load_items(set_name: str, data_dir: Path = DATA_DIR) -> list[dict]:
    path = data_dir / f"product_{set_name}.json"
    if not path.exists():
        raise SystemExit(f"Không tìm thấy bộ câu hỏi: {path}")
    if set_name == "test":
        sha_file = data_dir / "product_test.sha256"
        expected = sha_file.read_text().split() if sha_file.exists() else []
        if not expected or hashlib.sha256(path.read_bytes()).hexdigest() != expected[0].lower():
            raise SystemExit("Bộ test chưa khóa hoặc đã bị sửa (sha256 không khớp product_test.sha256): từ chối chạy.")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_cache(path: Path) -> dict[str, dict]:
    cache = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            cache[row["key"]] = row["res"]
    return cache


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["dev", "test"], required=True)
    ap.add_argument("--resume", action="store_true", help="dùng lại phản hồi đã cache")
    ap.add_argument("--limit", type=int, help="chỉ chạy N câu đầu (chỉ cho dev)")
    ap.add_argument("--api", default="http://localhost:8000")
    ap.add_argument("--data-dir", type=Path, default=DATA_DIR)
    ap.add_argument("--cache", type=Path, default=CACHE_PATH)
    ap.add_argument("--kho", type=Path, default=KHO_PATH)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--nhan-he-thong", default="",
                    help="nhãn phiên bản hệ thống (model, commit...); đổi nhãn thì --resume không dùng lại phản hồi cũ")
    args = ap.parse_args(argv)
    if args.limit is not None and (args.set == "test" or args.limit < 1):
        raise SystemExit("--limit chỉ dùng cho dev và phải ≥ 1: bộ test chạy trọn bộ ở mốc.")
    items = load_items(args.set, args.data_dir)[: args.limit]
    errs = validate_items(items)
    if errs:
        print("\n".join(errs) + f"\n-> dừng: {len(errs)} lỗi nhãn, chưa gọi bot")
        return 1
    kho = load_snapshot(args.kho)
    fingerprint = hashlib.sha256(args.kho.read_bytes()).hexdigest()[:16] + "|" + args.nhan_he_thong
    cache = _load_cache(args.cache) if args.resume else {}
    rows = []
    for it in items:
        key = hashlib.sha1(f"{it['id']}|{it['cau_hoi']}|{fingerprint}".encode()).hexdigest()
        if key not in cache:
            cache[key] = call_chat(it["cau_hoi"], args.api)
            with args.cache.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"key": key, "res": cache[key]}, ensure_ascii=False) + "\n")
        rows.append(score(it, cache[key], kho))
    report = {"bo": args.set, "so_van_ban_kho": len(kho["van_ban"]), "dau_van_tay": fingerprint,
              **aggregate(rows), "cau": rows}
    out = args.out or args.data_dir / f"ket_qua_{args.set}.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for m, r in report["tong"].items():
        shown = "—" if r["ty_le"] is None else f"{r['ty_le']:.1%}"
        print(f"{m:15s} {shown:>7s}  ({r['k']}/{r['n']}, CI95 {r['ci95'][0]:.1%}–{r['ci95'][1]:.1%})")
    if report["nghi_diem_ao"]:
        print(f"NGHI ĐIỂM ẢO (câu soạn cao hơn câu thật >10 điểm): {report['nghi_diem_ao']}")
    print(f"-> {out}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
