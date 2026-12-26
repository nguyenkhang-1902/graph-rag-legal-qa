# Feature Specification: Bộ đề đánh giá sản phẩm & đo độ phủ kho từ câu hỏi thật

**Feature Branch**: `007-eval-coverage` (cắt từ `004-temporal-versioning`) | **Created**: 2026-12-26 | **Status**: ✅ Đã duyệt thiết kế (nk-think, Q1–Q15)
**Bối cảnh**: các bộ đề hiện có nhỏ (30 / 110 / 255 câu) nên khoảng tin cậy rộng (QA 86.4% trên 110 câu thực chất là ~79–92%). Chưa câu nào có nhãn do người duyệt. Kho 24 văn bản chưa từng được đo **độ phủ**: không biết bao nhiêu % câu người lao động hỏi thật có văn bản căn cứ trong kho. Spec này làm 2 việc dùng chung một kho câu hỏi thật: **A** mở bộ đề lên ~330 câu, **B** đo độ phủ và chỉ ra văn bản cần thêm.

> [!NOTE]
> Hướng **nghiên cứu Graph RAG** được tạm gác, lưu tại [`docs/nghien-cuu/huong-nghien-cuu-graph-rag.md`](../../docs/nghien-cuu/huong-nghien-cuu-graph-rag.md). Spec này thuần hướng **sản phẩm**.

> [!IMPORTANT]
> 📌 **Quyết định đã chốt (nk-think 2026-12-26):**
> 1. **Mục đích:** ra quyết định nội bộ, sai số ~±5 điểm ở test → **test 250 câu, dev 80 câu** (Q1).
> 2. **Một kho câu thật dùng chung A + B**, thu và gán nhãn một lần (Q2).
> 3. **Nguồn:** câu "Đã trả lời" từ Hỏi–Đáp BHXH Việt Nam + tài liệu hỏi đáp chính thống; viết lại, ẩn danh, lưu URL; lấy mẫu **ngẫu nhiên theo chuyên mục**, không ưu tiên câu có mốc thời gian (Q3). Chỉ lấy câu đăng **từ 01/7/2025**, trừ khi quy định liên quan không đổi (Q11).
> 4. **Định dạng:** câu hỏi tự do; không mở rộng đúng/sai, trắc nghiệm. Bộ 110 câu cũ giữ làm mốc lịch sử (Q4).
> 5. **Độ phủ (B) = nhãn tĩnh "văn bản căn cứ cần có"**, không chạy model. Chạy bot chỉ để phân loại lý do từ chối (Q5).
> 6. **Phạm vi sản phẩm:** BHXH, lao động, tiền lương, thuế TNCN từ tiền lương **+ BHYT, TNLĐ–BNN, bảo hiểm thất nghiệp** (Q6).
> 7. **Người duyệt:** Khang duyệt **60–80 câu lõi vàng** (~4–5 giờ); nhãn chưa duyệt luôn gắn cờ "nháp" (Q7).
> 8. **Chấm điểm:** chỉ số tự động là chính; giám khảo LLM là phụ và phải đo độ khớp với người trên lõi vàng trước khi được báo cáo (Q8).
> 9. **11 chủ đề, sàn 20 câu/chủ đề**, phần còn lại theo tỉ lệ câu thật; giữ ~10% câu ngoài phạm vi (Q10; chủ đề 11 `thu_nop_so_the` thêm 2026-12-26 sau spike T001).
> 10. **Ngưỡng thêm văn bản:** căn cứ của **≥3% câu trong phạm vi** hoặc **≥20% câu một chủ đề**, và đang còn hiệu lực; thêm **theo lô ≤5 văn bản**, đo lại sau mỗi lô (Q12).
> 11. **Thu thập:** spike trước (trang BHXH hiện chặn mạng phát triển); crawler lịch sự chỉ khi điều khoản cho phép, nếu không thì bán thủ công + nguồn dự phòng (Q13).
> 12. **Đáp án tham chiếu** = câu trả lời chính thức của cơ quan (rút 2–4 ý bắt buộc + Điều được dẫn); không có thì Claude soạn nháp chờ duyệt (Q14).
> 13. **Lịch chạy:** dev chạy tự do; **test chỉ chạy ở mốc** (baseline, sau mỗi lô văn bản, trước release), qua đêm trên máy 32GB; test **đóng băng** sau baseline (Q15).

---

## 👥 User Scenarios & Testing

### User Story 1 — Biết kho thiếu văn bản nào (Priority: P1)
Người phát triển muốn biết trong câu người lao động hỏi thật, bao nhiêu % có đủ văn bản căn cứ trong kho, và nếu thiếu thì thiếu văn bản nào trước.

**Why this priority**: đây là lỗ hổng chưa từng được đo; hệ thống hiện từ chối an toàn nhưng không biết bao nhiêu câu bị từ chối **oan** vì thiếu văn bản.
**Independent Test**: chạy lệnh tính độ phủ trên kho câu thật đã gán nhãn → nhận tỉ lệ phủ (kèm khoảng tin cậy) theo từng chủ đề và danh sách văn bản thiếu xếp theo số câu cần, không gọi model.

