# Feature Specification v2: Tách ý để TRUY HỒI, sinh 1 lần (multi-query retrieval)

**Branch**: `feat/generation-answer-quality` | **Created**: 2026-12-14 | **Status**: ❌ Đã đo — không đạt, giữ cờ tắt (xem research.md §6)
**Thay thế**: cách "trả lời riêng từng ý" của spec 003 v1 — A/B cho thấy kém hơn luồng thường (xem `research.md` §2).

## 💡 Ý tưởng

Bộ tách ý (router v2, giữ nguyên) chỉ dùng để **tìm điều luật cho từng ý**; gộp ngữ cảnh các ý lại rồi **sinh MỘT câu trả lời** cho câu hỏi gốc. Giống chia việc *tra cứu* cho nhiều người nhưng chỉ *một người viết* bài trả lời, đọc toàn bộ tài liệu.

## User Story 1 — Câu nhiều ý đủ căn cứ cho mọi ý (P1)

Người hỏi 2–4 ý trong một câu → câu trả lời một mạch, trích được điều luật của **từng** ý, không có ý bị "chưa tìm thấy" chỉ vì ngữ cảnh bị chia nhỏ.

**Acceptance Scenarios**:
1. **Given** cờ bật và câu bị phân loại nhiều ý, **When** hỏi, **Then** truy hồi chạy cho câu gốc + từng ý, ngữ cảnh chứa ứng viên tốt nhất của mỗi ý (xen kẽ theo hạng), sinh 1 lần.
2. **Given** prompt sinh, **Then** có danh sách các ý để LLM trả lời đủ từng ý.
3. **Given** cờ tắt / prefilter trượt / router lỗi hoặc ra `don`, **Then** hành vi y hệt luồng 1 ý hiện tại.

## Requirements

- **FR-001**: Truy hồi entry point cho câu gốc và cho mỗi ý; gộp **xen kẽ theo hạng** (không so similarity thô giữa các truy vấn).
- **FR-002**: Pool ứng viên nới thêm 5 điều/ý để ý phụ không bị đẩy ra; ngữ cảnh cuối vẫn ≤ `MAX_CONTEXT_ARTICLES`.
- **FR-003**: Khi rerank bật: rerank pool theo câu gốc và theo từng ý, rồi xen kẽ các bảng xếp hạng để cắt ngữ cảnh.
- **FR-004**: Hồ sơ người hỏi **không** nối vào truy vấn truy hồi (bài học v1).
- **FR-005**: Xoá luồng trả lời-từng-ý v1 (`_answer_decomposed`, `DECOMPOSE_PART_ARTICLES`, trường `parts` trong response) — còn trong git `bdbba19` nếu cần.

## 🎯 Success Criteria (so với cờ TẮT đã đo 2026-12-13)

- **SC-001**: 36 lượt nhiều ý: trích ĐỦ gold > 19/36 và gold được trích ≥ 48/72.
- **SC-002**: 50 lượt 1 ý bị đẩy nhầm: trích ĐỦ ≥ 26/50 − nhiễu (~3 câu).
- **SC-003**: Thời gian tổng ≤ 1,5× cờ tắt.
- **SC-004**: Ngoài phạm vi 8/8, 0 lỗi/timeout.
- **SC-005**: Multipart "Ý ĐƯỢC TRẢ LỜI" ≥ 23/32.

## 💡 Assumptions

- Baseline cờ TẮT dùng lại số đo 2026-12-13 (luồng 1 ý không đổi code) → chỉ cần chạy lại cờ BẬT (~1,5h).
- Rerank thêm (1 + số ý) lần trên CPU — chấp nhận nếu đạt SC-003.
