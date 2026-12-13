# Feature Specification: Tách câu hỏi nhiều ý — trả lời từng ý (độc lập) & theo chuỗi (nối tiếp)
**Feature Branch**: `003-multi-part-question-decomposition` | **Created**: 2026-12-13 | **Status**: 🚧 Draft — ⏸️ chờ duyệt

> [!NOTE]
> Bối cảnh (số đo trong `specs/002-multihop-eval-cross-doc/research.md`, eval 69 hội thoại):
> - Lượt **nhiều ý**: retrieval đưa đúng Điều vào ngữ cảnh **85%** nhưng chỉ **44%** lượt trích ĐỦ gold → nút thắt là 7b phải ôm nhiều ý trong MỘT lần sinh, không phải tìm kiếm.
> - 7b hay viết "Chưa tìm thấy … về <ý>" ngay sau khi vừa trả lời ý đó (≈13/23 câu đã soát). NLI và hội đồng judge nhỏ **không** phát hiện được (~50%) → phải sửa **tận gốc ở khâu sinh**.
> - Người dùng thật hay hỏi 2–3 ý/lần; có loại ý **độc lập** ("làm hầm lò tối đa mấy tiếng/ngày **và** nghỉ phép bao nhiêu ngày") và loại **nối tiếp** (ý sau cần kết quả ý trước: "nghỉ việc được trợ cấp gì → mức tính sao → sau đó đóng tự nguyện được không").
>
> Tham khảo: Question Decomposition for RAG (Ammann et al., ACL 2025), Least-to-Most / Self-Ask (ý nối tiếp), Adaptive-RAG (phân luồng theo độ phức tạp), Chain-of-Verification (soát từng ý).

## 🎯 Mục tiêu & phi-mục-tiêu
- ✅ Câu hỏi nhiều ý ĐỘC LẬP: tách → tìm Điều riêng cho từng ý → trả lời từng ý → ghép.
- ✅ Câu hỏi nhiều ý NỐI TIẾP: trả lời lần lượt, mang kết quả ý trước + **hồ sơ tình huống** sang ý sau.
- ✅ Câu từ chối chỉ gắn đúng ý thiếu căn cứ (không còn "trả lời rồi lại từ chối").
- ✅ Câu hỏi 1 ý: **không đổi hành vi, không chậm thêm**.
- ❌ KHÔNG thêm model vào luồng chạy thật (máy 6GB VRAM chỉ chứa qwen2.5:7b); KHÔNG đổi vector store/graph; KHÔNG làm streaming/UI (ghi nhận làm sau).

## User Scenarios & Testing (mandatory)

### User Story 1 — Câu hỏi nhiều ý độc lập được trả lời đủ từng ý (Priority: P1)
Người lao động hỏi 2–4 ý không phụ thuộc nhau trong 1 tin nhắn; câu trả lời có từng phần rõ ràng cho từng ý, mỗi phần có trích dẫn riêng hoặc nói rõ ý đó chưa có quy định.
- **Why this priority**: loại phổ biến nhất trong eval (36 lượt "nhiều ý"), điểm thấp nhất sau "giải thích lại".
- **Independent Test**: chạy eval `--sets longconv --ids <các lượt nhiều ý>` + `--sets multipart` → so trích ĐỦ / "Ý ĐƯỢC TRẢ LỜI" với baseline.
- **Acceptance Scenarios**:
  1. **Given** câu "hầm lò làm tối đa mấy tiếng/ngày và nghỉ phép mấy ngày", **When** gửi /chat, **Then** câu trả lời có 2 phần, mỗi phần trích Điều đúng của ý đó.
  2. **Given** 1 trong 3 ý không có căn cứ trong kho, **When** gửi /chat, **Then** 2 phần có trích dẫn + 1 phần ghi "Chưa tìm thấy quy định cụ thể trong dữ liệu về <ý đó>"; KHÔNG có dòng từ chối ở phần đã trả lời.
  3. **Given** câu hỏi 1 ý, **When** gửi /chat, **Then** đi đúng luồng cũ (không gọi bước tách), kết quả và thời gian như trước.

### User Story 2 — Câu hỏi nối tiếp được giải theo chuỗi (Priority: P2)
Ý sau dùng kết quả ý trước (vd "bao nhiêu tuổi được nghỉ hưu → tỷ lệ lương hưu của chú tính sao").
- **Why this priority**: sai ở bước đầu sẽ kéo sai cả chuỗi; cần US1 chạy ổn trước.
- **Independent Test**: bộ ~20 câu nối tiếp mới (US3) → trích ĐỦ + kiểm tay số liệu chuỗi.
- **Acceptance Scenarios**:
  1. **Given** "sinh 1968, đóng 28 năm, bao nhiêu tuổi nghỉ hưu và lương hưu tính sao", **When** gửi /chat, **Then** ý 2 dùng đúng mốc tuổi/số năm từ ý 1 và hồ sơ (năm sinh, số năm đóng), có trích Điều cho cả hai.
  2. **Given** ý 1 không có căn cứ, **When** giải chuỗi, **Then** ý phụ thuộc ghi rõ "không xác định được vì thiếu căn cứ cho <ý 1>" thay vì đoán.

