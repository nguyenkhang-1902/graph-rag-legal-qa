# Che thông tin cá nhân trong câu hỏi

Người hỏi hay dán cả số điện thoại, CCCD, số tài khoản vào câu hỏi. Bot không cần
các số này để trả lời, nên `/chat` che chúng trước mọi bước khác: model, bước tìm
kiếm, log và câu trả lời chỉ thấy nhãn.

> `chuyển lương 15000000 vào stk 0123456789` → `chuyển lương 15000000 vào stk [STK]`

## Che gì

| Loại | Nhãn | Điều kiện |
|---|---|---|
| Email | `[EMAIL]` | theo dạng |
| Số điện thoại Việt Nam (0…, 84…, +84…, có cách/chấm/gạch/xuyệt) | `[SĐT]` | đầu số hợp lệ, hoặc có từ như "sđt", "zalo" |
| CCCD, CMND | `[CCCD]`, `[CMND]` | có từ ngữ cảnh |
| Mã số thuế | `[MST]` | có từ ngữ cảnh |
| Mã số, số sổ BHXH | `[BHXH]` | có từ ngữ cảnh |
| Thẻ BHYT | `[BHYT]` | mã 2 chữ + 13 số, hoặc có từ ngữ cảnh |
| Số tài khoản, số thẻ ngân hàng | `[STK]` | có từ ngữ cảnh |
| Dãy từ 9 chữ số bắt đầu bằng 0 | `[CCCD]` nếu đủ 12 số, còn lại `[ID]` | không cần từ ngữ cảnh |

Từ ngữ cảnh khớp cả khi gõ không dấu. Lương, tuổi, ngày tháng, bệnh, thai sản và số
hiệu văn bản được giữ nguyên vì bot cần chúng để trả lời và để tính thuế, tuổi hưu.

Bật/tắt bằng `PII_MASK_ENABLED` (mặc định bật, chỉ `false` mới tắt).

## Vì sao làm vậy

- **Che một chiều, không có bảng khôi phục.** Server không lưu hội thoại; giữ thêm
  bảng "nhãn → số thật" là tạo ra đúng thứ cần tránh.
- **Dãy số trần không bắt đầu bằng 0 cần từ ngữ cảnh đứng gần.** Chỉ dựa vào độ dài thì
  `Lương 120000000 một tháng` bị nhận nhầm là CMND 9 số. Tiền không bắt đầu bằng 0, nên
  dãy từ 9 chữ số bắt đầu bằng 0 được che luôn.
- **Phân biệt tiền với số giấy tờ khi chúng nằm gần nhau.** Số trông giống tiền (tròn
  nghìn, tách nhóm 3 bằng dấu chấm, có đơn vị, hoặc đứng sau "lương", "mức", "nhận"...)
  được giữ nguyên, trừ khi đứng sát từ chỉ giấy tờ (`CMND của tôi là 123456000`).
- **Thứ tự ưu tiên khi hai yêu cầu kéo ngược nhau:** không lọt số có từ chỉ loại đứng
  sát, rồi tới không che lương, rồi tới phần còn lại.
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
- 100.000 câu ghép ngẫu nhiên từ số bịa, lương, tuổi, ngày và số hiệu văn bản: 0 câu lọt
  số, 0 câu đổi khi che lần hai, 1 câu mất ngày tháng. Phép thử này chỉ phủ các kiểu viết
  đã nghĩ ra.
- Chưa có số đo tỷ lệ bỏ sót trên câu hỏi thật.

## Giới hạn

Còn lọt:

- Tên người, tên công ty, địa chỉ, ngày sinh, số hộ chiếu.
- Số không bắt đầu bằng 0 mà không có từ ngữ cảnh, hoặc từ ngữ cảnh cách quá 45 ký tự.
- Số trông giống tiền mà từ chỉ giấy tờ không đứng sát, hoặc chỉ có tên ngân hàng
  (`số tài khoản nhận lương 1234567000`, `Vietcombank 1234567000`).
- CMND 9 số đứng sau một chữ trùng với từ chỉ tiền (`CMND của chị Lương 123456789`).
- Mã BHXH gõ thiếu số (dưới 10 chữ số, không bắt đầu bằng 0).

Che nhầm:

- Số tiền viết liền đứng sát "tài khoản" (`tài khoản 15000000 rút ra được không`).
- Ngày viết bằng dấu chấm nối gạch ngang với một số khác, gần từ "sđt" (hiếm).
- Câu có từ của hai loại giấy tờ thì nhãn có thể sai loại, nhưng số vẫn bị che.
