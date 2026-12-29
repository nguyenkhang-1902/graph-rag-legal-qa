# Che thông tin cá nhân trong câu hỏi

Người hỏi hay dán cả số điện thoại, CCCD, số tài khoản vào câu hỏi. Bot không cần
các số này để trả lời, nên `/chat` che chúng trước mọi bước khác: model, bước tìm
kiếm, log và câu trả lời chỉ thấy nhãn.

> `chuyển lương 15000000 vào stk 0123456789` → `chuyển lương 15000000 vào stk [STK]`

## Che gì

| Loại | Nhãn | Điều kiện |
|---|---|---|
| Email | `[EMAIL]` | theo dạng |
| Số điện thoại Việt Nam (0…, 84…, +84…, có cách/chấm/gạch) | `[SĐT]` | đầu số hợp lệ, hoặc có từ như "sđt", "zalo" |
| CCCD, CMND | `[CCCD]`, `[CMND]` | có từ ngữ cảnh |
| Mã số thuế | `[MST]` | có từ ngữ cảnh |
| Mã số, số sổ BHXH | `[BHXH]` | có từ ngữ cảnh |
| Thẻ BHYT | `[BHYT]` | mã 2 chữ + 13 số, hoặc có từ ngữ cảnh |
| Số tài khoản, số thẻ ngân hàng | `[STK]` | có từ ngữ cảnh |

Từ ngữ cảnh khớp cả khi gõ không dấu. Lương, tuổi, ngày tháng, bệnh, thai sản và số
hiệu văn bản được giữ nguyên vì bot cần chúng để trả lời và để tính thuế, tuổi hưu.

Bật/tắt bằng `PII_MASK_ENABLED` (mặc định bật, chỉ `false` mới tắt).

## Vì sao làm vậy

- **Che một chiều, không có bảng khôi phục.** Server không lưu hội thoại; giữ thêm
  bảng "nhãn → số thật" là tạo ra đúng thứ cần tránh.
- **Dãy số trần cần từ ngữ cảnh đứng gần.** Chỉ dựa vào độ dài thì
  `Lương 120000000 một tháng` bị nhận nhầm là CMND 9 số. Số tròn nghìn hoặc có đơn vị
  tiền (tối đa 10 chữ số, không bắt đầu bằng 0) được coi là tiền dù đứng gần từ ngữ cảnh.
- **Nhiều giá trị cùng loại dùng chung một nhãn, không đánh số.** Câu trả lời không cần
  phân biệt hai số điện thoại. Nhãn `[SĐT_1]` thì thêm chữ số vào câu, dễ lẫn với bước
  đối chiếu số liệu.
- **Lỗi thì dừng.** Hàm che lỗi thì request trả 500, câu gốc không đi tiếp tới model.
- **Log.** Lỗi ở bước xác định ngày áp dụng chỉ ghi loại lỗi, vì nội dung lỗi có thể kèm
  câu hỏi (hiến pháp Điều 10).

## Số đo

- Che oan 0/289 câu trong sáu bộ đề (`bhxh_eval_set`, `bhxh_qa_set`, `bhxh_graph_set`,
  `_multihop_raw`, `navigational_questions`, `temporal_dev`). Đây là bằng chứng yếu: chỉ
  2 câu trong đó có dãy từ 6 chữ số.
- Chưa có số đo tỷ lệ bỏ sót trên câu hỏi thật. Các ca phải che trong
  `tests/serving/test_pii.py` là số bịa.

## Giới hạn

- Chưa che tên người, tên công ty, địa chỉ, ngày sinh, số hộ chiếu.
- Số giấy tờ đứng một mình, không có từ ngữ cảnh, thì không che
  (`001099012345 muốn rút bhxh`).
- Số giấy tờ hoặc tài khoản tối đa 10 chữ số, không bắt đầu bằng 0 và kết thúc bằng
  `000` thì bị coi là tiền và không che.
- Số tiền lẻ, liền nhau, không kèm đơn vị mà đứng gần từ "tài khoản" hay tên ngân hàng
  thì bị che nhầm (`tài khoản nhận 15500500`).
- Số viết tách nhóm rồi tới ngay một số khác thì nuốt luôn số đó
  (`CMND 123 456 789 45 tuổi` mất số 45).
- Nếu câu có cả từ của hai loại giấy tờ thì nhãn có thể sai loại, nhưng số vẫn bị che.
