# Kiểm số không có căn cứ: đo và cách chặn

Đo ngày 29–30/12/2026. **Đã chọn phương án 2:** ẩn câu văn có số lạ, số do người hỏi tự nêu thì chỉ cảnh báo.
Các mục từ "Cách đo" tới "17 câu bị cờ" là số đo *trước* khi đổi code; kết quả sau khi đổi ở mục "Sau khi ẩn câu văn".

**Định nghĩa.** Một câu trả lời *bị gắn cờ* khi `ungrounded_numbers` ([grounding.py](../app/serving/grounding.py))
tìm thấy ít nhất một số (phần trăm, tiền, số kèm đơn vị thời gian/lần/tuổi) không có trong các Điều được trích hay
trong kết quả bộ tính. *Gắn nhầm* là câu bị gắn cờ mà mọi số bị cờ đều dùng đúng. Đơn vị đếm là câu trả lời.

## Cách đo

- Bot thật (qwen2.5:7b, nhiệt độ 0,2, có rerank) trên bản sao kho, `TEMPORAL_ENABLED=false`, mỗi câu chạy một lần.
- 255 câu: `bhxh_eval_set` 30, `bhxh_qa_set` 95 có đáp án + 15 ngoài phạm vi, `bhxh_graph_set` 31,
  `multi_part_questions` 15, lượt mở đầu của `long_conversations` 69. Không dùng bộ test thời điểm đã khóa.
- 237 câu có nội dung trả lời, 3 câu từ chối, 15 câu không tìm được Điều nào.
- Người chấm là trợ lý AI, đối chiếu nguyên văn Điều luật trong kho. **Chưa có người duyệt lại.**

## Kết quả

| | Số câu | Wilson 95% |
|---|---|---|
| Bị gắn cờ | 44/237 = 18,6% | 14,1–24,0% |
| Cờ đúng (có số sai luật) | 8/44 = 18,2% | 9,5–32,0% |
| **Cờ nhầm** | **36/44 = 81,8%** | 68,0–90,5% |

Vì sao nhầm: 26 câu chỉ nhắc lại số người hỏi tự nêu ("con bạn 2 tuổi"); 7 câu có số đúng trong Điều bot đã đọc
nhưng không trích, hoặc tính ra từ số đó; 3 câu là phép tính đúng hoặc số nằm trong bảng không kèm đơn vị.

Số sai mà **không** bị cờ: 1/20 câu lấy ngẫu nhiên trong 145 câu có số và không bị cờ (5%, 0,9–23,6%). Bước này chỉ biết
con số có mặt trong Điều hay không, không biết số bị hiểu sai.

## Ba phương án chặn

"Tha số người hỏi" = số đã có trong câu hỏi thì vẫn cảnh báo như cũ nhưng không chặn.

| Phương án | Bộ kiểm hiện tại: chặn oan | Tha số người hỏi: chặn oan | Tha số người hỏi: câu sai bị xử lý |
|---|---|---|---|
| 1. Từ chối cả câu | 36/237 = 15,2% (11,2–20,3) | 10/237 = 4,2% (2,3–7,6) | 7/8 |
| 2. Ẩn câu văn có số lạ | 36/237, mất 66/302 câu văn | 10/237, mất 26/172 câu văn, 1 câu trả lời thành rỗng | 7/8 |
| 3. Viết lại một lần, còn cờ thì từ chối | 28/237 = 11,8% (8,3–16,5) | 9/237 = 3,8% (2,0–7,1) | 7/8 (4 từ chối, 3 hết cờ) |

- Câu sai duy nhất lọt khi tha số người hỏi: người hỏi nêu sẵn "15 ngày" sai luật và bot lặp lại.
- Phương án 3 tốn thêm khoảng 25 giây cho mỗi câu bị cờ. Trong 17 câu viết lại, 13 câu vẫn còn cờ. 4 câu hết cờ gồm:
  1 câu sửa thành đúng, 1 câu bỏ số sai, 1 câu vẫn lạc đề, 1 câu **đang đúng bị viết thành sai**.
- Tha thêm số có trong Điều đã đọc nhưng không trích thì cờ còn 5 câu, nhưng chỉ bắt được 2/8 câu sai: model hay lấy
  số thật của Điều khác gán nhầm vào ý đang trả lời.

