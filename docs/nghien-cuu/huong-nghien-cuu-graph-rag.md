# 🔬 Hướng nghiên cứu Graph RAG (lưu để dùng sau)

> 📅 Ghi ngày **2026-12-26**. Trạng thái: ⏸️ **tạm gác**. Dự án đang đi theo hướng **sản phẩm** (spec 007: mở rộng bộ đề + đo độ phủ kho).
> File này giữ nguyên lập luận để khi quay lại nghiên cứu không phải dựng lại từ đầu.

---

## 1. 🧭 Vì sao có file này

Dự án mang tên Graph RAG nhưng sau GĐ4 đã rẽ sang tối ưu khâu sinh câu trả lời. Phần "đồ thị" hiện chỉ còn dùng để giải thích dẫn chiếu và xử lý hiệu lực văn bản. Nếu muốn dự án quay về đúng bản chất **nghiên cứu Graph RAG**, câu hỏi nghiên cứu và thiết kế thí nghiệm dưới đây là điểm xuất phát.

> [!NOTE]
> Hướng sản phẩm và hướng nghiên cứu **đo những thứ khác nhau**:
> - Sản phẩm hỏi: *"trả lời đúng bao nhiêu %?"*. Bộ đề giống phân bố câu người dùng thật.
> - Nghiên cứu hỏi: *"vì sao, khi nào kỹ thuật X giúp hay hại?"*. Bộ đề **chia theo loại câu** mà giả thuyết dự đoán sẽ khác nhau; kết quả âm tính cũng là phát hiện.

## 2. 📊 Bằng chứng đã có (điểm xuất phát)

| Giai đoạn | Thí nghiệm | Kết quả |
|---|---|---|
| GĐ1 (kho Zalo, 793 câu) | Recall@4: dense vs Hybrid+Reranker vs duyệt đồ thị | dense 82.1% · Hybrid+Reranker 87.6% · Graph 69.5–81.8%. Đồ thị chỉ **+3.1 điểm** trên 32 câu đa bước |
| GĐ4 (spec 002, bộ đề trung lập) | 31 câu một-điều, 20 câu đa-điều; so dense, RRF, PPR+trộn điểm, tách câu+hai chiều | Một-điều: dense 96.8%, 0 câu cần đồ thị cứu. Đa-điều: dense 13/20 → PPR 14/20 (**+1/20**). Duyệt đồ thị "mạnh tay" **giảm** còn 3/7 |

**Giải thích đã đưa ra: nghịch lý mật độ cạnh.** Văn bản luật liên kết rất dày; 2 bước nhảy trên cạnh dẫn chiếu chạm **7–19% toàn kho**, nên mở rộng theo đồ thị kéo vào quá nhiều Điều không liên quan và làm loãng ngữ cảnh.

> [!WARNING]
> Bằng chứng còn **mỏng**: 20 câu đa-điều là quá ít (bài học số 1 của dự án: mẫu dưới 35 câu từng cho kết luận sai ít nhất 3 lần). Nghịch lý mật độ cạnh hiện là **giả thuyết có cơ sở**, chưa phải kết luận.

## 3. 🎯 Câu hỏi nghiên cứu (khuyến nghị)

> Trên văn bản luật có liên kết dày, đồ thị cấu trúc giúp RAG **khi nào**: khi dùng để **mở rộng truy hồi**, hay khi dùng **có chọn lọc theo loại quan hệ** (sửa đổi, thay thế, định nghĩa) như một ràng buộc?

**Giả thuyết (bác bỏ được):**
- **H1:** Mở rộng mù theo cạnh dẫn chiếu **không thắng** dense+reranker ở mọi loại câu, và **thua** ở câu một-điều (do loãng ngữ cảnh).
- **H2:** Duyệt **có chọn loại cạnh** thắng dense ở câu **sửa đổi** và câu **phiên bản theo thời gian**, nơi quan hệ giữa các Điều là thứ dense không thấy được.
- **H3:** Ở câu một-điều, mọi biến thể đồ thị **hòa** dense (đối chứng: nếu đồ thị "thắng" ở đây thì nghi bộ đề bị lệch).

## 4. 🔀 Ba hướng đã cân nhắc

| Hướng | Câu hỏi | Ưu | Nhược | Quyết định |
|---|---|---|---|---|
| **1. Mổ xẻ nghịch lý mật độ cạnh** | Đồ thị giúp ở loại câu nào? Lọc theo loại cạnh / duyệt chọn lọc có thắng mở rộng mù không? | Đi tiếp phát hiện riêng của dự án; giả thuyết rõ | Cần bộ đề chia loại đủ lớn | ✅ Trục chính |
| **2. Đồ thị làm ràng buộc thay vì mở rộng** | Giá trị nằm ở suy luận trên quan hệ (Điều nào sửa Điều nào, hiệu lực từ–đến)? | 004 đã có nền (phiên bản cấp Điều, cạnh thay thế); có bài toán đang hỏng: luật "Điều 1 sửa nhiều điều" chỉ trích đúng **4%** | Hẹp, gắn chặt miền luật | ✅ Gộp với hướng 1 |
| **3. GraphRAG kiểu phổ biến** (LLM tự trích thực thể/quan hệ, gom cộng đồng, tóm tắt; các họ Microsoft GraphRAG, HippoRAG, LightRAG) | Đồ thị LLM tự dựng có hơn đồ thị cấu trúc sẵn có của văn bản luật? | Đúng xu hướng, dễ trình bày | Tốn công trích xuất với 7B; luật vốn có cấu trúc rõ nên đồ thị trích bằng LLM dễ thêm nhiễu | ⏳ Nhánh so sánh về sau |

