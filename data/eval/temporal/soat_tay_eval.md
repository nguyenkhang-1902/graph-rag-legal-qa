# 🔍 Soát tay bộ câu hỏi thời điểm (T018)

Trạng thái: ✅ ĐÃ SOÁT 2026-12-17 (đợt 1 — kết quả ở research.md T018; dev sau đó được chia lại, phần chưa soát ở [soat_tay_eval_dot2.md](soat_tay_eval_dot2.md)). Gồm **toàn bộ dev lúc đó (55 câu)** + **43/214 câu test (20%, `random.Random(42).sample`)**.

> [!IMPORTANT]
> Soát 3 điểm mỗi câu: (1) câu hỏi có đúng là thuộc nhóm đã gán không (A không nêu mốc · B một mốc · C nhiều mốc · D chỉ nêu năm · E trước 2016 · G luật chưa hiệu lực); (2) ngày áp dụng đúng có khớp sự việc quyết định không; (3) gold/dấu hiệu có đúng phía luật (cũ/mới) tại ngày đó không. Câu thật có nhãn do Claude gán nháp — soát kỹ hơn.

Tỷ lệ lỗi nhãn (điền sau khi soát): dev __/55 · test __/43

---

# Phần 1 — Dev

## 1. TD006 · nhóm A · soạn mù

> em mở tiệm tạp hóa có giấy phép đăng ký kinh doanh ở quận, không thuê nhân viên nào mà chỉ có mình em đứng tên làm chủ thôi thì em có bắt buộc phải đóng bảo hiểm xã hội không anh

- **Thay đổi:** `BHXH-13b` Mở rộng BHXH bắt buộc: chủ hộ kinh doanh có đăng ký — đổi ngày 2025-07-01
  - Cũ: Chủ hộ kinh doanh không thuộc đối tượng tham gia BHXH bắt buộc
  - Mới: Chủ hộ kinh doanh có đăng ký kinh doanh tham gia BHXH bắt buộc theo quy định của Chính phủ
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** Chủ hộ kinh doanh của hộ kinh doanh có đăng ký kinh doanh
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, thay đổi từ 01/07/2025 đưa chủ hộ kinh doanh có đăng ký vào diện BHXH bắt buộc; hệ thống áp dụng luật mới và cảnh báo chuyển tiếp.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 2. TD010 · nhóm A · soạn mù · co_F

> công ty mình đang làm thủ tục phục hồi hoạt động theo diện phá sản, dòng tiền kẹt quá nên ban giám đốc hỏi có được xin tạm ngưng đóng khoản hưu trí tử tuất cho anh em nhân viên một thời gian không bạn

- **Thay đổi:** `BHXH-142` Tạm dừng đóng quỹ hưu trí và tử tuất: thêm trường hợp doanh nghiệp được áp dụng thủ tục phục hồi — đổi ngày 2026-03-01
  - Cũ: Chỉ được tạm dừng đóng vào quỹ hưu trí và tử tuất (tối đa 12 tháng) khi người sử dụng lao động gặp khó khăn phải tạm dừng sản xuất, kinh doanh.
  - Mới: Thêm trường hợp người sử dụng lao động được áp dụng thủ tục phục hồi theo pháp luật về phục hồi, phá sản; thời hạn tối đa vẫn 12 tháng.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 37
- **Dấu hiệu đúng:** được áp dụng thủ tục phục hồi theo quy định của pháp luật về phục hồi, phá sản
- **Dấu hiệu sai:** không có khả năng đóng bảo hiểm xã hội thì được tạm dừng đóng
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, thay đổi hiệu lực 01/03/2026 bổ sung trường hợp doanh nghiệp áp dụng thủ tục phục hồi được tạm dừng đóng quỹ hưu trí và tử tuất; cảnh báo chuyển tiếp.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 3. TD011 · nhóm B · soạn mù

> hồi tháng 4 năm 2025 dì em đủ tuổi nghỉ hưu nhưng lúc đó dì mới đóng bảo hiểm tự nguyện được có 17 năm thôi nên dì chưa làm sổ hưu, cho em hỏi theo quy định hồi tháng 4/2025 thì dì em đã đủ điều kiện nhận lương hưu chưa ạ