**Acceptance Scenarios**:
1. **Given** câu trong phạm vi có mọi văn bản căn cứ nằm trong kho, **When** tính độ phủ, **Then** câu được tính là "được phủ".
2. **Given** một văn bản là căn cứ của ≥3% câu trong phạm vi (hoặc ≥20% câu một chủ đề) và đang còn hiệu lực, **When** lập danh sách thiếu, **Then** văn bản đó có cờ "ứng viên thêm vào kho".
3. **Given** văn bản thiếu đã hết hiệu lực, **When** lập danh sách, **Then** không gắn cờ ứng viên, ghi lý do.
4. **Given** câu ngoài phạm vi, **When** tính độ phủ, **Then** câu không vào mẫu số.

### User Story 2 — Con số chất lượng đáng tin (Priority: P1)
Người phát triển muốn đo chất lượng trả lời trên bộ đề đủ lớn, giống câu người dùng thật, có khoảng tin cậy, và test không bị "luyện đề".

**Independent Test**: chạy eval trên dev → báo cáo theo chủ đề × nguồn (thật / soạn), mỗi chỉ số kèm khoảng tin cậy 95%.

**Acceptance Scenarios**:
1. **Given** bộ test đã khóa sha256, **When** file test bị sửa, **Then** lệnh eval từ chối chạy.
2. **Given** điểm câu soạn cao hơn câu thật quá 10 điểm, **When** báo cáo, **Then** gắn cờ "nghi điểm ảo".
3. **Given** câu ngoài phạm vi hoặc không được phủ, **When** hệ thống từ chối, **Then** tính là trả lời đúng.
4. **Given** chạy lại khi đã có cache, **When** dùng `--resume`, **Then** không gọi lại model cho câu đã có phản hồi.

### User Story 3 — Biết vì sao một câu bị từ chối (Priority: P2)
Với câu được phủ mà hệ thống vẫn từ chối hoặc trả lời thiếu, người phát triển muốn biết nguyên nhân: thiếu văn bản, truy hồi trượt, hay do model.

**Independent Test**: từ phản hồi `/chat` đã cache của bộ dev → mỗi câu thất bại được gán đúng một trong 3 nhóm.

**Acceptance Scenarios**:
1. **Given** Điều gold không có trong ngữ cảnh truy hồi, **When** phân loại, **Then** nhóm "truy hồi trượt".
2. **Given** Điều gold có trong ngữ cảnh nhưng không được trích, **When** phân loại, **Then** nhóm "model".

### User Story 4 — Thêm văn bản theo lỗ hổng đo được (Priority: P2)
Người phát triển thêm một lô văn bản ứng viên và thấy ngay độ phủ và chất lượng thay đổi thế nào.

**Independent Test**: thêm lô ≤5 văn bản → tính lại độ phủ (không cần model) và chạy test → báo cáo trước/sau trên cùng bộ câu.

### Edge Cases
- ⚠️ Câu trả lời chính thức dẫn **luật cũ** (đăng trước 01/7/2025): chỉ giữ khi quy định không đổi, ghi rõ trong nhãn.
- ⚠️ Câu hỏi chứa tên, số điện thoại, số CCCD, địa chỉ cụ thể: phải được viết lại; validator chặn.
- ⚠️ Câu trả lời chính thức không dẫn văn bản căn cứ: Claude soạn nhãn nháp, đưa vào lượt duyệt.
- ⚠️ Câu hỏi nhiều ý thuộc 2 chủ đề: gán chủ đề chính, ghi chủ đề phụ.
- ⚠️ Trang nguồn không truy cập được: dùng nguồn dự phòng, ghi tỉ lệ nguồn trong báo cáo.

---

## 📋 Requirements

### Functional Requirements

**Kho câu hỏi & nhãn**
- **FR-001**: Mỗi câu MUST có: id, nguồn (`that`/`soan`), URL + ngày đăng (câu thật), chủ đề (1 trong 11), phạm vi (`trong`/`ngoai`), câu hỏi đã viết lại, danh sách văn bản căn cứ (số hiệu, Điều nếu có), ý bắt buộc, dấu hiệu sai (tùy chọn), Điều gold, trạng thái nhãn (`nhap`/`da_duyet`).
- **FR-002**: Validator MUST từ chối câu chứa thông tin định danh (điện thoại, email, số CCCD/BHXH, họ tên đầy đủ kèm địa chỉ).
- **FR-003**: Validator MUST từ chối câu thật đăng trước 2025-07-01 trừ khi có cờ `quy_dinh_khong_doi` kèm lý do.
- **FR-004**: Câu soạn MUST qua lọc rò chữ (n-gram với nguyên văn kho) và lọc trùng như spec 004.
- **FR-005**: Chỉ lưu câu hỏi đã viết lại và tóm tắt ý chính của câu trả lời chính thức; MUST NOT lưu nguyên văn câu trả lời dài.

