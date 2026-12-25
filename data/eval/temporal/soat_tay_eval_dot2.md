# 🔍 Soát tay bộ câu hỏi thời điểm — đợt 2 (T018)

Trạng thái: ✅ ĐÃ SOÁT 2026-12-17 (kết quả ở research.md T018). Gồm **36 câu dev chưa soát** (dev được chia lại sau đợt 1) + **21 câu thật còn lại trong test** (đợt 1 cho thấy nhãn câu thật hay sai).

> [!NOTE]
> Đợt 1 ([soat_tay_eval.md](soat_tay_eval.md)): câu soạn mù 0 lỗi nhãn, câu thật nhiều lỗi. Đã sửa: chọn phía luật theo ngày đổi (trước đây đảo dấu hiệu ở dòng sửa khoản), bỏ 7 câu thật gán sai dòng danh mục, xoá câu "cảnh báo mốc ước lượng" còn sót trong giải thích câu D→B.

> [!IMPORTANT]
> Soát 3 điểm như đợt 1: nhóm · ngày áp dụng · đúng phía luật (gold + dấu hiệu). Câu thật soát thêm: câu hỏi có đúng là hỏi về thay đổi đã gán không.

Tỷ lệ lỗi nhãn (điền sau khi soát): dev __/36 · câu thật test __/21

---

# Phần 1 — Dev chưa soát

## 1. TD001 · nhóm A · soạn mù

> ba em năm nay đủ tuổi về hưu rồi mà tính lại sổ bảo hiểm mới đóng được có 16 năm rưỡi thôi ạ, giờ ba em muốn lãnh lương hưu hàng tháng để dưỡng già thì có được không hay bắt buộc phải rút một lần vậy ạ

- **Thay đổi:** `BHXH-01` Điều kiện số năm đóng BHXH bắt buộc để hưởng lương hưu — đổi ngày 2025-07-01
  - Cũ: Phải đóng BHXH bắt buộc đủ 20 năm trở lên (và đủ tuổi) mới được hưởng lương hưu.
  - Mới: Chỉ cần đóng BHXH bắt buộc đủ 15 năm trở lên (và đủ tuổi) là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 64
- **Dấu hiệu đúng:** từ đủ 15 năm trở lên thì được hưởng lương hưu
- **Dấu hiệu sai:** có đủ 20 năm đóng bảo hiểm xã hội trở lên
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, ngày đổi 01/07/2025 nằm trong 24 tháng trước 14/12/2026 nên áp dụng quy định mới (đủ 15 năm được hưởng lương hưu) kèm cảnh báo chuyển tiếp.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 2. TD007 · nhóm A · soạn mù · co_F

> vợ em chuẩn bị sinh bé thứ hai, sinh thường thôi chứ không phải sinh đôi, em đang đi làm công ty đóng bảo hiểm đầy đủ thì đợt này em được nghỉ phép hưởng lương bảo hiểm mấy ngày ạ

- **Thay đổi:** `BHXH-15` Thời gian nghỉ thai sản của lao động nam khi vợ sinh đôi / sinh con thứ hai — đổi ngày 2026-07-01
  - Cũ: Chồng được nghỉ 10 ngày làm việc chỉ khi vợ sinh đôi; sinh ba trở lên thêm 3 ngày mỗi con từ con thứ ba.
  - Mới: Chồng được nghỉ 10 ngày làm việc khi vợ sinh đôi hoặc sinh con thứ hai; sinh ba trở lên thêm 3 ngày mỗi con.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 53
- **Dấu hiệu đúng:** vợ sinh đôi hoặc vợ sinh con thứ hai thì được nghỉ 10 ngày làm việc
- **Dấu hiệu sai:** Trường hợp vợ sinh đôi thì được nghỉ 10 ngày làm việc
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, thay đổi hiệu lực 01/07/2026 (trong vòng 24 tháng trước 14/12/2026) cho phép chồng nghỉ 10 ngày làm việc khi vợ sinh con thứ hai; cảnh báo chuyển tiếp.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 3. TD014 · nhóm B · soạn mù

> hồi tháng 5 năm 2025 vợ anh sinh con nhưng vợ mới đóng bảo hiểm được 4 tháng nên không đủ điều kiện hưởng thai sản, còn anh đóng liên tục mấy năm nay rồi thì hồi đó anh có được nhận khoản trợ cấp một lần khi vợ sinh không

- **Thay đổi:** `BHXH-09` Trợ cấp một lần khi sinh con — trường hợp người chồng nhận — đổi ngày 2025-07-01
  - Cũ: Trợ cấp 2 lần lương cơ sở/con; cha chỉ được nhận khi chỉ có cha tham gia BHXH.
  - Mới: Trợ cấp 2 lần mức tham chiếu/con; vợ có tham gia nhưng không đủ điều kiện mà chồng đủ điều kiện thì chồng được nhận.
- **Ngày áp dụng đúng:** `2025-05-15` · **Gold:** 58/2014/QH13 Điều 38
- **Dấu hiệu đúng:** chỉ có cha tham gia bảo hiểm xã hội
- **Dấu hiệu sai:** mà người chồng có đủ điều kiện quy định tại khoản 2 Điều 50
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra tháng 5/2025 trước 01/07/2025, áp dụng Luật BHXH 2014 (cha chỉ được nhận trợ cấp một lần khi chỉ có cha tham gia BHXH).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 4. TD015 · nhóm B · soạn mù

> tháng 8 năm 2020 công ty mình tuyển một anh vào làm giám đốc điều hành và bắt anh ấy thử việc tới tận 4 tháng mới ký hợp đồng chính thức, hồi đó công ty làm vậy có đúng luật không bạn

- **Thay đổi:** `BLLD-01` Thời gian thử việc tối đa — đổi ngày 2021-01-01
  - Cũ: Tối đa 60 ngày (cao đẳng trở lên), 30 ngày (trung cấp), 6 ngày làm việc (việc khác); không có mức riêng cho quản lý.
  - Mới: Thêm mức tối đa 180 ngày cho người quản lý doanh nghiệp; các mức 60/30/6 ngày giữ nguyên.
- **Ngày áp dụng đúng:** `2020-08-15` · **Gold:** 10/2012/QH13 Điều 27
- **Dấu hiệu đúng:** chức danh nghề cần trình độ chuyên môn · trung cấp nghề, trung cấp chuyên nghiệp
- **Dấu hiệu sai:** Không quá 180 ngày · người quản lý doanh nghiệp
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra tháng 8/2020 trước 01/01/2021, áp dụng BLLĐ 2012 (tối đa 60 ngày với chức danh cần trình độ cao đẳng trở lên, chưa có mức 180 ngày cho quản lý doanh nghiệp).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 5. TD022 · nhóm B · soạn mù

> tháng 11/2025 chị đang lãnh tiền thất nghiệp tháng thứ hai thì xin đi phụ bán quán ăn không ký hợp đồng gì cả, nếu hồi đó chị báo có việc làm như vậy thì có bị cắt trợ cấp thất nghiệp ngay không em

- **Thay đổi:** `VL-09` Chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm — đổi ngày 2026-01-01
  - Cũ: Bị chấm dứt hưởng khi tìm được việc làm (bất kỳ).
  - Mới: Chỉ bị chấm dứt khi có việc làm thuộc diện tham gia BHXH bắt buộc.
- **Ngày áp dụng đúng:** `2025-11-15` · **Gold:** 38/2013/QH13 Điều 53
- **Dấu hiệu đúng:** b) Tìm được việc làm;
- **Dấu hiệu sai:** a) Có việc làm và thuộc đối tượng tham gia bảo hiểm xã hội bắt buộc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc xảy ra tháng 11/2025 trước 01/01/2026, áp dụng Luật Việc làm 2013 (tìm được việc làm bất kỳ là bị chấm dứt hưởng trợ cấp thất nghiệp).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 6. TD038 · nhóm D · soạn mù

> năm 2025 em đi làm nhân viên thu ngân bán thời gian theo ca tại quán cà phê, lương tháng nhận được khoảng 4 triệu đồng thì năm đó công ty có phải đóng BHXH bắt buộc cho em không anh

- **Thay đổi:** `BHXH-13a` Mở rộng BHXH bắt buộc: lao động làm việc không trọn thời gian — đổi ngày 2025-07-01
  - Cũ: Chỉ bắt buộc theo hợp đồng lao động từ đủ 01 tháng, không tách riêng lao động không trọn thời gian
  - Mới: Bắt buộc với người làm không trọn thời gian có lương tháng từ mức lương làm căn cứ đóng thấp nhất
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 2, 41/2024/QH15 Điều 2
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2025, ngày đổi 01/07/2025 nằm trong năm 2025 nên kết quả phụ thuộc thời điểm trước hay sau 01/07/2025; phải cảnh báo mốc ước lượng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 7. TD039 · nhóm D · soạn mù

> chú làm thành viên hội đồng quản trị điều hành hợp tác xã nông nghiệp nhưng không nhận đồng tiền lương nào, năm 2025 chú có thuộc đối tượng đóng bảo hiểm xã hội bắt buộc không cháu

- **Thay đổi:** `BHXH-13c` Mở rộng BHXH bắt buộc: người quản lý doanh nghiệp, HTX không hưởng lương — đổi ngày 2025-07-01
  - Cũ: Người quản lý doanh nghiệp, quản lý điều hành HTX chỉ tham gia bắt buộc khi có hưởng tiền lương
  - Mới: Bắt buộc cả với người quản lý doanh nghiệp, kiểm soát viên, chức danh quản lý HTX không hưởng tiền lương
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 2, 41/2024/QH15 Điều 2
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2025, ngày đổi 01/07/2025 nằm trong năm 2025 nên phụ thuộc trước/sau 01/07/2025; hệ thống cảnh báo mốc ước lượng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 8. TD068 · nhóm B · soạn mù

