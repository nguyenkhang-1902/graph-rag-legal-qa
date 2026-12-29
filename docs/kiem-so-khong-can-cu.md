# Đo bước kiểm số không có căn cứ

Đo ngày 29–30/12/2026, trước khi chọn cách chặn. Chưa đổi code của bot.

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

## Giới hạn

- Số câu sai ít (8), nên tỷ lệ bắt được 7/8 chỉ để tham khảo.
- Phần lớn câu hỏi do AI soạn. Quy tắc "tha số người hỏi" rút ra từ chính bộ này, nên khi code phải đo lại trên
  câu khác (các lượt sau của `long_conversations`).
- Chưa đo khi bật lọc theo ngày áp dụng.
