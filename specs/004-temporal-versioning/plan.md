# Implementation Plan: Phiên bản điều luật theo thời gian & truy hồi theo ngày áp dụng

**Branch**: `004-temporal-versioning` (tách từ `feat/generation-answer-quality`) | **Date**: 2026-12-14 | **Spec**: [spec.md](spec.md)
**Tasks**: [tasks.md](tasks.md) — làm theo thứ tự, TDD, mỗi task một commit.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mỗi Điều luật có nhiều phiên bản kèm khoảng hiệu lực; truy hồi chỉ lấy phiên bản có hiệu lực tại ngày áp dụng của câu hỏi; câu trả lời ghi rõ ngày áp dụng và cảnh báo chuyển tiếp.

**Eval:** đáp án lấy từ **danh mục thay đổi độc lập** do người duyệt theo văn bản chính thức — không từ dữ liệu hệ thống dựng ra (spec §7.0) — nên bộ eval soạn được ngay và kiểm được chính bộ dựng kho (SC-010).

**Architecture:** Logic thời gian thuần (ngày, tách bản vá, ghép phiên bản, kiểm toàn vẹn, xác định ngày áp dụng, chú thích câu trả lời) nằm trong gói mới `app/temporal/` — hàm thuần, test không cần Neo4j/Chroma/Ollama. Pipeline dựng kho (`scripts/build_corpus.py`) gọi các hàm đó rồi ghi `ArticleVersion` vào Neo4j và **1 vector/phiên bản** vào Chroma (metadata ngày dạng số). Serving (`app/serving/api.py`) chỉ nối dây: xác định ngày → truyền `as_of` vào truy hồi → thêm chú thích.

**Tech Stack:** Python 3.11, Neo4j 5 (Docker), ChromaDB (persistent, cosine), bge-m3, bge-reranker-v2-m3, Ollama `qwen2.5:7b-instruct`, pytest. **Không thêm thư viện mới** (dùng `re`, `difflib`, `dataclasses`, `datetime` của stdlib).

## Global Constraints
- Ngày lưu dạng **số nguyên `YYYYMMDD`**; còn hiệu lực = `OPEN_END = 99991231`.
- `version_id = f"{article_id}@{tu}"`; `article_id` giữ định dạng hiện tại `"{doc_id}_dieu-{so_dieu}"`.
- **Không xoá/ghi đè nội dung cũ**; chỉ đóng khoảng phiên bản cũ, mở phiên bản mới.
- Kiểm toàn vẹn **chặn cứng** (raise `SystemExit`), không tự đoán ngày.
- Dựng kho mới vào **kho tách biệt**: `CHROMA_PERSIST_DIR=./chroma_db_v2`, Neo4j thứ hai cổng `7688` (`.env.v2`). Kho cũ (`./chroma_db`, cổng 7687) không bị đụng cho tới bước chuyển (T021).
- Chuỗi hiển thị cho người dùng bằng **tiếng Việt**; tên hàm/biến tiếng Anh; commit Conventional Commits tiếng Anh.
- File mới nên ≤ 250 dòng; **không** nhét logic mới vào `api.py` (đã ~930 dòng, vượt trần 700 của hiến pháp) — api chỉ nối dây.
- Cửa sổ cảnh báo chuyển tiếp: `TRANSITION_WARNING_MONTHS` (mặc định 24). Mốc dữ liệu đầy đủ: `TEMPORAL_COVERAGE_START` (mặc định `2016-01-01`, chốt lại ở T010).
- Ngày chỉ có tháng → ngày 15 của tháng; chỉ có năm → 31/12 của năm, nguồn `uoc_luong`.

---

## 🧭 Technical Context

| Mục | Giá trị |
|---|---|
| Language | Python 3.11 |
| Storage | Neo4j (nút mới `ArticleVersion`, quan hệ `HAS_VERSION`, `AMENDS`→phiên bản) · Chroma collection `legal_articles` (id = `version_id`) |
| Testing | pytest; mock `Neo4jClient.run`, `get_chroma_collection`, `_call_ollama` theo pattern có sẵn |
| Target | Máy có GPU 6 GB; dựng kho ~30–60 phút |
| Scale | ~32 văn bản (24 hiện tại + ~6–8 thế hệ trước), ~1.150 → ~2.300 vector |
| Performance | Câu không nhắc thời gian: +≤1% độ trễ (chỉ thêm điều kiện lọc) |

## 🏛️ Constitution Check

| Điều | Đánh giá |
|---|---|
| Đơn giản, dùng cái có sẵn | ✅ Tái dùng `parse_vbpl_content`, `structure_parser`, `call_ollama_json`, `TEMPORAL_TODAY`, `_split_article_id` |
| TDD cho logic quan trọng | ✅ Toàn bộ `app/temporal/*` viết test trước |
| Hằng số thay magic value | ✅ `OPEN_END`, `TRANSITION_WARNING_MONTHS`, `TEMPORAL_COVERAGE_START` trong config |
| Kỷ luật cấu trúc (≤700 dòng) | ⚠️ `api.py` đã vượt — plan **không** tăng đáng kể (chỉ nối dây); tách api.py để spec riêng |
| Suy giảm duyên dáng | ✅ LLM xác định ngày lỗi → hôm nay; không bao giờ 500 vì ngày |
| Bảo mật | ✅ Không đổi auth; không log nội dung câu hỏi mới |