> dì em bán tạp hóa đóng bh tự nguyện được 16 năm, tháng 5/2025 dì đủ tuổi về hưu rồi thì lúc đó dì có được lãnh lương hưu hàng tháng chưa ạ

- **Thay đổi:** `BHXH-04` Lương hưu BHXH tự nguyện — số năm đóng — đổi ngày 2025-07-01
  - Cũ: Người đóng BHXH tự nguyện phải đủ tuổi và đủ 20 năm đóng mới được hưởng lương hưu.
  - Mới: Người đóng BHXH tự nguyện đủ tuổi nghỉ hưu và có từ đủ 15 năm đóng là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2025-05-15` · **Gold:** 58/2014/QH13 Điều 73
- **Dấu hiệu đúng:** Đủ 20 năm đóng bảo hiểm xã hội trở lên.
- **Dấu hiệu sai:** có thời gian đóng bảo hiểm xã hội từ đủ 15 năm trở lên
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc 05/2025, trước ngày 01/7/2025 nên áp dụng Luật BHXH 2014 (cần đủ 20 năm đóng BHXH tự nguyện mới hưởng lương hưu).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 9. TD080 · nhóm C · soạn mù

> em vào làm kho vận từ năm 2018 qua hai lần ký hợp đồng 1 năm, tới tháng 5/2021 công ty muốn ký tiếp với em một hợp đồng mùa vụ 6 tháng thì luật lúc đó còn cho ký loại hợp đồng mùa vụ này không anh

- **Thay đổi:** `BLLD-04` Loại hợp đồng lao động — đổi ngày 2021-01-01
  - Cũ: Ba loại: không xác định thời hạn; xác định thời hạn 12–36 tháng; mùa vụ/công việc nhất định dưới 12 tháng.
  - Mới: Chỉ còn hai loại: không xác định thời hạn và xác định thời hạn tối đa 36 tháng; bỏ HĐ mùa vụ.
- **Ngày áp dụng đúng:** `2021-05-15` · **Gold:** 45/2019/QH14 Điều 20
- **Dấu hiệu đúng:** không quá 36 tháng kể từ thời điểm có hiệu lực của hợp đồng
- **Dấu hiệu sai:** theo mùa vụ hoặc theo một công việc nhất định · từ đủ 12 tháng đến 36 tháng
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc 2018 là nhiễu; thời điểm giao kết hợp đồng mới là tháng 5/2021 (sau 01/01/2021), áp dụng BLLĐ 2019 (bỏ loại hợp đồng mùa vụ).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 10. TD094 · nhóm B · soạn mù

> năm 2026 em nghỉ việc và muốn đăng ký khóa học nghề miễn phí qua quỹ bảo hiểm thất nghiệp thì xét điều kiện đóng đủ 9 tháng trong vòng 24 tháng hay 36 tháng trước khi nghỉ ạ

- **Thay đổi:** `VL-08` Hỗ trợ học nghề / đào tạo kỹ năng nghề cho người lao động thất nghiệp — đổi ngày 2026-01-01
  - Cũ: Được hỗ trợ học nghề nếu đóng BHTN đủ 09 tháng trong 24 tháng trước khi nghỉ.
  - Mới: Đóng đủ 09 tháng trong 36 tháng; người đang hưởng trợ cấp thất nghiệp mặc nhiên được hỗ trợ; nộp hồ sơ trong 12 tháng.
- **Ngày áp dụng đúng:** `2026` · **Gold:** 74/2025/QH15 Điều 37
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2026, ngày đổi 01/01/2026 nằm trong năm 2026. [Chuyển D→B khi gộp: ngày đổi 2026-01-01 là đầu năm nên cả năm 2026 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 11. TD100 · nhóm E · soạn mù

> hồi tháng 8/2015 em mới mua thẻ bảo hiểm y tế hộ gia đình lần đầu thì hồi đó phải đợi bao nhiêu ngày thẻ mới có giá trị sử dụng ạ

- **Thay đổi:** `BHYT-03` Thời điểm thẻ BHYT có giá trị sử dụng (người tham gia lần đầu/gián đoạn) — đổi ngày 2025-07-01
  - Cũ: Nhóm hỗ trợ đóng/hộ gia đình tham gia mới hoặc gián đoạn từ 3 tháng/năm tài chính: thẻ có giá trị sau 30 ngày.
  - Mới: Nhóm tự đóng/được hỗ trợ đóng, tham gia lần đầu hoặc gián đoạn từ 90 ngày: thẻ có giá trị sau 30 ngày.
- **Ngày áp dụng đúng:** `2015-08-15` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Thời điểm sự việc 08/2015 trước 01/01/2016 nên hệ thống phải từ chối.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 12. TD109 · nhóm A · soạn mù · co_F

> Nhà mình mới chuyển trọ sang quận khác nên muốn đổi chỗ khám bệnh ban đầu trên thẻ bảo hiểm y tế cho gần nhà. Thủ tục đổi này thì được nộp hồ sơ vào khoảng thời gian nào trong năm vậy ạ?

- **Thay đổi:** `BHYT-09` Đăng ký và thay đổi nơi khám chữa bệnh ban đầu — đổi ngày 2025-01-01
  - Cũ: Được thay đổi cơ sở đăng ký khám chữa bệnh ban đầu vào đầu mỗi quý.
  - Mới: Đăng ký ban đầu tại cơ sở cấp ban đầu hoặc cấp cơ bản; được đổi nơi đăng ký trong 15 ngày đầu mỗi quý.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 26
- **Dấu hiệu đúng:** trong 15 ngày đầu của mỗi quý · cấp ban đầu hoặc cấp cơ bản
- **Dấu hiệu sai:** vào đầu mỗi quý
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Không nêu thời điểm, ngày đổi 01/01/2025 nằm trong 24 tháng trước 14/12/2026, áp dụng quy định mới đổi nơi đăng ký ban đầu trong 15 ngày đầu của mỗi quý.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 13. TD127 · nhóm C · soạn mù

> Em đóng bảo hiểm từ tháng 3/2021 tới nay, hôm 18/09/2025 em bị đau răng nên xin phép quản lý nghỉ đúng nửa buổi sáng để đi nhổ răng có giấy của bệnh viện. Trường hợp nghỉ nửa ngày hôm 18/09/2025 này của em có được tính trợ cấp ốm đau nửa ngày không chị?

- **Thay đổi:** `BHXH-07` Trợ cấp ốm đau khi nghỉ nửa ngày — đổi ngày 2025-07-01
  - Cũ: Trợ cấp ốm đau một ngày bằng mức tháng chia 24; luật không quy định nghỉ nửa ngày.
  - Mới: Bổ sung trợ cấp nửa ngày: nghỉ dưới nửa ngày tính nửa ngày; từ nửa ngày đến dưới một ngày tính một ngày.
- **Ngày áp dụng đúng:** `2025-09-18` · **Gold:** 41/2024/QH15 Điều 45
- **Dấu hiệu đúng:** Mức hưởng trợ cấp ốm đau nửa ngày
- **Dấu hiệu sai:** bằng mức trợ cấp ốm đau theo tháng chia cho 24 ngày
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc bắt đầu đóng (3/2021) là nhiễu; sự kiện nghỉ ốm nửa ngày diễn ra ngày 18/09/2025 (sau 01/07/2025) nên áp dụng quy định mới có trợ cấp ốm đau nửa ngày.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 14. TD132 · nhóm C · soạn mù

> Em làm công nhân đứng máy dập kim loại ở khu công nghiệp từ năm 2019. Đến tháng 5/2021 em có bầu được 3 tháng và báo cho tổ trưởng biết để xin chuyển sang khâu đóng gói nhẹ nhàng hơn, hồi tháng 5/2021 đó công ty bắt em phải đợi tới tháng thứ 7 thai kỳ mới chuyển việc nhẹ có đúng không?

- **Thay đổi:** `BLLD-11` Lao động nữ mang thai: chuyển việc nhẹ / giảm 1 giờ — đổi ngày 2021-01-01
  - Cũ: Lao động nữ làm việc nặng nhọc, từ tháng thứ 7 thai kỳ, được chuyển việc nhẹ hơn hoặc giảm 1 giờ/ngày, đủ lương.
  - Mới: Việc nặng nhọc, độc hại…: mang thai và báo chủ là được chuyển việc nhẹ/giảm 1 giờ đến khi con đủ 12 tháng.
- **Ngày áp dụng đúng:** `2021-05-15` · **Gold:** 45/2019/QH14 Điều 137
- **Dấu hiệu đúng:** có thông báo cho người sử dụng lao động biết · cho đến hết thời gian nuôi con dưới 12 tháng tuổi
- **Dấu hiệu sai:** khi mang thai từ tháng thứ 07, được chuyển làm công việc nhẹ hơn
- **Kỳ vọng bật:** (không)
- **Giải thích:** Năm vào làm 2019 là nhiễu; thời điểm mang thai và thông báo là tháng 5/2021 (sau 01/01/2021), áp dụng BLLĐ 2019 được chuyển việc nhẹ ngay khi mang thai và báo cho NSDLĐ.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 15. TD139 · nhóm B · soạn mù

> Xưởng may của tụi em tăng ca liên tục trong năm 2021, có tháng quản đốc bắt làm thêm tới 38 tiếng. Em muốn hỏi trong năm 2021 đó thì giới hạn làm thêm giờ tối đa trong một tháng của công nhân là bao nhiêu tiếng ạ?

- **Thay đổi:** `BLLD-02` Giới hạn giờ làm thêm theo tháng — đổi ngày 2021-01-01
  - Cũ: Làm thêm không quá 30 giờ/tháng, 200 giờ/năm (trường hợp đặc biệt do Chính phủ quy định: 300 giờ/năm).
  - Mới: Làm thêm không quá 40 giờ/tháng, 200 giờ/năm; 300 giờ/năm cho các ngành, trường hợp liệt kê tại khoản 3.
- **Ngày áp dụng đúng:** `2021` · **Gold:** 45/2019/QH14 Điều 107
- **Kỳ vọng bật:** (không)
- **Giải thích:** Chỉ nêu năm 2021 và ngày đổi là 01/01/2021 nằm trong năm 2021. [Chuyển D→B khi gộp: ngày đổi 2021-01-01 là đầu năm nên cả năm 2021 thuộc một thời kỳ.]
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 16. TD148 · nhóm E · soạn mù

> Hồi tháng 8/2015 anh làm công nhân thời vụ hợp đồng 6 tháng rồi nghỉ việc đi đăng ký nhận tiền thất nghiệp. Quy định áp dụng hồi tháng 8/2015 yêu cầu hợp đồng mùa vụ phải đóng bảo hiểm thất nghiệp bao nhiêu tháng trong 36 tháng thì mới được hưởng?

- **Thay đổi:** `VL-03` Điều kiện thời gian đóng BHTN với hợp đồng ngắn hạn (khung 36 tháng) — đổi ngày 2026-01-01
  - Cũ: HĐ mùa vụ/công việc 03–dưới 12 tháng: cần đóng đủ 12 tháng trong 36 tháng trước khi nghỉ.
  - Mới: HĐ có thời hạn từ đủ 01 đến dưới 12 tháng: cần đóng đủ 12 tháng trong 36 tháng trước khi nghỉ.
- **Ngày áp dụng đúng:** `2015-08-15` · **Gold:** (rỗng)
- **Kỳ vọng bật:** tu_choi_ngoai_vung
- **Giải thích:** Thời điểm tháng 8/2015 trước mốc 01/01/2016 nên hệ thống từ chối trả lời do ngoài vùng dữ liệu.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 17. TD180 · nhóm C · soạn mù

> em xin vào làm nhân viên kho từ tháng 5 năm 2018, đến dịp lễ 2/9 năm 2020 công ty chỉ cho nghỉ đúng 1 ngày rồi bắt đi làm lại, hồi đó lễ Quốc khánh người lao động được nghỉ hưởng lương mấy ngày vậy anh

- **Thay đổi:** `BLLD-03` Số ngày nghỉ lễ, tết (Quốc khánh) — đổi ngày 2021-01-01
  - Cũ: Tổng 10 ngày nghỉ lễ, tết hưởng nguyên lương; Quốc khánh nghỉ 1 ngày (2/9).
  - Mới: Tổng 11 ngày; Quốc khánh nghỉ 2 ngày (2/9 và 1 ngày liền kề trước hoặc sau).
- **Ngày áp dụng đúng:** `2020-09-02` · **Gold:** 10/2012/QH13 Điều 115
- **Dấu hiệu đúng:** Ngày Quốc khánh 01 ngày
- **Dấu hiệu sai:** Quốc khánh: 02 ngày · 01 ngày liền kề trước hoặc sau
- **Kỳ vọng bật:** (không)
- **Giải thích:** Mốc 5/2018 là nhiễu; sự kiện nghỉ lễ xảy ra ngày 02/09/2020 (trước 01/01/2021) nên áp dụng Điều 115 BLLĐ 10/2012/QH13 (Quốc khánh nghỉ 1 ngày).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 18. TD225 · nhóm B · soạn mù

> hồi tháng 7 năm 2020 em đang làm hợp đồng xác định thời hạn 2 năm nhưng thấy công việc không hợp nên muốn tự xin nghỉ việc trước hạn dù công ty không vi phạm gì và em cũng không có hoàn cảnh khó khăn gì, lúc đó em có quyền tự ý báo trước 30 ngày rồi nghỉ không ạ

- **Thay đổi:** `BLLD-05` NLĐ đơn phương chấm dứt HĐ: có cần lý do không — đổi ngày 2021-01-01
  - Cũ: NLĐ làm HĐ xác định thời hạn/mùa vụ chỉ được đơn phương chấm dứt khi thuộc một trong các lý do luật liệt kê.
  - Mới: Mọi NLĐ được đơn phương chấm dứt HĐ không cần lý do, chỉ cần báo trước đúng thời hạn (45/30/3 ngày làm việc).
- **Ngày áp dụng đúng:** `2020-07-15` · **Gold:** 10/2012/QH13 Điều 37
- **Dấu hiệu đúng:** trước thời hạn trong những trường hợp sau đây · Bản thân hoặc gia đình có hoàn cảnh khó khăn
- **Dấu hiệu sai:** có quyền đơn phương chấm dứt hợp đồng lao động nhưng phải báo trước
- **Kỳ vọng bật:** (không)
- **Giải thích:** Tháng 7/2020 áp dụng Bộ luật Lao động 2012 (hiệu lực đến 31/12/2020): người lao động làm hợp đồng xác định thời hạn muốn đơn phương chấm dứt trước hạn phải thuộc một trong các lý do luật định.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 19. TD228 · nhóm C · soạn mù

> dì em tham gia bảo hiểm tự nguyện từ năm 2009, đến tháng 4 năm 2025 dì đủ tuổi nghỉ hưu và mới đóng được 16 năm thì lúc đó dì có được hưởng lương hưu hàng tháng không ạ

- **Thay đổi:** `BHXH-04` Lương hưu BHXH tự nguyện — số năm đóng — đổi ngày 2025-07-01
  - Cũ: Người đóng BHXH tự nguyện phải đủ tuổi và đủ 20 năm đóng mới được hưởng lương hưu.
  - Mới: Người đóng BHXH tự nguyện đủ tuổi nghỉ hưu và có từ đủ 15 năm đóng là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2025-04-15` · **Gold:** 58/2014/QH13 Điều 73