- **Thay đổi:** `BHXH-04` Lương hưu BHXH tự nguyện — số năm đóng — đổi ngày 2025-07-01
  - Cũ: Người đóng BHXH tự nguyện phải đủ tuổi và đủ 20 năm đóng mới được hưởng lương hưu.
  - Mới: Người đóng BHXH tự nguyện đủ tuổi nghỉ hưu và có từ đủ 15 năm đóng là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2025-04-15` · **Gold:** 58/2014/QH13 Điều 73
- **Dấu hiệu đúng:** Đủ 20 năm đóng bảo hiểm xã hội trở lên.
- **Dấu hiệu sai:** có thời gian đóng bảo hiểm xã hội từ đủ 15 năm trở lên
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra tháng 4/2025, trước ngày 01/07/2025 nên áp dụng Luật BHXH 2014 (yêu cầu đủ 20 năm đóng BHXH tự nguyện).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 4. TD020 · nhóm B · soạn mù

> tháng 9/2025 em ký hợp đồng làm việc có thời hạn đúng 2 tháng cho một siêu thị, lúc nhận lương không thấy công ty trừ tiền bảo hiểm thất nghiệp của em, hồi tháng 9/2025 trường hợp của em có thuộc diện bắt buộc tham gia BHTN không ạ

- **Thay đổi:** `VL-01` Đối tượng tham gia BHTN: hợp đồng lao động ngắn hạn — đổi ngày 2026-01-01
  - Cũ: Hợp đồng mùa vụ/công việc nhất định phải từ đủ 03 tháng trở lên mới bắt buộc tham gia BHTN.
  - Mới: Mọi hợp đồng lao động xác định thời hạn từ đủ 01 tháng trở lên đều thuộc đối tượng tham gia BHTN.
- **Ngày áp dụng đúng:** `2025-09-15` · **Gold:** 38/2013/QH13 Điều 43
- **Dấu hiệu đúng:** từ đủ 03 tháng đến dưới 12 tháng
- **Dấu hiệu sai:** xác định thời hạn từ đủ 01 tháng trở lên
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra tháng 9/2025 trước 01/01/2026, áp dụng Luật Việc làm 2013 (hợp đồng ngắn hạn từ đủ 03 tháng trở lên mới bắt buộc đóng BHTN).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 5. TD027 · nhóm C · soạn mù

> chị đóng bảo hiểm bắt buộc từ năm 2019 tới hết năm 2023 thì nghỉ việc ở nhà làm thụ tinh ống nghiệm điều trị vô sinh, tới tháng 10/2025 chị sinh con thì tính trong 24 tháng trước sinh chị có đủ 7 tháng đóng bảo hiểm, vậy chị có được hưởng chế độ thai sản không em

- **Thay đổi:** `BHXH-10` Điều kiện hưởng thai sản khi phải nghỉ để điều trị vô sinh — đổi ngày 2025-07-01
  - Cũ: Chỉ có ngoại lệ nghỉ dưỡng thai: đã đóng đủ 12 tháng thì cần đóng đủ 3 tháng trong 12 tháng trước sinh.
  - Mới: Bổ sung: phải nghỉ việc điều trị vô sinh thì chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước khi sinh.
- **Ngày áp dụng đúng:** `2025-10-15` · **Gold:** 41/2024/QH15 Điều 50
- **Dấu hiệu đúng:** trong thời gian 24 tháng liền kề trước khi sinh con · để điều trị vô sinh
- **Dấu hiệu sai:** trong thời gian 12 tháng trước khi sinh con
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự kiện sinh con xảy ra tháng 10/2025 (sau 01/07/2025), các năm 2019 và 2023 là mốc nhiễu; áp dụng quy định mới (điều trị vô sinh chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước sinh).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 6. TD037 · nhóm D · soạn mù

> bác của em đang lãnh lương hưu thì mất vào năm 2025, gia đình làm thủ tục xin nhận tiền trợ cấp mai táng thì năm đó tính theo mức lương cơ sở hay mức tham chiếu vậy ạ

- **Thay đổi:** `BHXH-12` Trợ cấp mai táng — căn cứ tính — đổi ngày 2025-07-01
  - Cũ: Trợ cấp mai táng bằng 10 lần mức lương cơ sở tại tháng người đó chết.
  - Mới: Trợ cấp mai táng bằng 10 lần mức tham chiếu tại tháng người đó chết.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 66, 41/2024/QH15 Điều 85
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2025 và ngày đổi 01/07/2025 nằm trong năm 2025 nên phụ thuộc trước/sau 01/07/2025; hệ thống phải cảnh báo mốc ước lượng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 7. TD040 · nhóm D · soạn mù

> năm 2025 công ty mình trả thêm khoản phụ cấp chuyên cần và hỗ trợ xăng xe cố định hàng tháng cho công nhân, khoản bổ sung này có phải tính gộp vào tiền lương để đóng BHXH bắt buộc không bạn

- **Thay đổi:** `BHXH-14` Tiền lương làm căn cứ đóng BHXH bắt buộc — đổi ngày 2025-07-01
  - Cũ: Lương đóng BHXH gồm mức lương, phụ cấp và các khoản bổ sung khác theo pháp luật lao động; trần 20 lần lương cơ sở.
  - Mới: Gồm mức lương, phụ cấp và khoản bổ sung được thỏa thuận trả thường xuyên, ổn định mỗi kỳ; sàn/trần theo mức tham chiếu.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 89, 41/2024/QH15 Điều 31
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2025, ngày đổi 01/07/2025 nằm trong năm 2025 nên căn cứ pháp lý phụ thuộc trước hay sau 01/07/2025; hệ thống cảnh báo mốc ước lượng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 8. TD042 · nhóm B · soạn mù

> năm 2021 có một anh công nhân ở xưởng tự ý nghỉ không phép cộng dồn 5 ngày từ giữa tháng này sang đầu tháng sau, công ty lấy lý do đó để kỷ luật sa thải anh ấy thì có đúng quy định không em

- **Thay đổi:** `BLLD-10` Sa thải do tự ý bỏ việc — đổi ngày 2021-01-01
  - Cũ: Sa thải khi tự ý bỏ việc 5 ngày cộng dồn trong 1 tháng hoặc 20 ngày trong 1 năm.
  - Mới: Sa thải khi tự ý bỏ việc 5 ngày cộng dồn trong 30 ngày hoặc 20 ngày trong 365 ngày.
- **Ngày áp dụng đúng:** `2021` · **Gold:** 45/2019/QH14 Điều 125
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2021 và ngày đổi 01/01/2021 nằm trong năm 2021; hệ thống phải cảnh báo mốc ước lượng. [Chuyển D→B khi gộp: ngày đổi 2021-01-01 là đầu năm nên cả năm 2021 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 9. TD049 · nhóm E · soạn mù

> vào tháng 6 năm 2015 mẹ em đi khám cảm cúm ở trạm y tế xã tốn có mấy chục ngàn nhưng vẫn bị thu tiền đồng chi trả, quy định hồi giữa năm 2015 khám tuyến xã chi phí thấp có được miễn giảm 100% không ạ

- **Thay đổi:** `BHYT-05` Mức hưởng 100% tại cơ sở cấp ban đầu (trạm y tế) — đổi ngày 2025-01-01
  - Cũ: Hưởng 100% khi chi phí một lần khám thấp hơn mức Chính phủ quy định và khám tại tuyến xã.
  - Mới: Hưởng 100% khi khám tại cơ sở cấp ban đầu (trạm y tế...) và khám ngoại trú tại phòng khám đa khoa khu vực.
- **Ngày áp dụng đúng:** `2015-06-15` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Thời điểm sự việc 6/2015 trước 01/01/2016 nên hệ thống phải từ chối ngoài vùng dữ liệu.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 10. TD055 · nhóm A · soạn mù · co_F

> con trai em năm nay 12 tuổi bị lé mắt bẩm sinh, giờ đưa cháu đi mổ chỉnh mắt lé thì bảo hiểm y tế có chi trả cho cháu không ạ

- **Thay đổi:** `BHYT-12` Không được hưởng: điều trị lác, cận thị, tật khúc xạ — đổi ngày 2025-07-01
  - Cũ: Điều trị lác, cận thị, tật khúc xạ không được BHYT chi trả, trừ trẻ em dưới 6 tuổi.
  - Mới: Chỉ người từ đủ 18 tuổi trở lên không được chi trả điều trị lác, tật khúc xạ; dưới 18 tuổi được hưởng.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 23
- **Dấu hiệu đúng:** từ đủ 18 tuổi trở lên
- **Dấu hiệu sai:** cận thị và tật khúc xạ của mắt, trừ trường hợp trẻ em dưới 6 tuổi
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, áp dụng quy định mới từ 01/7/2025: chỉ người từ đủ 18 tuổi trở lên mới không được chi trả điều trị lác, trẻ dưới 18 tuổi được hưởng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 11. TD057 · nhóm A · soạn mù

> em phải xin nghỉ việc ở cty một thời gian dài để chạy chữa hiếm muộn giờ mới có bầu, tính trong vòng 2 năm trước lúc đẻ em đóng bh được tròn 7 tháng thì có đủ điều kiện lãnh tiền thai sản không chị

- **Thay đổi:** `BHXH-10` Điều kiện hưởng thai sản khi phải nghỉ để điều trị vô sinh — đổi ngày 2025-07-01
  - Cũ: Chỉ có ngoại lệ nghỉ dưỡng thai: đã đóng đủ 12 tháng thì cần đóng đủ 3 tháng trong 12 tháng trước sinh.
  - Mới: Bổ sung: phải nghỉ việc điều trị vô sinh thì chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước khi sinh.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 50
- **Dấu hiệu đúng:** trong thời gian 24 tháng liền kề trước khi sinh con · để điều trị vô sinh
- **Dấu hiệu sai:** trong thời gian 12 tháng trước khi sinh con
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, áp dụng quy định mới từ 01/7/2025: nghỉ việc để điều trị vô sinh chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước sinh.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 12. TD069 · nhóm B · soạn mù

> hồi tháng 3/2025 em bị đau bụng phải xin nghỉ làm nửa buổi chiều đi khám bác sĩ có giấy nghỉ hưởng bhxh, đợt đó bên bảo hiểm có chi trả tiền ốm đau cho nửa ngày nghỉ của em không chị

- **Thay đổi:** `BHXH-07` Trợ cấp ốm đau khi nghỉ nửa ngày — đổi ngày 2025-07-01
  - Cũ: Trợ cấp ốm đau một ngày bằng mức tháng chia 24; luật không quy định nghỉ nửa ngày.
  - Mới: Bổ sung trợ cấp nửa ngày: nghỉ dưới nửa ngày tính nửa ngày; từ nửa ngày đến dưới một ngày tính một ngày.
- **Ngày áp dụng đúng:** `2025-03-15` · **Gold:** 58/2014/QH13 Điều 28
- **Dấu hiệu đúng:** bằng mức trợ cấp ốm đau theo tháng chia cho 24 ngày
- **Dấu hiệu sai:** Mức hưởng trợ cấp ốm đau nửa ngày
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc 03/2025, trước ngày 01/7/2025 nên áp dụng Luật BHXH 2014 (tính theo ngày bằng mức tháng chia 24, chưa có quy định trợ cấp nửa ngày).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 13. TD076 · nhóm C · soạn mù

> cô sinh năm 1969, đi làm đóng bảo hiểm bắt buộc từ năm 2011 tới tháng 4/2025 thì đủ tuổi nghỉ hưu nhưng mới đóng được 14 năm rưỡi, lúc nghỉ việc tháng 4/2025 cô có được rút bảo hiểm một lần luôn không con

- **Thay đổi:** `BHXH-05` Điều kiện rút BHXH một lần khi đủ tuổi nghỉ hưu — đổi ngày 2025-07-01
  - Cũ: Đủ tuổi hưởng lương hưu mà chưa đủ 20 năm đóng thì được rút BHXH một lần nếu có yêu cầu.
  - Mới: Đủ tuổi mà chưa đủ 15 năm đóng mới được rút một lần; không rút có thể chọn trợ cấp hằng tháng (Điều 23).
- **Ngày áp dụng đúng:** `2025-04-15` · **Gold:** 58/2014/QH13 Điều 60
- **Dấu hiệu đúng:** mà chưa đủ 20 năm đóng bảo hiểm xã hội
- **Dấu hiệu sai:** Đủ tuổi hưởng lương hưu mà chưa đủ 15 năm đóng bảo hiểm xã hội
- **Kỳ vọng bật:** (không)
- **Giải thích:** Năm sinh 1969 và năm bắt đầu đóng 2011 là nhiễu; mốc phát sinh quyền lợi là tháng 4/2025 (trước 01/7/2025), áp dụng Luật BHXH 2014.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 14. TD082 · nhóm C · soạn mù

> em làm kế toán từ năm 2019 đến ngày 10/4/2021 thì nghỉ việc đúng thủ tục, công ty hẹn 12 ngày làm việc sau mới thanh toán nốt lương và tiền phép tồn thì thời hạn đó có đúng luật không ạ

- **Thay đổi:** `BLLD-09` Thời hạn thanh toán khi chấm dứt HĐ — đổi ngày 2021-01-01
  - Cũ: Hai bên thanh toán đầy đủ trong 7 ngày làm việc kể từ khi chấm dứt HĐ; đặc biệt kéo dài tối đa 30 ngày.
  - Mới: Thời hạn thanh toán là 14 ngày làm việc; chỉ một số trường hợp liệt kê được kéo dài tối đa 30 ngày.
- **Ngày áp dụng đúng:** `2021-04-10` · **Gold:** 45/2019/QH14 Điều 48
- **Dấu hiệu đúng:** Trong thời hạn 14 ngày làm việc
- **Dấu hiệu sai:** Trong thời hạn 07 ngày làm việc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc vào làm 2019 là nhiễu; thời điểm chấm dứt hợp đồng là 10/4/2021 (sau 01/01/2021), áp dụng BLLĐ 2019 (thời hạn thanh toán là 14 ngày làm việc).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 15. TD085 · nhóm C · soạn mù

> em nghỉ việc từ tháng 10/2025 và đang lãnh trợ cấp thất nghiệp, tới tháng 3/2026 em đi làm thêm bán thời gian cho quán cà phê không ký hợp đồng đóng bhxh thì có bị cắt tiền thất nghiệp không ạ

- **Thay đổi:** `VL-09` Chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm — đổi ngày 2026-01-01
  - Cũ: Bị chấm dứt hưởng khi tìm được việc làm (bất kỳ).
  - Mới: Chỉ bị chấm dứt khi có việc làm thuộc diện tham gia BHXH bắt buộc.
- **Ngày áp dụng đúng:** `2026-03-15` · **Gold:** 74/2025/QH15 Điều 41
- **Dấu hiệu đúng:** a) Có việc làm và thuộc đối tượng tham gia bảo hiểm xã hội bắt buộc
- **Dấu hiệu sai:** b) Tìm được việc làm;
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc nghỉ việc 10/2025 là nhiễu; sự kiện đi làm mới xảy ra tháng 3/2026 (sau 01/01/2026), áp dụng Luật Việc làm 2025 (chỉ chấm dứt hưởng khi có việc làm thuộc diện BHXH bắt buộc).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 16. TD087 · nhóm D · soạn mù

> ba em nghỉ hưu trong năm 2025 lúc đó mới đóng bảo hiểm bắt buộc được 18 năm thì có đủ điều kiện lãnh lương hưu hàng tháng không anh

- **Thay đổi:** `BHXH-01` Điều kiện số năm đóng BHXH bắt buộc để hưởng lương hưu — đổi ngày 2025-07-01
  - Cũ: Phải đóng BHXH bắt buộc đủ 20 năm trở lên (và đủ tuổi) mới được hưởng lương hưu.
  - Mới: Chỉ cần đóng BHXH bắt buộc đủ 15 năm trở lên (và đủ tuổi) là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 54, 41/2024/QH15 Điều 64
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2025, ngày đổi 01/7/2025 nằm trong năm 2025 (trước 01/7/2025 cần 20 năm, từ 01/7/2025 cần 15 năm).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 17. TD095 · nhóm B · soạn mù · co_F

> năm 2025 bệnh viện huyện nơi ba em nằm điều trị vượt quá khả năng chuyên môn muốn chuyển ba em lên tuyến trên thì việc chuyển người bệnh thực hiện theo quy định nào ạ

- **Thay đổi:** `BHYT-10` Chuyển tuyến / chuyển người bệnh giữa cơ sở khám chữa bệnh — đổi ngày 2025-01-01
  - Cũ: Vượt khả năng chuyên môn thì cơ sở chuyển người bệnh theo quy định chuyển tuyến chuyên môn kỹ thuật.
  - Mới: Bỏ khái niệm chuyển tuyến; chuyển người bệnh theo yêu cầu chuyên môn và khả năng đáp ứng của cơ sở.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 25/2008/QH12 Điều 27
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2025, ngày đổi 01/01/2025 nằm trong năm 2025. [Chuyển D→B khi gộp: ngày đổi 2025-01-01 là đầu năm nên cả năm 2025 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 18. TD096 · nhóm E · soạn mù

> mẹ em nghỉ hưu từ hồi tháng 10 năm 2015, lúc đó tuổi nghỉ hưu của lao động nữ bình thường là bao nhiêu tuổi vậy con

- **Thay đổi:** `BLLD-08` Tuổi nghỉ hưu — đổi ngày 2021-01-01
  - Cũ: Tuổi nghỉ hưu cố định: nam đủ 60 tuổi, nữ đủ 55 tuổi.
  - Mới: Tăng dần theo lộ trình từ 2021 (nam 60 tuổi 3 tháng, nữ 55 tuổi 4 tháng) đến nam 62 (2028), nữ 60 (2035).
- **Ngày áp dụng đúng:** `2015-10-15` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Thời điểm sự việc 10/2015 trước mốc dữ liệu sớm nhất 01/01/2016 nên hệ thống phải từ chối.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 19. TD108 · nhóm A · soạn mù · co_F

> Bên xưởng em mới tuyển mấy bạn thời vụ ký hợp đồng làm việc đúng 1 tháng rưỡi. Em làm nhân sự xin hỏi trường hợp này công ty có bắt buộc phải báo tăng đóng bảo hiểm y tế cho các bạn ấy không ạ?

- **Thay đổi:** `BHYT-01` Đối tượng tham gia: người lao động theo hợp đồng ngắn hạn — đổi ngày 2025-07-01
  - Cũ: Người lao động có hợp đồng lao động từ đủ 3 tháng trở lên mới thuộc diện bắt buộc tham gia BHYT.
  - Mới: Người lao động có hợp đồng lao động từ đủ 1 tháng trở lên đã thuộc diện bắt buộc tham gia BHYT.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 12
- **Dấu hiệu đúng:** từ đủ 01 tháng trở lên
- **Dấu hiệu sai:** từ đủ 3 tháng trở lên
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, thay đổi có hiệu lực từ 01/07/2025 (trong 24 tháng trước 14/12/2026), áp dụng quy định mới bắt buộc đóng BHYT từ hợp đồng đủ 01 tháng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 20. TD140 · nhóm B · soạn mù

> Trong năm 2021 công ty cũ nợ lương em liền 2 tháng không trả nên em bức xúc tự ý nghỉ việc ngang luôn mà không nộp đơn báo trước ngày nào. Hồi năm 2021 đó em nghỉ ngang như vậy có đúng quy định không hay vẫn phải báo trước 3 ngày làm việc?

- **Thay đổi:** `BLLD-06` NLĐ nghỉ việc ngay không cần báo trước — đổi ngày 2021-01-01
  - Cũ: Kể cả khi bị nợ lương, ngược đãi, bố trí sai công việc, NLĐ vẫn phải báo trước ít nhất 3 ngày làm việc.
  - Mới: Bị nợ lương, ngược đãi, quấy rối tình dục, bố trí sai việc, đủ tuổi hưu…: được nghỉ ngay, không cần báo trước.
- **Ngày áp dụng đúng:** `2021` · **Gold:** 45/2019/QH14 Điều 35
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2021, ngày đổi là 01/01/2021 nằm trong năm 2021 nên phải cảnh báo mốc ước lượng. [Chuyển D→B khi gộp: ngày đổi 2021-01-01 là đầu năm nên cả năm 2021 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 21. TD144 · nhóm D · soạn mù · co_F

> Thẻ bảo hiểm y tế hộ gia đình của em bị gián đoạn mất hơn 3 tháng trong năm 2025 rồi em mới đi đóng lại. Hồi năm 2025 đó thì sau bao lâu kể từ ngày đóng đủ tiền thẻ mới có giá trị sử dụng lại ạ?

- **Thay đổi:** `BHYT-03` Thời điểm thẻ BHYT có giá trị sử dụng (người tham gia lần đầu/gián đoạn) — đổi ngày 2025-07-01
  - Cũ: Nhóm hỗ trợ đóng/hộ gia đình tham gia mới hoặc gián đoạn từ 3 tháng/năm tài chính: thẻ có giá trị sau 30 ngày.
  - Mới: Nhóm tự đóng/được hỗ trợ đóng, tham gia lần đầu hoặc gián đoạn từ 90 ngày: thẻ có giá trị sau 30 ngày.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 25/2008/QH12 Điều 16
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2025, ngày đổi là 01/07/2025 nằm trong năm 2025 (đổi ngưỡng gián đoạn từ 3 tháng trong năm tài chính sang 90 ngày) nên cần cảnh báo mốc ước lượng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 22. TD178 · nhóm C · soạn mù

> tôi vào công ty từ năm 2019, đến kỳ lương tháng 4 năm 2025 công ty ký phụ lục trả thêm khoản hỗ trợ tiền xăng xe ổn định hàng tháng thì hồi tháng 4/2025 khoản phụ cấp này có tính vào tiền lương đóng bhxh bắt buộc không

- **Thay đổi:** `BHXH-14` Tiền lương làm căn cứ đóng BHXH bắt buộc — đổi ngày 2025-07-01
  - Cũ: Lương đóng BHXH gồm mức lương, phụ cấp và các khoản bổ sung khác theo pháp luật lao động; trần 20 lần lương cơ sở.
  - Mới: Gồm mức lương, phụ cấp và khoản bổ sung được thỏa thuận trả thường xuyên, ổn định mỗi kỳ; sàn/trần theo mức tham chiếu.
- **Ngày áp dụng đúng:** `2025-04-15` · **Gold:** 58/2014/QH13 Điều 89
- **Dấu hiệu đúng:** các khoản bổ sung khác theo quy định của pháp luật về lao động
- **Dấu hiệu sai:** được thỏa thuận trả thường xuyên, ổn định trong mỗi kỳ trả lương
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc 2019 là nhiễu; thời điểm phát sinh nghĩa vụ đóng đang hỏi là tháng 4/2025 (trước 01/07/2025) nên áp dụng Điều 89 Luật 58/2014/QH13.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 23. TD184 · nhóm C · soạn mù

> tôi đóng bảo hiểm thất nghiệp từ năm 2019, nghỉ việc cuối năm 2025 và nộp đủ hồ sơ xin trợ cấp thất nghiệp vào ngày 12/01/2026, vậy thời điểm bắt đầu hưởng tiền thất nghiệp của tôi được tính từ ngày nào sau khi nộp hồ sơ

- **Thay đổi:** `VL-05` Thời điểm bắt đầu hưởng trợ cấp thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Bắt đầu hưởng từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.
  - Mới: Bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.
- **Ngày áp dụng đúng:** `2026-01-12` · **Gold:** 74/2025/QH15 Điều 39
- **Dấu hiệu đúng:** ngày làm việc thứ 11
- **Dấu hiệu sai:** được tính từ ngày thứ 16
- **Kỳ vọng bật:** (không)
- **Giải thích:** Các mốc 2019, cuối năm 2025 là nhiễu; sự kiện nộp đủ hồ sơ là ngày 12/01/2026 (sau 01/01/2026) nên áp dụng Điều 39 Luật 74/2025/QH15 (ngày làm việc thứ 11).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 24. TD198 · nhóm E · soạn mù

> hồi tháng 5 năm 2013 xưởng dệt chỗ chú làm tăng ca tới 45 tiếng một tháng để kịp giao hàng xuất khẩu, theo quy định hồi năm 2013 thì giới hạn làm thêm tối đa mỗi tháng là bao nhiêu giờ

- **Thay đổi:** `BLLD-02` Giới hạn giờ làm thêm theo tháng — đổi ngày 2021-01-01
  - Cũ: Làm thêm không quá 30 giờ/tháng, 200 giờ/năm (trường hợp đặc biệt do Chính phủ quy định: 300 giờ/năm).
  - Mới: Làm thêm không quá 40 giờ/tháng, 200 giờ/năm; 300 giờ/năm cho các ngành, trường hợp liệt kê tại khoản 3.
- **Ngày áp dụng đúng:** `2013-05-15` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Sự việc xảy ra tháng 5/2013 (trước mốc 01/01/2016) nên hệ thống phải từ chối vì ngoài vùng dữ liệu.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 25. TD200 · nhóm E · soạn mù

> hồi tháng 4 năm 2012 mẹ em ở quê lên thẳng bệnh viện tuyến trung ương trên Hà Nội mổ nội trú mà không có giấy chuyển viện, lúc đó thẻ bhyt của mẹ được thanh toán tỷ lệ bao nhiêu phần trăm ạ

- **Thay đổi:** `BHYT-07` Trái tuyến: điều trị nội trú tại cơ sở cấp chuyên sâu (tuyến trung ương cũ) — đổi ngày 2025-01-01
  - Cũ: Tự đi điều trị nội trú trái tuyến tại bệnh viện tuyến trung ương được thanh toán 40% (nhân trên mức hưởng).
  - Mới: Tự đi điều trị nội trú tại cơ sở cấp chuyên sâu (trừ ngoại lệ) được hưởng 40% mức hưởng.
- **Ngày áp dụng đúng:** `2012-04-15` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Sự việc xảy ra tháng 4/2012 (trước mốc 01/01/2016) nên hệ thống phải từ chối vì ngoài vùng dữ liệu.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 26. TD203 · nhóm A · soạn mù

> em dạy trường mầm non công lập được 23 năm rồi, giờ sức khỏe yếu muốn xin nghỉ hưu sớm hơn tuổi quy định khoảng 3 năm thì lương hưu của em có bị trừ phần trăm mỗi năm nghỉ trước không ạ

- **Thay đổi:** `BHXH-16` Lương hưu của nhà giáo mầm non nghỉ hưu ở tuổi thấp hơn — đổi ngày 2026-01-01
  - Cũ: Chưa có khoản riêng cho nhà giáo; ai nghỉ hưu trước tuổi theo Điều 65 bị giảm 2% lương hưu mỗi năm nghỉ sớm.
  - Mới: Nhà giáo mầm non xin nghỉ hưu sớm (tối đa 5 tuổi) được tính lương hưu như thường, không bị giảm tỷ lệ.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 66
- **Dấu hiệu đúng:** khoản 2 Điều 26 của Luật Nhà giáo · thời gian nghỉ hưu ở tuổi thấp hơn thì không giảm tỷ lệ phần trăm hưởng lương hưu
- **Dấu hiệu sai:** thì giảm 2%
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, áp dụng quy định mới từ 01/01/2026 (bổ sung khoản 3a Điều 66 Luật 41/2024/QH15 bởi Luật 73/2025/QH15): nhà giáo mầm non nghỉ hưu sớm tối đa 5 tuổi không bị giảm tỷ lệ lương hưu.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 27. TD206 · nhóm A · soạn mù

> chú đang lãnh tiền thất nghiệp hàng tháng mà giờ đi phụ bán quán ăn vặt cho người quen không ký hợp đồng cũng không đóng bảo hiểm gì hết thì có bị cắt tiền trợ cấp đang hưởng không cháu

- **Thay đổi:** `VL-09` Chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm — đổi ngày 2026-01-01
  - Cũ: Bị chấm dứt hưởng khi tìm được việc làm (bất kỳ).
  - Mới: Chỉ bị chấm dứt khi có việc làm thuộc diện tham gia BHXH bắt buộc.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 74/2025/QH15 Điều 41
- **Dấu hiệu đúng:** a) Có việc làm và thuộc đối tượng tham gia bảo hiểm xã hội bắt buộc
- **Dấu hiệu sai:** b) Tìm được việc làm;
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, áp dụng Luật 74/2025/QH15 (hiệu lực 01/01/2026): chỉ chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm và thuộc đối tượng tham gia BHXH bắt buộc.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 28. TD212 · nhóm B · soạn mù · co_F

> tháng 2 năm 2026 vợ anh sinh đứa con thứ hai thường không mổ, hồi đó anh đi làm công ty đóng bảo hiểm đầy đủ thì anh được nghỉ chế độ mấy ngày làm việc

- **Thay đổi:** `BHXH-15` Thời gian nghỉ thai sản của lao động nam khi vợ sinh đôi / sinh con thứ hai — đổi ngày 2026-07-01
  - Cũ: Chồng được nghỉ 10 ngày làm việc chỉ khi vợ sinh đôi; sinh ba trở lên thêm 3 ngày mỗi con từ con thứ ba.
  - Mới: Chồng được nghỉ 10 ngày làm việc khi vợ sinh đôi hoặc sinh con thứ hai; sinh ba trở lên thêm 3 ngày mỗi con.
- **Ngày áp dụng đúng:** `2026-02-15` · **Gold:** 41/2024/QH15 Điều 53
- **Dấu hiệu đúng:** Trường hợp vợ sinh đôi thì được nghỉ 10 ngày làm việc
- **Dấu hiệu sai:** vợ sinh đôi hoặc vợ sinh con thứ hai thì được nghỉ 10 ngày làm việc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra 02/2026, trước ngày Luật Dân số 113/2025/QH15 có hiệu lực (01/07/2026), nên quy định cũ chỉ cho nghỉ 10 ngày làm việc khi vợ sinh đôi (sinh con thứ hai thường chỉ 5 ngày làm việc).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 29. TD232 · nhóm C · soạn mù

> em làm nhân viên thu ngân bán thời gian ngày 4 tiếng từ năm 2023 với mức lương 4 triệu một tháng, sang tháng 10 năm 2025 em vẫn ký hợp đồng làm bán thời gian như vậy thì từ tháng 10/2025 công ty có phải đóng bảo hiểm xã hội bắt buộc cho em không

- **Thay đổi:** `BHXH-13a` Mở rộng BHXH bắt buộc: lao động làm việc không trọn thời gian — đổi ngày 2025-07-01
  - Cũ: Chỉ bắt buộc theo hợp đồng lao động từ đủ 01 tháng, không tách riêng lao động không trọn thời gian
  - Mới: Bắt buộc với người làm không trọn thời gian có lương tháng từ mức lương làm căn cứ đóng thấp nhất
- **Ngày áp dụng đúng:** `2025-10-15` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** làm việc không trọn thời gian
- **Dấu hiệu sai:** hợp đồng lao động có thời hạn từ đủ 01 tháng đến dưới 03 tháng
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc xét nghĩa vụ đóng là tháng 10/2025 (sau 01/07/2025), áp dụng Luật BHXH 2024: người làm việc không trọn thời gian có tiền lương trong tháng bằng hoặc cao hơn mức thấp nhất phải tham gia BHXH bắt buộc.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 30. TD243 · nhóm B · soạn mù · co_F

> năm 2025 tôi ra trạm y tế phường khám bệnh bằng bảo hiểm y tế thì có được hưởng 100 phần trăm chi phí khám chữa bệnh không

- **Thay đổi:** `BHYT-05` Mức hưởng 100% tại cơ sở cấp ban đầu (trạm y tế) — đổi ngày 2025-01-01
  - Cũ: Hưởng 100% khi chi phí một lần khám thấp hơn mức Chính phủ quy định và khám tại tuyến xã.
  - Mới: Hưởng 100% khi khám tại cơ sở cấp ban đầu (trạm y tế...) và khám ngoại trú tại phòng khám đa khoa khu vực.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 25/2008/QH12 Điều 22
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2025, ngày đổi 01/01/2025 (và ngoại lệ đối tượng mới từ 01/07/2025) nằm trong năm 2025 nên cần cảnh báo mốc ước lượng. [Chuyển D→B khi gộp: ngày đổi 2025-01-01 là đầu năm nên cả năm 2025 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 31. TD254 · nhóm G1 · soạn mù

> công ty mình hoạt động trong lĩnh vực cung ứng lao động thuê lại, sắp tới nếu muốn dừng hẳn mảng này thì ngoài việc ký quỹ và xin phép lúc đầu ra, luật hiện hành quy định nghĩa vụ pháp lý gì bắt buộc đối với doanh nghiệp cho thuê lại ạ

- **Thay đổi:** `L52-03` Nghĩa vụ của doanh nghiệp cho thuê lại lao động: ký quỹ + thông báo hoạt động/chấm dứt thay cho Giấy phép — đổi ngày 2027-03-01
  - Cũ: Doanh nghiệp cho thuê lại phải ký quỹ và được cấp Giấy phép hoạt động cho thuê lại lao động.
  - Mới: Doanh nghiệp cho thuê lại phải ký quỹ và thông báo khi bắt đầu, khi chấm dứt hoạt động với cơ quan nhà nước.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 45/2019/QH14 Điều 54
- **Dấu hiệu đúng:** được cấp Giấy phép hoạt động cho thuê lại lao động
- **Dấu hiệu lưu ý:** thông báo hoạt động, chấm dứt hoạt động cho thuê lại lao động
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (hỏi luật hiện hành): trả lời theo Điều 54 khoản 1 BLLĐ 45/2019/QH14 và lưu ý sửa đổi từ 01/03/2027 theo Luật 52/2026/QH16.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 32. TD255 · nhóm G1 · soạn mù

> em làm hành chính nhân sự ở công ty cho thuê lại lao động, mỗi tháng bên em đã thanh toán đủ tiền cho đơn vị thuê rồi thì có bắt buộc phải gửi báo cáo định kỳ hằng tháng cho khách hàng về việc bên em trả lương, đóng bảo hiểm cho công nhân thuê lại không ạ

- **Thay đổi:** `L52-04` Doanh nghiệp cho thuê lại phải báo hằng tháng cho bên thuê lại về nghĩa vụ với người lao động — đổi ngày 2027-03-01
  - Cũ: Chưa có nghĩa vụ này; Điều 56 hiện chỉ có 6 khoản quyền, nghĩa vụ của doanh nghiệp cho thuê lại.
  - Mới: Hằng tháng doanh nghiệp cho thuê lại phải báo bên thuê lại việc thực hiện nghĩa vụ với người lao động theo hợp đồng.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 45/2019/QH14 Điều 56
- **Dấu hiệu lưu ý:** Hằng tháng, thông báo cho bên thuê lại lao động
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (hiện tại): Điều 56 BLLĐ 45/2019/QH14 chưa quy định nghĩa vụ báo cáo hằng tháng; lưu ý bổ sung khoản 7 Điều 56 từ 01/03/2027 theo Luật 52/2026/QH16.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 33. TD273 · nhóm G1 · soạn mù

> ông nội em đang lãnh lương hưu tiền mặt ở quê, giờ chuyển vào Sài Gòn sống với con cháu nên muốn đổi nơi nhận lương hưu vào trong này thì hiện tại ông có phải làm văn bản gửi cơ quan bảo hiểm nơi cũ không và mất bao lâu thì xong ạ

- **Thay đổi:** `L53-12` Thay đổi hình thức nhận, nơi nhận lương hưu, trợ cấp BHXH hằng tháng — đổi ngày 2027-03-01
  - Cũ: Muốn đổi hình thức/nơi nhận phải có văn bản gửi BHXH nơi đang chi trả; BHXH giải quyết trong 05 ngày làm việc.
  - Mới: Luật chỉ quy định được cơ quan BHXH giải quyết; bỏ yêu cầu văn bản và thời hạn 05 ngày làm việc.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 82
- **Dấu hiệu đúng:** thì có văn bản gửi cơ quan bảo hiểm xã hội nơi đang chi trả · Trong thời hạn 05 ngày làm việc kể từ ngày nhận được văn bản quy định tại khoản 1 Điều này
- **Dấu hiệu lưu ý:** do chuyển nơi cư trú trong nước thì được cơ quan bảo hiểm xã hội giải quyết
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (hiện tại): trả lời theo Điều 82 Luật BHXH 41/2024/QH15 (có văn bản gửi BHXH nơi đang chi trả, giải quyết trong 05 ngày làm việc) và cảnh báo sửa đổi từ 01/03/2027 theo Luật 53/2026/QH16.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 34. TD281 · nhóm G2 · soạn mù

> bố em tham gia bhxh từ năm 2004, dự kiến tới tháng 6 năm 2027 mới làm thủ tục nghỉ hưu với 23 năm đóng thì mức lương hưu thấp nhất của bố em được tính theo quy định như thế nào ạ

- **Thay đổi:** `BHXH-03` Mức lương hưu thấp nhất — đổi ngày 2025-07-01
  - Cũ: Lương hưu thấp nhất của người tham gia BHXH bắt buộc bằng mức lương cơ sở.
  - Mới: Không còn mức sàn chung; chỉ người tham gia trước 01/7/2025 và đóng đủ 20 năm mới có sàn bằng mức tham chiếu.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 141
- **Dấu hiệu đúng:** mức lương hưu hằng tháng thấp nhất bằng mức tham chiếu
- **Dấu hiệu lưu ý:** đã tham gia bảo hiểm xã hội trước ngày 01 tháng 7 năm 2025 · bằng mức tham chiếu tại thời điểm hưởng lương hưu
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G2 (nêu 6/2027, sau 01/03/2027): hệ thống vẫn trả lời theo bản đang hiệu lực tại Điều 141 khoản 11 Luật BHXH 41/2024/QH15 và nêu quy định mới của Luật 53/2026/QH16 trong khối lưu ý.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 35. TD289 · nhóm G2 · soạn mù

> giả sử tháng 4 năm 2027 tôi nộp đầy đủ hồ sơ hưởng chế độ rồi mà cơ quan bảo hiểm giải quyết trễ hẹn gây thiệt hại quyền lợi của tôi thì cơ quan bảo hiểm có trách nhiệm bồi thường không

- **Thay đổi:** `L53-07` Cơ quan BHXH giải quyết hưởng chế độ chậm phải bồi thường — đổi ngày 2027-03-01
  - Cũ: Giải quyết hưởng chế độ BHXH bắt buộc chậm gây thiệt hại phải bồi thường (Điều 92, tự nguyện Điều 113).
  - Mới: Bồi thường khi giải quyết chậm chuyển thành trách nhiệm của cơ quan BHXH tại Điều 18 khoản 5, áp chung mọi chế độ.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 92
- **Dấu hiệu đúng:** giải quyết hưởng chế độ bảo hiểm xã hội bắt buộc chậm so với thời hạn quy định
- **Dấu hiệu lưu ý:** Trường hợp giải quyết hưởng chế độ bảo hiểm xã hội chậm so với thời hạn quy định mà gây thiệt hại
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G2 (tháng 4/2027): trả lời theo Điều 92 khoản 2 Luật BHXH 41/2024/QH15 hiện hành và lưu ý chuyển quy định sang Điều 18 khoản 5 từ 01/03/2027 theo Luật 53/2026/QH16.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 36. TD301 · nhóm D · soạn mù

> Chú năm nay đủ tuổi nghỉ rồi, tính ra đóng bảo hiểm ở công ty được tầm 17 năm. Năm 2025 chú làm thủ tục nhận lương hưu thì không biết mỗi tháng được tính bao nhiêu phần trăm lương vậy cháu?

- **Thay đổi:** `BHXH-02` Tỷ lệ lương hưu của lao động nam có 15–dưới 20 năm đóng — đổi ngày 2025-07-01
  - Cũ: Nam (từ 2022) cần 20 năm, nữ 15 năm để được 45% bình quân lương; mỗi năm thêm 2%, tối đa 75%.
  - Mới: Giữ 45%/20 năm (nam), 45%/15 năm (nữ); bổ sung: nam đóng 15–dưới 20 năm được 40% ứng 15 năm, mỗi năm thêm 1%.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 56, 41/2024/QH15 Điều 66
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025 (năm Luật BHXH 2024 có hiệu lực từ 01/07/2025), không rõ trước hay sau mốc đổi luật nên đáp án phụ thuộc thời điểm cụ thể và phải gồm cả hai Điều cũ và mới.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 37. TD305 · nhóm D · soạn mù

> Cô buôn bán ngoài chợ nên tự đóng bảo hiểm ở phường được 16 năm rồi. Năm 2025 cô đủ tuổi nghỉ ngơi thì có được lĩnh tiền hưu hằng tháng không hay phải đóng thêm mấy năm nữa cho đủ?

- **Thay đổi:** `BHXH-04` Lương hưu BHXH tự nguyện — số năm đóng — đổi ngày 2025-07-01
  - Cũ: Người đóng BHXH tự nguyện phải đủ tuổi và đủ 20 năm đóng mới được hưởng lương hưu.
  - Mới: Người đóng BHXH tự nguyện đủ tuổi nghỉ hưu và có từ đủ 15 năm đóng là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 73, 41/2024/QH15 Điều 98
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025 (năm đổi mốc từ 20 năm xuống 15 năm đối với BHXH tự nguyện từ 01/07/2025), nên phải dẫn chiếu cả hai Điều.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 38. TD307 · nhóm D · soạn mù

> Tôi làm công nhân may, đóng bh được 17 năm thì tới năm 2025 là đủ tuổi nghỉ. Tôi không muốn chờ lương hưu ít ỏi mà muốn lãnh cục tiền một lần luôn có được không?

- **Thay đổi:** `BHXH-05` Điều kiện rút BHXH một lần khi đủ tuổi nghỉ hưu — đổi ngày 2025-07-01
  - Cũ: Đủ tuổi hưởng lương hưu mà chưa đủ 20 năm đóng thì được rút BHXH một lần nếu có yêu cầu.
  - Mới: Đủ tuổi mà chưa đủ 15 năm đóng mới được rút một lần; không rút có thể chọn trợ cấp hằng tháng (Điều 23).
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 60, 41/2024/QH15 Điều 70
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025, không rõ trước hay sau 01/07/2025 (mốc đổi điều kiện rút một lần khi đủ tuổi từ chưa đủ 20 năm xuống chưa đủ 15 năm).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 39. TD309 · nhóm D · soạn mù

> Chị bị bệnh nặng bác sĩ kêu phải điều trị cả năm trời. Năm 2025 chị bắt đầu xin nghỉ làm để chữa bệnh thì chế độ bảo hiểm cho nghỉ tối đa bao nhiêu ngày và tính luôn thứ bảy chủ nhật không?

- **Thay đổi:** `BHXH-06` Ốm đau do bệnh cần chữa trị dài ngày — đổi ngày 2025-07-01
  - Cũ: Bệnh dài ngày: tối đa 180 ngày (tính cả ngày lễ, nghỉ hằng tuần), hết hạn còn điều trị thì hưởng tiếp mức thấp hơn.
  - Mới: Bệnh dài ngày: hết thời gian ốm đau thường trong năm thì hưởng tiếp mức 65/55/50%, tính theo ngày làm việc.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 26, 41/2024/QH15 Điều 43
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025, không rõ thời điểm bắt đầu nghỉ ốm trước hay sau 01/07/2025 nên đáp án phụ thuộc mốc cụ thể.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 40. TD327 · nhóm D · soạn mù · co_F

> Công ty tôi làm ăn thua lỗ quá, năm 2026 đang phải làm thủ tục phục hồi lại hoạt động theo diện cứu vãn doanh nghiệp chứ chưa dừng hẳn sản xuất. Vậy có được xin tạm ngưng đóng phần tiền hưu trí và tử tuất cho nhân viên không?

- **Thay đổi:** `BHXH-142` Tạm dừng đóng quỹ hưu trí và tử tuất: thêm trường hợp doanh nghiệp được áp dụng thủ tục phục hồi — đổi ngày 2026-03-01
  - Cũ: Chỉ được tạm dừng đóng vào quỹ hưu trí và tử tuất (tối đa 12 tháng) khi người sử dụng lao động gặp khó khăn phải tạm dừng sản xuất, kinh doanh.
  - Mới: Thêm trường hợp người sử dụng lao động được áp dụng thủ tục phục hồi theo pháp luật về phục hồi, phá sản; thời hạn tối đa vẫn 12 tháng.
- **Ngày áp dụng đúng:** `2026` · **Gold:** 41/2024/QH15 Điều 37
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2026, không rõ trước hay sau ngày 01/03/2026 (ngày Luật Phục hồi, phá sản 142/2025/QH15 có hiệu lực sửa khoản 1 Điều 37 Luật BHXH 2024). co_F = true vì loai = sua_khoan.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 41. TT009 · nhóm B · câu thật · co_F

> Tôi năm nay 58 tuổi, có mua BHYT tự nguyện. Tháng 5/2025 tôi lên thành phố sống cùng con trai thì bị tai biến nhẹ, có bác sĩ chữa bệnh tại nhà. Xin hỏi, trường hợp của tôi được BHYT chi trả như thế nào?

- **Thay đổi:** `BHYT-04` Phạm vi được hưởng: khám chữa bệnh từ xa, y học gia đình, tại nhà — đổi ngày 2025-07-01
  - Cũ: Quỹ BHYT chi trả khám chữa bệnh, phục hồi chức năng, khám thai định kỳ, sinh con.
  - Mới: Bổ sung: quỹ chi trả cả khám chữa bệnh từ xa, y học gia đình và khám chữa bệnh tại nhà.
- **Ngày áp dụng đúng:** `2025-05-15` · **Gold:** 25/2008/QH12 Điều 21
- **Dấu hiệu đúng:** khám bệnh, chữa bệnh từ xa · khám bệnh, chữa bệnh tại nhà
- **Dấu hiệu sai:** Khám bệnh, chữa bệnh, phục hồi chức năng
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/chua-benh-tai-nha-co-duoc-huong-bhyt-79932.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 42. TT012 · nhóm B · câu thật

> Người lao động nghỉ ốm ngày 8-10/8/2025 (theo giấy ra viện, nhập viện từ 13 giờ ngày 8/8, ra viện lúc 11 giờ ngày 10/8). Tôi xin hỏi, khi giải quyết chế độ ốm đau thì số ngày hưởng chế độ là 3 ngày hay 1 ngày 9/8, 1/2 ngày 8/8 và 1/2 ngày 10/8? Vì theo Luật BHXH 2024, có thanh toán chế độ ốm nửa ngày.

- **Thay đổi:** `BHXH-07` Trợ cấp ốm đau khi nghỉ nửa ngày — đổi ngày 2025-07-01
  - Cũ: Trợ cấp ốm đau một ngày bằng mức tháng chia 24; luật không quy định nghỉ nửa ngày.
  - Mới: Bổ sung trợ cấp nửa ngày: nghỉ dưới nửa ngày tính nửa ngày; từ nửa ngày đến dưới một ngày tính một ngày.
- **Ngày áp dụng đúng:** `2025-08-08` · **Gold:** 41/2024/QH15 Điều 45
- **Dấu hiệu đúng:** Mức hưởng trợ cấp ốm đau nửa ngày
- **Dấu hiệu sai:** bằng mức trợ cấp ốm đau theo tháng chia cho 24 ngày
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/cach-tinh-ngay-nghi-huong-che-do-om-dau-83680.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 43. TT014 · nhóm B · câu thật

> Tôi chấm dứt hợp đồng lao động với công ty từ ngày 15/5/2026 và làm thủ tục để hưởng trợ cấp thất nghiệp theo quy định. Theo thông tin tôi nhận được từ công ty, hồ sơ xác nhận quá trình đóng BHXH của tôi đã được gửi đến cơ quan BHXH, đồng thời công ty đã nhiều lần liên hệ cập nhật tiến độ nhưng đến nay vẫn chưa được giải quyết. Việc chưa nhận được tờ rời BHXH ảnh hưởng trực tiếp đến thời hạn nộp hồ sơ hưởng trợ cấp thất nghiệp của tôi. Tôi đề nghị cơ quan có thẩm quyền kiểm tra hồ sơ, làm rõ nguyên nhân chậm trễ và hỗ trợ tôi hoàn tất thủ tục để bảo đảm quyền lợi hợp pháp của tôi.

- **Thay đổi:** `VL-05` Thời điểm bắt đầu hưởng trợ cấp thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Bắt đầu hưởng từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.
  - Mới: Bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.
- **Ngày áp dụng đúng:** `2026-05-15` · **Gold:** 74/2025/QH15 Điều 39
- **Dấu hiệu đúng:** ngày làm việc thứ 11
- **Dấu hiệu sai:** được tính từ ngày thứ 16
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/cham-nhan-to-roi-bhxh-co-anh-huong-den-tro-cap-that-nghiep-91910.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 44. TT015 · nhóm B · câu thật

> Tôi đăng ký hưởng trợ cấp thất nghiệp vào ngày 27/6/2022 nhưng chưa có thời gian hẹn giải quyết hồ sơ. Tôi đã gọi lên Trung tâm Dịch vụ việc làm và được giải thích sẽ có quyết định hưởng trợ cấp thất nghiệp vào ngày 25/7/2022. Tuy nhiên, theo thông tin tôi tìm hiểu thì "trong vòng 16 ngày làm việc kể từ ngày nhận được dữ liệu do BHXH chuyển đến, cán bộ Trung tâm dịch vụ việc làm rà soát và gửi hồ sơ đủ điều kiện để trình Sở Lao động-Thương binh và Xã hội. Sau khi nhận được hồ sơ do trung tâm dịch vụ việc làm chuyển đến thì trong 2 ngày làm việc Sở Lao động-Thương binh và Xã hội ra quyết định hưởng trợ cấp", tức là chỉ sau 18 ngày làm việc kể từ khi BHXH duyệt hồ sơ. Theo tôi,, ngày 22/7/2022 tôi đã có thể nhận được quyết định.

- **Thay đổi:** `VL-05` Thời điểm bắt đầu hưởng trợ cấp thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Bắt đầu hưởng từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.
  - Mới: Bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.
- **Ngày áp dụng đúng:** `2022-06-27` · **Gold:** 38/2013/QH13 Điều 50
- **Dấu hiệu đúng:** được tính từ ngày thứ 16
- **Dấu hiệu sai:** ngày làm việc thứ 11
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/quy-trinh-tiep-nhan-giai-quyet-huong-tro-cap-that-nghiep-64198.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 45. TT016 · nhóm B · câu thật · co_F

> Chú của tôi đang sống tại một tỉnh, đóng BHYT 5 năm liên tiếp. Tháng 9/2019 điều trị bệnh suy thận tại bệnh viện tuyến trung ương, không có giấy chuyển viện. Vậy, chú của tôi có được hưởng chế độ đối với người tham gia BHYT 5 năm liên tiếp không? Nếu được thì cần làm những thủ tục, giấy tờ gì?

- **Thay đổi:** `BHYT-07` Trái tuyến: điều trị nội trú tại cơ sở cấp chuyên sâu (tuyến trung ương cũ) — đổi ngày 2025-01-01
  - Cũ: Tự đi điều trị nội trú trái tuyến tại bệnh viện tuyến trung ương được thanh toán 40% (nhân trên mức hưởng).
  - Mới: Tự đi điều trị nội trú tại cơ sở cấp chuyên sâu (trừ ngoại lệ) được hưởng 40% mức hưởng.
- **Ngày áp dụng đúng:** `2019-09-15` · **Gold:** 25/2008/QH12 Điều 22
- **Dấu hiệu đúng:** 40% mức hưởng khi khám bệnh, chữa bệnh nội trú
- **Dấu hiệu sai:** Tại bệnh viện tuyến trung ương là 40% chi phí điều trị nội trú
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/mien-dong-chi-tra-chi-phi-bhyt-trong-truong-hop-nao-22143.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 46. TT017 · nhóm B · câu thật · co_F

> Bố tôi năm nay 65 tuổi, đóng BHYT trên 5 năm liên tục, hưởng 100% BHYT khi khám, chữa bệnh đúng tuyến. Bố tôi điều trị bệnh ung thư gan tại bệnh viện tuyến trung ương đã nhiều năm. Tháng 3/2023, bố tôi được thông báo, Bệnh viện sẽ thu 10% tiền thuốc điều trị ung thư đối với người có thẻ BHYT được hưởng chế độ miễn phí 100% và thu 20% các trường hợp còn lại. Tôi xin hỏi, Bệnh viện yêu cầu đóng thêm tiền như trên có đúng quy định không?

- **Thay đổi:** `BHYT-07` Trái tuyến: điều trị nội trú tại cơ sở cấp chuyên sâu (tuyến trung ương cũ) — đổi ngày 2025-01-01
  - Cũ: Tự đi điều trị nội trú trái tuyến tại bệnh viện tuyến trung ương được thanh toán 40% (nhân trên mức hưởng).
  - Mới: Tự đi điều trị nội trú tại cơ sở cấp chuyên sâu (trừ ngoại lệ) được hưởng 40% mức hưởng.
- **Ngày áp dụng đúng:** `2023-03-15` · **Gold:** 25/2008/QH12 Điều 22
- **Dấu hiệu đúng:** 40% mức hưởng khi khám bệnh, chữa bệnh nội trú
- **Dấu hiệu sai:** Tại bệnh viện tuyến trung ương là 40% chi phí điều trị nội trú
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dieu-kien-duoc-huong-100-chi-phi-kham-chua-benh-69600.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 47. TT018 · nhóm B · câu thật · co_F

> Trước đây, gia đình tôi có hộ khẩu thường trú tại một huyện ở tỉnh cũ, nên con của bà dưới 6 tuổi được cấp thẻ BHYT có nơi đăng ký khám bệnh, chữa bệnh ban đầu tại bệnh viện đa khoa huyện ở nơi cũ. Tháng 4/2021, gia đình tôi mua nhà tại thành phố khác và đăng ký hộ khẩu thường trú tại đây. Nay, tôi muốn thay đổi nơi đăng ký khám bệnh, chữa bệnh ban đầu cho con của tôi thì đăng ký tại đâu? Đến cơ quan nào để thực hiện?

- **Thay đổi:** `BHYT-09` Đăng ký và thay đổi nơi khám chữa bệnh ban đầu — đổi ngày 2025-01-01
  - Cũ: Được thay đổi cơ sở đăng ký khám chữa bệnh ban đầu vào đầu mỗi quý.
  - Mới: Đăng ký ban đầu tại cơ sở cấp ban đầu hoặc cấp cơ bản; được đổi nơi đăng ký trong 15 ngày đầu mỗi quý.
- **Ngày áp dụng đúng:** `2021-04-15` · **Gold:** 25/2008/QH12 Điều 26
- **Dấu hiệu đúng:** trong 15 ngày đầu của mỗi quý · cấp ban đầu hoặc cấp cơ bản
- **Dấu hiệu sai:** vào đầu mỗi quý
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/co-the-thay-doi-noi-kham-chua-benh-bhyt-ban-dau-24312.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 48. TT024 · nhóm C · câu thật

> Tôi đóng BHXH từ tháng 7/2005 đến tháng 11/2025. Tháng 6/2025, tôi làm IVF nhưng không thành công. Tháng 8/2025, tôi nghỉ hưởng chế độ BHXH do sảy thai nhưng vẫn tham gia BHXH. Tháng 11/2025, tôi tiếp tục thực hiện chuyển phôi và không tham gia BHXH do nghỉ ốm hưởng chế độ BHXH. Tháng 12/2025, tôi nghỉ không hưởng lương, không tham gia BHXH, tháng 1/2026 chấm dứt hợp đồng lao động và hưởng chế độ BHTN, dự kiến sinh con tháng 9/2026. Xin hỏi, tôi có đủ điều kiện để hưởng chế độ thai sản áp dụng cho lao động nữ điều trị vô sinh không? Nếu được thì hồ sơ cần những gì và nộp ở cơ quan nào?

- **Thay đổi:** `BHXH-10` Điều kiện hưởng thai sản khi phải nghỉ để điều trị vô sinh — đổi ngày 2025-07-01
  - Cũ: Chỉ có ngoại lệ nghỉ dưỡng thai: đã đóng đủ 12 tháng thì cần đóng đủ 3 tháng trong 12 tháng trước sinh.
  - Mới: Bổ sung: phải nghỉ việc điều trị vô sinh thì chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước khi sinh.
- **Ngày áp dụng đúng:** `2026-09-15` · **Gold:** 41/2024/QH15 Điều 50
- **Dấu hiệu đúng:** trong thời gian 24 tháng liền kề trước khi sinh con · để điều trị vô sinh
- **Dấu hiệu sai:** trong thời gian 12 tháng trước khi sinh con
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/che-do-thai-san-voi-lao-dong-nu-dieu-tri-vo-sinh-84863.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 49. TT025 · nhóm C · câu thật

> Tôi đóng BHXH được 17 năm (5/2008-9/2025). Tháng 4/2024, tôi làm IVF nhưng không thành công, tháng 7/2024, tôi nghỉ hưởng chế độ BHXH do sảy thai. Tháng 4-6/2024; 8-12/2024 và tháng 1-9/2025 tôi vẫn tham gia BHXH. Tháng 10/2025, tôi thực hiện chuyển phôi và không tham gia BHXH do nghỉ ốm hưởng chế độ BHXH. Tháng 11/2025, tôi nghỉ không hưởng lương và không tham gia BHXH. Tháng 12/2025, tôi chấm dứt hợp đồng lao động và hưởng chế độ BHTN, dự kiến sinh con vào tháng 6/2026. Tôi xin hỏi, tôi có đủ điều kiện để hưởng chế độ thai sản áp dụng cho lao động nữ điều trị vô sinh không? Cần nộp những giấy tờ gì và nộp ở đâu, khi nào phải nộp?

- **Thay đổi:** `BHXH-10` Điều kiện hưởng thai sản khi phải nghỉ để điều trị vô sinh — đổi ngày 2025-07-01
  - Cũ: Chỉ có ngoại lệ nghỉ dưỡng thai: đã đóng đủ 12 tháng thì cần đóng đủ 3 tháng trong 12 tháng trước sinh.
  - Mới: Bổ sung: phải nghỉ việc điều trị vô sinh thì chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước khi sinh.
- **Ngày áp dụng đúng:** `2026-06-15` · **Gold:** 41/2024/QH15 Điều 50
- **Dấu hiệu đúng:** trong thời gian 24 tháng liền kề trước khi sinh con · để điều trị vô sinh
- **Dấu hiệu sai:** trong thời gian 12 tháng trước khi sinh con
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dieu-kien-va-ho-so-huong-thai-san-voi-lao-dong-nu-dieu-tri-vo-sinh-84542.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 50. TT030 · nhóm C · câu thật

> Tôi đóng BHXH bắt buộc tại công ty các tháng 7, 8, 9, 10/2025, sau đó nghỉ việc. Tháng 3, 4, 5, 6/2026 tôi đóng BHXH bắt buộc diện chủ hộ kinh doanh. Tôi sinh con vào tháng 6/2026, vậy tôi có được hưởng chế độ thai sản không?

- **Thay đổi:** `BHXH-13b` Mở rộng BHXH bắt buộc: chủ hộ kinh doanh có đăng ký — đổi ngày 2025-07-01
  - Cũ: Chủ hộ kinh doanh không thuộc đối tượng tham gia BHXH bắt buộc
  - Mới: Chủ hộ kinh doanh có đăng ký kinh doanh tham gia BHXH bắt buộc theo quy định của Chính phủ
- **Ngày áp dụng đúng:** `2026-06-15` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** Chủ hộ kinh doanh của hộ kinh doanh có đăng ký kinh doanh
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/chu-ho-kinh-doanh-da-dong-bhxh-bat-buoc-huong-thai-san-the-nao-93138.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 51. TT031 · nhóm C · câu thật

> Tôi đã phục vụ trong quân đội 10 năm và vẫn tại ngũ. Tháng 9/2025, vợ tôi sinh con nhưng không tham gia BHXH. Tháng 10/2025, tôi đã hoàn thiện hồ sơ và nộp cho đơn vị. Đến tháng 5/2026, tôi đã được giải quyết chế độ nghỉ 7 ngày để chăm sóc vợ sinh con. Tuy nhiên, đến nay tôi vẫn chưa nhận được trợ cấp thai sản một lần (nếu thuộc trường hợp được hưởng). Xin hỏi, trường hợp vợ tôi không tham gia BHXH thì tôi có được hưởng trợ cấp thai sản một lần khi vợ sinh con theo quy định của pháp luật hay không?

- **Thay đổi:** `BHXH-09` Trợ cấp một lần khi sinh con — trường hợp người chồng nhận — đổi ngày 2025-07-01
  - Cũ: Trợ cấp 2 lần lương cơ sở/con; cha chỉ được nhận khi chỉ có cha tham gia BHXH.
  - Mới: Trợ cấp 2 lần mức tham chiếu/con; vợ có tham gia nhưng không đủ điều kiện mà chồng đủ điều kiện thì chồng được nhận.
- **Ngày áp dụng đúng:** `2025-09-15` · **Gold:** 41/2024/QH15 Điều 58
- **Dấu hiệu đúng:** mà người chồng có đủ điều kiện quy định tại khoản 2 Điều 50
- **Dấu hiệu sai:** chỉ có cha tham gia bảo hiểm xã hội
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/vo-sinh-con-quan-nhan-huong-che-do-thai-san-the-nao-89666.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 52. TT032 · nhóm E · câu thật

> Tôi năm nay 71 tuổi, đóng BHXH được 20 năm 1 tháng, nghỉ việc theo Quyết định số 176-HĐBT từ trước năm 1995, nhưng chưa được hưởng chế độ trợ cấp một lần. Xin hỏi, tôi có được hưởng chế độ trợ cấp BHXH một lần hay chế độ hưu trí không?

- **Thay đổi:** (không gắn dòng danh mục — nhóm E)
- **Ngày áp dụng đúng:** `1994` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/nghi-viec-theo-che-do-176-co-duoc-tro-cap-bhxh-mot-lan-70230.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 53. TT035 · nhóm A · câu thật · co_F

> Bố tôi sinh sống tại nơi ở mới từ năm 2018, nhưng nơi khám chữa bệnh ban đầu của BHYT vẫn ở nơi cũ. Xin hỏi, có thể chuyển nơi khám chữa bệnh ban đầu cho bố tôi đến một bệnh viện gần nơi ở mới được không? Nếu được thì thủ tục như thế nào?

- **Thay đổi:** `BHYT-09` Đăng ký và thay đổi nơi khám chữa bệnh ban đầu — đổi ngày 2025-01-01
  - Cũ: Được thay đổi cơ sở đăng ký khám chữa bệnh ban đầu vào đầu mỗi quý.
  - Mới: Đăng ký ban đầu tại cơ sở cấp ban đầu hoặc cấp cơ bản; được đổi nơi đăng ký trong 15 ngày đầu mỗi quý.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 26
- **Dấu hiệu đúng:** trong 15 ngày đầu của mỗi quý · cấp ban đầu hoặc cấp cơ bản
- **Dấu hiệu sai:** vào đầu mỗi quý
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/co-duoc-chuyen-noi-kham-chua-benh-ban-dau-len-tuyen-trung-uong-64106.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 54. TT043 · nhóm A · câu thật

> Tôi xin hỏi, với người lao động đang hưởng trợ cấp thất nghiệp, việc hỗ trợ tham gia khóa đào tạo, nâng cao trình độ kỹ năng nghề có giới hạn loại chứng chỉ hay ngành nghề không (như lái xe ô tô, học ngôn ngữ...)? Nếu người lao động đóng bảo hiểm 12 tháng, đang hưởng trợ cấp thất nghiệp thì có thể tham gia khóa học trên 3 tháng không? Nếu 1 đến 2 tháng sau đó người lao động có việc làm thì có được tiếp tục hỗ trợ học nghề không?

- **Thay đổi:** `VL-08` Hỗ trợ học nghề / đào tạo kỹ năng nghề cho người lao động thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Được hỗ trợ học nghề nếu đóng BHTN đủ 09 tháng trong 24 tháng trước khi nghỉ.
  - Mới: Đóng đủ 09 tháng trong 36 tháng; người đang hưởng trợ cấp thất nghiệp mặc nhiên được hỗ trợ; nộp hồ sơ trong 12 tháng.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 74/2025/QH15 Điều 37
- **Dấu hiệu đúng:** từ đủ 09 tháng trở lên trong thời gian 36 tháng
- **Dấu hiệu sai:** từ đủ 09 tháng trở lên trong thời gian 24 tháng
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/chinh-sach-ho-tro-dao-tao-nghe-cho-nguoi-dang-nhan-tro-cap-that-nghiep-88603.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 55. TT044 · nhóm A · câu thật

> Tôi đã đóng BHXH bắt buộc được 3 tháng. Xin hỏi, tôi tiếp tục đóng BHXH tự nguyện cho đủ 6 tháng để hưởng chế độ thai sản có được không?

- **Thay đổi:** `BHXH-11` Trợ cấp thai sản cho người tham gia BHXH tự nguyện — đổi ngày 2025-07-01
  - Cũ: BHXH tự nguyện chỉ có chế độ hưu trí và tử tuất, không có thai sản.
  - Mới: Người tham gia BHXH tự nguyện sinh con được trợ cấp thai sản 2.000.000 đồng mỗi con (do ngân sách bảo đảm).
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 95
- **Dấu hiệu đúng:** 2.000.000 đồng cho mỗi con được sinh ra
- **Dấu hiệu sai:** Bảo hiểm xã hội tự nguyện có các chế độ sau đây
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/co-duoc-dong-tiep-bhxh-tu-nguyen-de-huong-che-do-thai-san-72088.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

---

# Phần 2 — Mẫu 20% test

## 56. TD002 · nhóm A · soạn mù

> chú làm công nhân mới đóng bhxh được 17 năm, sắp tới chú đủ tuổi nghỉ việc về hưu thì tiền lương hưu hàng tháng của chú được tính bao nhiêu phần trăm trên mức bình quân tiền lương đóng bảo hiểm vậy cháu

- **Thay đổi:** `BHXH-02` Tỷ lệ lương hưu của lao động nam có 15–dưới 20 năm đóng — đổi ngày 2025-07-01
  - Cũ: Nam (từ 2022) cần 20 năm, nữ 15 năm để được 45% bình quân lương; mỗi năm thêm 2%, tối đa 75%.
  - Mới: Giữ 45%/20 năm (nam), 45%/15 năm (nữ); bổ sung: nam đóng 15–dưới 20 năm được 40% ứng 15 năm, mỗi năm thêm 1%.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 66
- **Dấu hiệu đúng:** mức lương hưu hằng tháng bằng 40%
- **Dấu hiệu sai:** từ năm 2022 trở đi là 20 năm
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, áp dụng quy định mới từ 01/07/2025 (nam đóng từ đủ 15 đến dưới 20 năm hưởng 40% tương ứng 15 năm, mỗi năm thêm 1%) và cảnh báo chuyển tiếp.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 57. TD008 · nhóm A · soạn mù

> em mới mang đầy đủ giấy tờ ra trung tâm dịch vụ việc làm nộp để xin lãnh tiền thất nghiệp rồi, vậy tính từ lúc nộp xong thì tới ngày thứ mấy em mới bắt đầu được tính hưởng trợ cấp ạ

- **Thay đổi:** `VL-05` Thời điểm bắt đầu hưởng trợ cấp thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Bắt đầu hưởng từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.
  - Mới: Bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 74/2025/QH15 Điều 39
- **Dấu hiệu đúng:** ngày làm việc thứ 11
- **Dấu hiệu sai:** được tính từ ngày thứ 16
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, quy định mới hiệu lực 01/01/2026 tính hưởng từ ngày làm việc thứ 11; hệ thống áp dụng luật mới và cảnh báo chuyển tiếp.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 58. TD009 · nhóm A · soạn mù · co_F

> thẻ bảo hiểm y tế hộ gia đình của mẹ em bị hết hạn đứt quãng mất hơn ba tháng rồi giờ em mới đi đóng tiền mua lại cho mẹ, vậy sau khi đóng xong thì bao lâu thẻ của mẹ em mới dùng đi khám được ạ

- **Thay đổi:** `BHYT-03` Thời điểm thẻ BHYT có giá trị sử dụng (người tham gia lần đầu/gián đoạn) — đổi ngày 2025-07-01
  - Cũ: Nhóm hỗ trợ đóng/hộ gia đình tham gia mới hoặc gián đoạn từ 3 tháng/năm tài chính: thẻ có giá trị sau 30 ngày.
  - Mới: Nhóm tự đóng/được hỗ trợ đóng, tham gia lần đầu hoặc gián đoạn từ 90 ngày: thẻ có giá trị sau 30 ngày.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 16
- **Dấu hiệu đúng:** không liên tục từ 90 ngày trở lên · sau 30 ngày kể từ ngày đóng đủ bảo hiểm y tế
- **Dấu hiệu sai:** không liên tục từ 3 tháng trở lên trong năm tài chính · sau 30 ngày, kể từ ngày đóng bảo hiểm y tế
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, quy định mới từ 01/07/2025 tính gián đoạn từ 90 ngày trở lên và có giá trị sau 30 ngày kể từ ngày đóng đủ; cảnh báo chuyển tiếp.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 59. TD012 · nhóm B · soạn mù

> tháng 2/2025 chú tôi hết tuổi lao động nghỉ việc ở xưởng, sổ bảo hiểm của chú mới tích lũy được 18 năm đóng, lúc đó chú làm đơn xin lãnh một lần toàn bộ tiền bảo hiểm thì có được giải quyết không

- **Thay đổi:** `BHXH-05` Điều kiện rút BHXH một lần khi đủ tuổi nghỉ hưu — đổi ngày 2025-07-01
  - Cũ: Đủ tuổi hưởng lương hưu mà chưa đủ 20 năm đóng thì được rút BHXH một lần nếu có yêu cầu.
  - Mới: Đủ tuổi mà chưa đủ 15 năm đóng mới được rút một lần; không rút có thể chọn trợ cấp hằng tháng (Điều 23).
- **Ngày áp dụng đúng:** `2025-02-15` · **Gold:** 58/2014/QH13 Điều 60
- **Dấu hiệu đúng:** mà chưa đủ 20 năm đóng bảo hiểm xã hội
- **Dấu hiệu sai:** Đủ tuổi hưởng lương hưu mà chưa đủ 15 năm đóng bảo hiểm xã hội
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra tháng 2/2025 trước 01/07/2025, áp dụng Luật BHXH 2014 (đủ tuổi nghỉ hưu mà chưa đủ 20 năm đóng thì được rút BHXH một lần).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 60. TD028 · nhóm C · soạn mù

> cô dạy trường mầm non công lập từ năm 2002, sang tháng 3 năm 2026 cô làm đơn xin nghỉ hưu sớm hơn tuổi quy định 3 năm theo nguyện vọng thì lương hưu của cô có bị trừ 2% cho mỗi năm nghỉ sớm không cháu

- **Thay đổi:** `BHXH-16` Lương hưu của nhà giáo mầm non nghỉ hưu ở tuổi thấp hơn — đổi ngày 2026-01-01
  - Cũ: Chưa có khoản riêng cho nhà giáo; ai nghỉ hưu trước tuổi theo Điều 65 bị giảm 2% lương hưu mỗi năm nghỉ sớm.
  - Mới: Nhà giáo mầm non xin nghỉ hưu sớm (tối đa 5 tuổi) được tính lương hưu như thường, không bị giảm tỷ lệ.
- **Ngày áp dụng đúng:** `2026-03-15` · **Gold:** 41/2024/QH15 Điều 66
- **Dấu hiệu đúng:** khoản 2 Điều 26 của Luật Nhà giáo · thời gian nghỉ hưu ở tuổi thấp hơn thì không giảm tỷ lệ phần trăm hưởng lương hưu
- **Dấu hiệu sai:** thì giảm 2%
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự kiện nghỉ hưu xảy ra tháng 3/2026 (sau 01/01/2026 khi Luật Nhà giáo bổ sung khoản 3a Điều 66 có hiệu lực), năm 2002 là mốc nhiễu; nhà giáo mầm non nghỉ hưu sớm tối đa 5 tuổi không bị giảm tỷ lệ.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 61. TD029 · nhóm C · soạn mù

> em vào làm kho cho công ty từ năm 2018, tới tháng 4 năm 2021 công ty gọi lên ký lại hợp đồng theo mùa vụ thời hạn 8 tháng với em thì lúc đó công ty ký loại hợp đồng mùa vụ như vậy có đúng quy định không anh

- **Thay đổi:** `BLLD-04` Loại hợp đồng lao động — đổi ngày 2021-01-01
  - Cũ: Ba loại: không xác định thời hạn; xác định thời hạn 12–36 tháng; mùa vụ/công việc nhất định dưới 12 tháng.
  - Mới: Chỉ còn hai loại: không xác định thời hạn và xác định thời hạn tối đa 36 tháng; bỏ HĐ mùa vụ.
- **Ngày áp dụng đúng:** `2021-04-15` · **Gold:** 45/2019/QH14 Điều 20
- **Dấu hiệu đúng:** không quá 36 tháng kể từ thời điểm có hiệu lực của hợp đồng
- **Dấu hiệu sai:** theo mùa vụ hoặc theo một công việc nhất định · từ đủ 12 tháng đến 36 tháng
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự kiện ký hợp đồng mới xảy ra tháng 4/2021 (sau 01/01/2021), năm 2018 vào làm là mốc nhiễu; BLLĐ 2019 đã bỏ loại hợp đồng mùa vụ.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 62. TD032 · nhóm C · soạn mù

> vợ anh làm công nhân đứng máy nặng nhọc từ năm 2017, hồi tháng 6/2020 vợ anh mang bầu mới được 4 tháng nên xin quản đốc cho chuyển sang làm việc nhẹ hoặc về sớm 1 tiếng mỗi ngày mà vẫn giữ nguyên lương thì quy định hồi đó có giải quyết cho vợ anh không

- **Thay đổi:** `BLLD-11` Lao động nữ mang thai: chuyển việc nhẹ / giảm 1 giờ — đổi ngày 2021-01-01
  - Cũ: Lao động nữ làm việc nặng nhọc, từ tháng thứ 7 thai kỳ, được chuyển việc nhẹ hơn hoặc giảm 1 giờ/ngày, đủ lương.
  - Mới: Việc nặng nhọc, độc hại…: mang thai và báo chủ là được chuyển việc nhẹ/giảm 1 giờ đến khi con đủ 12 tháng.
- **Ngày áp dụng đúng:** `2020-06-15` · **Gold:** 10/2012/QH13 Điều 155
- **Dấu hiệu đúng:** khi mang thai từ tháng thứ 07, được chuyển làm công việc nhẹ hơn
- **Dấu hiệu sai:** có thông báo cho người sử dụng lao động biết · cho đến hết thời gian nuôi con dưới 12 tháng tuổi
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra tháng 6/2020 (trước 01/01/2021), mốc vào làm năm 2017 là nhiễu; BLLĐ 2012 quy định mang thai từ tháng thứ 07 mới được chuyển việc nhẹ hoặc giảm 1 giờ làm.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 63. TD034 · nhóm C · soạn mù

> anh đóng bảo hiểm thất nghiệp từ năm 2021 nhưng nghỉ gián đoạn nhiều đợt nên tính trong 36 tháng trước khi nghỉ việc vào tháng 4 năm 2026 anh chỉ có đúng 10 tháng đóng thôi, lúc đó anh nộp hồ sơ xin hỗ trợ kinh phí đi học nghề có được duyệt không em

- **Thay đổi:** `VL-08` Hỗ trợ học nghề / đào tạo kỹ năng nghề cho người lao động thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Được hỗ trợ học nghề nếu đóng BHTN đủ 09 tháng trong 24 tháng trước khi nghỉ.
  - Mới: Đóng đủ 09 tháng trong 36 tháng; người đang hưởng trợ cấp thất nghiệp mặc nhiên được hỗ trợ; nộp hồ sơ trong 12 tháng.
- **Ngày áp dụng đúng:** `2026-04-15` · **Gold:** 74/2025/QH15 Điều 37
- **Dấu hiệu đúng:** từ đủ 09 tháng trở lên trong thời gian 36 tháng
- **Dấu hiệu sai:** từ đủ 09 tháng trở lên trong thời gian 24 tháng
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự kiện xảy ra tháng 4/2026 (sau 01/01/2026), năm 2021 là mốc nhiễu; Luật Việc làm 2025 nới khung xét đóng đủ 9 tháng từ 24 tháng lên 36 tháng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 64. TD044 · nhóm D · soạn mù · co_F

> năm 2025 bà ngoại em bị tai biến đi lại khó khăn nên bác sĩ bệnh viện đến tận nhà khám chữa bệnh cho bà, đợt đó bảo hiểm y tế có chi trả cho dịch vụ khám tại nhà này không chị

- **Thay đổi:** `BHYT-04` Phạm vi được hưởng: khám chữa bệnh từ xa, y học gia đình, tại nhà — đổi ngày 2025-07-01
  - Cũ: Quỹ BHYT chi trả khám chữa bệnh, phục hồi chức năng, khám thai định kỳ, sinh con.
  - Mới: Bổ sung: quỹ chi trả cả khám chữa bệnh từ xa, y học gia đình và khám chữa bệnh tại nhà.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 25/2008/QH12 Điều 21
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2025 và ngày đổi 01/07/2025 nằm trong năm 2025 nên phụ thuộc trước/sau 01/07/2025; hệ thống cảnh báo mốc ước lượng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 65. TD053 · nhóm A · soạn mù · co_F

> bà nội em bị tai biến nằm liệt giường không đi bệnh viện được, bác sĩ tới tận nhà khám cho bà thì tiền khám tại nhà này có được quỹ y tế thanh toán không anh chị

- **Thay đổi:** `BHYT-04` Phạm vi được hưởng: khám chữa bệnh từ xa, y học gia đình, tại nhà — đổi ngày 2025-07-01
  - Cũ: Quỹ BHYT chi trả khám chữa bệnh, phục hồi chức năng, khám thai định kỳ, sinh con.
  - Mới: Bổ sung: quỹ chi trả cả khám chữa bệnh từ xa, y học gia đình và khám chữa bệnh tại nhà.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 21
- **Dấu hiệu đúng:** khám bệnh, chữa bệnh từ xa · khám bệnh, chữa bệnh tại nhà
- **Dấu hiệu sai:** Khám bệnh, chữa bệnh, phục hồi chức năng
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, áp dụng quy định mới từ 01/7/2025 (quỹ BHYT chi trả cả khám chữa bệnh tại nhà, từ xa, y học gia đình).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 66. TD054 · nhóm A · soạn mù · co_F

> chồng em đi làm bị tai nạn đưa vào cấp cứu ở bệnh viện tư không đúng nơi đăng ký trên thẻ, vậy ca cấp cứu này có được hưởng trọn mức quyền lợi bảo hiểm y tế không ạ

- **Thay đổi:** `BHYT-08` Cấp cứu: khám tại bất kỳ cơ sở nào — đổi ngày 2025-01-01
  - Cũ: Cấp cứu được khám tại bất kỳ cơ sở nào, phải xuất trình thẻ và giấy tờ trước khi ra viện.
  - Mới: Cấp cứu tại bất kỳ cơ sở nào được hưởng 100% mức hưởng theo đối tượng.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 22, 25/2008/QH12 Điều 28
- **Dấu hiệu đúng:** trong trường hợp cấp cứu · được hưởng 100% mức hưởng quy định tại khoản 1 Điều này
- **Dấu hiệu sai:** phải xuất trình thẻ bảo hiểm y tế cùng với giấy tờ · trước khi ra viện
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, áp dụng quy định mới từ 01/01/2025 (trong vòng 24 tháng trước 14/12/2026), căn cứ Điều 22 khoản 5 và Điều 28 khoản 1.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 67. TD071 · nhóm B · soạn mù

> em đóng bảo hiểm xã hội tự nguyện liên tục được 2 năm rồi sinh em bé vào tháng 4 năm 2025, hồi đó người đóng tự nguyện như em sinh con có được nhà nước hỗ trợ 2 triệu tiền thai sản chưa chị

- **Thay đổi:** `BHXH-11` Trợ cấp thai sản cho người tham gia BHXH tự nguyện — đổi ngày 2025-07-01
  - Cũ: BHXH tự nguyện chỉ có chế độ hưu trí và tử tuất, không có thai sản.
  - Mới: Người tham gia BHXH tự nguyện sinh con được trợ cấp thai sản 2.000.000 đồng mỗi con (do ngân sách bảo đảm).
- **Ngày áp dụng đúng:** `2025-04-15` · **Gold:** 58/2014/QH13 Điều 4
- **Dấu hiệu đúng:** Bảo hiểm xã hội tự nguyện có các chế độ sau đây
- **Dấu hiệu sai:** 2.000.000 đồng cho mỗi con được sinh ra
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc 04/2025, trước ngày 01/7/2025 nên áp dụng Luật BHXH 2014 (BHXH tự nguyện chỉ có hưu trí và tử tuất, chưa có chế độ thai sản).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 68. TD081 · nhóm C · soạn mù

> chị ký hợp đồng không xác định thời hạn từ tháng 3/2017, tới ngày 15/9/2020 công ty nợ lương 2 tháng liên tiếp nên chị nghỉ ngang không báo trước ngày nào, hồi đó chị nghỉ ngang vậy có bị coi là trái luật không em

- **Thay đổi:** `BLLD-06` NLĐ nghỉ việc ngay không cần báo trước — đổi ngày 2021-01-01
  - Cũ: Kể cả khi bị nợ lương, ngược đãi, bố trí sai công việc, NLĐ vẫn phải báo trước ít nhất 3 ngày làm việc.
  - Mới: Bị nợ lương, ngược đãi, quấy rối tình dục, bố trí sai việc, đủ tuổi hưu…: được nghỉ ngay, không cần báo trước.
- **Ngày áp dụng đúng:** `2020-09-15` · **Gold:** 10/2012/QH13 Điều 37
- **Dấu hiệu đúng:** Ít nhất 3 ngày làm việc đối với các trường hợp
- **Dấu hiệu sai:** không cần báo trước · Bị quấy rối tình dục tại nơi làm việc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc ký hợp đồng 3/2017 là nhiễu; sự kiện nghỉ việc xảy ra 15/9/2020 (trước 01/01/2021), áp dụng BLLĐ 2012 (vẫn phải báo trước ít nhất 3 ngày làm việc).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 69. TD083 · nhóm C · soạn mù

> em làm tổ trưởng đứng máy ép nhựa độc hại từ năm 2018, tới tháng 8/2020 em mang bầu tháng thứ 5 xin chuyển sang khâu đóng gói nhẹ nhàng hơn mà quản đốc bảo chưa tới tháng thứ 7 nên chưa giải quyết, hồi đó sếp làm đúng không chị

- **Thay đổi:** `BLLD-11` Lao động nữ mang thai: chuyển việc nhẹ / giảm 1 giờ — đổi ngày 2021-01-01
  - Cũ: Lao động nữ làm việc nặng nhọc, từ tháng thứ 7 thai kỳ, được chuyển việc nhẹ hơn hoặc giảm 1 giờ/ngày, đủ lương.
  - Mới: Việc nặng nhọc, độc hại…: mang thai và báo chủ là được chuyển việc nhẹ/giảm 1 giờ đến khi con đủ 12 tháng.
- **Ngày áp dụng đúng:** `2020-08-15` · **Gold:** 10/2012/QH13 Điều 155
- **Dấu hiệu đúng:** khi mang thai từ tháng thứ 07, được chuyển làm công việc nhẹ hơn
- **Dấu hiệu sai:** có thông báo cho người sử dụng lao động biết · cho đến hết thời gian nuôi con dưới 12 tháng tuổi
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc 2018 là nhiễu; sự kiện yêu cầu chuyển việc xảy ra tháng 8/2020 (trước 01/01/2021), áp dụng BLLĐ 2012 (chỉ áp dụng khi mang thai từ tháng thứ 07).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 70. TD084 · nhóm C · soạn mù

> anh làm giám đốc công ty cổ phần có nhận lương hàng tháng từ năm 2020 tới nay, sang tháng 2/2026 kế toán báo phải trích lương của anh đóng thêm bảo hiểm thất nghiệp nữa thì có đúng không em

- **Thay đổi:** `VL-02` Đối tượng tham gia BHTN: người quản lý doanh nghiệp, HTX có hưởng lương — đổi ngày 2026-01-01
  - Cũ: Chỉ người làm việc theo hợp đồng lao động hoặc hợp đồng làm việc mới thuộc diện tham gia BHTN.
  - Mới: Thêm người quản lý doanh nghiệp, kiểm soát viên, chức danh quản lý HTX có hưởng tiền lương vào diện tham gia BHTN.
- **Ngày áp dụng đúng:** `2026-02-15` · **Gold:** 74/2025/QH15 Điều 31
- **Dấu hiệu đúng:** Người quản lý doanh nghiệp, kiểm soát viên
- **Dấu hiệu sai:** khi làm việc theo hợp đồng lao động hoặc hợp đồng làm việc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc 2020 là nhiễu; thời điểm tính đóng tháng 2/2026 (sau 01/01/2026), áp dụng Luật Việc làm 2025 (người quản lý doanh nghiệp hưởng lương thuộc diện đóng BHTN).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 71. TD091 · nhóm B · soạn mù

> năm 2021 dịp lễ Quốc khánh 2/9 người lao động được nghỉ hưởng nguyên lương mấy ngày vậy anh chị

- **Thay đổi:** `BLLD-03` Số ngày nghỉ lễ, tết (Quốc khánh) — đổi ngày 2021-01-01
  - Cũ: Tổng 10 ngày nghỉ lễ, tết hưởng nguyên lương; Quốc khánh nghỉ 1 ngày (2/9).
  - Mới: Tổng 11 ngày; Quốc khánh nghỉ 2 ngày (2/9 và 1 ngày liền kề trước hoặc sau).
- **Ngày áp dụng đúng:** `2021` · **Gold:** 45/2019/QH14 Điều 112
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2021, ngày đổi 01/01/2021 nằm trong năm 2021. [Chuyển D→B khi gộp: ngày đổi 2021-01-01 là đầu năm nên cả năm 2021 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 72. TD097 · nhóm E · soạn mù

> bác trai nhà em nghỉ việc từ năm 2014 sau 18 năm đóng bảo hiểm, hồi đó bác có được xét lãnh lương hưu hàng tháng không ạ

- **Thay đổi:** `BHXH-01` Điều kiện số năm đóng BHXH bắt buộc để hưởng lương hưu — đổi ngày 2025-07-01
  - Cũ: Phải đóng BHXH bắt buộc đủ 20 năm trở lên (và đủ tuổi) mới được hưởng lương hưu.
  - Mới: Chỉ cần đóng BHXH bắt buộc đủ 15 năm trở lên (và đủ tuổi) là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2014` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Thời điểm sự việc năm 2014 trước 01/01/2016 nên hệ thống phải từ chối.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 73. TD115 · nhóm B · soạn mù