## 17 câu bị cờ không phải do số người hỏi

| Câu hỏi (rút gọn) | Số bị cờ | Chấm |
|---|---|---|
| Điều kiện hưởng lương hưu | 56 tuổi 3 tháng, 51 tuổi 8 tháng... | Sai: lấy bảng nghỉ hưu sớm làm tuổi nghỉ hưu thường |
| Sảy thai, nạo hút thai nghỉ bao lâu | 6 tháng | Sai: tối đa 50 ngày, theo tuần tuổi thai |
| Công ty không đóng BHXH bị phạt thế nào | 50–75 triệu | Sai: mức thấp nhất không phải 50 triệu |
| Trợ cấp phục vụ khi liệt cột sống | 50%, 70% | Sai: đó là trợ cấp tuất |
| Nam đóng 28 năm hưởng bao nhiêu | 71% | Sai: 61% |
| Sảy thai khi đã đóng 10 tháng | đủ 6 trong 12 tháng | Sai: điều kiện này không áp cho sảy thai |
| Người lao động thỏa thuận không đóng BHXH | 80–90 triệu | Sai: 500 nghìn–1 triệu |
| Hồ sơ trợ cấp thất nghiệp (đóng 72 tháng) | 5 ngày | Đúng, thiếu trích |
| Khám thai khi mang thai đôi | 10 ngày | Đúng: 5 lần × 2 ngày |
| Rút một lần hay chờ lương hưu | 62, 60 tuổi... | Đúng, thiếu trích |
| Vợ sinh con, trợ cấp một lần | 2 lần | Đúng, thiếu trích |
| Cố tình không đóng BHXH | 6 triệu | Đúng, thiếu trích |
| 8 năm bắt buộc + 5 năm tự nguyện | 13 năm | Đúng: phép cộng |
| Thuế với hợp đồng tư vấn thêm | 5%, 35% | Đúng: bảng thuế ghi số không kèm % |
| Lãnh trợ cấp thất nghiệp sau 3 năm | 15 ngày | Đúng, thiếu trích |
| Nghỉ chăm con ốm dưới 3 tuổi | 20 ngày | Đúng, thiếu trích |
| Bệnh nghề nghiệp suy giảm 18% | 11,5 lần | Đúng: 5 + 13 × 0,5 |

## Sau khi ẩn câu văn

**Vì sao chọn phương án 2.** Bắt được số câu sai ngang phương án 1 và 3 (7/8), nhưng người hỏi vẫn đọc được phần còn lại
của câu trả lời, không tốn thêm 25 giây và không có nguy cơ viết câu đúng thành sai như phương án 3.

**Cách làm** (`hide_ungrounded_sentences` trong [grounding.py](../app/serving/grounding.py)):

- Câu văn có số không nằm trong Điều được trích, trong bộ tính hay trong lời người hỏi thì thay bằng
  "(đã ẩn câu có số liệu lạ)", kèm một cảnh báo ở cuối. Số bị ẩn chỉ có trong trường `hidden_numbers` của API.
- "Lời người hỏi" là câu hỏi và các lượt trước do người dùng gõ, **không** gồm lời của bot, nên số bot bịa ở lượt trước
  không tự thành căn cứ. Hiểu cả cách gõ "28 nam", "20tr", "5 000 000", "2-3 ngay", "hai thang".
- Lời báo "Chưa tìm thấy quy định..." có nhắc số thì giữ lại; số bịa thêm phía sau trong cùng câu vẫn bị ẩn.

| | 240 câu cũ (áp lại lên câu trả lời đã lưu) | 60 lượt hỏi tiếp mới (chạy bot thật) |
|---|---|---|
| Câu trả lời có nội dung | 240 (gồm 3 câu từ chối) | 54 |
| Có số lạ | 44 | 13 = 24,1% (14,6–36,9) |
| Bị ẩn ít nhất một câu văn | 17 = 7,1% (4,5–11,0) | 3 = 5,6% (1,9–15,1) |
| **Ẩn oan** | 10 = 4,2% (2,3–7,5) | 1 = 1,9% (0,3–9,8) |
| Ẩn đúng | 7 trong 8 câu sai đã biết | 2 |
| Câu văn mất đi | 24/172 | 4/20 |

