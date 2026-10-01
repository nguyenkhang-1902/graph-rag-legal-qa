"""check_corpus_freshness.py (GD2 - cap nhat luat tu dong): kiem tra tung
van ban trong corpus CON HIEU LUC tren vbpl.vn khong -> phat hien van ban
da bi THAY THE (superseded) ma minh van dang phuc vu.

Luong: doc so_hieu + trang_thai da luu tu Neo4j -> search vbpl.vn qua
`discover_vbpl.search_vbpl` -> so trang_thai LIVE. Van ban vbpl bao "Het
hieu luc" ma minh dang phuc vu -> CANH BAO. Human-in-the-loop: script chi
BAO CAO, KHONG tu crawl/sua/xoa (nguoi duyet roi chay build_corpus lai).

Vi sao day la nen GD2: dung CHINH resolver (huong 1-B) + trang_thai vbpl
tra ve san trong ket qua search - khong can API rieng. Chay dinh ky (vd
hang thang) de biet luat nao trong corpus da cu.

CACH DUNG:
    python -m scripts.check_corpus_freshness            # kiem toan bo corpus
    python -m scripts.check_corpus_freshness --max 5    # gioi han (test nhanh)
"""
from __future__ import annotations

import argparse
import re
import time

from app.graph_store.neo4j_client import Neo4jClient
from scripts.discover_vbpl import (
    SEARCH_DELAY_SECONDS,
    keyword_from_slug,
    search_vbpl,
    suggest_replacements,
)
from scripts.fetch_bhxh_corpus import BHXH_CORPUS_URLS, _slug_from_url


def _so_hieu_norm(so_hieu: str) -> str:
    """Chuan hoa so hieu de khop voi slug URL: '12/2022/NĐ-CP' -> '12-2022-nd-cp'."""
    return so_hieu.lower().replace("/", "-").replace("đ", "d")


def _keyword_for(so_hieu: str) -> str | None:
    """Tim keyword tim ban thay the cho van ban `so_hieu`: khop URL trong
    BHXH_CORPUS_URLS co slug CHUA so hieu (chuan hoa) -> lay phan mo ta slug
    lam keyword. Khong khop (vd van ban da bi go khoi danh muc) -> None."""
    norm = _so_hieu_norm(so_hieu)
    for entry in BHXH_CORPUS_URLS:
        slug = _slug_from_url(entry["url"])
        if norm in slug:
            return keyword_from_slug(slug)
    return None

# Phan loai trang_thai LIVE tu vbpl.vn (chuoi tieng Viet trong ket qua search).
STATUS_CURRENT = "current"    # Con hieu luc
STATUS_PARTIAL = "partial"    # Het hieu luc mot phan (sua doi mot so Dieu)
STATUS_EXPIRED = "expired"    # Het hieu luc toan bo (da bi thay the)
STATUS_UNKNOWN = "unknown"    # Khong tim thay / khong doc duoc trang_thai


def classify_status(live_trang_thai: str | None) -> str:
    """Phan loai chuoi trang_thai vbpl.vn thanh 4 muc. Ham THUAN (test offline).

    "Het hieu luc mot phan" -> PARTIAL (van con phan lon hieu luc, chi sua
    mot so Dieu). "Het hieu luc" (toan bo) -> EXPIRED. Thu tu kiem: PARTIAL
    truoc EXPIRED vi ca hai deu chua "het hieu luc".
    """
    if not live_trang_thai:
        return STATUS_UNKNOWN
    s = live_trang_thai.lower()
    if "một phần" in s:
        return STATUS_PARTIAL
    if "hết hiệu lực" in s:
        return STATUS_EXPIRED
    if "còn hiệu lực" in s:
        return STATUS_CURRENT
    return STATUS_UNKNOWN


def _corpus_docs(client: Neo4jClient) -> list[dict]:
    rows = client.run(
        "MATCH (d:Document) WHERE d.che_do IS NOT NULL AND d.so_hieu IS NOT NULL "
        "RETURN d.doc_id AS doc_id, d.so_hieu AS so_hieu, d.trang_thai AS trang_thai "
        "ORDER BY d.doc_id"
    )
    return [dict(r) for r in rows]


def title_matches_so_hieu(title: str, so_hieu: str) -> bool:
    """True neu `title` chua DUNG `so_hieu` (khong bi so hieu khac nuot lam
    substring - vd '112/2022/NĐ-CP' KHONG duoc coi la khop '12/2022/NĐ-CP').
    Ham THUAN. Chan bang look-behind: so hieu khong dung sau chu so/dau '/'."""
    return re.search(r"(?<![\d/])" + re.escape(so_hieu), title or "") is not None