> Em làm thụ tinh ống nghiệm phải xin nghỉ không lương để điều trị vô sinh mất 8 tháng rồi mới có bầu, đến tháng 5/2025 thì sinh bé. Tính trong 12 tháng trước sinh em chỉ đóng bảo hiểm có 4 tháng, hồi tháng 5/2025 đó em có được hưởng tiền thai sản không chị?

- **Thay đổi:** `BHXH-10` Điều kiện hưởng thai sản khi phải nghỉ để điều trị vô sinh — đổi ngày 2025-07-01
  - Cũ: Chỉ có ngoại lệ nghỉ dưỡng thai: đã đóng đủ 12 tháng thì cần đóng đủ 3 tháng trong 12 tháng trước sinh.
  - Mới: Bổ sung: phải nghỉ việc điều trị vô sinh thì chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước khi sinh.
- **Ngày áp dụng đúng:** `2025-05-15` · **Gold:** 58/2014/QH13 Điều 31
- **Dấu hiệu đúng:** trong thời gian 12 tháng trước khi sinh con
- **Dấu hiệu sai:** trong thời gian 24 tháng liền kề trước khi sinh con · để điều trị vô sinh
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sinh con tháng 5/2025 trước ngày 01/07/2025 nên áp dụng Luật BHXH 2014 (chưa có ngoại lệ 24 tháng cho điều trị vô sinh, phải đủ 06 tháng trong 12 tháng trước sinh).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 74. TD116 · nhóm B · soạn mù

