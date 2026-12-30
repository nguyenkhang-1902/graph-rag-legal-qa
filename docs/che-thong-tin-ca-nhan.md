# Che thông tin cá nhân trong câu hỏi

Người hỏi hay dán cả số điện thoại, CCCD, số tài khoản vào câu hỏi. Bot không cần
các số này để trả lời, nên `/chat` che chúng trước mọi bước khác: model, bước tìm
kiếm, log và câu trả lời chỉ thấy nhãn.

> `chuyển lương 15000000 vào stk 0123456789` → `chuyển lương 15000000 vào stk [STK]`

## Che gì

Nguyên tắc: **không chắc thì che**. Một con số chỉ được giữ khi nhận ra rõ nó là tiền có đơn
vị (hoặc tiền tròn đứng cạnh từ như "lương"), ngày, năm, tuổi, số lượng, phần trăm, hệ số hay số
hiệu luật. Còn lại đều thành `[SỐ]`, và câu trả lời kèm lời nhắc ghi thêm đơn vị nếu đó là số tiền.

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
| Hộ chiếu | `[HỘ CHIẾU]` | chữ cái + 7–8 số, hoặc số đứng sau "hộ chiếu", "passport" |
| Địa chỉ | `[ĐỊA CHỈ]` | có phần từ cấp phường/xã trở xuống: số nhà, ngõ, hẻm, đường, thôn, ấp, chung cư, phòng... |
| Mã nhân viên, số hồ sơ, hợp đồng, biển số, OTP, số đọc thành chữ, mọi dãy số từ 4 chữ số không rõ loại | `[SỐ]` | mặc định |

**Cố ý giữ:** tên người, ngày sinh, và tên tỉnh/huyện/quận đứng một mình (bot cần để tra lương tối
thiểu vùng). Tên trong một cụm địa chỉ thì bị che theo cả cụm.

Số có thể gõ tách nhóm bằng dấu cách, chấm, phẩy, gạch, kể cả tách từng chữ số
(`sổ bhxh 7 9 1 2 3 4 5 6 7 8`), và phải che trọn, không để sót nhóm cuối. Từ ngữ cảnh
khớp cả khi gõ không dấu. Lương, tuổi, ngày tháng, bệnh, thai sản và số
hiệu văn bản được giữ nguyên vì bot cần chúng để trả lời và để tính thuế, tuổi hưu.

Bật/tắt bằng `PII_MASK_ENABLED` (mặc định bật, chỉ `false` mới tắt).

## Vì sao làm vậy

- **Che một chiều, không có bảng khôi phục.** Server không lưu hội thoại; giữ thêm
  bảng "nhãn → số thật" là tạo ra đúng thứ cần tránh.
- **Vì sao đảo sang "không chắc thì che".** Cách cũ liệt kê thứ cần che nên kiểu viết chưa nghĩ ra là
  lọt. Cách mới liệt kê thứ được giữ: kiểu viết lạ thì bị che, sai cũng chỉ mất một con số mà người
  hỏi gõ lại được.
- **Mẫu cũ vẫn chạy trước** để gắn đúng loại nhãn; lớp "không chắc" quét phần còn lại
  (`app/serving/pii_strict.py`).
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

Mỗi bộ dưới đây có 420 câu (320 câu có thứ cần che, 100 câu không) do người viết khác soạn từ đặc
tả, không xem code. Mỗi bộ chỉ chấm **một lần** khi chưa ai mở ra; sau đó mới dùng để sửa luật.
"Lọt" nghĩa là câu còn sót ít nhất một phần thông tin cần che.

| Bộ | Bản cũ (chưa có luật mới) | Bản mới, lần chấm đầu | Che oan |
|---|---|---|---|
| 1 | 221/320 = 69% | 13/320 = 4,1% (Wilson 95%: 2,4–6,8) | 3/420 |
| 2 | 234/320 = 73% | 24/320 = 7,5% (5,1–10,9) | 3/420 |
| 3 | 231/320 = 72% | **6/320 = 1,9% (0,9–4,0)** | 0/420 |

- **Con số nên tin là 1,9% của bộ 3.** Sáu câu đó đã được sửa, nhưng bản sau khi sửa chưa có bộ câu
  mới để chấm. Bộ 2 cố ý khó hơn, nên 7,5% → 1,9% không hoàn toàn do luật tốt lên.
- Sau bộ 3, bước soát code và phá thử còn tìm thêm vài kiểu lọt mà cả ba bộ không có (dãy số đứng trước
  "cho", "nha", "con"; số CMND sau chữ "câu", "vùng") và một kiểu che oan ("lương cơ sở 2.340.000").
  Đã sửa, có test. Điều này cho thấy vẫn còn kiểu viết chưa ai nghĩ tới.
- 6 câu lọt ở bộ 3: 3 địa chỉ (sót tên xóm hoặc số nhà), 2 số đọc thành chữ, 1 email viết né `(a)`.
  Hộ chiếu, CCCD, điện thoại, tài khoản, mã BHXH, mã số thuế: 0 câu lọt.
- Che oan trên 745 câu hỏi của các bộ đề có sẵn: 0 câu. Trên 239 câu trả lời đã lưu của bot: 1 câu.
- Trộn ngẫu nhiên 2 × 20.000 câu: 0 câu lọt, 0 câu đổi khi che lần hai. Khoảng 5–10% số tiền lẻ
  không ghi đơn vị bị che, đúng theo nguyên tắc.
- Cả ba bộ và bộ dùng để chỉnh (tổng 1.460 câu, dữ liệu bịa) nằm ở
  `tests/serving/pii_blind_cases.json`, giờ chỉ còn giá trị chống thụt lùi.
- Đáp án do LLM soạn, chưa có người duyệt. Chưa đo trên câu hỏi thật.

## Giới hạn

**Không có con số nào ở trên chứng minh được 100%.** Địa chỉ gõ tự do là phần yếu nhất, vì không có
hình dạng cố định như dãy số.

Còn lọt:

- Địa chỉ không có từ báo hiệu nào (`nhà em ngay sau chợ cũ`), tên làng xóm lạ viết thường.
- Số từ 1 đến 3 chữ số đứng riêng.
- Tên tài khoản mạng xã hội, đường dẫn trang cá nhân.
- Dãy số có chữ thường chen giữa (`079 rồi tới 201 rồi 001234` chỉ che phần đủ dài).
- Số ghi kèm đơn vị tiền thì luôn được coi là tiền (`12345678 đ`).

Che nhầm:

- Số tiền lẻ không ghi đơn vị (`trợ cấp 7123456`), số tổng đài (`1900 9068`).
- Tên người có chữ trùng từ chỉ địa danh (`Võ Thị Xóm Nhỏ`).
- Nơi làm việc ghi kèm địa chỉ cũng bị che như địa chỉ nhà.
- Câu có từ của hai loại giấy tờ thì nhãn có thể sai loại, nhưng số vẫn bị che.
