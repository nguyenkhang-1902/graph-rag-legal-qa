# Feature Specification: Contextual Embedding (tiền tố tất định)

**Feature Branch**: `006-contextual-embedding` | **Created**: 2026-12-18 | **Status**: 🚧 Draft
**Spec trước liên quan**: 001 (retrieval lõi), 004 (phiên bản theo thời gian — kho v2)

## 0. 🧭 Bối cảnh

Mỗi chunk trong kho vector là **một Điều luật**. Văn bản đem embed hiện chỉ bắt đầu bằng
chính nội dung Điều, ví dụ `"Điều 19. Điều khoản chuyển tiếp…"`. Vector vì thế **không mang
ngữ cảnh văn bản**: không biết Điều này thuộc Luật nào, Chương nào. Tên luật chỉ nằm ở metadata
(dùng để lọc theo ngày), không đi vào vector. Hệ quả: hai Điều cùng tiêu đề ở hai luật khác nhau
("Điều khoản chuyển tiếp", "Giải thích từ ngữ", "Đối tượng áp dụng") khó phân biệt bằng vector,
và câu hỏi nêu bối cảnh luật ("theo luật BHXH mới…") khớp yếu.

Kỹ thuật **contextual retrieval** xử lý điều này bằng cách ghép ngữ cảnh vào **trước** chunk rồi mới
embed. Bản gốc (Anthropic) dùng LLM đọc cả tài liệu (prompt caching) sinh 1–2 câu ngữ cảnh/chunk.
**Không hợp dự án:** Ollama local không có prompt caching kiểu API; một bộ luật dài hàng trăm nghìn
token vượt `num_ctx` 8192. Spec này làm **bản tất định**: tiền tố lấy từ **cấu trúc sẵn có** của văn
bản (số hiệu, tên, Chương, tên Điều) — rẻ, không gọi LLM, không bịa được.

> [!IMPORTANT]
> Thử nghiệm này **chỉ bắt đầu sau khi T020 (spec 004) chạy xong số đo** — đổi cách embed giữa lúc
> đo eval thời điểm sẽ trộn hai thay đổi vào một số liệu, không tách được nguyên nhân.

## 1. User Scenarios & Testing