**Độ phủ (B)**
- **FR-006**: Hệ thống MUST tính độ phủ = số câu trong phạm vi có **mọi** văn bản căn cứ trong kho / tổng câu trong phạm vi, tổng và theo chủ đề, kèm khoảng tin cậy Wilson 95%.
- **FR-007**: Hệ thống MUST lập danh sách văn bản thiếu, xếp theo số câu cần, gắn cờ ứng viên theo ngưỡng Q12 và trạng thái hiệu lực.
- **FR-008**: Tính độ phủ MUST NOT gọi model.
- **FR-009**: Với câu được phủ mà thất bại, hệ thống MUST phân loại nguyên nhân: `thieu_van_ban` / `truy_hoi_truot` / `model`.

**Bộ đề & chấm (A)**
- **FR-010**: Bộ đề MUST chia dev 80 / test 250, phân tầng theo chủ đề × nguồn, thứ tự cố định theo hash(seed, id).
- **FR-011**: Bộ test MUST khóa bằng sha256; sửa sau baseline phải ghi errata và khóa lại.
- **FR-012**: Chỉ số tự động MUST gồm: tỉ lệ Điều gold được trích, tỉ lệ câu trích đủ gold, tỉ lệ câu chứa đủ ý bắt buộc (không chứa dấu hiệu sai), tỉ lệ từ chối đúng (câu ngoài phạm vi / không được phủ).
- **FR-013**: Mọi chỉ số MUST báo cáo kèm cỡ mẫu và khoảng tin cậy 95%, tách theo chủ đề và nguồn; gắn cờ nghi điểm ảo khi câu soạn cao hơn câu thật >10 điểm.
- **FR-014**: Giám khảo LLM MUST chỉ được báo cáo khi độ khớp với nhãn người trên lõi vàng đã được đo và ghi kèm.
- **FR-015**: Eval MUST hỗ trợ cache + `--resume` (không gọi lại model cho câu đã có phản hồi).

### Key Entities
- **Câu hỏi đánh giá**: một câu hỏi + nhãn (chủ đề, phạm vi, văn bản căn cứ, ý bắt buộc, Điều gold, trạng thái duyệt).
- **Danh sách văn bản trong kho**: ảnh chụp các văn bản kho đang có, số hiệu đã chuẩn hóa, kèm hiệu lực.
- **Báo cáo độ phủ**: tỉ lệ phủ + danh sách văn bản thiếu xếp hạng + cờ ứng viên.
- **Lô văn bản**: ≤5 văn bản thêm cùng lúc, có số đo trước/sau.

---

## 🎯 Success Criteria

- **SC-001**: Bộ đề có **≥330 câu** (dev ≥80, test ≥250); mỗi chủ đề **≥20 câu**; câu thật chiếm **≥60%**.
- **SC-002**: **≥60 câu lõi vàng** có trạng thái `da_duyet`, phủ đủ 11 chủ đề.
- **SC-003**: Có báo cáo độ phủ: tỉ lệ tổng + theo chủ đề (kèm khoảng tin cậy) và danh sách văn bản thiếu xếp hạng, tạo lại được bằng một lệnh, không gọi model.
- **SC-004**: Có **baseline test** cho mọi chỉ số FR-012, kèm khoảng tin cậy, ghi trong `research.md`.
- **SC-005**: **≥90%** câu được phủ mà thất bại trên dev được phân vào đúng một nhóm nguyên nhân.
- **SC-006**: Độ khớp giám khảo LLM ↔ người trên lõi vàng được đo và ghi; giám khảo chỉ dùng làm chỉ số phụ khi độ khớp ≥80%.
- **SC-007**: Lô văn bản đầu tiên có số đo trước/sau (độ phủ + test) trên cùng bộ câu.
- **SC-008**: **0 câu** chứa thông tin định danh người hỏi (validator xanh trên toàn bộ kho câu).

---

## 💡 Assumptions
- Mỗi câu chạy qua `/chat` mất ~54 giây (đo ở 004) → dev ~1h15, test ~3h45 trên máy 32GB.
- Ngưỡng 80% độ khớp giám khảo (SC-006) là **giá trị chọn**, chưa có cơ sở đo; xem lại sau khi có số đầu tiên.
- Câu trả lời chính thức của cơ quan BHXH được coi là đáp án tham chiếu; nếu spike T001 cho thấy câu trả lời không dẫn văn bản căn cứ, nhãn văn bản căn cứ do Claude soạn nháp và Khang duyệt.
- ⚠️ **[CẦN DUYỆT]** Quy tắc riêng số 1 trong `constitution.md` vẫn ghi phạm vi "Zalo corpus" (lỗi thời từ sau pivot) và chưa có BHYT/TNLĐ–BNN/thất nghiệp. Spec này không tự sửa hiến pháp; đề xuất sửa ở T016.

## 🚫 Ngoài phạm vi
- Thí nghiệm nghiên cứu về vai trò đồ thị (xem file hướng nghiên cứu).
- Đổi model sinh (Vi-Qwen2) và mọi thay đổi pipeline trả lời: spec này chỉ **đo**, chỉ thêm văn bản vào kho ở US4.
- Bộ đề đạt mức công bố học thuật (400+ câu, nhiều người duyệt).
