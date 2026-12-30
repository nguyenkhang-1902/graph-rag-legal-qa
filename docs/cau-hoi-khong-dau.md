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

- **Không gọi model.** Bảng đếm dựng một lần từ kho, dưới 1 giây, ở câu không dấu đầu tiên.
- **Không đổi được chữ hay số**, vì chỉ chọn trong các chữ mà bỏ dấu ra đúng chữ người dùng gõ.
- **Chỉ đụng câu gần như không dấu**: tỉ lệ âm tiết mang dấu dưới `REACCENT_MAX_ACCENTED_RATIO` = 0,4.
  289 câu có dấu dùng để chọn ngưỡng có tỉ lệ thấp nhất là 0,46. Chữ đã có dấu thì giữ nguyên.
- **Bỏ qua câu tiếng nước ngoài** (hơn 30% số từ có nguyên âm nhưng không phải âm tiết tiếng Việt) và từ viết hoa
  2–3 chữ như "OT", "VAT" nằm giữa câu thường.
- Kho luật thiếu lời hỏi đời thường ("cho tôi hỏi", "vợ tôi", "tôi là nam") nên có thêm 101 cụm viết tay. Các cụm này
  và cụm trong `LAY_TERMS` được tính nặng hơn chữ trong kho.
- Mọi chữ số tính như nhau khi đếm, nhờ vậy "nam 61 tuổi" dùng được số đếm của "nam 60 tuổi".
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
| **Chưa xem lúc chọn cách làm:** câu mở đầu `long_conversations` (69) | 64 [84–97%] | 3 [1–12%] | **61** [79–94%] |
| **Chưa xem:** `multi_part_questions` (15) | 15 [80–100%] | 5 [15–58%] | **15** [80–100%] |

¹ Không có đáp án: "đúng" là tìm ra điều đứng đầu của chính câu đó khi có dấu.

- **Sau rerank:** 30/30 và 94/95, bằng câu có dấu.
- **Câu có dấu:** không câu nào trong 226 câu bị đổi.
- **15 câu ngoài phạm vi:** 13 câu không tìm thấy gì, đúng 13 câu như khi có dấu.
- **Gõ lẫn** (cứ 4 chữ thì 1 chữ còn dấu): 30/30, 94/95, 25/31, 51/55.
- **Thời gian thêm:** trung bình 0,2–0,9 ms mỗi câu, lâu nhất 2 ms.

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
- **"nam" và "năm" vẫn có thể lẫn** (sai 1/162 lần trên 7 bộ; trước khi thêm cụm chỉ giới tính là 15/162). Lẫn chữ này
  nguy hiểm hơn các chữ khác vì tuổi hưu của nam và nữ khác nhau. Phép so bỏ dấu không bắt được lỗi này.
- **Mất phần ghép thuật ngữ luật** ở 3/345 câu thử (cụm `LAY_TERMS` bị thêm sai dấu nên không khớp nữa).
- **Tên riêng có thể bị thêm dấu** nếu trùng một chữ trong kho.
- **Chưa đo:** kho v2 và điểm câu trả lời cuối. Mới thử tay 2 câu qua bot thật: trước không tìm thấy gì, sau trích
  cùng điều luật với bản có dấu.
- Danh sách cụm đời thường được viết sau khi đã thấy một số lỗi trên bốn bộ đầu, nên hai bộ "chưa xem" là số nên tin hơn.
  Sau lần đo đầu trên hai bộ đó (60/69 và 15/15), code được sửa theo lỗi của code review, không theo lỗi của hai bộ này.
- Bộ câu là câu có dấu bị máy bỏ dấu, không phải câu người dùng thật gõ (thiếu viết tắt, sai chính tả).

## Các câu bị thêm sai dấu

30 + 95 + 31 câu có đáp án: 11 câu sai ít nhất một chữ, tất cả vẫn tìm đúng điều luật.

| Câu | Sai | Hạng của điều đúng |
|---|---|---|
| Dưỡng sức phục hồi sức khoẻ sau thai sản được nghỉ mấy ngày? | khoẻ → khỏe | 1 |
| Dưỡng sức phục hồi sức khoẻ sau khi ốm đau? | khoẻ → khỏe | 1 |
| Lao động nữ được nghỉ thai sản trước và sau khi sinh con tổng cộng 06 tháng. | cộng → công | 1 |
| Lao động nữ sinh đôi thì tính từ con thứ hai, mỗi con mẹ được nghỉ thai sản thêm 02 tháng. | đôi → đối | 1 |
| Lao động nữ cần đóng bảo hiểm xã hội bao nhiêu năm để mức lương hưu hằng tháng đạt 45%? | cần → căn, đạt → đất | 1 |
| Người tham gia bảo hiểm xã hội tự nguyện cần đóng bao nhiêu năm để hưởng lương hưu? | cần → căn, đóng → động | 1 |
| Tôi vừa nghỉ việc, muốn xin trợ cấp thất nghiệp. Tôi cần đáp ứng điều kiện gì và trong bao lâu phải nộp hồ sơ? | tôi → tối, cần → căn | 2 |
| Vợ tôi sinh con, tôi đang đóng bảo hiểm xã hội. Vợ nghỉ được bao lâu và có trợ cấp một lần không? | nghỉ → nghị | 1 |
| Công ty tôi cố tình không đóng bảo hiểm xã hội. Bị xử lý thế nào? | cố → có, tình → tính | 1 |
| Tôi đang mang thai tháng thứ 8. Công ty có được yêu cầu tôi làm ca đêm không? | có → cổ | 1 |
| Số giờ làm thêm trong 01 ngày không được quá bao nhiêu phần trăm số giờ làm việc bình thường? | số → sổ | 2 |

Câu mất hẳn so với bản có dấu (bộ `bhxh_graph_set`): "Trợ cấp hưu trí xã hội là gì?". Câu này được thêm dấu đúng hết,
chỉ khác chữ hoa đầu câu.

## Chạy cùng bước che thông tin cá nhân (30/12/2026)

Thứ tự: che thông tin → thêm dấu → viết lại câu hỏi nối tiếp. Model và kho chỉ thấy bản đã che. Nhãn như `[ĐỊA CHỈ]` không tính là
chữ có dấu, và số viết bằng chữ ("hai muoi ngay") được hiểu theo bản đã thêm dấu nên không bị coi là số lạ.

Kiểm trên bản sao kho: 255 câu có dấu không bị đổi. Hỏi thử 3 câu không dấu với model thật (2 câu kèm số giấy tờ, số điện thoại bịa):
0 số lọt vào nội dung gửi đi. Ba câu chỉ đủ để biết các bước nối đúng, không phải số đo chất lượng.
