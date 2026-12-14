# Tasks: Tách câu hỏi nhiều ý
Format: `[ID] [P?] [Story] Mô tả — file`

## Phase 1 — Foundational
- [x] T001 [US1] Cờ `DECOMPOSE_ENABLED` (false), `DECOMPOSE_PART_ARTICLES` (5), `DECOMPOSE_MAX_PARTS` (4) — `app/config.py`
- [x] T002 [US1] `looks_multi_part(q)` + `analyze(q, call_json)` → `Analysis(kind, parts, profile, overflow)` | None; prompt bảo thủ + JSON schema; validate (kind hợp lệ, 2–4 ý, cắt >4) — `app/serving/decompose.py` + `tests/serving/test_decompose.py`
- [x] T003 [US1] Refactor `chat()` → `_answer_part()` (retrieval→sinh→hậu xử lý→resolve citation) + `_finalize()` (guard + cảnh báo + label + response). **Không đổi hành vi**: toàn bộ `tests/serving/test_api.py` xanh — `app/serving/api.py`

## Phase 2 — US1 độc lập (P1) 🎯
- [x] T004 [US1] `_answer_decomposed()`: mỗi ý gọi `_answer_part(max_articles=5)`, ghép "**N. <ý>**", hợp citation/edges/cảnh báo, `parts` trong response, tất cả từ chối → `_REFUSAL`, lỗi → luồng 1 ý — `app/serving/api.py` + test
- 🎯 Checkpoint: unit test xanh; smoke 1 câu "hầm lò… và nghỉ phép…" với cờ bật.

## Phase 3 — US2 nối tiếp (P2)
- [x] T005 [US2] `noi_tiep`: đưa tóm tắt ý trước + hồ sơ vào prompt ý sau; ý trước từ chối → ý sau "không xác định được vì thiếu căn cứ cho ý: …" — `app/serving/api.py` + test

## Phase 4 — US3 đo (P3)
- [x] T006 [P] [US3] `scripts/eval_router.py`: chạy `analyze` trên lượt longconv, so với nhãn `nhieu_y` → accuracy, tỉ lệ 1 ý bị đẩy nhầm, phân bố doc_lap/noi_tiep — + test nhỏ
- [x] T007 [US3] Chạy router eval + A/B 36 lượt nhiều ý (cờ tắt/bật) + multipart 15 câu → ghi `research.md`; quyết bật cờ mặc định nếu đạt SC-001/002/006 → ✅ chạy xong, KẾT LUẬN: giữ cờ tắt (xem research.md)

## Phase 5 — Polish
- [x] T008 Full test suite xanh → `nk-test` → `/code-review` → commit
