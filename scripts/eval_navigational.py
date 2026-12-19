"""Do bo cham "dinh huong" (spec 005): cau hoi neu dich danh Dieu/van ban thi
`build_pins` co ghim dung khong. OFFLINE - chi can Chroma (khong goi mo hinh).

    python -m scripts.eval_navigational [--chroma DIR] [--today YYYYMMDD]

Tieu chi:
- so_hieu_dieu / ten_dieu: expect_article nam trong `pins`.
- chi_van_ban: expect_doc nam trong `sweep` (khong ghim Dieu nao).
- bay: khong ghim gi (pins rong, sweep rong) -> khong tao nhieu.
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

import chromadb

from app.retrieval.exact_lookup import build_doc_index, build_pins

DATA = Path("data/eval/navigational_questions.json")


def load_doc_index(chroma_dir: str, collection: str = "legal_articles") -> dict:
    col = chromadb.PersistentClient(chroma_dir).get_collection(collection)
    r = col.get(include=["metadatas"])
    def den(v):
        s = str(v)
        return 99991231 if s in ("None", "", "OPEN_END") else int(v)
    entries = [(i.split("@")[0], m["so_hieu"], int(m["tu"]), den(m.get("den")))
               for i, m in zip(r["ids"], r["metadatas"])]
    return build_doc_index(entries)


def score(items: list[dict], idx: dict, today: int) -> dict:
    per = collections.defaultdict(lambda: [0, 0])  # loai -> [dung, tong]
    fails = []
    for it in items:
        ref = today if it["as_of"] == "hom_nay" else int(it["as_of"].replace("-", ""))
        pins, sweep = build_pins(it["cau_hoi"], idx, ref)
        loai = it["loai"]
        if loai in ("so_hieu_dieu", "ten_dieu"):
            ok = it["expect_article"] in pins
        elif loai == "chi_van_ban":
            ok = it["expect_doc"] in sweep and not pins
        else:  # bay
            ok = not pins and not sweep
        per[loai][0] += ok
        per[loai][1] += 1
        if not ok:
            fails.append((it["id"], loai, it["cau_hoi"][:60], "pins=", pins, "sweep=", sweep))
    return {"per": {k: v for k, v in per.items()}, "fails": fails}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chroma", default="chroma_db_v2")
    ap.add_argument("--today", type=int, default=20261218)
    args = ap.parse_args(argv)
    items = json.loads(DATA.read_text(encoding="utf-8"))
    idx = load_doc_index(args.chroma)
    res = score(items, idx, args.today)
    tot = [0, 0]
    for loai, (d, n) in sorted(res["per"].items()):
        tot[0] += d; tot[1] += n
        print(f"{loai:14s} {d}/{n}")
    print(f"{'TONG':14s} {tot[0]}/{tot[1]}  ({100*tot[0]/tot[1]:.0f}%)")
    if res["fails"]:
        print("\nFAIL:")
        for f in res["fails"]:
            print("  ", f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