### User Story 1 — Phân biệt Điều cùng tiêu đề giữa các luật (P1)
Người dùng hỏi một tình huống mà đúng Điều nằm ở một Điều có **tiêu đề chung chung** (vd "Điều khoản
chuyển tiếp"). Hiện vector hay kéo nhầm Điều cùng tên ở luật khác.
**Why P1**: đây là điểm yếu đã quan sát của kho hiện tại; là lý do chính làm thử nghiệm.
**Independent Test**: chạy bộ truy hồi (không cần sinh) trên kho v2 (đối chứng) và kho v3 (tiền tố),
so tỷ lệ đúng Điều gold.
**Acceptance Scenarios**:
1. **Given** kho v3 có tiền tố Chương/Luật, **When** hỏi câu khớp một Điều "Điều khoản chuyển tiếp"
   của Luật BHXH, **Then** Điều đúng vào top-k cao hơn hoặc bằng kho v2 (không tụt).

### User Story 2 — Câu hỏi nêu bối cảnh luật/lĩnh vực (P2)
Người dùng hỏi "theo luật bảo hiểm thất nghiệp…", "quy định lao động về…". Tiền tố tên luật/lĩnh vực
trong vector giúp khớp đúng họ văn bản.
**Independent Test**: tập con câu hỏi có nêu lĩnh vực; so độ phủ gold v2 vs v3.
**Acceptance Scenarios**:
1. **Given** kho v3, **When** hỏi nêu tên lĩnh vực, **Then** độ phủ gold ≥ v2.

### Edge Cases
- ⚠️ Tiền tố dài làm **loãng** phần nội dung Điều (vector bị tên Chương chi phối) → phải so cả bản
  tiền tố **ngắn** (số hiệu + tên Điều) và bản **đủ** (thêm Chương).
- ⚠️ Điều không thuộc Chương nào (một số Nghị định phẳng) → tiền tố bỏ phần Chương, không để trống kỳ cục.
- ⚠️ Ngưỡng tương đồng `SIMILARITY_THRESHOLD=0.60` tinh chỉnh cho kho v2; tiền tố chung làm các Điều
  cùng luật gần nhau hơn → ngưỡng có thể phải chỉnh, phải kiểm lại.
- ⚠️ Phiên bản theo thời gian (spec 004): mỗi phiên bản Điều vẫn là một vector riêng mang `tu`/`den`;
  tiền tố **không** được phá vỡ bộ lọc ngày (id vẫn `…@tu`, metadata giữ nguyên).

## 2. Requirements

### Functional Requirements
- **FR-001**: Hệ thống phải dựng được **văn bản-để-embed** cho mỗi phiên bản Điều = `tiền_tố + "\n\n" +
  nội_dung_Điều`, trong đó `nội_dung_Điều` **giữ nguyên** như kho v2.
- **FR-002**: Tiền tố **tất định**, sinh từ dữ liệu cấu trúc sẵn có; **không** gọi LLM; cùng đầu vào →
  cùng tiền tố.
- **FR-003**: Hai biến thể tiền tố, chọn bằng cấu hình (`<tên văn bản>` đã gồm loại, vd "Luật Bảo
  hiểm xã hội"; `<tiêu đề Điều>` = dòng đầu nội dung Điều, dạng "Điều N. …"):
  - `ngan`: `"<tên văn bản> <số hiệu> — <tiêu đề Điều>"`
  - `du`: thêm `" › Chương <n>. <tiêu đề Chương>"` khi Điều có Chương.
- **FR-004**: Chỉ **văn bản đem embed** đổi; **văn bản đưa vào prompt** (ngữ cảnh trả lời) và metadata
  (`tu`/`den`/`so_hieu`/`so_dieu`) **giữ nguyên** — không tốn thêm context khi sinh, không phá lọc ngày.
- **FR-005**: Dựng kho thử **riêng** (vd `CHROMA_PERSIST_DIR=./chroma_db_v3`); **không** đè kho v2.
  Quy trình dựng phải **từ chối** ghi vào thư mục kho v2.
- **FR-006**: Có bộ đo A/B offline (không gọi mô hình sinh): cùng bộ câu hỏi, chạy truy hồi trên v2 và v3,
  báo độ phủ gold / Recall@k / MRR **tách theo bộ** (dev thời điểm, 20 câu đa-điều, QA BHXH) và
  **tách soạn/thật** nếu có.
- **FR-007**: Kiểm lại `SIMILARITY_THRESHOLD` trên v3 (quét vài mức), báo mức tốt nhất; không vá cứng.

### Key Entities
- **Văn bản-để-embed**: chuỗi text đưa vào embedder; khác với **nội dung Điều** (đưa vào prompt).
- **Tiền tố**: phần đầu tất định mô tả vị trí Điều trong hệ thống văn bản.
- **Kho v3**: Chroma collection song song v2, cùng id/metadata, khác ở vector (vì text embed khác).

## 3. 🎯 Success Criteria (đo được)
- **SC-001**: Trên **cả** bộ dev thời điểm **và** bộ 20 câu đa-điều **và** QA BHXH, độ phủ gold của v3
  (bản thắng trong 2 biến thể) **≥ v2**; ít nhất **một** bộ tăng ≥ 3 điểm phần trăm.
- **SC-002**: Không bộ nào tụt quá 1 điểm phần trăm so với v2 (không đánh đổi âm thầm).
- **SC-003**: Kết quả tách **soạn/thật** không mâu thuẫn dấu (không phải tăng trên câu soạn nhưng giảm
  trên câu thật) — nếu mâu thuẫn, **không adopt**, ghi lại.
- **SC-004**: Lọc theo ngày (spec 004) vẫn đúng trên v3: kiểm gold dev/test đều truy được và đúng phiên bản.

## 4. 💡 Assumptions
- Dữ liệu cấu trúc (số hiệu, tên văn bản, số/tên Chương, số/tiêu đề Điều) đã có trong pipeline dựng
  phiên bản (spec 004 `build_versions`) hoặc parser cấu trúc — cần xác minh khi implement, không bịa.
- Tên văn bản ngắn gọn lấy từ nguồn tin cậy (slug vbpl.vn trong `corpus_manifest.json`), **không** đoán.
- Embedder `bge-m3` xử lý tiền tố tiếng Việt bình thường; độ dài tiền tố < ~40 token, không tràn.

## 5. 🚫 Ngoài phạm vi (Out of scope)
- Biến thể dùng **LLM sinh ngữ cảnh** cho từng chunk (bản gốc Anthropic) — để lần sau, cần prompt caching.
- Vector cấp **Khoản** (đã thử, âm tính — xem research 3c).
- BM25 / rank fusion (đã thử, âm tính — ROADMAP).
- Đổi mô hình embedding.

## 6. Phụ thuộc & rủi ro
- Phải dựng lại toàn bộ vector kho thử (~2 nghìn Điều) → chạy ở máy có GPU; **cần người dùng duyệt**
  trước khi dựng (ràng buộc CLAUDE.md: không tự dựng kho nặng).
- Nếu cả hai biến thể đều không vượt v2 → kết luận **âm tính**, ghi số vào `research.md` như 3c, đóng nhánh.