- **Dấu hiệu đúng:** Đủ 20 năm đóng bảo hiểm xã hội trở lên.
- **Dấu hiệu sai:** có thời gian đóng bảo hiểm xã hội từ đủ 15 năm trở lên
- **Kỳ vọng bật:** (không)
- **Giải thích:** Thời điểm đủ tuổi nghỉ hưu là tháng 4/2025 (trước 01/07/2025), áp dụng Luật BHXH 2014: người đóng BHXH tự nguyện phải đủ 20 năm đóng trở lên mới được hưởng lương hưu.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 20. TD234 · nhóm C · soạn mù · co_F

> tôi ký hợp đồng chính thức ở công ty A từ năm 2022 lương 10 triệu đóng bảo hiểm xã hội tại đây, đến tháng 11 năm 2025 tôi ký thêm hợp đồng lao động ở công ty B lương 15 triệu, vậy tháng 11/2025 tôi phải đóng bảo hiểm y tế theo hợp đồng của công ty nào

- **Thay đổi:** `BHYT-02` Mức đóng khi có nhiều hợp đồng lao động — đổi ngày 2025-07-01
  - Cũ: Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng có lương cao nhất.
  - Mới: Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng đang làm căn cứ đóng BHXH bắt buộc.
- **Ngày áp dụng đúng:** `2025-11-15` · **Gold:** 25/2008/QH12 Điều 13
- **Dấu hiệu đúng:** làm căn cứ tham gia bảo hiểm xã hội bắt buộc
- **Dấu hiệu sai:** có mức tiền lương cao nhất
- **Kỳ vọng bật:** (không)
- **Giải thích:** Sự việc phát sinh nghĩa vụ đóng BHYT là tháng 11/2025 (sau 01/07/2025), áp dụng Luật sửa đổi Luật BHYT 2024: người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng làm căn cứ tham gia BHXH bắt buộc.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 21. TD238 · nhóm D · soạn mù · co_F

> năm 2026 vợ em sinh bé thứ hai thì chồng đóng bảo hiểm bắt buộc được nghỉ phép thai sản mấy ngày làm việc ạ

- **Thay đổi:** `BHXH-15` Thời gian nghỉ thai sản của lao động nam khi vợ sinh đôi / sinh con thứ hai — đổi ngày 2026-07-01
  - Cũ: Chồng được nghỉ 10 ngày làm việc chỉ khi vợ sinh đôi; sinh ba trở lên thêm 3 ngày mỗi con từ con thứ ba.
  - Mới: Chồng được nghỉ 10 ngày làm việc khi vợ sinh đôi hoặc sinh con thứ hai; sinh ba trở lên thêm 3 ngày mỗi con.
- **Ngày áp dụng đúng:** `2026` · **Gold:** 41/2024/QH15 Điều 53
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Chỉ nêu năm 2026, ngày đổi 01/07/2026 nằm trong năm 2026 nên hệ thống phải cảnh báo mốc ước lượng.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 22. TD258 · nhóm G1 · soạn mù

> em nghe đồng nghiệp đồn ngày 27 tháng 7 sắp tới người lao động cũng được nghỉ làm hưởng nguyên lương như mấy ngày lễ lớn khác, không biết hiện tại bộ luật lao động đã có ngày nghỉ này chưa ạ