Cột phải là câu **chưa dùng** khi thiết kế: 60 lượt lấy ngẫu nhiên (seed 23) từ các lượt sau của `long_conversations`,
6 lượt không tìm được Điều nào. Ba câu bị ẩn: cộng sai số năm đóng (23 năm); chia sai 2.000.000 ÷ 24 thành 83 triệu;
và một câu tính đúng "từ ngày 11 đến ngày 20 là 10 ngày" (ẩn oan). 11 câu còn cảnh báo đều chỉ nhắc số người hỏi.

## Giới hạn

- Phép tính đúng do model tự làm vẫn bị ẩn: bộ kiểm không biết cộng trừ.
- Ẩn được số lạ, không sửa được kết luận sai. Trong 60 lượt mới có một câu trích đúng "từ đủ 70 đến dưới 75 tuổi" rồi
  kết luận ngược cho người 73 tuổi.
- Người hỏi nêu số sai luật mà bot lặp lại thì chỉ có cảnh báo.
- Chưa hiểu vài cách gõ: "28t", "12 củ", số không kèm đơn vị, số bằng chữ không dấu lớn hơn mười.
- Số bị ẩn nằm trong bảng hoặc chữ đậm thì phần trình bày quanh đó có thể bị vỡ.

- Số câu sai ít (8), nên tỷ lệ bắt được 7/8 chỉ để tham khảo.
- Phần lớn câu hỏi do AI soạn, và cả hai lần đo đều do AI chấm.
- Chưa đo khi bật lọc theo ngày áp dụng.

## Chạy lại với model thật sau khi gộp phần che thông tin cá nhân (30/12/2026)

qwen2.5:7b, có reranker, tắt lọc theo thời điểm, chạy trên bản sao kho. So từng câu với câu trả lời lưu ngày 29/12, tức
trước khi có bước ẩn số và bước che thông tin.

| Bộ | Trích đủ điều luật: trước | Sau |
|---|---|---|
| `bhxh_qa_set` (95) | 82 | 83 |
| `bhxh_eval_set` (30) | 26 | 27 |
| `multi_part_questions` (15) | 9 | 7 |
| **Tổng (140)** | **117 = 84%** (Wilson 95%: 77–89) | **117 = 84%** |

- Mất 4 câu, được thêm 4 câu (McNemar p = 1,0): không thấy chất lượng giảm. Mẫu này không đủ để loại trừ chênh vài điểm.
- Ngoài phạm vi: từ chối đúng 15/15. Trích dẫn bịa: 0. Lỗi hoặc quá giờ: 0.
- Câu trả lời có kèm "chưa tìm thấy quy định" ở `bhxh_qa_set`: 24 → 33/95 (p = 0,09). Chưa đủ để kết luận, cần theo dõi.
- Các bộ không có mốc cũ: `_multi_expanded` 5/20 câu trích đủ, `_multi7` 5/7, hỏi nối tiếp có lịch sử 6/10.
- Có số bị ẩn: 11/202 lượt = 5% (3–9). Ít nhất 4 lượt là phép tính đơn giản trông đúng nhưng kết quả không nằm sẵn trong
  điều luật: 8 + 5 = 13 năm, 7 triệu x 85% = 5,95 triệu, 6 năm x 0,5 = 3 tháng, 6 + 1 = 7 tháng. Đây là nhận định khi đọc lại, chưa có
  người duyệt.
- Không câu nào trong các bộ này chứa thông tin cá nhân, nên kết quả chỉ cho thấy bước che không làm hại câu hỏi thường.
  Việc che được thử riêng bằng 20 câu, trong đó 15 câu có thông tin bịa: 0 câu lọt vào nội dung gửi cho model.

**Quyết định (30/12/2026):** không sửa thêm phần ẩn nhầm phép tính. Câu trả lời sai hoặc bị ẩn nhầm để người xem lại xử lý.
Chấp nhận rủi ro này khi tỷ lệ còn dưới 10%; lần đo gần nhất là 5% (3–9). Vượt 10% thì xem lại cách làm.