## 5. 🧪 Thiết kế thí nghiệm

### 5.1 Bộ đề chia theo loại câu (khoảng 60–100 câu mỗi loại)

| Loại | Vai trò | Ví dụ |
|---|---|---|
| Một-điều | **Đối chứng** (H3) | "Điều kiện hưởng BHXH một lần là gì?" |
| Đa-điều liên văn bản | Kiểm H1 | Câu cần cả Luật và nghị định hướng dẫn |
| Sửa đổi | Kiểm H2 | Câu về Điều đã bị một luật/nghị định khác sửa |
| Phiên bản theo thời gian | Kiểm H2 | Câu nêu mốc sự việc, cần đúng phiên bản Điều (tái dùng bộ đề 004) |
| Định nghĩa thuật ngữ | Kiểm H1/H2 | Câu cần Điều giải thích từ ngữ đi kèm Điều quy định |

Nguồn câu: ưu tiên **câu thật** từ kho câu hỏi của hướng sản phẩm (spec 007), cộng câu soạn **mù** (người soạn không thấy cấu trúc đồ thị), đúng nguyên tắc trung lập của spec 002.

### 5.2 Các hệ thống so sánh

| Hệ thống | Mô tả |
|---|---|
| **Baseline** | dense bge-m3 + reranker (hệ thống hiện tại, bỏ phần đồ thị) |
| Mở rộng mù | baseline + duyệt 1–2 bước trên mọi cạnh dẫn chiếu |
| PPR | Personalized PageRank từ các Điều hạt giống (đã thử ở GĐ4) |
| **Duyệt chọn loại cạnh** | Chỉ đi theo cạnh đúng loại với câu hỏi (sửa đổi / thay thế / định nghĩa), có giới hạn số Điều thêm vào |
| (sau) Đồ thị LLM tự dựng | Hướng 3 |

### 5.3 Chỉ số & thống kê

- **Chỉ số chính đo ở tầng truy hồi/ngữ cảnh**, không phải câu trả lời cuối: recall Điều gold, tỉ lệ câu có **đủ** mọi Điều gold trong ngữ cảnh, số Điều thừa đưa vào ngữ cảnh (đo độ loãng).
  - Lý do: theo **mô hình hai trần**, trần của 7B ở khâu sinh sẽ che mất đóng góp của đồ thị nếu chỉ đo câu trả lời cuối.
- Câu trả lời cuối (gold-được-trích) là chỉ số **phụ**.
- So **cặp** trên cùng câu hỏi (baseline vs từng biến thể), kiểm định **McNemar**; báo cáo theo từng loại câu, không gộp.
- Báo cáo cả kết quả âm tính.

### 5.4 Phần cứng

Thí nghiệm ở tầng truy hồi **không cần gọi LLM sinh**: chỉ cần Neo4j + bge-m3 (+ reranker). Mỗi vòng chạy tính bằng **phút** thay vì ~4 giờ như eval đầu-cuối, chạy được cả trên máy 16GB (tắt reranker nếu chật RAM). Chỉ chạy đầu-cuối ở các mốc chốt, trên máy 32GB.

## 6. 🧰 Tái dùng được từ hạ tầng hiện có

- Chia dev/test cố định theo hash, cache phản hồi, cờ "nghi điểm ảo" (scripts eval của 004).
- Kho v2: phiên bản Điều có hiệu lực từ–đến, cạnh `REFERENCES` / `SUPERSEDES` trong Neo4j.
- Bộ đề trung lập của spec 002 (`data/eval/bhxh_graph_set.json`, `_multihop_*.json`) làm hạt giống cho loại đa-điều.
- ⚠️ Cạnh **định nghĩa thuật ngữ** chưa có trong kho hiện tại; hiện chỉ có bảng bắc cầu 39 cặp thuật ngữ ở tầng truy vấn. Cần dựng nếu chạy loại câu định nghĩa.

## 7. ▶️ Khi nào quay lại

- Sau khi spec 007 có **kho câu hỏi thật** đã gán nhãn: dùng lại làm nguồn câu cho bộ đề chia loại.
- Hoặc khi cần một phần **nghiên cứu** cho portfolio/bài viết: chủ đề gợi ý *"Nghịch lý mật độ cạnh trong Graph RAG trên văn bản pháp luật"*.

Liên quan: [`../tong-ket/`](../tong-ket/) (lịch sử dự án), [`../../specs/002-multihop-eval-cross-doc/`](../../specs/002-multihop-eval-cross-doc/) (thí nghiệm đồ thị GĐ4), [`../../specs/004-temporal-versioning/`](../../specs/004-temporal-versioning/) (phiên bản Điều).
