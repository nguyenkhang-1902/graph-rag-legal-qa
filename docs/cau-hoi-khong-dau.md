# Câu hỏi gõ không dấu

> Đo ngày 2026-12-29 trên bản sao kho v1 (1.327 đoạn), `TEMPORAL_ENABLED=false`. Code: `app/serving/reaccent.py`.
> Bật bằng `REACCENT_ENABLED=true` (mặc định đang tắt).

## Vấn đề

Bge-m3 đặt câu không dấu rất xa văn bản luật có dấu, điểm tương đồng rơi dưới `SIMILARITY_THRESHOLD`
(0,60) nên không tìm thấy điều nào. Cùng một câu hỏi, bỏ dấu đi thì số câu tìm đúng điều luật trong
10 kết quả đầu tụt từ 94/95 xuống 27/95.

## Cách làm

Mỗi chữ không dấu có vài cách bỏ dấu (`nam` → nam, năm, nằm). Ta đếm trong kho luật hai chữ nào hay đi
liền nhau, rồi chọn dãy chữ có tổng khả năng cao nhất (thuật toán Viterbi). Ví dụ `lao dong nam` → "lao động
nam", còn `moi nam` → "mỗi năm".

- **Không gọi model.** Bảng đếm dựng một lần từ kho, khoảng 0,4 giây, ở câu không dấu đầu tiên.
- **Không đổi được chữ hay số**, vì chỉ chọn trong các chữ mà bỏ dấu ra đúng chữ người dùng gõ.
- **Chỉ đụng câu gần như không dấu**: tỉ lệ âm tiết mang dấu dưới `REACCENT_MAX_ACCENTED_RATIO` = 0,4.
  289 câu có dấu dùng để chọn ngưỡng có tỉ lệ thấp nhất là 0,46. Chữ đã có dấu thì giữ nguyên.
- Kho luật thiếu lời hỏi đời thường ("cho tôi hỏi", "vợ tôi") nên có thêm 83 cụm viết tay.
- Chạy trước khi viết lại câu hỏi theo lịch sử, và chạy lại sau bước đó vì "giải thích lại" lấy câu cũ từ lịch sử.
- Đọc kho lỗi thì giữ câu gốc, log chỉ ghi loại lỗi.

## Số đo

Số câu có điều luật đúng trong 10 kết quả đầu, kèm khoảng tin cậy Wilson 95%.

| Bộ câu | Có dấu | Không dấu, trước | Không dấu, sau |
|---|---|---|---|
| `bhxh_eval_set` (30) | 30 [89–100%] | 4 [5–30%] | **30** [89–100%] |
| `bhxh_qa_set` có đáp án (95) | 94 [94–100%] | 27 [20–38%] | **94** [94–100%] |
| `bhxh_graph_set` (31) | 25 [64–91%] | 2 [2–21%] | **24** [60–89%] |
| Câu đời thường, `temporal_dev` (55) ¹ | 53 | 5 [4–20%] | **50** [80–96%] |
| **Chưa xem lúc chọn cách làm:** câu mở đầu `long_conversations` (69) | 64 [84–97%] | 3 [1–12%] | **60** [77–93%] |
| **Chưa xem:** `multi_part_questions` (15) | 15 [80–100%] | 5 [15–58%] | **15** [80–100%] |

¹ Không có đáp án: "đúng" là tìm ra điều đứng đầu của chính câu đó khi có dấu.

- **Sau rerank** (đo trên cùng các câu đã thêm dấu): 30/30 và 94/95, bằng câu có dấu.
- **Câu có dấu:** không câu nào trong 226 câu bị đổi.
- **15 câu ngoài phạm vi:** 13 câu không tìm thấy gì, đúng 13 câu như khi có dấu.
- **Gõ lẫn** (cứ 4 chữ thì 1 chữ còn dấu): 30/30, 94/95, 25/31, 51/55.
- **Thời gian thêm:** trung bình 0,2–0,8 ms mỗi câu, lâu nhất 2 ms.

## Vì sao chọn cách này

