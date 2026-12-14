# Feature Specification: Phiên bản điều luật theo thời gian & truy hồi theo ngày áp dụng

**Feature Branch**: `004-temporal-versioning` | **Created**: 2026-12-14 | **Status**: 🚧 Draft — chờ duyệt
**Bối cảnh**: hệ thống hiện chỉ biết văn bản "còn/hết hiệu lực" ở cấp văn bản và chỉ cảnh báo, không lọc. Luật sửa đổi một phần (vd Luật 51/2024 sửa Luật BHYT 2008) nằm trong một khối "Điều 1" dài 45.328 ký tự → điều bị sửa vẫn được trích theo bản gốc (tỷ lệ trích đúng 4%). Kho chỉ có luật hiện hành nên không trả lời đúng được sự việc xảy ra trước khi luật đổi.

> [!IMPORTANT]
> 📌 **Quyết định đã chốt (brainstorming 2026-12-14):**
> 1. Phạm vi lịch sử **(b)** — luật hiện hành + các bản sửa đổi + **một thế hệ luật liền trước**.
> 2. Ngày áp dụng do **LLM xác định** từ câu hỏi (thời điểm phát sinh quyền lợi/nghĩa vụ), mặc định hôm nay.
> 3. Không nêu mốc + điều luật vừa đổi → trả lời theo luật hiện hành **kèm cảnh báo chuyển tiếp** (cửa sổ 24 tháng, cấu hình được).
> 4. Kiến trúc **Phương án 1** — mỗi Điều nhiều phiên bản có khoảng hiệu lực, lọc theo ngày ngay trong truy vấn. Phương án chia kho theo năm bị loại (luật đổi giữa năm, nhân bản ~10× dữ liệu, không tiết kiệm thời gian thật — xem §8).

---

## 👥 User Scenarios & Testing

### User Story 1 — Luôn trả lời theo đúng bản luật đang có hiệu lực (Priority: P1)
Người lao động hỏi về một quy định đã bị sửa từng khoản; hệ thống trích **bản đã sửa**, không trích bản gốc cũ.

**Why this priority**: đây là lỗi đang xảy ra (trích bản chưa sửa mà không cảnh báo).
**Independent Test**: hỏi về Điều 22 Luật BHYT với ngày áp dụng hôm nay → trích dẫn là phiên bản sửa đổi bởi Luật 51/2024.

**Acceptance Scenarios**:
1. **Given** Điều X có 2 phiên bản (gốc đến 30/6/2025, sửa đổi từ 01/7/2025), **When** hỏi không nêu mốc, **Then** ngữ cảnh chỉ chứa phiên bản sửa đổi và trích dẫn ghi "sửa đổi bởi …".
2. **Given** câu hỏi không nêu mốc và phiên bản đang dùng bắt đầu trong 24 tháng gần đây, **When** trả lời, **Then** có cảnh báo chuyển tiếp nêu ngày đổi và quy định trước đó (nếu sửa từng khoản) hoặc tên luật trước đó (nếu thay toàn bộ).
3. **Given** câu hỏi không nhắc thời gian, **When** xử lý, **Then** không phát sinh thêm lời gọi LLM nào.

### User Story 2 — Trả lời theo luật tại thời điểm sự việc (Priority: P1)
Người hỏi nêu thời điểm sự việc trong quá khứ; hệ thống áp dụng luật có hiệu lực tại thời điểm đó.

**Independent Test**: "Tôi nghỉ việc tháng 3/2025, trợ cấp thất nghiệp thế nào?" → trích Luật Việc làm 2013, dòng đầu "Áp dụng quy định tại thời điểm 03/2025".