## 🗂️ Project Structure

```text
specs/004-temporal-versioning/   spec.md · plan.md · tasks.md · prompt_soan_cau_hoi_thoi_diem.md · research.md (tạo ở T020)

data/corpus_manifest.json        ✚ danh mục nguồn (thay BHXH_CORPUS_URLS trong code)
data/build_report.json           ✚ báo cáo dựng kho (bản vá, xử lý tay, VBHN) — gitignore
data/eval/temporal_change_catalog.json ✚ danh mục thay đổi độc lập (người duyệt) — nguồn đáp án eval + SC-010
data/eval/temporal_questions_{soan,that}.json ✚ câu soạn mù / câu hỏi thật
data/eval/temporal/              ✚ temporal_dev.json · temporal_test.json · temporal_test.sha256 (đóng băng)

app/temporal/__init__.py         ✚
app/temporal/dates.py            ✚ to_int / to_iso / fmt_vn / add_months / OPEN_END
app/temporal/manifest.py         ✚ ManifestEntry, load_manifest
app/temporal/amendments.py       ✚ Patch, ParseResult, parse_amendment_article
app/temporal/versions.py         ✚ ArticleSnapshot, Version, DocSpan, snapshot_from_article, apply_patch, build_versions
app/temporal/validate.py         ✚ validate_versions
app/temporal/applicable_date.py  ✚ ApplicableDate, mentions_time, resolve_applicable_date
app/temporal/answer_notes.py     ✚ date_header, transition_notes, estimate_notes, version_suffix

app/config.py                    ✎ TRANSITION_WARNING_MONTHS, TEMPORAL_COVERAGE_START
app/graph_store/upsert.py        ✎ upsert_versions, upsert_version_amends, mark_amending_articles
app/retrieval/embedder.py        ✎ get_versions, get_texts(..., as_of), corpus_versions_count
app/retrieval/entry_point.py     ✎ find_entry_points(..., as_of) + where-filter, _article_id_of hiểu "@"
app/serving/calculators.py       ✎ route_calculation(question, as_of) + khoảng hiệu lực bộ tính
app/serving/api.py               ✎ nối dây (ngày áp dụng, as_of, chú thích, trường API, prompt, condense)

scripts/fetch_bhxh_corpus.py     ✎ BHXH_CORPUS_URLS đọc từ manifest
scripts/build_versions.py        ✚ dựng phiên bản từ file thô + manifest → (versions, report)
scripts/embed_versions.py        ✚ embed 1 vector/phiên bản
scripts/build_corpus.py          ✎ chèn bước phiên bản, reconcile theo số phiên bản
scripts/check_change_catalog.py  ✚ kiểm danh mục + in_force/period_key/norm_so_hieu (dùng lại ở eval)
scripts/check_catalog_vs_versions.py ✚ SC-010: mốc phiên bản của hệ thống khớp danh mục
scripts/split_temporal_eval.py   ✚ lọc (gồm chống rò từ ngữ) + chia dev/test theo nhóm & nguồn + đóng băng
scripts/eval_temporal.py         ✚ chấm theo danh mục độc lập, tách soạn/thật (SC-011)
docker-compose.yml               ✎ service neo4j-v2 (profile v2, cổng 7688)
.env.v2.example                  ✚
```

## 🔁 Phases

| Phase | Tasks | Kết quả độc lập kiểm được |
|---|---|---|
| 0. Setup | T001 | Nhánh + kho v2 chạy được |
| 1. Lõi thời gian (thuần) | T002–T006 | Unit test xanh: ngày, manifest, bản vá, phiên bản, toàn vẹn |
| 2. Dựng kho | T007–T011 | Kho v2 dựng xong, SC-006/007/008/010 đạt |
| E. Bộ eval độc lập (**song song, bắt đầu ngay**) | T012, T018 | Danh mục thay đổi đã duyệt; tập dev 50 (35 soạn + 15 thật); tập test ~165 đã đóng băng |
| 3. Truy hồi theo ngày | T013–T016 | `/chat` lọc đúng phiên bản theo `as_of` |
| 4. Câu trả lời | T017 | Dòng ngày, cảnh báo, trích dẫn phiên bản, trường API |
| 5. Đánh giá & chuyển kho | T019–T021 | SC-001…011 trên dev rồi test (tách soạn/thật); chuyển cấu hình sang v2 |

## ⚠️ Complexity Tracking

| Vi phạm | Vì sao cần | Lựa chọn đơn giản hơn bị loại vì |
|---|---|---|
| Thêm nút `ArticleVersion` thay vì thuộc tính trên `Article` | Một Điều có nhiều khoảng hiệu lực | Thuộc tính danh sách trên Article không lọc được theo khoảng trong Cypher/Chroma |
| Neo4j thứ hai khi dựng | Không đụng kho đang phục vụ | Dựng đè kho cũ → mất khả năng quay lại |