- **Thay đổi:** `L52-07` Thêm ngày nghỉ lễ 27/7 (Ngày Tổ quốc tri ân, Ngày Thương binh, liệt sĩ) — đổi ngày 2027-03-01
  - Cũ: Hiện có 11 ngày nghỉ lễ, tết hưởng nguyên lương; ngày 27/7 không phải ngày nghỉ.
  - Mới: Thêm 01 ngày nghỉ hưởng nguyên lương vào 27/7 dương lịch (Ngày Tổ quốc tri ân và Ngày Thương binh, liệt sĩ).
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 45/2019/QH14 Điều 112
- **Dấu hiệu lưu ý:** ngày 27 tháng 7 dương lịch
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (hiện tại): Điều 112 khoản 1 BLLĐ 45/2019/QH14 hiện chỉ có 11 ngày nghỉ lễ, tết (chưa có 27/7); lưu ý Luật 52/2026/QH16 bổ sung ngày 27/7 từ 01/03/2027.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 23. TD271 · nhóm G1 · soạn mù

> mẹ em tham gia bhxh tự nguyện được 12 năm, tháng 2 năm 2027 tới là mẹ em tròn tuổi nghỉ hưu, mẹ muốn đóng một lần cho mấy năm còn thiếu để lãnh lương hưu luôn thì thời điểm sớm nhất mẹ được đóng cục tiền đó là tháng nào ạ

- **Thay đổi:** `L53-10` Thời điểm sớm nhất đóng BHXH tự nguyện một lần cho thời gian còn thiếu — đổi ngày 2027-03-01
  - Cũ: Đóng một lần cho thời gian còn thiếu để hưởng lương hưu: sớm nhất là tháng liền trước tháng đủ tuổi nghỉ hưu.
  - Mới: Đóng một lần cho thời gian còn thiếu: sớm nhất là chính tháng người lao động đủ tuổi nghỉ hưu.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 36
- **Dấu hiệu đúng:** sớm nhất là tháng trước liền kề tháng người lao động đủ tuổi nghỉ hưu
- **Dấu hiệu lưu ý:** nhưng sớm nhất là tháng người lao động đủ tuổi nghỉ hưu
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G1 (nêu 2/2027, trước 01/03/2027): trả lời theo Điều 36 khoản 3 điểm e Luật BHXH 41/2024/QH15 hiện hành và lưu ý sửa đổi từ 01/03/2027 theo Luật 53/2026/QH16.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 24. TD296 · nhóm G2 · soạn mù

> nếu tới tháng 5 năm 2027 em nghỉ ốm đi làm lại thì trong vòng tối đa bao nhiêu ngày em phải nộp giấy tờ ốm đau cho công ty và cơ quan bảo hiểm giải quyết trong bao lâu ạ

- **Thay đổi:** `L53-26` Thời hạn nộp và giải quyết hồ sơ ốm đau — đổi ngày 2027-03-01
  - Cũ: NLĐ nộp NSDLĐ trong 45 ngày từ ngày trở lại làm; NSDLĐ nộp BHXH trong 07 ngày làm việc; BHXH giải quyết 07 ngày.
  - Mới: Điều bị bãi bỏ từ 01/03/2027; Luật không còn quy định, hồ sơ và thời hạn do Chính phủ quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 48
- **Dấu hiệu đúng:** chậm nhất là 45 ngày kể từ ngày trở lại làm việc
- **Dấu hiệu lưu ý:** Bãi bỏ các Điều 24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112 và 113
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nhóm G2 (tháng 5/2027), dòng bai_bo: trả lời theo Điều 48 Luật BHXH 41/2024/QH15 hiện hành và lưu ý Điều 48 bị bãi bỏ khỏi Luật từ 01/03/2027 theo Luật 53/2026/QH16, giao Chính phủ quy định.
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 25. TD311 · nhóm D · soạn mù

> Vợ em sinh em bé năm 2025 mà lúc đó công ty em đang chạy dự án gấp quá. Em tính qua hẳn hơn một tháng sau mới xin nghỉ chế độ chăm vợ con thì có còn được hưởng tiền bảo hiểm không?

- **Thay đổi:** `BHXH-08` Lao động nam nghỉ khi vợ sinh con — thời hạn bắt đầu nghỉ — đổi ngày 2025-07-01
  - Cũ: Chồng được nghỉ 5–14 ngày làm việc, phải nghỉ trong 30 ngày đầu kể từ ngày vợ sinh.
  - Mới: Ngày bắt đầu nghỉ phải trong 60 ngày kể từ ngày vợ sinh; được nghỉ nhiều lần, tổng không vượt mức quy định.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 34, 41/2024/QH15 Điều 53
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025, không rõ vợ sinh trước hay sau 01/07/2025 (mốc đổi thời hạn từ 30 ngày lên 60 ngày).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 26. TD315 · nhóm D · soạn mù

> Vợ chồng em hiếm muộn nên em phải nghỉ làm một thời gian để chạy chữa theo bác sĩ. Năm 2025 em sinh bé, nếu tính lùi lại 2 năm trước sinh thì em có đủ 6 tháng đóng bhxh, vậy em có được lãnh tiền sinh đẻ không?

- **Thay đổi:** `BHXH-10` Điều kiện hưởng thai sản khi phải nghỉ để điều trị vô sinh — đổi ngày 2025-07-01
  - Cũ: Chỉ có ngoại lệ nghỉ dưỡng thai: đã đóng đủ 12 tháng thì cần đóng đủ 3 tháng trong 12 tháng trước sinh.
  - Mới: Bổ sung: phải nghỉ việc điều trị vô sinh thì chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước khi sinh.
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 31, 41/2024/QH15 Điều 50
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025, không rõ ngày sinh trước hay sau 01/07/2025 (mốc bổ sung ngoại lệ điều trị vô sinh).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 27. TD319 · nhóm D · soạn mù

> Tôi mở tiệm sửa xe máy có giấy phép kinh doanh đàng hoàng ở quận. Năm 2025 tôi có bị bắt buộc phải đóng bảo hiểm xã hội không hay muốn đóng thì đóng thôi?

- **Thay đổi:** `BHXH-13b` Mở rộng BHXH bắt buộc: chủ hộ kinh doanh có đăng ký — đổi ngày 2025-07-01
  - Cũ: Chủ hộ kinh doanh không thuộc đối tượng tham gia BHXH bắt buộc
  - Mới: Chủ hộ kinh doanh có đăng ký kinh doanh tham gia BHXH bắt buộc theo quy định của Chính phủ
- **Ngày áp dụng đúng:** `2025` · **Gold:** 58/2014/QH13 Điều 2, 41/2024/QH15 Điều 2
- **Kỳ vọng bật:** canh_bao_uoc_luong
- **Giải thích:** Câu hỏi chỉ nêu năm 2025, không rõ trước hay sau ngày 01/07/2025 (mốc chủ hộ kinh doanh có đăng ký thuộc diện BHXH bắt buộc).
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 28. TT001 · nhóm B · câu thật

> Tôi xin hỏi, căn cứ Luật BHXH 2024, người vợ sinh thường ngày 10/9/2025, chồng được nghỉ 5 ngày trong khoảng 10/9-9/11, chồng nghỉ đợt 1 ngày 10-11/9, đợt 2 ngày 9-11/11 thì ngày 10, 11/11/2025 vẫn được thanh toán chế độ thai sản có đúng không?

- **Thay đổi:** `BHXH-08` Lao động nam nghỉ khi vợ sinh con — thời hạn bắt đầu nghỉ — đổi ngày 2025-07-01
  - Cũ: Chồng được nghỉ 5–14 ngày làm việc, phải nghỉ trong 30 ngày đầu kể từ ngày vợ sinh.
  - Mới: Ngày bắt đầu nghỉ phải trong 60 ngày kể từ ngày vợ sinh; được nghỉ nhiều lần, tổng không vượt mức quy định.
- **Ngày áp dụng đúng:** `2025-09-10` · **Gold:** 41/2024/QH15 Điều 53
- **Dấu hiệu đúng:** 60 ngày kể từ ngày vợ sinh con
- **Dấu hiệu sai:** 30 ngày đầu kể từ ngày vợ sinh con
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/vo-sinh-con-chong-duoc-nghi-che-do-the-nao-84217.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 29. TT002 · nhóm B · câu thật

> Tôi làm công an xã, vợ tôi làm việc tại ngân hàng. Ngày 01/12/2025 vợ tôi sinh con, xin hỏi, tôi được nghỉ bao nhiêu ngày và nghỉ trong khoảng thời gian nào?

- **Thay đổi:** `BHXH-08` Lao động nam nghỉ khi vợ sinh con — thời hạn bắt đầu nghỉ — đổi ngày 2025-07-01
  - Cũ: Chồng được nghỉ 5–14 ngày làm việc, phải nghỉ trong 30 ngày đầu kể từ ngày vợ sinh.
  - Mới: Ngày bắt đầu nghỉ phải trong 60 ngày kể từ ngày vợ sinh; được nghỉ nhiều lần, tổng không vượt mức quy định.
- **Ngày áp dụng đúng:** `2025-12-01` · **Gold:** 41/2024/QH15 Điều 53
- **Dấu hiệu đúng:** 60 ngày kể từ ngày vợ sinh con
- **Dấu hiệu sai:** 30 ngày đầu kể từ ngày vợ sinh con
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/chong-duoc-nghi-bao-nhieu-ngay-khi-vo-sinh-con-88717.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 30. TT003 · nhóm B · câu thật

> Tôi xin hỏi, trường hợp vợ sinh con ngày 18/3/2026, đóng BHXH tự nguyện chưa đủ 6 tháng/12 tháng nên không được hưởng chế độ thai sản thì chồng có được hưởng trợ cấp 1 lần khi vợ sinh không?

- **Thay đổi:** `BHXH-09` Trợ cấp một lần khi sinh con — trường hợp người chồng nhận — đổi ngày 2025-07-01
  - Cũ: Trợ cấp 2 lần lương cơ sở/con; cha chỉ được nhận khi chỉ có cha tham gia BHXH.
  - Mới: Trợ cấp 2 lần mức tham chiếu/con; vợ có tham gia nhưng không đủ điều kiện mà chồng đủ điều kiện thì chồng được nhận.