**Acceptance Scenarios**:
1. **Given** câu nêu nhiều mốc ("đóng từ 2010, nghỉ hưu 6/2025"), **When** xác định ngày, **Then** chọn mốc phát sinh quyền lợi (6/2025).
2. **Given** câu chỉ nêu năm và trong năm có điều liên quan bị đổi, **When** trả lời, **Then** có cảnh báo mốc ước lượng và nhãn tối đa 🟡.
3. **Given** ngày áp dụng trước mốc dữ liệu sớm nhất, **When** trả lời, **Then** trả câu cố định "Hệ thống chỉ có dữ liệu pháp luật từ ngày …" (không gọi LLM sinh).
4. **Given** LLM trả ngày không hợp lệ/lỗi, **When** xử lý, **Then** dùng hôm nay, không lỗi 500.

### User Story 3 — Kho dữ liệu có phiên bản, dựng lại an toàn (Priority: P1)
Người vận hành chạy một lệnh dựng kho; luật sửa đổi được tách thành bản vá và ghép thành phiên bản; dữ liệu sai thì dừng.

**Independent Test**: dựng kho trên Neo4j/Chroma riêng → báo cáo: 0 lỗi toàn vẹn, độ phủ bản vá, tỷ lệ khớp văn bản hợp nhất.

**Acceptance Scenarios**:
1. **Given** khoản sửa đổi không khớp mẫu nào, **When** dựng kho, **Then** khoản đó vào danh sách "chờ xử lý tay" và bản dựng bị đánh dấu chưa hoàn chỉnh (không bỏ qua lặng lẽ).
2. **Given** hai phiên bản của cùng Điều chồng/hở khoảng, hoặc thiếu ngày bắt đầu, **When** dựng kho, **Then** dừng với thông báo chỉ rõ Điều lỗi.
3. **Given** kho mới dựng xong, **When** chưa chuyển cấu hình, **Then** kho cũ và mọi tiến trình đang chạy không bị ảnh hưởng (blue/green).

### User Story 4 — Đo được "không đè tài liệu cũ" (Priority: P2)
Có bộ eval câu hỏi theo thời điểm với đáp án sinh từ bảng phiên bản; chạy được trên tập phát triển và tập kiểm tra tách biệt.

### ⚠️ Edge Cases
- Luật có hiệu lực **từng phần ở các ngày khác nhau** → ghi đè ngày cấp Điều trong danh mục nguồn.
- Bản vá trỏ tới **văn bản không có trong kho** → ghi nhận, bỏ qua có báo cáo.
- Điều hàng xóm trên đồ thị **đã hết hiệu lực** tại ngày áp dụng → loại khỏi ngữ cảnh.
- **Bộ tính** (thuế TNCN, tuổi hưu) ngoài khoảng thời gian bộ tính đúng → không dùng bộ tính, LLM trả lời từ điều luật kèm cảnh báo.
- Ngày áp dụng **ở tương lai** → áp luật đã ban hành có hiệu lực tại ngày đó.
- Câu hỏi **so sánh hai thời kỳ** → ngoài phạm vi lần này (mỗi câu một ngày áp dụng); ghi hạn chế.

---

## 📋 Requirements

### Functional Requirements

**Dữ liệu**
- **FR-001**: Mỗi Điều (`Article`, giữ nguyên danh tính và trích dẫn) có ≥1 **phiên bản** (`ArticleVersion`): `version_id = <article_id>@<YYYYMMDD bắt đầu>`, `tu`, `den` (rỗng = còn hiệu lực), `nguon` ∈ {goc, sua_doi, vbhn}.
- **FR-002**: Quan hệ `Article -[HAS_VERSION]-> ArticleVersion`; `Article(điều sửa đổi) -[AMENDS {ngay, khoan, loai ∈ sua_doi|bo_sung|bai_bo|thay_cum_tu}]-> ArticleVersion`.
- **FR-003**: Chroma lưu **1 vector/phiên bản**, id = `version_id`, metadata `article_id`, `doc_id`, `so_dieu`, `tu`, `den` dạng số nguyên `YYYYMMDD` (`den` còn hiệu lực = 99991231).
- **FR-004**: Điều "đi sửa luật khác" **không** vào kho vector; nội dung đã được rải vào phiên bản của điều bị sửa; vẫn giữ trong Neo4j để truy nguồn.
- **FR-005**: Không xoá/ghi đè nội dung cũ; luật mới chỉ đóng khoảng phiên bản cũ và mở phiên bản mới. "Bãi bỏ" chỉ đóng.

**Nạp kho**
- **FR-010**: Danh mục nguồn dạng file dữ liệu (không nằm trong code): URL, vai trò (gốc / sửa đổi / bị thay toàn bộ bởi …), ghi đè ngày hiệu lực cấp văn bản hoặc cấp Điều.
- **FR-011**: Bổ sung thế hệ luật liền trước: Luật BHXH 58/2014, BLLĐ 10/2012, Luật Việc làm 38/2013 và các nghị định hướng dẫn chính (chốt danh sách ở plan).
- **FR-012**: Mọi văn bản phải có ngày hiệu lực (từ tab "Thuộc tính" vbpl hoặc ghi đè); thiếu → dừng.
- **FR-013**: Bộ tách bản vá dựa trên quy tắc (không LLM) cho các mẫu: thay Điều, thay khoản, sửa lồng a)/b), bổ sung khoản/Điều, bãi bỏ, thay cụm từ. Không khớp → danh sách chờ xử lý tay.
- **FR-014**: Bộ ghép áp bản vá theo thứ tự ngày ở cấp khoản; văn bản bị thay toàn bộ → đóng mọi phiên bản tại ngày luật mới hiệu lực.
- **FR-015**: Kiểm tra toàn vẹn chặn cứng: khoảng chồng/hở, thiếu ngày, bản vá trỏ khoản không tồn tại.
- **FR-016**: Đối chiếu với văn bản hợp nhất (nơi có) theo từng Điều, xuất báo cáo khớp/lệch. VBHN chỉ dùng để kiểm, không làm nguồn phiên bản.
- **FR-017**: Dựng vào kho tách biệt (thư mục Chroma + Neo4j riêng); chuyển bằng cấu hình.

**Truy hồi**
- **FR-020**: Bộ lọc rẻ (regex mốc thời gian) quyết định có gọi LLM xác định ngày hay không; không khớp → hôm nay.
- **FR-021**: Xác định ngày bằng 1 lời gọi LLM JSON `{ngay_ap_dung, su_kien}`; quy tắc "thời điểm phát sinh quyền lợi/nghĩa vụ"; mốc tương đối theo hôm nay; chỉ nêu năm → ngày ước lượng (chốt cách ước lượng ở plan) và `nguon_ngay = uoc_luong`; lỗi → hôm nay.
- **FR-022**: Bước viết lại câu hỏi giữ mốc thời gian từ lịch sử hội thoại.
- **FR-023**: Truy vấn vector lọc `tu ≤ ngày < den`; mã phiên bản ánh xạ về mã Điều cho trích dẫn.
- **FR-024**: Duyệt đồ thị chỉ giữ Điều có phiên bản hiệu lực tại ngày áp dụng; nội dung đưa LLM là nội dung của phiên bản đó.
- **FR-025**: Bộ tính khai báo khoảng thời gian áp dụng; ngoài khoảng → không định tuyến tới bộ tính.

**Trả lời**
- **FR-030**: Dòng đầu luôn có ngày áp dụng và nguồn ngày (mặc định / theo câu hỏi / ước lượng) — do code thêm.
- **FR-031**: Cảnh báo chuyển tiếp khi không nêu mốc và Điều được trích có phiên bản bắt đầu trong `TRANSITION_WARNING_MONTHS` (mặc định 24); sửa từng khoản → trích khoản cũ; thay toàn bộ → nêu luật trước đó + gợi ý hỏi kèm thời điểm. Do code thêm, không bịa nội dung cũ.
- **FR-032**: Cảnh báo mốc ước lượng khi chỉ nêu năm và năm đó có thay đổi; nhãn tối đa 🟡.
- **FR-033**: Trích dẫn kèm phiên bản khi không phải bản hiện hành hoặc là bản sửa đổi.
- **FR-034**: Ngoài vùng dữ liệu → câu cố định, không gọi LLM sinh.
- **FR-035**: Lời nhắc sinh thêm đúng 1 dòng "bản có hiệu lực tại {ngày}".
- **FR-036**: API `/chat` thêm `ngay_ap_dung`, `nguon_ngay`, `canh_bao_chuyen_tiep`; mỗi phần tử `citation_path` thêm `version_id`, `tu`, `den`. Giao diện web không bắt buộc sửa.

### 🗂️ Key Entities
- **Article (Điều)**: danh tính cố định của một Điều trong một văn bản; đơn vị trích dẫn.
- **ArticleVersion (Phiên bản)**: nội dung của Điều trong một khoảng hiệu lực liên tục; đơn vị truy hồi.
- **Patch (Bản vá)**: một thay đổi do một khoản của luật sửa đổi tạo ra: đích, hành động, nội dung mới, ngày.
- **Ngày áp dụng**: mốc thời gian dùng để chọn phiên bản cho một câu hỏi, kèm nguồn (mặc định/câu hỏi/ước lượng).

---

## 🎯 Success Criteria

| ID | Tiêu chí | Ngưỡng |
|---|---|---|
| **SC-001** | ⭐ Tỷ lệ trích **phiên bản sai thời điểm** trên tập kiểm tra | **0 lỗi**; với 150 câu → cận trên 95% là 2% (quy tắc "ba", §7) |
| **SC-002** | Xác định đúng ngày áp dụng (đúng thời kỳ pháp lý) | ≥ 90% |
| **SC-003** | Cảnh báo chuyển tiếp bật đúng (nhóm A), không bật thừa | ≥ 90% / ≤ 5% bật thừa |
| **SC-004** | Gold được trích ở nhóm B, C | ≥ 80% |
| **SC-005** | Hồi quy (ngày áp dụng = hôm nay): bộ 20 câu, 94 lượt hội thoại, bộ QA 110 câu | Không giảm quá biên nhiễu ~5 điểm; ngoài phạm vi 8/8 |
| **SC-006** | Kiểm tra toàn vẹn dữ liệu | 0 lỗi |
| **SC-007** | Độ phủ bản vá trên các Điều sửa đổi | 100% (hoặc trong danh sách xử lý tay đã duyệt) |
| **SC-008** | Khớp văn bản hợp nhất (luật có VBHN) | ≥ 95% Điều khớp nguyên văn sau chuẩn hoá |
| **SC-009** | Độ trễ câu không nhắc thời gian | Tăng ≤ 1% |

---

## 🧪 7. Bộ eval "câu hỏi theo thời điểm" — quy mô và quy trình

### 7.1. Quy mô đề xuất (có căn cứ)

| Tập | Số câu | Dùng để |
|---|---|---|
| **Phát triển (dev)** | 50 | Chạy lặp trong lúc phát triển, tinh chỉnh |
| **Kiểm tra (test, giữ kín)** | ~150 | Chạy **một lần** khi dev đạt ngưỡng — con số báo cáo chính thức |
| **Tổng cần giữ lại** | ~200 | |
| **Số câu cần soạn** | **~300** (= 6 × 50) | Dự phòng tỷ lệ loại ~1/3 qua lọc tự động + soát tay |