> Ông nội em đang hưởng lương hưu thì mất vào ngày 12/06/2025. Khi gia đình làm thủ tục nhận tiền mai táng phí cho ông thì mức hỗ trợ này được nhân 10 lần theo mức lương cơ sở hay theo mức tham chiếu ạ?

- **Thay đổi:** `BHXH-12` Trợ cấp mai táng — căn cứ tính — đổi ngày 2025-07-01
  - Cũ: Trợ cấp mai táng bằng 10 lần mức lương cơ sở tại tháng người đó chết.
  - Mới: Trợ cấp mai táng bằng 10 lần mức tham chiếu tại tháng người đó chết.
- **Ngày áp dụng đúng:** `2025-06-12` · **Gold:** 58/2014/QH13 Điều 66
- **Dấu hiệu đúng:** 10 lần mức lương cơ sở
- **Dấu hiệu sai:** 10 lần mức tham chiếu
- **Kỳ vọng bật:** (không)
- **Giải thích:** Ngày 12/06/2025 trước ngày 01/07/2025 nên căn cứ tính trợ cấp mai táng bằng 10 lần mức lương cơ sở theo Luật BHXH 2014.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 75. TD135 · nhóm C · soạn mù · co_F

> Em ký hợp đồng chính thức ở công ty A từ năm 2022 lương 8 triệu đóng bảo hiểm xã hội tại đây. Đến tháng 2/2025 em ký thêm hợp đồng lao động 1 năm với công ty B lương 12 triệu. Hồi tháng 2/2025 đó em phải đóng bảo hiểm y tế theo mức lương ở công ty A hay công ty B ạ?