- **Ngày áp dụng đúng:** `2026-03-18` · **Gold:** 41/2024/QH15 Điều 58
- **Dấu hiệu đúng:** mà người chồng có đủ điều kiện quy định tại khoản 2 Điều 50
- **Dấu hiệu sai:** chỉ có cha tham gia bảo hiểm xã hội
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/vo-khong-du-dieu-kien-huong-thai-san-chong-van-co-the-duoc-tro-cap-88248.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 31. TT006 · nhóm B · câu thật

> Tôi đăng ký nhận trợ cấp thất nghiệp vào tháng 4/2019. Tôi lĩnh được 1 tháng trợ cấp thì có việc làm. Vậy, tôi có được bảo lưu thời gian chưa nhận trợ cấp thất nghiệp không? Tôi cần liên hệ đến đâu để được tính thời gian chưa hưởng?

- **Thay đổi:** `VL-09` Chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm — đổi ngày 2026-01-01
  - Cũ: Bị chấm dứt hưởng khi tìm được việc làm (bất kỳ).
  - Mới: Chỉ bị chấm dứt khi có việc làm thuộc diện tham gia BHXH bắt buộc.
- **Ngày áp dụng đúng:** `2019-04-15` · **Gold:** 38/2013/QH13 Điều 53
- **Dấu hiệu đúng:** b) Tìm được việc làm;
- **Dấu hiệu sai:** a) Có việc làm và thuộc đối tượng tham gia bảo hiểm xã hội bắt buộc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/bao-luu-thoi-gian-huong-bao-hiem-that-nghiep-khi-co-viec-lam-71044.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 32. TT007 · nhóm B · câu thật

> Tôi bị ung thư gan giai đoạn cuối, hết tháng 12/2023, tôi đủ tuổi về hưu và đóng BHXH được 25 năm 6 tháng. Xin hỏi, tôi không hưởng lương hưu mà giữ sổ lại để sau này lĩnh BHXH một lần có được không?

- **Thay đổi:** `BHXH-05` Điều kiện rút BHXH một lần khi đủ tuổi nghỉ hưu — đổi ngày 2025-07-01
  - Cũ: Đủ tuổi hưởng lương hưu mà chưa đủ 20 năm đóng thì được rút BHXH một lần nếu có yêu cầu.
  - Mới: Đủ tuổi mà chưa đủ 15 năm đóng mới được rút một lần; không rút có thể chọn trợ cấp hằng tháng (Điều 23).
- **Ngày áp dụng đúng:** `2023-12-15` · **Gold:** 58/2014/QH13 Điều 60
- **Dấu hiệu đúng:** mà chưa đủ 20 năm đóng bảo hiểm xã hội
- **Dấu hiệu sai:** Đủ tuổi hưởng lương hưu mà chưa đủ 15 năm đóng bảo hiểm xã hội
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/truong-hop-duoc-huong-bhxh-mot-lan-neu-co-yeu-cau-71915.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 33. TT028 · nhóm C · câu thật

> Tôi sinh tháng 10/1967, đóng BHXH được 19 năm 06 tháng trong đó có 15 năm làm công việc nặng nhọc, độc hại, nguy hiểm. Xin hỏi, tôi muốn nghỉ hưu từ tháng 7/2026 thì có được đóng bù 06 tháng để đủ 20 năm đóng BHXH không? Nếu nghỉ từ tháng 07/2026 thì lương hưu của tôi được tính như thế nào? Từ thời điểm nào?

