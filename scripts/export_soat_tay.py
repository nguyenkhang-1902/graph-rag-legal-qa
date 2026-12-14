"""Xuat 20 phien ban ngau nhien (seed 42) tu kho v2 de nguoi soat tay (T011)."""
import random
from pathlib import Path

import chromadb

from app import config
from app.temporal.dates import OPEN_END

OUT = Path("data/eval/temporal/soat_tay_20.md")


def _d(n: int) -> str:
    return "nay" if n == OPEN_END else f"{n // 10000:04d}-{n // 100 % 100:02d}-{n % 100:02d}"


def main(n: int = 20) -> None:
    col = chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIR).get_collection(config.CHROMA_COLLECTION_NAME)
    got = col.get(include=["documents", "metadatas"])
    rows = sorted(zip(got["ids"], got["metadatas"], got["documents"]))
    out = ["# Soát tay 20 phiên bản (seed 42)", "", "Trạng thái: CHƯA DUYỆT (người dùng duyệt từng mục: đúng / sai + ghi chú).", ""]
    for i, (vid, m, doc) in enumerate(random.Random(42).sample(rows, n), 1):
        out += [f"## {i}. {vid}", f"- Văn bản: {m['so_hieu']} (doc_id `{m['doc_id']}`)", f"- Điều: {m['so_dieu']}",
                f"- Khoảng hiệu lực: {_d(m['tu'])} -> {_d(m['den'])} (den loại trừ)", f"- Nguồn: {m['nguon']}",
                f"- Sửa đổi bởi: {m['sua_doi_boi'] or '-'}", "- Kết quả soát: [ ] đúng  [ ] sai — ghi chú:", "", "```", doc, "```", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"{OUT}: {n} muc")


if __name__ == "__main__":
    main()