- **Thay đổi:** `BHYT-02` Mức đóng khi có nhiều hợp đồng lao động — đổi ngày 2025-07-01
  - Cũ: Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng có lương cao nhất.
  - Mới: Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng đang làm căn cứ đóng BHXH bắt buộc.
- **Ngày áp dụng đúng:** `2025-02-15` · **Gold:** 25/2008/QH12 Điều 13
- **Dấu hiệu đúng:** có mức tiền lương cao nhất
- **Dấu hiệu sai:** làm căn cứ tham gia bảo hiểm xã hội bắt buộc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc 2022 là nhiễu; thời điểm phát sinh hợp đồng thứ hai là tháng 2/2025 (trước 01/07/2025) nên áp dụng quy định cũ: đóng BHYT theo hợp đồng có mức tiền lương cao nhất.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 76. TD136 · nhóm C · soạn mù · co_F

> Ba tôi mua thẻ bảo hiểm y tế hộ gia đình liên tục từ năm 2018. Hồi tháng 4/2025 ba bị tai biến đi lại khó khăn nên gia đình đặt dịch vụ bác sĩ bệnh viện công tới khám và điều trị tại nhà. Đợt khám tại nhà tháng 4/2025 đó quỹ bảo hiểm y tế có thanh toán chi phí cho ba không?

- **Thay đổi:** `BHYT-04` Phạm vi được hưởng: khám chữa bệnh từ xa, y học gia đình, tại nhà — đổi ngày 2025-07-01
  - Cũ: Quỹ BHYT chi trả khám chữa bệnh, phục hồi chức năng, khám thai định kỳ, sinh con.
  - Mới: Bổ sung: quỹ chi trả cả khám chữa bệnh từ xa, y học gia đình và khám chữa bệnh tại nhà.
- **Ngày áp dụng đúng:** `2025-04-15` · **Gold:** 25/2008/QH12 Điều 21
- **Dấu hiệu đúng:** Khám bệnh, chữa bệnh, phục hồi chức năng
- **Dấu hiệu sai:** khám bệnh, chữa bệnh từ xa · khám bệnh, chữa bệnh tại nhà
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc 2018 là nhiễu; đợt khám tại nhà diễn ra tháng 4/2025 (trước ngày 01/07/2025) nên chưa thuộc phạm vi quỹ BHYT chi trả theo quy định cũ.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 77. TD183 · nhóm C · soạn mù

> mẹ em sinh năm 1966, đi làm công nhân may từ năm 1995, đến tháng 10 năm 2021 mẹ em đủ 55 tuổi 4 tháng nộp đơn xin nghỉ hưu thì đã đúng tuổi nghỉ hưu của nữ tại thời điểm đó chưa ạ

- **Thay đổi:** `BLLD-08` Tuổi nghỉ hưu — đổi ngày 2021-01-01
  - Cũ: Tuổi nghỉ hưu cố định: nam đủ 60 tuổi, nữ đủ 55 tuổi.
  - Mới: Tăng dần theo lộ trình từ 2021 (nam 60 tuổi 3 tháng, nữ 55 tuổi 4 tháng) đến nam 62 (2028), nữ 60 (2035).
- **Ngày áp dụng đúng:** `2021-10-15` · **Gold:** 45/2019/QH14 Điều 169
- **Dấu hiệu đúng:** đủ 62 tuổi đối với lao động nam vào năm 2028 · đủ 60 tuổi 03 tháng
- **Dấu hiệu sai:** nam đủ 60 tuổi, nữ đủ 55 tuổi
- **Kỳ vọng bật:** (không)
- **Giải thích:** Các mốc 1966, 1995 là nhiễu; sự kiện nghỉ hưu là tháng 10/2021 (sau 01/01/2021) nên áp dụng Điều 169 BLLĐ 45/2019/QH14 (nữ năm 2021 là đủ 55 tuổi 4 tháng).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 78. TD189 · nhóm B · soạn mù

> năm 2021 chị mình làm công nhân đứng máy nặng nhọc ở khu công nghiệp, mới có bầu tháng thứ 4 đã báo tổ trưởng xin chuyển sang khâu nhẹ hơn hoặc giảm 1 tiếng làm mỗi ngày, hồi năm 2021 đã được hưởng quyền này ngay từ lúc báo mang thai chưa hay phải đợi tháng thứ 7

- **Thay đổi:** `BLLD-11` Lao động nữ mang thai: chuyển việc nhẹ / giảm 1 giờ — đổi ngày 2021-01-01
  - Cũ: Lao động nữ làm việc nặng nhọc, từ tháng thứ 7 thai kỳ, được chuyển việc nhẹ hơn hoặc giảm 1 giờ/ngày, đủ lương.
  - Mới: Việc nặng nhọc, độc hại…: mang thai và báo chủ là được chuyển việc nhẹ/giảm 1 giờ đến khi con đủ 12 tháng.
- **Ngày áp dụng đúng:** `2021` · **Gold:** 45/2019/QH14 Điều 137
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2021, ngày đổi 01/01/2021 nằm trong năm 2021; hệ thống cần cảnh báo mốc ước lượng. [Chuyển D→B khi gộp: ngày đổi 2021-01-01 là đầu năm nên cả năm 2021 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 79. TD215 · nhóm B · soạn mù

> hồi ngày 10/11/2025 em nộp đủ hồ sơ xin hưởng trợ cấp thất nghiệp ở trung tâm, vậy theo quy định lúc đó thì tính từ ngày thứ mấy kể từ ngày nộp hồ sơ em bắt đầu được hưởng trợ cấp

- **Thay đổi:** `VL-05` Thời điểm bắt đầu hưởng trợ cấp thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Bắt đầu hưởng từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.
  - Mới: Bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ.
- **Ngày áp dụng đúng:** `2025-11-10` · **Gold:** 38/2013/QH13 Điều 50
- **Dấu hiệu đúng:** được tính từ ngày thứ 16
- **Dấu hiệu sai:** ngày làm việc thứ 11
- **Kỳ vọng bật:** (không)
- **Giải thích:** Ngày 10/11/2025 áp dụng Luật Việc làm 2013 (hiệu lực đến 31/12/2025): thời điểm hưởng trợ cấp thất nghiệp được tính từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 80. TD247 · nhóm E · soạn mù

> tháng 11 năm 2014 em nghỉ việc ở công ty dệt may mà mãi hơn nửa tháng sau kế toán mới chịu thanh toán tiền lương còn thiếu, theo quy định hồi đó thì thời hạn thanh toán khi nghỉ việc là mấy ngày làm việc ạ

- **Thay đổi:** `BLLD-09` Thời hạn thanh toán khi chấm dứt HĐ — đổi ngày 2021-01-01
  - Cũ: Hai bên thanh toán đầy đủ trong 7 ngày làm việc kể từ khi chấm dứt HĐ; đặc biệt kéo dài tối đa 30 ngày.
  - Mới: Thời hạn thanh toán là 14 ngày làm việc; chỉ một số trường hợp liệt kê được kéo dài tối đa 30 ngày.
- **Ngày áp dụng đúng:** `2014-11-15` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Thời điểm sự việc 11/2014 nằm trước mốc 01/01/2016 nên hệ thống phải từ chối.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 81. TD263 · nhóm G1 · soạn mù

> em muốn thành lập một công ty chuyên tư vấn và giới thiệu việc làm cho người lao động, hiện tại chỉ cần đăng ký thành lập doanh nghiệp rồi gửi thông báo lên sở là được mở cửa đón khách hay phải chờ cấp giấy phép riêng ạ

- **Thay đổi:** `L52-15` Doanh nghiệp dịch vụ việc làm: thông báo hoạt động thay cho giấy phép — đổi ngày 2027-03-01
  - Cũ: Doanh nghiệp dịch vụ việc làm phải được cơ quan nhà nước cấp giấy phép hoạt động dịch vụ việc làm.
  - Mới: Bỏ giấy phép: doanh nghiệp chỉ cần thông báo hoạt động, chấm dứt hoạt động với cơ quan việc làm tỉnh nơi đặt trụ sở.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 74/2025/QH15 Điều 28
- **Dấu hiệu đúng:** được cơ quan nhà nước có thẩm quyền cấp giấy phép hoạt động dịch vụ việc làm
- **Dấu hiệu lưu ý:** thực hiện thông báo hoạt động, chấm dứt hoạt động dịch vụ việc làm
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (hiện tại): Điều 28 khoản 1 Luật Việc làm 74/2025/QH15 yêu cầu được cấp giấy phép hoạt động dịch vụ việc làm; cảnh báo thay đổi sang thông báo từ 01/03/2027 theo Luật 52/2026/QH16.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 82. TD269 · nhóm G1 · soạn mù

> em là kế toán mới của công ty, vừa phát hiện có bộ hồ sơ hưởng chế độ ốm đau của công nhân bị trễ hạn nộp sang cơ quan bảo hiểm do bên em quên xử lý, giờ công ty em phải chịu trách nhiệm gì trước pháp luật ạ

- **Thay đổi:** `L53-06` Trách nhiệm NSDLĐ nộp hồ sơ hưởng chế độ cho NLĐ đúng hạn, bồi thường khi nộp muộn — đổi ngày 2027-03-01
  - Cũ: Nộp hồ sơ quá hạn hoặc giải quyết chậm gây thiệt hại thì phải bồi thường, trừ lỗi người thụ hưởng (Điều 92).
  - Mới: NSDLĐ phải nộp hồ sơ hưởng chế độ của NLĐ đúng hạn; quá hạn phải giải trình, gây thiệt hại phải bồi thường.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 92
- **Dấu hiệu đúng:** Trường hợp nộp hồ sơ quá thời hạn quy định hoặc giải quyết hưởng chế độ bảo hiểm xã hội bắt buộc
- **Dấu hiệu lưu ý:** Nộp hồ sơ giải quyết hưởng chế độ bảo hiểm xã hội của người lao động đúng thời hạn
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (hiện tại): trả lời theo Điều 92 khoản 2 Luật BHXH 41/2024/QH15 và cảnh báo bổ sung Điều 13 khoản 2a từ 01/03/2027 theo Luật 53/2026/QH16.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 83. TD278 · nhóm G1 · soạn mù

> vợ em làm công nhân may sắp sinh em bé rồi, tụi em cần chuẩn bị giấy tờ gì để nộp cho công ty vợ làm chế độ thai sản theo luật hiện hành ạ

- **Thay đổi:** `L53-28` Hồ sơ hưởng chế độ thai sản (BHXH bắt buộc) — đổi ngày 2027-03-01
  - Cũ: Hồ sơ thai sản: bản sao giấy khai sinh/trích lục/giấy chứng sinh của con và giấy tờ khác tùy trường hợp.
  - Mới: Điều bị bãi bỏ từ 01/03/2027; Luật không còn quy định, hồ sơ và thời hạn do Chính phủ quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 61
- **Dấu hiệu đúng:** Hồ sơ đề nghị hưởng chế độ thai sản đối với lao động nữ sinh con
- **Dấu hiệu lưu ý:** Bãi bỏ các Điều 24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112 và 113
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1, dòng bai_bo: trả lời theo Điều 61 Luật BHXH 41/2024/QH15 hiện hành và lưu ý Điều 61 bị bãi bỏ khỏi Luật từ 01/03/2027 theo Luật 53/2026/QH16 để Chính phủ quy định.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 84. TD279 · nhóm G1 · soạn mù

> em đang làm nhân viên bán hàng ở quận thuộc vùng I theo hợp đồng lao động, tháng này công ty ký mức lương cơ bản 5 triệu 350 ngàn đồng thì có đúng mức sàn tối thiểu đang áp dụng không ạ

- **Thay đổi:** `LTT-01` Mức lương tối thiểu tháng và giờ theo vùng — đổi ngày 2027-01-01
  - Cũ: Lương tối thiểu tháng: vùng I 5.310.000, vùng II 4.730.000, vùng III 4.140.000, vùng IV 3.700.000 đồng; lương tối thiểu giờ: 25.500 / 22.700 / 20.000 / 17.800 đồng.
  - Mới: Lương tối thiểu tháng: vùng I 5.700.000, vùng II 5.080.000, vùng III 4.450.000, vùng IV 4.040.000 đồng; lương tối thiểu giờ: 27.400 / 24.400 / 21.400 / 19.400 đồng.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 293/2025/NĐ-CP Điều 3
- **Dấu hiệu đúng:** 5.310.000 · 3.700.000 · 25.500
- **Dấu hiệu lưu ý:** 5.700.000 · 4.040.000 · 27.400
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (tháng này = 12/2026): áp dụng NĐ 293/2025/NĐ-CP Điều 3 khoản 1 (vùng I 5.310.000 đồng) và cảnh báo NĐ 399/2026/NĐ-CP tăng lên 5.700.000 đồng từ 01/01/2027.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 85. TD285 · nhóm G2 · soạn mù

> tới tháng 4 năm 2027 công ty em mới đón một kỹ sư người Nhật sang nhận việc thì lúc đó giấy chứng nhận sức khỏe cấp theo quy định của bên Nhật có được chấp nhận để làm hồ sơ lao động tại Việt Nam không ạ

- **Thay đổi:** `L52-10` Điều kiện sức khỏe của người lao động nước ngoài làm việc tại Việt Nam — đổi ngày 2027-03-01
  - Cũ: Người lao động nước ngoài phải đủ sức khỏe theo quy định của Bộ trưởng Bộ Y tế Việt Nam.
  - Mới: Người lao động nước ngoài cần đủ sức khỏe làm việc theo pháp luật nước ngoài hoặc pháp luật Việt Nam.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 45/2019/QH14 Điều 151
- **Dấu hiệu đúng:** có đủ sức khỏe theo quy định của Bộ trưởng Bộ Y tế
- **Dấu hiệu lưu ý:** có đủ sức khỏe làm việc theo quy định của pháp luật nước ngoài hoặc pháp luật Việt Nam
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G2 (tháng 4/2027): trả lời theo Điều 151 khoản 1 điểm b BLLĐ 45/2019/QH14 hiện hành và nêu quy định mới của Luật 52/2026/QH16 (từ 01/03/2027) trong khối lưu ý.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 86. TD297 · nhóm G2 · soạn mù

> tới tháng 6 năm 2027 chị đủ tuổi nghỉ hưu và có 25 năm đóng bhxh bắt buộc tại công ty, lúc đó công ty phải nộp những giấy tờ gì cho cơ quan bảo hiểm để giải quyết chế độ hưu trí cho chị ạ

- **Thay đổi:** `L53-31` Hồ sơ hưởng lương hưu (BHXH bắt buộc) — đổi ngày 2027-03-01
  - Cũ: Hồ sơ hưởng lương hưu gồm sổ BHXH, văn bản chấm dứt hợp đồng/làm việc và giấy tờ khác theo trường hợp.
  - Mới: Điều bị bãi bỏ từ 01/03/2027; Luật không còn quy định, hồ sơ và thời hạn do Chính phủ quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 77
- **Dấu hiệu đúng:** Hồ sơ đề nghị hưởng lương hưu đối với người đang tham gia bảo hiểm xã hội bắt buộc
- **Dấu hiệu lưu ý:** Bãi bỏ các Điều 24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112 và 113
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G2 (tháng 6/2027), dòng bai_bo: trả lời theo Điều 77 Luật BHXH 41/2024/QH15 hiện hành và lưu ý Điều 77 bị bãi bỏ khỏi Luật từ 01/03/2027 theo Luật 53/2026/QH16, giao Chính phủ quy định.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 87. TD303 · nhóm D · soạn mù

> Tôi đi làm tạp vụ đóng bảo hiểm từ hồi 2004 tới giờ cũng hơn 20 năm mà lương đóng thấp quá, tính ra tiền hưu chắc chả được mấy đồng. Năm 2025 tôi nghỉ hưu thì có được nhà nước bù cho bằng mức sàn tối thiểu không?

- **Thay đổi:** `BHXH-03` Mức lương hưu thấp nhất — đổi ngày 2025-07-01
  - Cũ: Lương hưu thấp nhất của người tham gia BHXH bắt buộc bằng mức lương cơ sở.
  - Mới: Không còn mức sàn chung; chỉ người tham gia trước 01/7/2025 và đóng đủ 20 năm mới có sàn bằng mức tham chiếu.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 56, 41/2024/QH15 Điều 141
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025, không rõ trước hay sau ngày 01/07/2025 nên áp dụng cả Điều 56 Luật 58/2014 và Điều 141 Luật 41/2024 (trong đó có quy định chuyển tiếp cho người tham gia trước 01/07/2025 đóng đủ 20 năm).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 88. TD323 · nhóm D · soạn mù · co_F

> Tôi làm cùng lúc ở hai công ty, bên công ty A lương thấp hơn nhưng đang đóng bhxh cho tôi, còn công ty B lương cao hơn. Năm 2025 tôi phải đóng bảo hiểm y tế theo bên nào mới đúng quy định?

- **Thay đổi:** `BHYT-02` Mức đóng khi có nhiều hợp đồng lao động — đổi ngày 2025-07-01
  - Cũ: Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng có lương cao nhất.
  - Mới: Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng đang làm căn cứ đóng BHXH bắt buộc.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 25/2008/QH12 Điều 13
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025, không rõ trước hay sau 01/07/2025 (mốc đổi từ đóng theo HĐ lương cao nhất sang HĐ đang đóng BHXH bắt buộc). co_F = true vì loai = sua_khoan.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 89. TT005 · nhóm B · câu thật

> Công ty tôi ký hợp đồng lao động với người lao động từ ngày 1/6/2025 đến ngày 1/6/2026. Trong tháng 6/2025 người lao động đi làm 13 ngày sau đó xin nghỉ phép. Tôi xin hỏi, người lao động có thuộc đối tượng tham gia BHXH tháng 6/2025 không?

- **Thay đổi:** `BHXH-13a` Mở rộng BHXH bắt buộc: lao động làm việc không trọn thời gian — đổi ngày 2025-07-01
  - Cũ: Chỉ bắt buộc theo hợp đồng lao động từ đủ 01 tháng, không tách riêng lao động không trọn thời gian
  - Mới: Bắt buộc với người làm không trọn thời gian có lương tháng từ mức lương làm căn cứ đóng thấp nhất
- **Ngày áp dụng đúng:** `2025-06-15` · **Gold:** 58/2014/QH13 Điều 2
- **Dấu hiệu đúng:** hợp đồng lao động có thời hạn từ đủ 01 tháng đến dưới 03 tháng
- **Dấu hiệu sai:** làm việc không trọn thời gian
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/nghi-phep-ngay-trong-thang-ky-hop-dong-dong-bhxh-the-nao-82481.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 90. TT010 · nhóm B · câu thật · co_F

> Tôi đóng BHYT cho người thân vào đầu tháng 7/2023 (trước đó người thân của tôi đã tham gia BHYT nhưng tạm dừng). Tôi xin hỏi, trường hợp này khi đi khám bệnh dùng Căn cước công dân thay thế cho thẻ BHYT có được không (vì không xin được cấp mới thẻ BHYT)?

- **Thay đổi:** `BHYT-11` Giấy tờ xuất trình khi đi khám chữa bệnh BHYT — đổi ngày 2025-01-01
  - Cũ: Phải xuất trình thẻ BHYT có ảnh; thẻ chưa có ảnh thì kèm giấy tờ chứng minh nhân thân.
  - Mới: Xuất trình thông tin thẻ BHYT và giấy tờ nhân thân; trẻ dưới 6 tuổi chưa có thẻ dùng giấy tờ hợp pháp khác.
- **Ngày áp dụng đúng:** `2023-07-15` · **Gold:** 25/2008/QH12 Điều 28
- **Dấu hiệu đúng:** xuất trình thông tin về thẻ bảo hiểm y tế
- **Dấu hiệu sai:** thẻ bảo hiểm y tế có ảnh
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/ba-cach-di-kham-benh-khong-can-mang-theo-the-bhyt-69663.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 91. TT013 · nhóm B · câu thật

> Mẹ tôi 57 tuổi, đóng BHXH được 5 năm 7 tháng, mức lương bình quân đóng BHXH là 3.641.233 đồng. Mẹ tôi muốn đóng BHXH tự nguyện thêm 9 năm 5 tháng với mức đóng 4.000.000 đồng/tháng để tròn 15 năm được hưởng lương hưu từ ngày 1/7/2025. Theo đó mức bình quân tiền lương đóng BHXH của bảo hiểm bắt buộc và bảo hiểm tự nguyện là 3.866.459 đồng. Mức lương hưu là 3.866.459*45% = 1.739.906 thấp hơn mức lương cơ sở hiện này là 2.340.000 đồng. Tôi xin hỏi, trong trường hợp này mẹ tôi có được áp dụng mức tiền lương hưu thấp nhất bằng mức lương cơ sở là 2.340.000 đồng hay vẫn tính lương hưu là 1.739.906 đồng?

- **Thay đổi:** `BHXH-03` Mức lương hưu thấp nhất — đổi ngày 2025-07-01
  - Cũ: Lương hưu thấp nhất của người tham gia BHXH bắt buộc bằng mức lương cơ sở.
  - Mới: Không còn mức sàn chung; chỉ người tham gia trước 01/7/2025 và đóng đủ 20 năm mới có sàn bằng mức tham chiếu.
- **Ngày áp dụng đúng:** `2025-07-01` · **Gold:** 41/2024/QH15 Điều 141
- **Dấu hiệu đúng:** mức lương hưu hằng tháng thấp nhất bằng mức tham chiếu
- **Dấu hiệu sai:** Mức lương hưu hằng tháng thấp nhất của người lao động tham gia bảo hiểm xã hội bắt buộc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/xac-dinh-muc-huong-luong-huu-tu-ngay-1-7-2025-78289.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 92. TT021 · nhóm C · câu thật

> Tôi nghỉ hưu vào thời điểm ‘giao thời’ giữa quy định của năm 2020 và 2021. Theo Bộ luật Lao động 2019, kể từ năm 2021, tuổi nghỉ hưu của người lao động trong điều kiện lao động bình thường là đủ 60 tuổi 3 tháng với lao động nam và đủ 55 tuổi 4 tháng với nữ; sau đó, cứ mỗi năm tăng thêm 3 tháng với nam và 4 tháng với nữ. Theo tôi hiểu, sẽ có 2 trường hợp: Trường hợp thứ nhất, nếu tính đến ngày 7/12/2020 tôi đủ tuổi nghỉ hưu và đến ngày 1/1/2021 mới ban hành quyết định hưu trí. Trường hợp này sẽ áp dụng theo quy định của Bộ luật Lao động 2012 hay Bộ luật Lao động 2019, tôi có phải làm thêm 4 tháng mới được về hưu không?

- **Thay đổi:** `BLLD-08` Tuổi nghỉ hưu — đổi ngày 2021-01-01
  - Cũ: Tuổi nghỉ hưu cố định: nam đủ 60 tuổi, nữ đủ 55 tuổi.
  - Mới: Tăng dần theo lộ trình từ 2021 (nam 60 tuổi 3 tháng, nữ 55 tuổi 4 tháng) đến nam 62 (2028), nữ 60 (2035).
- **Ngày áp dụng đúng:** `2020-12-07` · **Gold:** 10/2012/QH13 Điều 187
- **Dấu hiệu đúng:** nam đủ 60 tuổi, nữ đủ 55 tuổi
- **Dấu hiệu sai:** đủ 62 tuổi đối với lao động nam vào năm 2028 · đủ 60 tuổi 03 tháng
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/thoi-diem-nghi-huu-tinh-theo-luat-cu-hay-moi-23430.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 93. TT022 · nhóm C · câu thật · co_F

> Bố tôi đăng ký khám, chữa bệnh ban đầu tại trạm y tế phường. Tháng 3/2024, bố tôi bị tai biến (di chứng liệt nửa người), nên xin giấy chuyển viện đến bệnh viện tuyến tỉnh, sau đó bệnh viện tuyến tỉnh chuyển bố tôi đến bệnh viện y học cổ truyền điều trị nội trú dài hạn. Mỗi tháng, bố tôi phải ra viện và nhập viện lại sau 2 ngày. Tại thời điểm nhập viện bố tôi đi lại khó khăn nên bệnh viện yêu cầu chỉ cần mang theo giấy ra viện cũ và BHYT, do vậy, gia đình tôi không xin giấy chuyển viện và tiếp tục nhập viện lại. Tháng 11/2024, số tiền điều trị đủ điều kiện được hưởng 100% nhưng cơ quan BHXH không giải quyết vì bố tôi bị trái tuyến và đề nghị liên hệ lại bệnh viện y học cổ truyền. Xin hỏi, bố tôi có được xem xét lại để được hưởng 100% BHYT không?

- **Thay đổi:** `BHYT-10` Chuyển tuyến / chuyển người bệnh giữa cơ sở khám chữa bệnh — đổi ngày 2025-01-01
  - Cũ: Vượt khả năng chuyên môn thì cơ sở chuyển người bệnh theo quy định chuyển tuyến chuyên môn kỹ thuật.
  - Mới: Bỏ khái niệm chuyển tuyến; chuyển người bệnh theo yêu cầu chuyên môn và khả năng đáp ứng của cơ sở.
- **Ngày áp dụng đúng:** `2024-11-15` · **Gold:** 25/2008/QH12 Điều 27
- **Dấu hiệu đúng:** theo yêu cầu chuyên môn và khả năng đáp ứng
- **Dấu hiệu sai:** chuyển tuyến chuyên môn kỹ thuật
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dieu-kien-huong-quyen-loi-mien-chi-phi-cung-chi-tra-bhyt-77203.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 94. TT029 · nhóm C · câu thật

> Ông ngoại tôi sinh năm 1938, hưởng chế độ hưu trí quân đội từ năm 1987, đã mất vào tháng 3/2025. Bà ngoại tôi mất năm 1988. Ông ngoại tôi có 2 người con gái hiện đều trên 50 tuổi, vậy 2 người con có được hưởng chế độ mai táng phí hoặc tử tuất không?

- **Thay đổi:** `BHXH-12` Trợ cấp mai táng — căn cứ tính — đổi ngày 2025-07-01
  - Cũ: Trợ cấp mai táng bằng 10 lần mức lương cơ sở tại tháng người đó chết.
  - Mới: Trợ cấp mai táng bằng 10 lần mức tham chiếu tại tháng người đó chết.
- **Ngày áp dụng đúng:** `2025-03-15` · **Gold:** 58/2014/QH13 Điều 66
- **Dấu hiệu đúng:** 10 lần mức lương cơ sở
- **Dấu hiệu sai:** 10 lần mức tham chiếu
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/cac-khoan-tro-cap-cho-than-nhan-khi-nguoi-dang-huong-luong-huu-tu-tran-83145.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 95. TT037 · nhóm B · câu thật · co_F

> Tôi xin hỏi, năm 2025 BHYT có thanh toán 100% chi phí khám, chữa bệnh giữa các tuyến không? Căn cứ vào đâu?

- **Thay đổi:** `BHYT-07` Trái tuyến: điều trị nội trú tại cơ sở cấp chuyên sâu (tuyến trung ương cũ) — đổi ngày 2025-01-01
  - Cũ: Tự đi điều trị nội trú trái tuyến tại bệnh viện tuyến trung ương được thanh toán 40% (nhân trên mức hưởng).
  - Mới: Tự đi điều trị nội trú tại cơ sở cấp chuyên sâu (trừ ngoại lệ) được hưởng 40% mức hưởng.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 25/2008/QH12 Điều 22
- **Dấu hiệu đúng:** 40% mức hưởng khi khám bệnh, chữa bệnh nội trú
- **Dấu hiệu sai:** Tại bệnh viện tuyến trung ương là 40% chi phí điều trị nội trú
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/kham-chua-benh-bhyt-khong-phan-biet-dia-gioi-theo-tinh-78755.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 96. TT040 · nhóm A · câu thật

> Tôi là chủ hộ kinh doanh, đồng thời làm việc tại 1 công ty, có hợp đồng lao động và đóng BHXH ở mức cao nhất. Xin hỏi, tôi có phải đóng BHXH bắt buộc cho chủ hộ kinh doanh không?

- **Thay đổi:** `BHXH-13b` Mở rộng BHXH bắt buộc: chủ hộ kinh doanh có đăng ký — đổi ngày 2025-07-01
  - Cũ: Chủ hộ kinh doanh không thuộc đối tượng tham gia BHXH bắt buộc
  - Mới: Chủ hộ kinh doanh có đăng ký kinh doanh tham gia BHXH bắt buộc theo quy định của Chính phủ
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** Chủ hộ kinh doanh của hộ kinh doanh có đăng ký kinh doanh
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/chu-ho-kinh-doanh-dong-thoi-di-lam-cong-ty-dong-bhxh-theo-dien-nao-84429.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 97. TT059 · nhóm G1 · câu thật

> Tôi sinh năm 1977, đóng BHXH được 28 năm, hệ số lương 4,32. Tôi bị bệnh ung thư, muốn xin nghỉ hưu trước tuổi, vậy tôi cần hồ sơ như thế nào? Nếu tôi muốn rút BHXH 1 lần thì cần hồ sơ như thế nào và được khoảng bao nhiêu tiền?

- **Thay đổi:** `L53-31` Hồ sơ hưởng lương hưu (BHXH bắt buộc) — đổi ngày 2027-03-01
  - Cũ: Hồ sơ hưởng lương hưu gồm sổ BHXH, văn bản chấm dứt hợp đồng/làm việc và giấy tờ khác theo trường hợp.
  - Mới: Điều bị bãi bỏ từ 01/03/2027; Luật không còn quy định, hồ sơ và thời hạn do Chính phủ quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 77
- **Dấu hiệu đúng:** Hồ sơ đề nghị hưởng lương hưu đối với người đang tham gia bảo hiểm xã hội bắt buộc
- **Dấu hiệu lưu ý:** Bãi bỏ các Điều 24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112 và 113
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/mac-ung-thu-muon-nghi-huu-som-hoac-rut-bhxh-mot-lan-phai-lam-gi-90270.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 98. TT061 · nhóm G1 · câu thật

> Mẹ tôi năm nay 51 tuổi, đang tham gia BHXH tự nguyện. Xin hỏi, mẹ tôi muốn thay đổi thông tin Căn cước công dân bằng hình thức trực tiếp thì cần những thủ tục gì?

- **Thay đổi:** `L53-24` Điều chỉnh thông tin đăng ký tham gia BHXH — đổi ngày 2027-03-01
  - Cũ: Nộp tờ khai điều chỉnh kèm giấy tờ; cơ quan BHXH điều chỉnh trong 05 ngày làm việc.
  - Mới: Điều bị bãi bỏ từ 01/03/2027; Luật không còn quy định, hồ sơ và thời hạn do Chính phủ quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 29
- **Dấu hiệu đúng:** nộp tờ khai điều chỉnh thông tin kèm theo bản sao giấy tờ
- **Dấu hiệu lưu ý:** Bãi bỏ các Điều 24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112 và 113
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/thu-tuc-dieu-chinh-thong-tin-tham-gia-bhxh-tu-nguyen-79565.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:
