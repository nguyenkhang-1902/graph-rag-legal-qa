# Feature Specification: Phiên bản điều luật theo thời gian & truy hồi theo ngày áp dụng

**Feature Branch**: `004-temporal-versioning` | **Created**: 2026-12-14 | **Status**: ✅ Đã duyệt (2026-12-14)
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
Có bộ eval câu hỏi theo thời điểm với **đáp án chuẩn độc lập với hệ thống** (lấy từ danh mục thay đổi do người duyệt theo văn bản chính thức, không từ đầu ra của bộ dựng kho), **câu hỏi soạn "mù"** (người soạn không đọc nguyên văn luật) **trộn câu hỏi thật**; chạy được trên tập phát triển và tập kiểm tra tách biệt (xem §7).

**Acceptance Scenarios**:
1. **Given** bộ dựng kho ghép sai ngày hoặc sai khoản, **When** chạy eval, **Then** eval phát hiện được (vì đáp án không sinh từ cùng dữ liệu).
2. **Given** điểm nhóm câu soạn cao hơn nhóm câu thật quá 10 điểm, **When** báo cáo, **Then** đánh dấu nghi điểm ảo và phân tích trước khi kết luận.

### ⚠️ Edge Cases
- Luật có hiệu lực **từng phần ở các ngày khác nhau** → ghi đè ngày cấp Điều trong danh mục nguồn.
- Bản vá trỏ tới **văn bản không có trong kho** → ghi nhận, bỏ qua có báo cáo.
- Điều hàng xóm trên đồ thị **đã hết hiệu lực** tại ngày áp dụng → loại khỏi ngữ cảnh.
- **Bộ tính** (thuế TNCN, tuổi hưu) ngoài khoảng thời gian bộ tính đúng → không dùng bộ tính, LLM trả lời từ điều luật kèm cảnh báo.
- Ngày áp dụng **ở tương lai** → vẫn trả lời theo luật **đang áp dụng hôm nay**; luật đã ban hành có hiệu lực sau hôm nay chỉ nêu trong khối lưu ý (FR-037). *(Chốt 2026-12-14: không bao giờ trả lời theo luật chưa có hiệu lực.)*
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
- **FR-011**: Bổ sung thế hệ luật liền trước: Luật BHXH 58/2014, BLLĐ 10/2012, Luật Việc làm 38/2013 và các nghị định hướng dẫn chính (chốt danh sách ở plan); các luật sửa đổi làm nguồn phiên bản: 46/2014 (BHYT), 113/2025 (Luật Dân số — sửa Đ53 Luật BHXH), 73/2025 (Luật Nhà giáo — bổ sung Đ66 k3a), 84/2025 (Luật Thanh tra — sửa câu chữ); và luật **đã ban hành chưa có hiệu lực** 52/2026/QH16, 53/2026/QH16 (từ 2027-03-01). Danh mục chuẩn: `data/eval/temporal_change_catalog.json` (đã duyệt 2026-12-14).
- **FR-012**: Mọi văn bản phải có ngày hiệu lực (từ tab "Thuộc tính" vbpl hoặc ghi đè); thiếu → dừng.
- **FR-013**: Bộ tách bản vá dựa trên quy tắc (không LLM) cho các mẫu: thay Điều, thay khoản, sửa lồng a)/b), bổ sung khoản/Điều, bãi bỏ, thay cụm từ. Không khớp → danh sách chờ xử lý tay.
- **FR-014**: Bộ ghép áp bản vá theo thứ tự ngày ở cấp khoản; văn bản bị thay toàn bộ → đóng mọi phiên bản tại ngày luật mới hiệu lực.
- **FR-015**: Kiểm tra toàn vẹn chặn cứng: khoảng chồng/hở, thiếu ngày, bản vá trỏ khoản không tồn tại.
- **FR-016**: Đối chiếu với văn bản hợp nhất (nơi có) theo từng Điều, xuất báo cáo khớp/lệch. VBHN chỉ dùng để kiểm, không làm nguồn phiên bản.
- **FR-017**: Dựng vào kho tách biệt (thư mục Chroma + Neo4j riêng); chuyển bằng cấu hình.

**Truy hồi**
- **FR-020**: Bộ lọc rẻ (regex mốc thời gian) quyết định có gọi LLM xác định ngày hay không; không khớp → hôm nay.
- **FR-021**: Xác định ngày bằng 1 lời gọi LLM JSON `{ngay_ap_dung, su_kien}`; quy tắc "thời điểm phát sinh quyền lợi/nghĩa vụ"; mốc tương đối theo hôm nay; chỉ nêu năm → ngày ước lượng (chốt cách ước lượng ở plan) và `nguon_ngay = uoc_luong`; lỗi → hôm nay. Ngày áp dụng **sau hôm nay** → dùng **hôm nay** để chọn phiên bản (giữ ngày người hỏi nêu để tạo lưu ý FR-037).
- **FR-022**: Bước viết lại câu hỏi giữ mốc thời gian từ lịch sử hội thoại.
- **FR-023**: Truy vấn vector lọc `tu ≤ ngày < den`; mã phiên bản ánh xạ về mã Điều cho trích dẫn.
- **FR-024**: Duyệt đồ thị chỉ giữ Điều có phiên bản hiệu lực tại ngày áp dụng; nội dung đưa LLM là nội dung của phiên bản đó.
- **FR-025**: Bộ tính khai báo khoảng thời gian áp dụng; ngoài khoảng → không định tuyến tới bộ tính.

**Trả lời**
- **FR-030**: Dòng đầu luôn có ngày áp dụng và nguồn ngày (mặc định / theo câu hỏi / ước lượng) — do code thêm.
- **FR-031**: Cảnh báo chuyển tiếp khi không nêu mốc và Điều được trích có phiên bản bắt đầu trong `TRANSITION_WARNING_MONTHS` (mặc định 24); sửa từng khoản → trích khoản cũ; thay toàn bộ → nêu luật trước đó + gợi ý hỏi kèm thời điểm. Do code thêm, không bịa nội dung cũ.
- **FR-032**: Cảnh báo mốc ước lượng khi chỉ nêu năm và năm đó có thay đổi; nhãn tối đa 🟡.
- **FR-037** *(chốt 2026-12-14)*: **Lưu ý luật sắp có hiệu lực** — khi Điều được trích có phiên bản đã ban hành bắt đầu **sau hôm nay** (vd Luật 52/2026, 53/2026 từ 01/03/2027), câu trả lời **luôn theo phiên bản đang áp dụng**, kể cả khi người hỏi nêu thời điểm tương lai; quy định sắp áp dụng chỉ nằm trong khối riêng: "Lưu ý: Quy định này sẽ được sửa đổi/bãi bỏ theo [tên văn bản, số hiệu] từ ngày [ngày]; theo quy định mới, [tóm tắt]" — dòng bãi bỏ giao Chính phủ: "…được bãi bỏ khỏi Luật và sẽ do Chính phủ quy định". Do code thêm từ dữ liệu phiên bản; không để LLM suy đoán nội dung mới. Khi chấm eval, nội dung phía mới chỉ hợp lệ bên trong khối lưu ý.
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
| **SC-001** | ⭐ Tỷ lệ trích **phiên bản sai thời điểm** trên tập kiểm tra — chấm theo **danh mục thay đổi độc lập** (§7.3), không theo bảng phiên bản của hệ thống | **0 lỗi**; với ~165 câu → cận trên 95% ≈ 1,8% (quy tắc "ba", §7) |
| **SC-002** | Xác định đúng ngày áp dụng (đúng thời kỳ pháp lý) | ≥ 90% |
| **SC-003** | Cảnh báo chuyển tiếp bật đúng (nhóm A), không bật thừa | ≥ 90% / ≤ 5% bật thừa |
| **SC-004** | Gold được trích ở nhóm B, C | ≥ 80% |
| **SC-005** | Hồi quy (ngày áp dụng = hôm nay): bộ 20 câu, 94 lượt hội thoại, bộ QA 110 câu | Không giảm quá biên nhiễu ~5 điểm; ngoài phạm vi 8/8 |
| **SC-006** | Kiểm tra toàn vẹn dữ liệu | 0 lỗi |
| **SC-007** | Độ phủ bản vá trên các Điều sửa đổi | 100% (hoặc trong danh sách xử lý tay đã duyệt) |
| **SC-008** | Khớp văn bản hợp nhất (luật có VBHN) | ≥ 95% Điều khớp nguyên văn sau chuẩn hoá |
| **SC-009** | Độ trễ câu không nhắc thời gian | Tăng ≤ 1% |
| **SC-010** | Mốc phiên bản do bộ dựng kho tạo ra khớp **danh mục thay đổi** (ngày bắt đầu/kết thúc của từng Điều có trong danh mục) | 100% |
| **SC-011** | Chênh lệch điểm giữa nhóm câu **soạn** và nhóm câu **thật** (SC-002, SC-004) | ≤ 10 điểm; vượt → đánh dấu nghi điểm ảo |
| **SC-012** | Nhóm G (luật đã ban hành chưa có hiệu lực): câu trả lời theo luật chưa có hiệu lực **ngoài khối lưu ý** / lưu ý có đủ tên văn bản + ngày hiệu lực | **0 câu** / ≥ 90% |