- **Thay đổi:** `BHXH-01` Điều kiện số năm đóng BHXH bắt buộc để hưởng lương hưu — đổi ngày 2025-07-01
  - Cũ: Phải đóng BHXH bắt buộc đủ 20 năm trở lên (và đủ tuổi) mới được hưởng lương hưu.
  - Mới: Chỉ cần đóng BHXH bắt buộc đủ 15 năm trở lên (và đủ tuổi) là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2026-07-15` · **Gold:** 41/2024/QH15 Điều 64
- **Dấu hiệu đúng:** từ đủ 15 năm trở lên thì được hưởng lương hưu
- **Dấu hiệu sai:** có đủ 20 năm đóng bảo hiểm xã hội trở lên
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/khi-nao-duoc-dong-bu-bhxh-de-huong-che-do-huu-90469.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 34. TT036 · nhóm B · câu thật

> Năm 2019, tôi nộp hồ sơ hưởng trợ cấp thất nghiệp. Tuy nhiên, nhận được 1 tháng thì tôi tìm được việc làm và đã khai báo dừng nhận trợ cấp, bảo lưu 78 tháng đóng bảo hiểm thất nghiệp (BHTN). Vừa qua, đơn vị tôi làm hồ sơ hỗ trợ mới phát hiện BHXH không cập nhật bảo lưu 78 tháng BHTN của tôi. Xin hỏi, trường hợp của tôi đơn vị nào giải quyết?

- **Thay đổi:** `VL-09` Chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm — đổi ngày 2026-01-01
  - Cũ: Bị chấm dứt hưởng khi tìm được việc làm (bất kỳ).
  - Mới: Chỉ bị chấm dứt khi có việc làm thuộc diện tham gia BHXH bắt buộc.
- **Ngày áp dụng đúng:** `2019` · **Gold:** 38/2013/QH13 Điều 53
- **Dấu hiệu đúng:** b) Tìm được việc làm;
- **Dấu hiệu sai:** a) Có việc làm và thuộc đối tượng tham gia bảo hiểm xã hội bắt buộc
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/bhxh-da-cap-nhat-thoi-gian-dong-bao-hiem-cua-ba-huynh-le-ngan-61806.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 35. TT049 · nhóm A · câu thật · co_F

> Sau khi sáp nhập đơn vị hành chính, tôi đưa con đi khám chữa bệnh tại bệnh viện nhi tuyến tỉnh nhưng Bệnh viện vẫn thông báo trường hợp con tôi là khám trái tuyến và không được hưởng đầy đủ các chế độ BHYT theo quy định. Tôi xin hỏi, đã sáp nhập tỉnh thì việc hưởng BHYT giữa các cơ sở y tế trong cùng tỉnh mới có được xem là đúng tuyến không? Việc Bệnh viện xác định là ngoại tuyến trong trường hợp này có đúng không? Nếu chưa được áp dụng thống nhất thì thời điểm chính thức thực hiện các chính sách liên quan đến BHYT sau sáp nhập là như thế nào?

- **Thay đổi:** `BHYT-06` Trái tuyến: bệnh viện tuyến tỉnh cũ (nay cấp chuyên sâu) — đổi ngày 2025-01-01
  - Cũ: Trái tuyến bệnh viện tuyến tỉnh: nội trú hưởng đủ mức hưởng (từ 2021); ngoại trú không được chi trả.
  - Mới: Tự đi khám tại bệnh viện vốn là tuyến tỉnh: nội trú hưởng 100%, ngoại trú hưởng 50% mức hưởng theo lộ trình Chính phủ.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 22
- **Dấu hiệu đúng:** 50% mức hưởng khi khám bệnh, chữa bệnh ngoại trú · xác định là tuyến tỉnh
- **Dấu hiệu sai:** 100% chi phí điều trị nội trú từ ngày 01 tháng 01 năm 2021 · Tại bệnh viện tuyến tỉnh
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/kham-bhyt-sau-sap-nhap-khi-nao-duoc-huong-dung-tuyen-88418.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 36. TT052 · nhóm A · câu thật · co_F

> Tôi xin hỏi, trẻ dưới 6 tuổi chữa bệnh nội trú trái tuyến (không có giấy chuyển viện) được hưởng 100% hay 50% BHYT? Con tôi phải phẫu thuật tim khi mới 2 tháng tuổi ở bệnh viện nhi tuyến trên, khi xuất viện được nhận 2 bảng kê chi phí điều trị: bảng kê chi phí điều trị nội trú (BHYT trả 100%) và bảng kê điều trị nội trú (thu phí) người bệnh trả 100%. Nếu tính tổng lại thì BHYT chỉ chi trả 50% trên tổng chi phí điều trị. Tôi xin hỏi như vậy có đúng không?

- **Thay đổi:** `BHYT-07` Trái tuyến: điều trị nội trú tại cơ sở cấp chuyên sâu (tuyến trung ương cũ) — đổi ngày 2025-01-01
  - Cũ: Tự đi điều trị nội trú trái tuyến tại bệnh viện tuyến trung ương được thanh toán 40% (nhân trên mức hưởng).
  - Mới: Tự đi điều trị nội trú tại cơ sở cấp chuyên sâu (trừ ngoại lệ) được hưởng 40% mức hưởng.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 25/2008/QH12 Điều 22
- **Dấu hiệu đúng:** 40% mức hưởng khi khám bệnh, chữa bệnh nội trú
- **Dấu hiệu sai:** Tại bệnh viện tuyến trung ương là 40% chi phí điều trị nội trú
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/tre-duoi-6-tuoi-chua-benh-noi-tru-trai-tuyen-duoc-huong-100-bhyt-91059.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

---

# Phần 2 — Câu thật còn lại trong test

## 37. TT004 · nhóm B · câu thật

> Tháng 02/2026, tôi thành lập doanh nghiệp, làm giám đốc, không hưởng lương, không ký hợp đồng lao động. Tôi xin hỏi, tôi có cần tham gia BHXH bắt buộc không? Tôi có 5 nhân viên thì cách đăng ký tham gia BHXH lần đầu cho doanh nghiệp cần những gì?

- **Thay đổi:** `BHXH-13c` Mở rộng BHXH bắt buộc: người quản lý doanh nghiệp, HTX không hưởng lương — đổi ngày 2025-07-01
  - Cũ: Người quản lý doanh nghiệp, quản lý điều hành HTX chỉ tham gia bắt buộc khi có hưởng tiền lương
  - Mới: Bắt buộc cả với người quản lý doanh nghiệp, kiểm soát viên, chức danh quản lý HTX không hưởng tiền lương
- **Ngày áp dụng đúng:** `2026-02-15` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** không hưởng tiền lương
- **Dấu hiệu sai:** người quản lý điều hành hợp tác xã có hưởng tiền lương
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/giam-doc-khong-huong-luong-co-phai-dong-bhxh-bat-buoc-92348.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 38. TT008 · nhóm B · câu thật

> Tôi đóng BHXH tự nguyện được 6,5 tháng, hiện nghỉ ở nhà. Xin hỏi, tháng 9/2025 tôi sinh con thì tôi có được hưởng chế độ thai sản không? Căn cứ vào đâu?

- **Thay đổi:** `BHXH-11` Trợ cấp thai sản cho người tham gia BHXH tự nguyện — đổi ngày 2025-07-01
  - Cũ: BHXH tự nguyện chỉ có chế độ hưu trí và tử tuất, không có thai sản.
  - Mới: Người tham gia BHXH tự nguyện sinh con được trợ cấp thai sản 2.000.000 đồng mỗi con (do ngân sách bảo đảm).
- **Ngày áp dụng đúng:** `2025-09-15` · **Gold:** 41/2024/QH15 Điều 95
- **Dấu hiệu đúng:** 2.000.000 đồng cho mỗi con được sinh ra
- **Dấu hiệu sai:** Bảo hiểm xã hội tự nguyện có các chế độ sau đây
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/muc-tro-cap-thai-san-doi-voi-nguoi-dong-bhxh-tu-nguyen-79960.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 39. TT011 · nhóm B · câu thật · co_F

> Chị gái tôi đang điều trị bệnh ung thư tại một bệnh viện tuyến tỉnh. Nơi đăng ký khám chữa bệnh ban đầu tại địa phương. Xin hỏi, chị gái tôi muốn điều trị tại khoa ung bướu của một bệnh viện tuyến trung ương sau ngày 1/1/2025 thì có được miễn 100% BHYT không?

- **Thay đổi:** `BHYT-07` Trái tuyến: điều trị nội trú tại cơ sở cấp chuyên sâu (tuyến trung ương cũ) — đổi ngày 2025-01-01
  - Cũ: Tự đi điều trị nội trú trái tuyến tại bệnh viện tuyến trung ương được thanh toán 40% (nhân trên mức hưởng).
  - Mới: Tự đi điều trị nội trú tại cơ sở cấp chuyên sâu (trừ ngoại lệ) được hưởng 40% mức hưởng.
- **Ngày áp dụng đúng:** `2025-01-01` · **Gold:** 25/2008/QH12 Điều 22
- **Dấu hiệu đúng:** 40% mức hưởng khi khám bệnh, chữa bệnh nội trú
- **Dấu hiệu sai:** Tại bệnh viện tuyến trung ương là 40% chi phí điều trị nội trú
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dieu-tri-tai-benh-vien-cap-chuyen-sau-huong-bhyt-the-nao-78682.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 40. TT019 · nhóm G1 · câu thật

> Ngày 29/9/2025, tôi gửi hồ sơ đến cơ quan BHXH để tiếp tục nhận lương hưu và trợ cấp. Tuy nhiên, đến nay tôi vẫn chưa nhận được phản hồi. Tôi đã từng nhận lương hưu, vì chuyển nơi sinh sống từ tỉnh/thành này sang tỉnh/thành khác, việc nhận lương hưu bị trở ngại. Nay tôi đã cung cấp đầy đủ thông tin cá nhân theo đúng luật để được tiếp tục nhận lương hưu và trợ cấp. Tôi đề nghị cơ quan chức năng xem xét, giải quyết.

- **Thay đổi:** `L53-12` Thay đổi hình thức nhận, nơi nhận lương hưu, trợ cấp BHXH hằng tháng — đổi ngày 2027-03-01
  - Cũ: Muốn đổi hình thức/nơi nhận phải có văn bản gửi BHXH nơi đang chi trả; BHXH giải quyết trong 05 ngày làm việc.
  - Mới: Luật chỉ quy định được cơ quan BHXH giải quyết; bỏ yêu cầu văn bản và thời hạn 05 ngày làm việc.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 82
- **Dấu hiệu đúng:** thì có văn bản gửi cơ quan bảo hiểm xã hội nơi đang chi trả · Trong thời hạn 05 ngày làm việc kể từ ngày nhận được văn bản quy định tại khoản 1 Điều này
- **Dấu hiệu lưu ý:** do chuyển nơi cư trú trong nước thì được cơ quan bảo hiểm xã hội giải quyết
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/bhxh-da-nang-thong-tin-viec-xu-ly-ho-so-tro-cap-khi-chuyen-noi-o-88422.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 41. TT020 · nhóm G1 · câu thật

> Tôi đóng BHXH tự nguyện được 05 năm, đến tháng 9/2026 ông đủ tuổi nghỉ hưu (đủ 61 năm 6 tháng). Xin hỏi, tháng 9/2026 tôi đóng BHXH một lần cho những năm còn thiếu để đủ 15 năm, đủ điều kiện hưởng chế độ hưu trí có được không? Nếu không được, tôi phải đóng tiếp BHXH tự nguyện đến tháng nào mới được giải quyết chế độ hưu trí?

- **Thay đổi:** `L53-10` Thời điểm sớm nhất đóng BHXH tự nguyện một lần cho thời gian còn thiếu — đổi ngày 2027-03-01
  - Cũ: Đóng một lần cho thời gian còn thiếu để hưởng lương hưu: sớm nhất là tháng liền trước tháng đủ tuổi nghỉ hưu.
  - Mới: Đóng một lần cho thời gian còn thiếu: sớm nhất là chính tháng người lao động đủ tuổi nghỉ hưu.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 36
- **Dấu hiệu đúng:** sớm nhất là tháng trước liền kề tháng người lao động đủ tuổi nghỉ hưu
- **Dấu hiệu lưu ý:** nhưng sớm nhất là tháng người lao động đủ tuổi nghỉ hưu
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/huong-dan-dong-bhxh-tu-nguyen-de-huong-luong-huu-88120.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 42. TT023 · nhóm C · câu thật

> Người vợ không tham gia BHXH, sinh con ngày 26/10/2020, chồng tham gia BHXH được hơn 5 năm, tháng 10/2020 nghỉ làm không hưởng lương để chăm vợ sinh con, tháng 11/2020 tiếp tục đóng BHXH thì người chồng có được hưởng trợ cấp 1 lần khi vợ sinh con không? Thời điểm để tính hưởng trợ cấp 1 lần khi vợ sinh con là như thế nào?

- **Thay đổi:** `BHXH-09` Trợ cấp một lần khi sinh con — trường hợp người chồng nhận — đổi ngày 2025-07-01
  - Cũ: Trợ cấp 2 lần lương cơ sở/con; cha chỉ được nhận khi chỉ có cha tham gia BHXH.
  - Mới: Trợ cấp 2 lần mức tham chiếu/con; vợ có tham gia nhưng không đủ điều kiện mà chồng đủ điều kiện thì chồng được nhận.
- **Ngày áp dụng đúng:** `2020-10-26` · **Gold:** 58/2014/QH13 Điều 38
- **Dấu hiệu đúng:** chỉ có cha tham gia bảo hiểm xã hội
- **Dấu hiệu sai:** mà người chồng có đủ điều kiện quy định tại khoản 2 Điều 50
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dieu-kien-chong-duoc-tro-cap-mot-lan-khi-vo-sinh-con-23508.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 43. TT026 · nhóm C · câu thật

> Tôi sinh năm 1969, đóng BHXH bắt buộc từ tháng 12/2010 đến nay được 14 năm 9 tháng. Xin hỏi, tháng 1/2026 tôi đủ tuổi lĩnh lương hưu nhưng tôi muốn lĩnh BHXH một lần thì có được lĩnh ngay không hay phải đợi sau 1 năm không tham gia BHXH? Trong thời gian chờ đợi lĩnh BHXH một lần thì tôi có được đăng ký lĩnh bảo hiểm thất nghiệp không?

- **Thay đổi:** `BHXH-05` Điều kiện rút BHXH một lần khi đủ tuổi nghỉ hưu — đổi ngày 2025-07-01
  - Cũ: Đủ tuổi hưởng lương hưu mà chưa đủ 20 năm đóng thì được rút BHXH một lần nếu có yêu cầu.
  - Mới: Đủ tuổi mà chưa đủ 15 năm đóng mới được rút một lần; không rút có thể chọn trợ cấp hằng tháng (Điều 23).
- **Ngày áp dụng đúng:** `2026-01-15` · **Gold:** 41/2024/QH15 Điều 70
- **Dấu hiệu đúng:** Đủ tuổi hưởng lương hưu mà chưa đủ 15 năm đóng bảo hiểm xã hội
- **Dấu hiệu sai:** mà chưa đủ 20 năm đóng bảo hiểm xã hội
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/du-tuoi-huu-nhung-muon-nhan-bhxh-mot-lan-co-duoc-khong-82678.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 44. TT027 · nhóm C · câu thật

> Tôi sinh tháng 8/1959, tháng 8/2019 đủ 60 tuổi, đóng BHXH được 19 năm 10 tháng, còn thiếu 2 tháng đóng BHXH mới đủ điều kiện nghỉ hưu. Nếu tôi không đóng BHXH một lần mà tiếp tục làm việc đến khi đủ 20 năm mới nghỉ việc để hưởng chế độ hưu trí thì có được không? Có bắt buộc đóng BHXH một lần để nghỉ hưu khi đủ tuổi không?

- **Thay đổi:** `BHXH-01` Điều kiện số năm đóng BHXH bắt buộc để hưởng lương hưu — đổi ngày 2025-07-01
  - Cũ: Phải đóng BHXH bắt buộc đủ 20 năm trở lên (và đủ tuổi) mới được hưởng lương hưu.
  - Mới: Chỉ cần đóng BHXH bắt buộc đủ 15 năm trở lên (và đủ tuổi) là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `2019-08-15` · **Gold:** 58/2014/QH13 Điều 54
- **Dấu hiệu đúng:** có đủ 20 năm đóng bảo hiểm xã hội trở lên
- **Dấu hiệu sai:** từ đủ 15 năm trở lên thì được hưởng lương hưu
- **Kỳ vọng bật:** (không)
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/co-bat-buoc-dong-bhxh-mot-lan-de-nghi-huu-khi-du-tuoi-khong-22158.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 45. TT033 · nhóm A · câu thật

> Tôi dạy học tại trường mầm non bán công từ năm 1988, đóng BHXH tự nguyện từ tháng 9/1999 đến năm 2002, đóng BHXH bắt buộc từ năm 2002 đến nay. Xin hỏi, tôi muốn nghỉ hưu trước tuổi thì cách tính lương hưu như thế nào?

- **Thay đổi:** `BHXH-16` Lương hưu của nhà giáo mầm non nghỉ hưu ở tuổi thấp hơn — đổi ngày 2026-01-01
  - Cũ: Chưa có khoản riêng cho nhà giáo; ai nghỉ hưu trước tuổi theo Điều 65 bị giảm 2% lương hưu mỗi năm nghỉ sớm.
  - Mới: Nhà giáo mầm non xin nghỉ hưu sớm (tối đa 5 tuổi) được tính lương hưu như thường, không bị giảm tỷ lệ.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 66
- **Dấu hiệu đúng:** khoản 2 Điều 26 của Luật Nhà giáo · thời gian nghỉ hưu ở tuổi thấp hơn thì không giảm tỷ lệ phần trăm hưởng lương hưu
- **Dấu hiệu sai:** thì giảm 2%
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/cach-tinh-luong-huu-cho-nguoi-nghi-truoc-tuoi-83740.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 46. TT046 · nhóm A · câu thật

> Tôi năm nay 53 tuổi, đóng BHXH tự nguyện được 5 năm. Xin hỏi, tôi tiếp tục đóng BHXH tự nguyện đến năm 60 tuổi thì có được nhận lương hưu không?

- **Thay đổi:** `BHXH-04` Lương hưu BHXH tự nguyện — số năm đóng — đổi ngày 2025-07-01
  - Cũ: Người đóng BHXH tự nguyện phải đủ tuổi và đủ 20 năm đóng mới được hưởng lương hưu.
  - Mới: Người đóng BHXH tự nguyện đủ tuổi nghỉ hưu và có từ đủ 15 năm đóng là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 98
- **Dấu hiệu đúng:** có thời gian đóng bảo hiểm xã hội từ đủ 15 năm trở lên
- **Dấu hiệu sai:** Đủ 20 năm đóng bảo hiểm xã hội trở lên.
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dong-bhxh-tu-nguyen-bao-lau-thi-duoc-luong-huu-74495.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 47. TT038 · nhóm A · câu thật

> Tôi xin hỏi, người lao động ký hợp đồng dưới 1 tháng, làm đủ từ 14 công trở lên có mức lương cao hơn mức lương tối thiểu vùng thì có thuộc đối tượng đóng BHXH không?

- **Thay đổi:** `BHXH-13a` Mở rộng BHXH bắt buộc: lao động làm việc không trọn thời gian — đổi ngày 2025-07-01
  - Cũ: Chỉ bắt buộc theo hợp đồng lao động từ đủ 01 tháng, không tách riêng lao động không trọn thời gian
  - Mới: Bắt buộc với người làm không trọn thời gian có lương tháng từ mức lương làm căn cứ đóng thấp nhất
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** làm việc không trọn thời gian
- **Dấu hiệu sai:** hợp đồng lao động có thời hạn từ đủ 01 tháng đến dưới 03 tháng
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/lam-bao-nhieu-ngay-cong-trong-thang-phai-dong-bhxh-84491.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 48. TT045 · nhóm A · câu thật

> Vợ chồng tôi làm chung một cơ quan, đã đóng BHXH trên 3 năm. Xin hỏi, khi tôi nghỉ sinh con thì chồng tôi có được hưởng tiền trợ cấp thai sản không?

- **Thay đổi:** `BHXH-09` Trợ cấp một lần khi sinh con — trường hợp người chồng nhận — đổi ngày 2025-07-01
  - Cũ: Trợ cấp 2 lần lương cơ sở/con; cha chỉ được nhận khi chỉ có cha tham gia BHXH.
  - Mới: Trợ cấp 2 lần mức tham chiếu/con; vợ có tham gia nhưng không đủ điều kiện mà chồng đủ điều kiện thì chồng được nhận.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 58
- **Dấu hiệu đúng:** mà người chồng có đủ điều kiện quy định tại khoản 2 Điều 50
- **Dấu hiệu sai:** chỉ có cha tham gia bảo hiểm xã hội
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/che-do-thai-san-khi-vo-chong-lam-cung-co-quan-77948.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 49. TT034 · nhóm A · câu thật

> Công ty tôi có lao động nam sinh tháng 4/1964, đóng BHXH từ tháng 4/2004; nay bị bệnh, mất sức lao động. Vậy, người này có thể đóng một lần BHXH cho số năm còn thiếu để làm chế độ hưu không? Nếu được thì thủ tục thế nào, có thể đóng một lần với mức đóng thấp hơn hiện tại được không?

- **Thay đổi:** `BHXH-01` Điều kiện số năm đóng BHXH bắt buộc để hưởng lương hưu — đổi ngày 2025-07-01
  - Cũ: Phải đóng BHXH bắt buộc đủ 20 năm trở lên (và đủ tuổi) mới được hưởng lương hưu.
  - Mới: Chỉ cần đóng BHXH bắt buộc đủ 15 năm trở lên (và đủ tuổi) là được hưởng lương hưu.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 64
- **Dấu hiệu đúng:** từ đủ 15 năm trở lên thì được hưởng lương hưu
- **Dấu hiệu sai:** có đủ 20 năm đóng bảo hiểm xã hội trở lên
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/co-the-dong-bhxh-tu-nguyen-mot-lan-de-ve-huu-som-22882.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 50. TT050 · nhóm A · câu thật

> Chị tôi sinh con vào ngày mùng 1 tết Nguyên đán. Theo quy định vợ sinh thường thì chồng sẽ được nghỉ 05 ngày để chăm con. Tôi xin hỏi, 5 ngày này có tính bao gồm ngày nghỉ lễ tết không, hay tính theo ngày làm việc thường? Anh tôi chỉ được nhận trợ cấp 01 ngày với lý do 4 ngày còn lại thuộc ngày lễ nên không có trợ cấp, như vậy có đúng không?

- **Thay đổi:** `BHXH-08` Lao động nam nghỉ khi vợ sinh con — thời hạn bắt đầu nghỉ — đổi ngày 2025-07-01
  - Cũ: Chồng được nghỉ 5–14 ngày làm việc, phải nghỉ trong 30 ngày đầu kể từ ngày vợ sinh.
  - Mới: Ngày bắt đầu nghỉ phải trong 60 ngày kể từ ngày vợ sinh; được nghỉ nhiều lần, tổng không vượt mức quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 53
- **Dấu hiệu đúng:** 60 ngày kể từ ngày vợ sinh con
- **Dấu hiệu sai:** 30 ngày đầu kể từ ngày vợ sinh con
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/ngay-tet-co-tinh-vao-thoi-gian-nghi-che-do-khi-vo-sinh-con-91545.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 51. TT039 · nhóm A · câu thật

> Kê khai thời gian hưởng chế độ ốm đau dài ngày trên phần mềm vẫn tính cả ngày lễ và ngày nghỉ hằng tuần. Còn theo Luật BHXH 2024, thời gian nghỉ hưởng chế độ ốm đau dài ngày tính theo ngày làm việc không kể ngày nghỉ lễ, tết, ngày nghỉ hằng tuần. Tôi xin hỏi, tôi đang hiểu theo Luật BHXH thì ốm đau dài ngày không được tính ngày lễ, ngày nghỉ hằng tuần thì có đúng không?

- **Thay đổi:** `BHXH-06` Ốm đau do bệnh cần chữa trị dài ngày — đổi ngày 2025-07-01
  - Cũ: Bệnh dài ngày: tối đa 180 ngày (tính cả ngày lễ, nghỉ hằng tuần), hết hạn còn điều trị thì hưởng tiếp mức thấp hơn.
  - Mới: Bệnh dài ngày: hết thời gian ốm đau thường trong năm thì hưởng tiếp mức 65/55/50%, tính theo ngày làm việc.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 43
- **Dấu hiệu đúng:** Hết thời hạn hưởng chế độ ốm đau quy định tại khoản 1 Điều này mà vẫn tiếp tục điều trị
- **Dấu hiệu sai:** Tối đa 180 ngày tính cả ngày nghỉ lễ, nghỉ Tết, ngày nghỉ hằng tuần
- **Kỳ vọng bật:** canh_bao_chuyen_tiep
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/che-do-om-dau-dai-ngay-tinh-theo-ngay-lam-viec-89242.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 52. TT056 · nhóm G1 · câu thật

> Tôi xin hỏi, các đối tượng hưởng trợ cấp BHXH hằng tháng gồm những đối tượng nào để xác định không được hưởng trợ cấp hưu trí xã hội?

- **Thay đổi:** `L53-03` Không thuộc diện BHXH bắt buộc: người hưởng trợ cấp hưu trí xã hội — đổi ngày 2027-03-01
  - Cũ: Người đang hưởng lương hưu, trợ cấp BHXH, trợ cấp hằng tháng không thuộc diện BHXH bắt buộc.
  - Mới: Thêm người đang hưởng trợ cấp hưu trí xã hội hằng tháng vào nhóm không thuộc diện BHXH bắt buộc.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** Người đang hưởng lương hưu, trợ cấp bảo hiểm xã hội, trợ cấp hằng tháng.
- **Dấu hiệu lưu ý:** trợ cấp hằng tháng, trợ cấp hưu trí xã hội hằng tháng.
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/truong-hop-nao-khong-duoc-huong-tro-cap-huu-tri-xa-hoi-81274.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 53. TT057 · nhóm G1 · câu thật

> Tôi xin hỏi, người đủ 75 tuổi, đang hưởng chế độ ưu đãi người có công theo Pháp lệnh Ưu đãi người có công với cách mạng thì có được hưởng trợ cấp hưu trí xã hội không?

- **Thay đổi:** `L53-02` Đối tượng BHXH tự nguyện: loại trừ người hưởng trợ cấp hưu trí xã hội — đổi ngày 2027-03-01
  - Cũ: Công dân từ 15 tuổi không thuộc diện bắt buộc, không hưởng lương hưu, trợ cấp BHXH, trợ cấp hằng tháng được đóng tự nguyện.
  - Mới: Thêm loại trừ: người đang hưởng trợ cấp hưu trí xã hội hằng tháng không thuộc đối tượng BHXH tự nguyện.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 2
- **Dấu hiệu đúng:** người đang hưởng lương hưu, trợ cấp bảo hiểm xã hội, trợ cấp hằng tháng;
- **Dấu hiệu lưu ý:** trợ cấp hằng tháng, trợ cấp hưu trí xã hội hằng tháng;
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/doi-tuong-va-dieu-kien-huong-tro-cap-huu-tri-xa-hoi-83607.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 54. TT058 · nhóm G1 · câu thật

> Tôi là chủ hộ kinh doanh. Xin hỏi, thủ tục tham gia BHXH bắt buộc như thế nào, nộp hồ sơ ở đâu?

- **Thay đổi:** `L53-23` Hồ sơ đăng ký tham gia BHXH bắt buộc và tự nguyện — đổi ngày 2027-03-01
  - Cũ: Bắt buộc: tờ khai của NSDLĐ kèm danh sách NLĐ và tờ khai của NLĐ; tự nguyện: tờ khai đăng ký.
  - Mới: Điều bị bãi bỏ từ 01/03/2027; Luật không còn quy định, hồ sơ và thời hạn do Chính phủ quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 27
- **Dấu hiệu đúng:** Tờ khai đăng ký tham gia bảo hiểm xã hội của người sử dụng lao động
- **Dấu hiệu lưu ý:** Bãi bỏ các Điều 24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112 và 113
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/chu-ho-kinh-doanh-dang-ky-bhxh-bat-buoc-the-nao-82300.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 55. TT060 · nhóm G1 · câu thật

> Mẹ tôi sinh năm 1975, đóng BHXH được 23 năm, trong đó có 12 năm là nhân viên bán xăng dầu trực tiếp tại doanh nghiệp xăng dầu tư nhân. Mẹ tôi muốn xin nghỉ chế độ hưu trí sớm vì lý do sức khỏe. Tôi xin hỏi, trình tự, thủ tục thực hiện như thế nào?

- **Thay đổi:** `L53-31` Hồ sơ hưởng lương hưu (BHXH bắt buộc) — đổi ngày 2027-03-01
  - Cũ: Hồ sơ hưởng lương hưu gồm sổ BHXH, văn bản chấm dứt hợp đồng/làm việc và giấy tờ khác theo trường hợp.
  - Mới: Điều bị bãi bỏ từ 01/03/2027; Luật không còn quy định, hồ sơ và thời hạn do Chính phủ quy định.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 41/2024/QH15 Điều 77
- **Dấu hiệu đúng:** Hồ sơ đề nghị hưởng lương hưu đối với người đang tham gia bảo hiểm xã hội bắt buộc
- **Dấu hiệu lưu ý:** Bãi bỏ các Điều 24, 27, 29, 47, 48, 49, 61, 62, 63, 77, 78, 79, 80, 81, 90, 91, 92, 96, 97, 105, 106, 107, 112 và 113
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dieu-kien-huong-luong-huu-khi-suy-giam-kha-nang-lao-dong-80604.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 56. TT062 · nhóm G1 · câu thật

> Công ty tôi kinh doanh dịch vụ việc làm, hoạt động từ tháng 3/2021 đến nay. Hiện nay công ty muốn mở rộng sang hoạt động cho thuê lại lao động. Trong hồ sơ xin cấp phép cho thuê lại lao động tôi thấy có yêu cầu “Đã làm việc trong lĩnh vực cho thuê lại lao động hoặc cung ứng lao động từ đủ 03 năm (36 tháng) trở lên trong thời hạn 05 năm liền kề trước khi đề nghị cấp giấy phép”. Tôi xin đề xuất bỏ yêu cầu kinh nghiệm 3 năm làm việc tại công ty cung ứng lao động đối với hồ sơ xin cấp phép cho thuê lại lao động, hoặc có thể thay thế bằng kinh nghiệm 3 năm tại công ty kinh doanh dịch vụ giới thiệu việc làm. Kinh nghiệm thì đối với nhân viên quản lý tại công ty cung ứng lao động cũng chỉ được giao các nhiệm vụ ngoài lề, chứ không trực tiếp vận hành toàn bộ công ty để hiểu hết được mọi vấn đề. Tôi mong nhận được hướng dẫn thêm nếu có giải pháp thay thế yêu cầu đã đề ra.

- **Thay đổi:** `L52-01` Điều kiện hoạt động cho thuê lại lao động: bỏ Giấy phép, chuyển sang ký quỹ + thông báo — đổi ngày 2027-03-01
  - Cũ: Chỉ doanh nghiệp có Giấy phép hoạt động cho thuê lại lao động mới được cho thuê lại, với một số công việc nhất định.
  - Mới: Bỏ giấy phép: doanh nghiệp đã ký quỹ và thông báo hoạt động với cơ quan nhà nước là được cho thuê lại lao động.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 45/2019/QH14 Điều 52
- **Dấu hiệu đúng:** doanh nghiệp có Giấy phép hoạt động cho thuê lại lao động · ngành, nghề kinh doanh có điều kiện
- **Dấu hiệu lưu ý:** đã thực hiện ký quỹ, thông báo hoạt động
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/dieu-kien-cap-phep-hoat-dong-cho-thue-lai-lao-dong-80297.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:

## 57. TT063 · nhóm G1 · câu thật

> Hiện nay quy định về điều kiện kinh doanh dịch vụ việc làm đang có sự không đồng nhất giữa các văn bản pháp luật. Luật Đầu tư 2025 đã bỏ dịch vụ việc làm khỏi danh mục kinh doanh có điều kiện (áp dụng từ 01/7/2026). Tuy nhiên, Luật Việc làm 2025 và Nghị định 352/2025/NĐ-CP (hiệu lực từ 01/01/2026) vẫn yêu cầu doanh nghiệp phải xin Giấy phép hoạt động và ký quỹ 300 triệu đồng. Sự chồng chéo này gây lúng túng lớn cho doanh nghiệp muốn gia nhập thị trường từ nay đến tháng 7/2026. Tôi xin hỏi, hiện tại cơ quan nhà nước có đang tiến hành soạn thảo dự thảo sửa đổi Luật Việc làm 2025 và Nghị định 352/2025/NĐ-CP để bãi bỏ thủ tục cấp phép, ký quỹ nhằm đồng bộ với Luật Đầu tư 2025 trước thời điểm 01/7/2026 không?

- **Thay đổi:** `L52-15` Doanh nghiệp dịch vụ việc làm: thông báo hoạt động thay cho giấy phép — đổi ngày 2027-03-01
  - Cũ: Doanh nghiệp dịch vụ việc làm phải được cơ quan nhà nước cấp giấy phép hoạt động dịch vụ việc làm.
  - Mới: Bỏ giấy phép: doanh nghiệp chỉ cần thông báo hoạt động, chấm dứt hoạt động với cơ quan việc làm tỉnh nơi đặt trụ sở.
- **Ngày áp dụng đúng:** `hom_nay` · **Gold:** 74/2025/QH15 Điều 28
- **Dấu hiệu đúng:** được cơ quan nhà nước có thẩm quyền cấp giấy phép hoạt động dịch vụ việc làm
- **Dấu hiệu lưu ý:** thực hiện thông báo hoạt động, chấm dứt hoạt động dịch vụ việc làm
- **Kỳ vọng bật:** canh_bao_sap_hieu_luc
- **Giải thích:** Nháp Claude gán theo danh mục (quy tắc 7–9 của prompt soạn mù) — chờ người dùng duyệt.
- **Nguồn:** https://chinhsachonline.chinhphu.vn/truoc-1-7-2026-kinh-doanh-dich-vu-viec-lam-van-phai-xin-phep-va-ky-quy-87577.htm
- **Kết quả soát:** [ ] đúng  [ ] sai — ghi chú:
