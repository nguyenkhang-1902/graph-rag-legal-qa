# Implementation Plan: Contextual Embedding (tiền tố tất định)

**Branch**: `006-contextual-embedding` | **Date**: 2026-12-18 | **Spec**: [spec.md](spec.md)

## Summary
Ghép tiền tố tất định (số hiệu + tên văn bản + tên Điều, tùy chọn thêm Chương) vào **văn bản đem
embed**, giữ **nguyên** văn bản đưa vào prompt và metadata. Dựng kho thử `chroma_db_v3` song song,
đo A/B offline so với v2. Làm bản **ngắn trước**; bản **đủ (có Chương)** chỉ làm nếu ngắn hứa hẹn.

## Technical Context
- **Chỗ chèn**: `scripts/embed_versions.py::embed_versions`. Hiện embed `v.text` và `upsert_embeddings(
  ids, texts=v.text, metas)`.
- **Tách embed khỏi prompt**: `embedder.upsert_embeddings` tính embedding từ text truyền vào rồi
  `collection.upsert(documents=texts, embeddings=…)`. Để tiền tố **chỉ vào vector**: tính embedding từ
  `tiền_tố + text` nhưng `documents=` vẫn là `text` **sạch**. Cần tách tham số "text-để-embed" khỏi
  "text-để-lưu" trong `upsert_embeddings`.
- **Nguồn dữ liệu tiền tố** (đã có, không bịa):
  - số hiệu: `doc_meta[doc_id]["so_hieu"]`.
  - tên văn bản ngắn: **thêm** `doc_meta[doc_id]["ten"]`, lấy từ slug vbpl.vn
    (`scripts/fetch_bhxh_corpus._slug_from_url` / `corpus_manifest.json`) — nguồn chính thức.
  - tên Điều: dòng đầu của `v.text` (luôn dạng `"Điều N. <tiêu đề>"`).
  - Chương (bản đủ): **chưa** có trong `Version`; parser cấu trúc có `tieu_de` Chương nhưng
    `build_versions` làm phẳng → phải carry Chương theo Điều (task riêng, chỉ làm cho bản đủ).
- **Cấu hình**: `EMBED_CONTEXT_PREFIX = "off" | "ngan" | "du"` (mặc định `off` = hành vi v2).
- **Kho thử**: `CHROMA_PERSIST_DIR=./chroma_db_v3`. Quy trình dựng **từ chối** nếu thư mục trỏ tới kho v2.

## 🏛️ Constitution / ràng buộc
- Không đè kho v2 (FR-005). Không tự dựng kho nặng — **hỏi người dùng** trước khi chạy embed toàn kho.
- Chỉ đổi text-để-embed; prompt + metadata + lọc ngày (spec 004) giữ nguyên (FR-004, SC-004).
- Âm tính thì ghi số, đóng nhánh — không ép adopt.

## Project Structure
```
specs/006-contextual-embedding/{spec,plan,tasks,research}.md
app/retrieval/context_prefix.py      # build_prefix(version, doc_meta, mode) -> str  (THUẦN, test offline)
app/retrieval/embedder.py            # upsert_embeddings: tách text-embed vs text-lưu
scripts/embed_versions.py            # dùng build_prefix khi EMBED_CONTEXT_PREFIX != off
app/config.py                        # EMBED_CONTEXT_PREFIX
scripts/eval_retrieval_coverage.py   # A/B độ phủ gold v2 vs v3 (offline, không sinh)
```

## Thứ tự & cổng quyết định
1. **Bản ngắn** (Task 1–5): context_prefix (ngắn) + tách upsert + flag + dựng v3 (xin duyệt) + A/B.
2. **Cổng**: nếu bản ngắn đạt SC-001/002/003 → cân nhắc **bản đủ** (Task 6–7, thêm Chương). Nếu không
   vượt v2 → dừng, ghi research âm tính.
3. Không làm bản đủ trước khi bản ngắn có số.

## ⚠️ Complexity Tracking
| Việc | Vì sao cần | Lựa chọn nhẹ hơn bị loại vì |
|---|---|---|
| Carry Chương qua `build_versions` (bản đủ) | Tiền tố "đủ" cần tên Chương | Hoãn tới khi bản ngắn chứng minh có lợi |
| Kho v3 song song | Không được đè v2 đang phục vụ | Không có — bắt buộc tách |