**Căn cứ:**
1. **Chỉ số chính là "0 lỗi"** — theo quy tắc "ba" (Hanley & Lippman-Hand, *JAMA* 1983), quan sát 0 lỗi trên n câu cho cận trên khoảng tin cậy 95% ≈ 3/n. 50 câu → chỉ khẳng định được tỷ lệ lỗi ≤ 6%; **150 câu → ≤ 2%**. Vì vậy tập kiểm tra cần ~150 câu.
2. **Chỉ số tỷ lệ (vd 90%)** — sai số 95% ≈ ±1,96·√(p(1−p)/n): n = 50 → ±14 điểm (p = 0,5); n = 150 → ±8; n = 200 → ±7. Khớp với mức nhiễu ~5 điểm đã đo ở dự án.
3. **Tỷ lệ soạn dư** — các pipeline sinh dữ liệu tổng hợp đều soạn dư rồi lọc; InPars (Bonifacio et al., 2022) sinh 100.000 truy vấn và chỉ giữ 10.000 (10%) vì dùng tự động để huấn luyện. Bộ eval này có đáp án sinh từ bảng phiên bản và soát tay nên tỷ lệ giữ cao hơn nhiều; ước tính giữ ~2/3 (kinh nghiệm dự án: khoảng 1/5 lượt trong bộ hội thoại dài HT25–69 phải sửa nhãn). 200 ÷ 0,67 ≈ 300.
4. **Tách dev/test** — tinh chỉnh trên tập nào thì số đo trên tập đó bị lạc quan; con số báo cáo phải lấy từ tập chưa dùng để chỉnh (thực hành chuẩn của học máy).

> So với đề xuất 4× (200 câu soạn): sau lọc còn ~130 → tập test ~80 câu → chỉ khẳng định được tỷ lệ trích sai ≤ 3,75%, sai số tỷ lệ ±11 điểm. 6× đủ đạt SC-001 với chi phí soạn tăng 50%.

### 7.2. Quy trình
1. **Soạn** ~300 câu bằng prompt `prompt_soan_cau_hoi_thoi_diem.md` (chạy **sau** khi đã có bảng phiên bản xuất từ kho mới).
2. **Lọc tự động**: gold phải tồn tại trong bảng phiên bản và có hiệu lực tại ngày đáp án; nhóm/loại mốc khớp định nghĩa; loại câu trùng (độ tương đồng cao).
3. **Soát tay**: toàn bộ tập dev (50) + mẫu ngẫu nhiên 20% tập test; tỷ lệ lỗi ở mẫu dùng để ước lượng nhiễu nhãn của tập test.
4. **Chia** phân tầng theo nhóm, seed cố định: dev 50 (A 10 · B 15 · C 11 · D 9 · E 5 — cùng tỷ lệ với từng lượt soạn; ≥ 10 câu cờ F nằm trong các nhóm A–D), phần còn lại là test.
5. **Chạy**: lặp trên dev đến khi đạt SC; sau đó chạy **toàn bộ test một lần**; báo cáo cả hai.

---

## 💡 8. Assumptions & phương án bị loại

- vbpl có văn bản hợp nhất cho một phần các luật vừa sửa — **cần kiểm ở plan**; nếu không có, SC-008 đánh giá trên phần có, phần còn lại dựa vào soát tay.
- Văn bản sửa đổi theo mẫu câu chuẩn của kỹ thuật lập pháp Việt Nam (đã xác minh trên 51/2024).
- Dựng kho trên máy cá nhân hoặc trên máy hiện tại sau khi eval đang chạy kết thúc; không đụng kho đang phục vụ.
- **Loại — chia kho theo năm**: luật đổi giữa năm (01/7/2025, 01/7/2026) nên vẫn phải lọc theo ngày; nhân bản ~10× vector (đa số trùng); cập nhật nhiều nơi; lọc khoảng trên ~2.000 vector tốn mili giây trong khi một câu trả lời mất 30–60 giây.

## 🚫 Out of scope
- Câu hỏi so sánh hai thời kỳ; nhiều ngày áp dụng trong một câu.
- Tự động hoá lịch kiểm tra độ mới và phát hiện luật mới (hướng C, spec riêng).
- Giao diện chọn ngày trên web.
- Ánh xạ Điều cũ ↔ Điều mới khi luật bị thay toàn bộ (số Điều khác nhau).

## 📚 Tài liệu tham khảo
- J. A. Hanley, A. Lippman-Hand, "If Nothing Goes Wrong, Is Everything All Right?", *JAMA* 249(13):1743–1745, 1983.
- L. Bonifacio et al., "InPars: Data Augmentation for Information Retrieval using Large Language Models", arXiv:2202.05144, 2022.