### User Story 3 — Đo được: bộ eval nối tiếp + độ chính xác phân luồng (Priority: P3)
- Gán nhãn `doc_lap` / `noi_tiep` cho 36 lượt "nhiều ý" hiện có; soạn thêm ~20 câu nối tiếp (theo prompt soạn của 002).
- Đo độ chính xác bộ phân luồng (đơn / độc lập / nối tiếp) trên toàn bộ lượt có gold.

### Edge Cases
- ⚠️ Câu dài nhưng chỉ 1 ý (kể lể hoàn cảnh rồi hỏi 1 câu) → phải đi luồng 1 ý.
- ⚠️ > 4 ý → gộp các ý cuối / trả lời 4 ý đầu + nhắc người dùng hỏi tiếp phần còn lại.
- ⚠️ Ý cần TÍNH (thuế, tuổi hưu) → bộ tính tất định (`route_calculation`) chạy theo TỪNG ý.
- ⚠️ Có lịch sử hội thoại → bước tách chạy SAU condense (câu đã độc lập).
- ⚠️ Bước tách trả JSON lỗi / timeout → rơi về luồng 1 ý cũ (không làm hỏng câu trả lời).

## Requirements (mandatory)
### Functional Requirements
- **FR-001**: System MUST phân luồng câu hỏi thành `don` / `doc_lap` / `noi_tiep`; luồng `don` giữ nguyên pipeline hiện tại.
- **FR-002**: System MUST chỉ gọi LLM phân tích khi bộ lọc rẻ (luật: nhiều dấu "?", liên từ "và/còn/hay/với lại", độ dài) nghi ngờ có nhiều ý — câu 1 ý không tốn thêm lời gọi.
- **FR-003**: Với `doc_lap`, System MUST tìm Điều (entry point + graph + rerank) RIÊNG cho từng ý và sinh câu trả lời từng ý với ngữ cảnh của ý đó.
- **FR-004**: Với `noi_tiep`, System MUST giải lần lượt, đưa câu trả lời rút gọn của các ý trước + hồ sơ tình huống vào truy vấn và prompt của ý sau.
- **FR-005**: System MUST rút **hồ sơ tình huống** (đối tượng/diện pháp lý, giới tính, năm sinh, số năm đóng, loại HĐ, mốc thời gian) trong cùng lời gọi phân tích và đưa vào mọi ý.
- **FR-006**: Câu từ chối MUST chỉ nằm trong phần của ý thiếu căn cứ; hậu xử lý từ chối hiện có (`_drop_bare_refusal`) áp theo TỪNG phần.
- **FR-007**: Response MUST giữ nguyên schema hiện tại (`answer`, `cited_article_ids`, `citation_path`, nhãn căn cứ...) — `cited_article_ids`/`citation_path` là hợp các phần; thêm trường tùy chọn `parts` (ý, loại luồng).
- **FR-008**: Mọi lỗi ở bước tách MUST rơi về luồng 1 ý (graceful degradation, constitution Điều 7).
- **FR-009**: Bật/tắt qua cờ cấu hình (`DECOMPOSE_ENABLED`) để A/B trong eval.

### Key Entities
- **Phân tích câu hỏi**: loại luồng, danh sách ý (tối đa 4, mỗi ý là câu hỏi độc lập đầy đủ), hồ sơ tình huống.
- **Phần trả lời**: ý, ngữ cảnh riêng, câu trả lời, trích dẫn, có/không từ chối.

## 🎯 Success Criteria (mandatory)
- **SC-001**: Lượt "nhiều ý" trích ĐỦ gold **44% → ≥ 60%** (36 lượt longconv); "Ý ĐƯỢC TRẢ LỜI" bộ multipart không giảm.
- **SC-002**: Câu 1 ý: trích ĐỦ không giảm quá mức nhiễu (~5 điểm) và thời gian trả lời tăng ≤ 5%.
- **SC-003**: Câu nhiều ý: thời gian trả lời ≤ **1,8×** hiện tại (hiện ~60 giây).
- **SC-004**: Từ chối tự mâu thuẫn ("trả lời rồi lại từ chối cùng ý") giảm ≥ 50% trên mẫu soát tay.
- **SC-005**: Bộ phân luồng đúng ≥ 85% trên lượt đã gán nhãn; câu 1 ý bị đưa nhầm sang luồng nhiều ý ≤ 5%.
- **SC-006**: Ngoài phạm vi vẫn từ chối đúng 8/8; 0 lỗi/timeout mới.

## 💡 Assumptions
- Tối đa 4 ý/câu (đủ cho đa số câu thật; >4 hiếm).
- Lời gọi phân tích dùng chính qwen2.5:7b (JSON schema của Ollama) — không thêm model vào luồng chạy thật.
- Per-ý: bỏ HyDE nếu cần để giữ SC-003 (HyDE tốn 1 lời gọi LLM/ý); quyết bằng đo A/B ở plan.
- Ngữ cảnh mỗi ý cắt nhỏ hơn (~5 Điều) để prompt ngắn → sinh nhanh hơn.
- Streaming từng ý (giảm cảm giác chờ) để sau — API hiện không streaming.