| Cách | 30 câu | 95 câu | Đời thường (55) | 15 câu ngoài phạm vi: số câu không ra gì | Chờ thêm |
|---|---|---|---|---|---|
| Mốc: câu có dấu | 30 | 94 | 53 | 13 | 0 |
| A. Model 7B thêm dấu, lệch chữ thì bỏ cả câu | 20 | 60 | 15 | 13 | ~1,6 s |
| A. Như trên nhưng nhận từng chữ | 25 | 86 | 42 | 13 | ~1,6 s |
| B. BM25, bỏ dấu cả hai phía | 24 | 82 | 25 | **0** | gần 0 |
| C. A, không được thì B | 26 | 90 | 29 | 11 | ~1,6 s |
| **D. Cặp từ của kho luật + cụm đời thường** | **30** | **94** | **50** | **13** | **<1 ms** |

A thua vì model đổi chữ ở 53/140 câu. B thua vì câu nào cũng ra kết quả, kể cả câu ngoài phạm vi.
Mốc phải đạt là 24/30 và 82/95.

## Còn yếu

- **Câu đời thường chỉ đúng khoảng 90% số chữ** (câu kiểu luật: 99%). Hay sai: tới → tôi, đóng → động,
  anh → ảnh, hồi → hội, nghỉ → nghị. 52/55 câu `temporal_dev` có ít nhất một chữ sai dấu.
- **"nam" và "năm" sai 11/93 lần.** Truy hồi vẫn ra đúng điều, nhưng model trả lời đọc câu đã sai dấu nên có thể
  hiểu lầm "lao động nam". Phép so bỏ dấu không bắt được lỗi này.
- **Tên riêng có thể bị thêm dấu** nếu trùng một chữ trong kho.
- **Chưa đo:** kho v2 và điểm câu trả lời cuối. Mới thử tay 2 câu qua bot thật: trước không tìm thấy gì, sau trích
  cùng điều luật với bản có dấu.
- Danh sách cụm đời thường được viết sau khi đã thấy một số lỗi trên bốn bộ đầu, nên hai bộ "chưa xem" là số nên tin hơn.
- Bộ câu là câu có dấu bị máy bỏ dấu, không phải câu người dùng thật gõ (thiếu viết tắt, sai chính tả).

## Các câu bị thêm sai dấu

30 + 95 + 31 câu có đáp án: 14 câu sai ít nhất một chữ, cả 14 vẫn tìm đúng điều luật ở hạng 1 hoặc 2.

| Câu | Sai |
|---|---|
| Dưỡng sức phục hồi sức khoẻ… (2 câu) | khoẻ → khỏe (chỉ khác kiểu đặt dấu) |
| Lao động nữ được nghỉ thai sản trước và sau khi sinh con tổng cộng 06 tháng. | cộng → công |
| Lao động nữ sinh đôi thì tính từ con thứ hai… | đôi → đối |
| Lao động nam đóng bảo hiểm xã hội cao hơn 35 năm khi nghỉ hưu… | nam → năm |
| Lao động nữ cần đóng bảo hiểm xã hội bao nhiêu năm để mức lương hưu hằng tháng đạt 45%? | cần → căn, năm → nam, đạt → đất |
| Người tham gia bảo hiểm xã hội tự nguyện cần đóng bao nhiêu năm để hưởng lương hưu? | cần → căn, đóng → động, năm → nam |
| Lao động nam đóng bảo hiểm xã hội bao nhiêu năm để được hưởng trợ cấp một lần… | nam → năm, năm → nam |
| Lao động nữ đóng bảo hiểm xã hội bao nhiêu năm để được hưởng trợ cấp một lần… | năm → nam |
| Tôi vừa nghỉ việc, muốn xin trợ cấp thất nghiệp. Tôi cần đáp ứng điều kiện gì… | tôi → tối, cần → căn |
| Vợ tôi sinh con, tôi đang đóng bảo hiểm xã hội. Vợ nghỉ được bao lâu… | nghỉ → nghị |
| Tôi đã đóng bảo hiểm xã hội 10 năm, năm nay 62 tuổi… | nay → này |
| Công ty tôi cố tình không đóng bảo hiểm xã hội… | cố → có, tình → tính |
| Tôi đang mang thai tháng thứ 8. Công ty có được yêu cầu tôi làm ca đêm không? | có → cổ |

Câu mất hẳn so với bản có dấu (bộ `bhxh_graph_set`): "Trợ cấp hưu trí xã hội là gì?". Câu này được thêm dấu đúng hết,
chỉ khác chữ hoa đầu câu.
