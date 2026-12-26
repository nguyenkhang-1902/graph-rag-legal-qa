# 📘 Tổng kết 004 — Temporal Versioning: số liệu, quyết định & sai lầm

> Bản rút kinh nghiệm: **số liệu qua từng giai đoạn test → đã cải thiện bằng cách nào → vì sao chọn hướng đó (và loại hướng nào) → sai lầm mắc phải**.
> Chi tiết kỹ thuật: [`research.md`](research.md) · giới hạn model: [`../../ROADMAP.md`](../../ROADMAP.md).

---

## 🎯 1. Bài toán & thước đo

Chatbot luật lao động/BHXH phải trả lời **theo luật có hiệu lực tại thời điểm sự việc của người hỏi**, không phải luật mới nhất. Tính năng 004 = lưu phiên bản điều luật theo hiệu lực + bộ phân giải ngày (T015) suy ra `ngay_ap_dung` từ câu hỏi + lọc truy hồi theo ngày đó.

| Thước đo | Ý nghĩa | Hướng tốt |
|---|---|---|
| 🎯 **SC-001** | Tỉ lệ trích dẫn **sai thời điểm**. *Raw* = số **trích dẫn** chỉ vào Điều không có hiệu lực tại ngày sự việc / tổng trích dẫn; *theo dấu hiệu* = số **câu hỏi** có câu trả lời chứa cụm từ đặc trưng của luật sai thời điểm (dấu hiệu sai gắn sẵn trong đề) mà không có dấu hiệu đúng nào / tổng câu | ↓ thấp |
| SC-002 | Phân giải đúng ngày áp dụng | ↑ cao |
| SC-004 | Trích **đủ** điều gold (năng lực sinh câu trả lời) | ↑ cao |

---

## 📊 2. Số liệu qua từng giai đoạn

**SC-001 raw — trích sai thời điểm (dev / test, thấp = tốt):**

| Giai đoạn | Dev | Test | Đòn bẩy |
|---|---|---|---|
| **Gốc** (chưa vá) | 16.2% (19/117) | 6.9% (30/434) | — |
| **Vá catalog** | 9.40% (11/117) | 1.38% (6/434) | sửa **dữ liệu** |
| **Resolver A+B** | **4.31%** (5/116) | **2.25%** (10/445) | sửa **bộ phân giải ngày** |
| **Vá regression** | *verify bằng probe 4/4* | | sửa **đập chuột** |

> [!IMPORTANT]
> 📉 Các số trên là **SÀN** — đo *trước* bản vá regression cuối (`fcf2301`). Bản vá sửa đúng 4 câu test bị phân giải sai → số test thật của code hiện tại nhỉnh hơn một chút. CHƯA chạy lại full eval 4h để lấy số chốt (quyết định: dùng probe tất định verify).

**Chỉ số lõi (ở GĐ resolver A+B):**
- 🎯 **SC-001 theo dấu hiệu** (nội dung trả lời nói theo luật sai thời điểm): **dev 0% (0/55 câu) · test 1.0% (2/200 câu)** → tính năng temporal đạt mục tiêu.
- SC-002 đúng ngày: dev 92.9 · test 94.2 · SC-004 trích đủ gold: dev 69.2% · test 60.4%.

**Hiệu ứng ròng từ gốc:** SC-001 raw test đi **6.9% → 1.38% → 2.25%** — vá catalog là cú nhảy lớn nhất; resolver nhả lại chút trên raw test nhưng SC-001-theo-dấu-hiệu và dev đều cải thiện trọn vẹn.

---

## 🔧 3. Cải thiện bằng cách nào & VÌ SAO chọn vậy

### ① Vá catalog trước, không đụng model (cú nhảy lớn nhất)
- **Vấn đề:** 35 trích dẫn bị gắn cờ "sai thời điểm" → nghi hệ thống tệ.
- **Chẩn đoán:** 25/35 là **oan** — câu hỏi ở 2019–2025 khi 2 nghị định (115/2015, 28/2015) *vẫn còn hiệu lực*, nhưng chúng **thiếu trong danh mục** → hàm `in_force` trả False → tưởng hết hiệu lực.
- **Chọn:** thêm 2 entry vào catalog, lấy ngày + văn bản thay thế **khớp từ kho corpus** (không bịa).
- **Vì sao hướng này:** catalog là *chuẩn vàng* cho `in_force`; kho đã có sẵn ngày đúng. Sửa **dữ liệu** rẻ và đúng-gốc hơn nhiều so với nới lỏng logic chấm (dễ giấu lỗi thật). → SC-001 test 6.9%→1.38%.

### ② Khoanh lỗi còn lại về đúng bộ phân giải ngày, không phải kho
- **Vấn đề:** còn 6 câu sai thật sau khi vá catalog.
- **Chọn:** soi từng câu thay vì đoán. Cả 6 đều do `resolve_applicable_date` ra **ngày sai**: (1) bỏ sót mốc → rơi về hôm nay; (2) câu thai sản nhiều mốc → neo vào IVF/nghỉ việc thay vì ngày sinh con; (3) sự việc trước 2016 → không từ chối.
- **Vì sao kết luận là resolver (không phải kho/lọc):** khi ép ngày đúng thì trích dẫn đúng theo → chứng minh bằng probe. Kho và lọc as_of vận hành đúng. → **sửa đúng chỗ, tránh vá nhầm vào retrieval.**