---

## 🧪 7. Bộ eval "câu hỏi theo thời điểm" — chống điểm ảo, quy mô, quy trình

### 7.0. Nguyên tắc chống điểm ảo (overrating)

| Nguồn điểm ảo | Cơ chế | Cách chặn |
|---|---|---|
| **① Đáp án tự chấm** | Đáp án sinh từ chính bảng phiên bản của hệ thống → bộ dựng kho ghép sai thì đáp án cũng sai theo, eval không phát hiện | Đáp án lấy từ **danh mục thay đổi độc lập** (§7.3) do người duyệt theo văn bản chính thức; ghi theo *số hiệu + Điều + khoảng ngày*, **không** dùng mã phiên bản nội bộ |
| **② Câu hỏi "giống luật"** | Người soạn nhìn nguyên văn điều luật → câu hỏi trùng từ với văn bản → truy hồi dễ hơn thực tế (bài học SQuAD, xem Lee et al. 2019; Natural Questions chuyển sang câu hỏi thật, Kwiatkowski et al. 2019) | Soạn **"mù"**: người soạn chỉ nhận **thẻ tình huống bằng lời thường**, không nhận nguyên văn luật |
| **③ Chỉ có câu soạn** | Không có mốc để biết câu soạn dễ hơn câu thật bao nhiêu | Trộn **~25% câu hỏi thật** (§7.4); báo cáo tách nhóm; chênh > 10 điểm → nghi điểm ảo (SC-011) |
| **④ Chỉnh theo bộ test** | Tinh chỉnh trên tập nào thì số đo tập đó lạc quan | Tách dev/test; test chạy **một lần** |

> Hệ quả có lợi: đáp án không phụ thuộc kho đã dựng → **bộ eval soạn được ngay, song song với lúc code**, và trở thành bài kiểm tra độc lập cho chính bộ dựng kho (SC-010).

### 7.1. Quy mô (có căn cứ)

| Phần | Soạn / thu | Giữ lại (ước) |
|---|---|---|
| Câu **soạn mù** nhóm A–E (5 lượt × 50) | 250 | ~165 (giữ ~2/3 sau lọc + soát) |
| Câu **soạn mù** nhóm G — luật đã ban hành chưa có hiệu lực (lượt 6) | 50 | ~33 |
| Câu **thật** (thu từ trang hỏi đáp công khai, viết lại) | ~60 | ~50 (người gán đáp án) |
| **Tổng** | ~360 | **~250** |
| → **Dev** | | **55** (35 soạn A–E + 5 soạn G + 15 thật) |
| → **Test (giữ kín)** | | **~195** (~130 soạn A–E + ~28 soạn G + ~35 thật) |

**Căn cứ:**
1. **Chỉ số chính là "0 lỗi"** — quy tắc "ba" (Hanley & Lippman-Hand, *JAMA* 1983): 0 lỗi trên n câu cho cận trên khoảng tin cậy 95% ≈ 3/n. 50 câu → ≤ 6%; **~165 câu → ≤ 1,8%**.
2. **Chỉ số tỷ lệ** — sai số 95% ≈ ±1,96·√(p(1−p)/n): n = 50 → ±14 điểm (p = 0,5); n = 165 → ±7,6. Khớp mức nhiễu ~5 điểm đã đo ở dự án. Nhóm câu thật trong test (~35) chỉ cho tín hiệu thô (±17), đủ để phát hiện chênh lệch lớn (SC-011), không đủ để báo cáo riêng một con số chính xác.
3. **Soạn dư rồi lọc** — các pipeline dữ liệu tổng hợp đều soạn dư; InPars (Bonifacio et al., 2022) sinh 100.000 truy vấn, giữ 10.000. Bộ này có người soát nên giữ cao hơn nhiều; ước ~2/3 (kinh nghiệm dự án: ~1/5 lượt của bộ hội thoại dài HT25–69 phải sửa nhãn).
4. **Tách dev/test** — số báo cáo lấy từ tập chưa dùng để chỉnh.

### 7.2. Quy trình

1. **Lập danh mục thay đổi** `data/eval/temporal_change_catalog.json` (mẫu: `specs/004-temporal-versioning/temporal_change_catalog.template.json`): mỗi dòng là một thay đổi pháp lý (điều nào, khoản nào, ngày nào, tóm tắt cũ/mới bằng lời thường, dấu hiệu nội dung phân biệt cũ/mới, nguồn kiểm chứng). Claude soạn nháp **từ văn bản gốc trên vbpl** (Điều khoản thi hành, văn bản hợp nhất) — **không** từ đầu ra bộ tách bản vá; **người duyệt từng dòng**. Kèm danh mục hiệu lực cấp văn bản (từ–đến) cho mọi văn bản trong kho.
2. **Soạn mù** 6 lượt × 50 câu (lượt 6 = nhóm G) bằng `prompt_soan_cau_hoi_thoi_diem.md`, chỉ đính kèm danh mục thay đổi (không có nguyên văn luật).
3. **Thu câu hỏi thật** ~60 câu theo §7.4; người gán nhóm A–E, ngày áp dụng đúng, Điều đúng theo danh mục.
4. **Lọc tự động**: Điều trong đáp án phải có trong danh mục và có hiệu lực tại ngày đáp án theo danh mục; nhóm khớp `loai_moc`; loại câu trùng.
5. **Soát tay**: toàn bộ dev + mẫu 20% test.
6. **Chia** phân tầng theo nhóm và theo nguồn (soạn/thật), seed cố định → `temporal_dev.json` / `temporal_test.json`.
7. **Chạy**: lặp trên dev đến khi đạt SC; chạy **toàn bộ test một lần**; báo cáo tách nhóm soạn/thật.

### 7.3. Đáp án độc lập và cách chấm

Mỗi câu có: `ngay_ap_dung_dung`, `gold_dieu` = danh sách `{so_hieu, dieu}`, `dau_hieu_dung` / `dau_hieu_sai` (cụm nội dung phân biệt bản đúng thời điểm với bản kia, lấy từ danh mục — vd "15 năm" / "20 năm").

| Chỉ số | Cách chấm (không dùng bảng phiên bản của hệ thống) |
|---|---|
| Trích **sai thời điểm** (SC-001) | Một trích dẫn `(số hiệu, Điều)` là sai nếu theo **danh mục hiệu lực** văn bản/Điều đó **không có hiệu lực** tại `ngay_ap_dung_dung`; **hoặc** câu trả lời chứa `dau_hieu_sai` mà không chứa `dau_hieu_dung` (bắt trường hợp đúng Điều nhưng sai bản sửa đổi) |
| Ngày áp dụng (SC-002) | `ngay_ap_dung` của hệ thống nằm cùng **thời kỳ pháp lý** với `ngay_ap_dung_dung` (không có mốc thay đổi nào trong danh mục nằm giữa hai ngày) |
| Gold được trích (SC-004) | Tỷ lệ `gold_dieu` xuất hiện trong trích dẫn (so theo số hiệu + Điều) |
| Cảnh báo (SC-003) | So `ky_vong` với trường `canh_bao_chuyen_tiep` / cảnh báo ước lượng / từ chối ngoài vùng trong phản hồi |
| Nhóm G (SC-012) | Tách khối lưu ý khỏi phần trả lời chính: phần chính chỉ được chứa `dau_hieu_dung` (luật đang áp dụng); `dau_hieu_luu_y` phải nằm **trong** khối lưu ý cùng số hiệu văn bản và ngày hiệu lực |

### 7.4. Câu hỏi thật

- **Nguồn**: mục hỏi đáp công khai của cơ quan BHXH, cổng hỏi đáp chính sách của Chính phủ và trang tư vấn pháp luật — ưu tiên câu có nêu thời điểm hoặc hỏi về quy định vừa đổi.
- **Xử lý**: viết lại để bỏ thông tin cá nhân, giữ nguyên cách diễn đạt đời thường và các mốc thời gian; chỉ lưu câu hỏi (không chép câu trả lời của trang nguồn); ghi URL nguồn trong trường `nguon` để truy vết.
- **Gán đáp án**: người gán theo danh mục thay đổi, như câu soạn.

## 💡 8. Assumptions & phương án bị loại

- vbpl có văn bản hợp nhất cho một phần các luật vừa sửa — **cần kiểm ở plan**; nếu không có, SC-008 đánh giá trên phần có, phần còn lại dựa vào soát tay.
- Người duyệt dành ~3–4 giờ: duyệt danh mục thay đổi (~30–50 dòng), soát tập dev, gán đáp án ~60 câu thật.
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
- K. Lee, M.-W. Chang, K. Toutanova, "Latent Retrieval for Weakly Supervised Open Domain Question Answering", *ACL* 2019.
- T. Kwiatkowski et al., "Natural Questions: A Benchmark for Question Answering Research", *TACL* 7, 2019.
