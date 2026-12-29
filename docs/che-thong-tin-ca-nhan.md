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
| Số tài khoản, số thẻ ngân hàng | `[STK]` | có từ ngữ cảnh, hoặc cạnh tên ngân hàng (trước hay ngay sau số) |
| Dãy liền từ 9 chữ số, hoặc dãy tách nhóm mà nhóm đầu bắt đầu bằng 0 và có từ 3 số | `[CCCD]` nếu 12 số bắt đầu bằng 0, còn lại `[ID]` | không cần từ ngữ cảnh, miễn không giống tiền |

Số có thể gõ tách nhóm bằng dấu cách, chấm, phẩy, gạch, kể cả tách từng chữ số
(`sổ bhxh 7 9 1 2 3 4 5 6 7 8`), và phải che trọn, không để sót nhóm cuối. Từ ngữ cảnh
khớp cả khi gõ không dấu. Lương, tuổi, ngày tháng, bệnh, thai sản và số
hiệu văn bản được giữ nguyên vì bot cần chúng để trả lời và để tính thuế, tuổi hưu.

Bật/tắt bằng `PII_MASK_ENABLED` (mặc định bật, chỉ `false` mới tắt).

## Vì sao làm vậy

- **Che một chiều, không có bảng khôi phục.** Server không lưu hội thoại; giữ thêm
  bảng "nhãn → số thật" là tạo ra đúng thứ cần tránh.
- **Dãy liền từ 9 chữ số thì che, trừ khi giống tiền.** Chỉ dựa vào độ dài thì
  `Lương 120000000 một tháng` bị nhận nhầm là CMND 9 số. Coi là tiền khi (tối đa 12 chữ số,
  không bắt đầu bằng 0) số đó tách nhóm 3 bằng dấu chấm hoặc phẩy, có đơn vị tiền phía sau, đứng gần
  từ như "lương", "vay", "bán", "thuế", hoặc là số tròn nghìn.
- **Từ chỉ giấy tờ đứng sát thì thắng dấu hiệu tiền** (`CMND của tôi là 123456000`).
- **Cạnh tên ngân hàng thì số tròn nghìn từ 9 chữ số vẫn là tài khoản**
  (`Vietcombank 1234567000`), nhưng từ tiền vẫn thắng (`Vietcombank cho vay 500000000`).
- **Số lẻ từ 10 chữ số trở lên được che dù gần từ tiền.** Độ dài đó gần như luôn là mã BHXH,
  MST hay tài khoản (`em đóng được 5 năm, 7912345678 tra giúp`), hiếm khi là tiền.
- **Từ tiền xét trên chữ còn dấu,** vì bỏ dấu thì "nhận"/"nhân", "bán"/"bạn" lẫn nhau. Dạng
  không dấu chỉ nhận những từ ít nhầm.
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
- Bộ thử khó 76 câu do người khác soạn từ đặc tả, không xem code
  (`tests/serving/pii_hard_cases.json`): trước khi sửa đúng 64/76, lọt 12/48 câu có số cần
  che; sau khi sửa đúng 76/76, 0 câu mất số cần giữ. Mẫu đã được sửa theo chính bộ này nên
  con số sau lạc quan hơn thực tế.
- 100.000 câu ghép ngẫu nhiên từ số bịa, tên ngân hàng, số tiền, tuổi, ngày và số hiệu văn
  bản: 38 câu lọt (số 9 chữ số nối ngay sau một số tiền), 1 câu mất số cần giữ, 0 câu đổi khi
  che lần hai.
- 60.000 câu ghép với số tách nhóm ngẫu nhiên và tiền gõ đủ kiểu (150k, 15tr5, 15,5 triệu,
  15 000 000): 44 câu lọt, gần hết là số cạnh tên ngân hàng tách nhóm 3 như tiền, 0 câu mất số
  cần giữ, 0 câu đổi khi che lần hai. Hai phép trộn này chỉ phủ các kiểu viết đã nghĩ ra.
- Chưa có số đo tỷ lệ bỏ sót trên câu hỏi thật.
- Nửa giữ kín của bộ thử khó (76 câu, không dùng khi sửa mẫu): đúng 62/76 → 73/76, câu lọt
  14/48 → 3/48 (Wilson 95%: 2–17%), 0 câu mất số cần giữ. Đây là con số nên tin. Đáp án do
  LLM soạn từ đặc tả, chưa có người duyệt.

## Giới hạn

Còn lọt:

- Tên người, tên công ty, địa chỉ, ngày sinh, số hộ chiếu.
- Số lẻ 9 chữ số, hoặc số tròn nghìn, đứng sau từ tiền mà không sát từ chỉ giấy tờ
  (`CMND của chị Lương 123456789`, `nhận lương qua Vietcombank 1234567000`).
- Số 9 chữ số nối ngay sau một số tiền, vì trông như "lương từ A đến B"
  (`lương 15000000, 123456789 là của em`).
- Số cạnh tên ngân hàng mà tách nhóm 3 bằng chấm hoặc phẩy (`Vietcombank 834.543.674`).
- Số điện thoại tách nhóm mà có nhóm giống năm (`gọi 09 1919 1966`).
- Số tròn nghìn không có từ ngữ cảnh, hoặc chỉ có chữ "ngân hàng" chung chung
  (`ngân hàng 1234567000`).
- Dãy dưới 9 chữ số, hoặc dãy tách nhóm không bắt đầu bằng 0, mà không có từ ngữ cảnh trong
  45 ký tự (`212 345 678 của em`).
- Gõ không dấu: "vay" cũng là "vậy", nên `vay 123456789 la so gi` bị coi là tiền.

Che nhầm:

- Số tiền viết liền đứng sát "tài khoản" (`tài khoản 15000000 rút ra được không`), hoặc số
  tròn từ 9 chữ số cạnh tên ngân hàng mà không có từ tiền (`gửi Vietcombank 500000000 lãi sao`).
- Số tiền lẻ từ 9 chữ số không kèm từ tiền hay đơn vị, và số tiền lẻ từ 10 chữ số không kèm
  đơn vị (`thu nhập năm 1234567890`).
- Số điện thoại viết tách nhóm, gần tên ngân hàng, có thể nuốt luôn con số đứng ngay sau.
- Câu có từ của hai loại giấy tờ thì nhãn có thể sai loại, nhưng số vẫn bị che.
- Mã tài khoản kế toán (`tk 911 334 338`) bị nhận nhầm là số tài khoản.