def _live_status(so_hieu: str) -> tuple[str, str | None]:
    """Search vbpl.vn THEO SO HIEU (search_in='number' - chinh xac), tra
    (classify_status, trang_thai_raw) cua ket qua KHOP DUNG so_hieu. Khong
    khop -> UNKNOWN."""
    for hit in search_vbpl(so_hieu, max_results=5, search_in="number"):
        if title_matches_so_hieu(hit.get("title") or "", so_hieu):
            return classify_status(hit.get("trang_thai")), hit.get("trang_thai")
    return STATUS_UNKNOWN, None


def _print_suggestions(so_hieu: str) -> None:
    """In ung vien van ban THAY THE cho `so_hieu` (het hieu luc): suy keyword
    tu slug URL -> suggest_replacements. Human duyet, KHONG tu ingest."""
    keyword = _keyword_for(so_hieu)
    if not keyword:
        print("        (khong suy duoc keyword — tim tay: discover_vbpl \"<chu de>\")")
        return
    time.sleep(SEARCH_DELAY_SECONDS)  # lich su voi vbpl
    cands = suggest_replacements(keyword, exclude_so_hieu=so_hieu, max_results=6)
    if not cands:
        print(f"        (chua thay ban thay the con hieu luc cho: {keyword[:40]}...)")
        return
    print(f"        -> ung vien thay the (con hieu luc, DUYET truoc khi them):")
    for c in cands[:4]:
        print(f"           . {(c['title'] or '')[:60]}  [hl={c['ngay_hieu_luc']}]")
        print(f"             {c['url']}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Kiem tra van ban corpus con hieu luc tren vbpl.vn (GD2)."
    )
    parser.add_argument("--max", type=int, default=None, help="Gioi han so van ban kiem (test).")
    parser.add_argument(
        "--no-suggest", dest="suggest", action="store_false",
        help="Khong tu goi y van ban thay the cho van ban het hieu luc (it goi vbpl hon).",
    )
    args = parser.parse_args()

    with Neo4jClient() as client:
        docs = _corpus_docs(client)
    if args.max:
        docs = docs[: args.max]

    print(f"[freshness] kiem {len(docs)} van ban tren vbpl.vn "
          f"(nghi {SEARCH_DELAY_SECONDS}s/lan cho lich su)...\n")
    expired: list[str] = []   # het hieu luc TOAN BO -> THAY hoac GO
    partial: list[str] = []   # het hieu luc MOT PHAN -> GIU (van la luat hien hanh)
    for i, d in enumerate(docs, 1):
        if i > 1:  # nghi giua cac lan search -> tranh bi vbpl chan IP
            time.sleep(SEARCH_DELAY_SECONDS)
        status, raw = _live_status(d["so_hieu"])
        icon = {
            STATUS_CURRENT: "OK  ",
            STATUS_PARTIAL: "~PART",
            STATUS_EXPIRED: "!!EXP",
            STATUS_UNKNOWN: "  ?  ",
        }[status]
        print(f"  [{i:>2}/{len(docs)}] {icon} {d['so_hieu']:<22} vbpl='{raw}'")
        if status == STATUS_EXPIRED:
            expired.append((d["so_hieu"], raw))
        elif status == STATUS_PARTIAL:
            partial.append(f"{d['so_hieu']} ({raw})")

    print("\n=== TONG KET ===")
    # Chinh sach GD2: EXPIRED (toan bo) = phai THAY/GO; PARTIAL (mot phan) =
    # GIU vi van la luat hien hanh, chi vai Dieu bi sua (vd BLLĐ/BHYT lõi).
    if expired:
        print(f"  !! {len(expired)} HET HIEU LUC TOAN BO -> THAY bang ban moi, hoac GO:")
        for so_hieu, raw in expired:
            print(f"    - {so_hieu} ({raw})")
            if args.suggest:
                _print_suggestions(so_hieu)
    if partial:
        print(f"  ~  {len(partial)} het hieu luc MOT PHAN -> GIU (luat lõi hien hanh, theo doi Dieu bi sua):")
        for f in partial:
            print(f"    - {f}")
    if not expired and not partial:
        print("  Tat ca van ban con hieu luc (hoac khong doc duoc trang_thai).")


if __name__ == "__main__":
    main()