### ③ Chọn hướng A (prompt) + B (guard tất định), **bỏ** hướng C
- **3 hướng cân nhắc:** A = siết prompt phân giải ngày · B = hậu kiểm tất định (regex ép từ chối mốc trước 2016) · C = nhận là trần 7B, ghi roadmap, không sửa.
- **Chọn A+B, vì:** lỗi là phân giải **sai** (fixable), không phải model dốt → A nhắm đúng. Riêng việc từ chối sự việc trước vùng dữ liệu thì **B tất định đáng tin hơn** là trông chờ 7B tự từ chối.
- **Bỏ C, vì:** 6 câu còn fixable → chưa phải lúc nhận trần.

### ④ Verify bằng **resolver probe tất định**, không chạy full eval mỗi vòng
- **Chọn:** probe gọi thẳng `resolve_applicable_date` trên 6 câu lỗi + nhóm control.
- **Vì sao:** bộ phân giải chạy **temperature 0 → tất định**, probe cho tín hiệu tin cậy trong *vài phút*. Full eval chạy cả pipeline (có nhiễu sinh văn bản) + tốn **~4h**. Dùng công cụ đúng cho vòng lặp sửa lỗi.

### ⑤ Tách nhiễu model TRƯỚC khi kết luận regression
- **Vấn đề:** full eval cho thấy test "lùi" SC-004 → phản xạ đầu là đổ cho code.
- **Chọn:** so câu **cùng-ngày** cũ↔mới trước khi vá. Kết quả: 5/9 câu lùi có `as_of` y hệt → khác citation = **nhiễu sinh văn bản 7B**, không phải code. Chỉ 4 câu là lỗi code thật.

---

## ❌ 4. Sai lầm mắc phải (phần để rút kinh nghiệm)

| # | Sai lầm | Hậu quả | Bài học |
|---|---|---|---|
| 1 | 🐛 **Đập chuột prompt:** siết hướng A dựa trên 6 câu mục tiêu + 12 control random dev, nhưng **không phủ đủ pattern rủi ro** | Full eval test lộ **4 câu quá-khứ-nêu-mốc khác bị hỏng** (bỏ sót mốc → về hôm nay) | Sửa prompt LLM nhỏ phải verify trên bộ regression **bao được pattern rủi ro**, không chỉ câu mục tiêu. Control random không bắt được pattern hiếm |
| 2 | 🎲 **Suýt kết luận sai về regression:** phản xạ đổ test-SC-004-lùi cho code | Suýt đi vá nhầm chỗ | **Tách nhiễu sinh văn bản khỏi lỗi code tất định** trước khi kết luận. Cùng `as_of` mà khác citation ⇒ nhiễu, không phải code |
| 3 | 🔒 **Push bị chặn email-privacy:** commit đêm dùng Gmail thật do git config worktree chưa set noreply | Phải rebase viết lại loạt commit | Set git identity **per-worktree** trước khi chạy tự động, nhất là **repo public** |
| 4 | 🔁 **Vá regression lại làm 1 control lệch (TD015)** 8/2020→12/2020 | Nhưng **eval-neutral** (cùng kỳ hiệu lực) | Đập chuột là *bản chất* của tuning prompt 7B — chấp nhận drift trung tính, đừng đuổi theo vô hạn |
| 5 | 🔑 **Đọc cache nhầm khóa:** join raw `cau_hoi` thay vì `sha1(id\|cau_hoi)` khi soi | Mất thời gian dò 0 kết quả | Đọc đúng khóa cache + đúng field (`cited_article_ids`) trước khi phân tích |

> [!TIP]
> **Bài học xương sống:** trên LLM nhỏ (7B), *đừng tin một con số eval đơn lẻ* và *đừng tin một bản vá prompt chỉ test trên mục tiêu*. Luôn (a) tách nhiễu sinh-văn-bản khỏi lỗi code tất định, và (b) verify prompt trên bộ regression phủ được pattern rủi ro — nếu không sẽ **đuổi theo bóng ma và vá nhầm**.

---

## 🧠 5. Kết luận

- ✅ **Lõi temporal đạt mục tiêu:** khi người dùng nêu rõ mốc, tỉ lệ trích sai thời điểm gần như 0 (dev 0%, test 1%). Đây đúng là việc 004 sinh ra để làm.
- ⚠️ **SC-004 yếu là trần model 7B, không phải lỗi temporal.** Nó đo năng lực *sinh* câu trả lời của `qwen2.5:7b`. [`ROADMAP.md`](../../ROADMAP.md): với 7B, 70% gold-cited không đạt lành mạnh (ép recall thì precision sụp); reranker đẩy 44%→53%, phần còn lại là khả năng phân biệt của 7B. Vượt trần cần model mạnh hơn (14b/API) — ngoài phạm vi 004.
- 📏 **Câu người thật khó hơn câu soạn:** test SC-004 "thật" 46.2% < "soạn" 62.2% — tín hiệu thật về độ lắt léo câu đời thường.

**Chốt:** với vai trò của tính năng temporal, số liệu **ổn và đủ để khép 004**; SC-004 là nợ của model, đã ghi rõ trong ROADMAP.
