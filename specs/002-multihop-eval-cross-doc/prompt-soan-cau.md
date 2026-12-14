# Brief cho AI SO?N ?? ? b? c?u h?i multi-hop (BHXH / lu?t lao ??ng VN)

> B?n ch? **so?n c?u h?i**. M?t h? kh?c s? ch?y ??nh gi? (gi? trung l?p ? ng??i so?n ? ng??i ch?m).

## M?c ti?u
M?i c?u h?i l? c?u **t? nhi?n** ng??i lao ??ng c? th? h?i, m? **??p ?n ??ng n?m ? "?i?u B"** cho s?n.
?i?u B ???c "?i?u A" (? v?n b?n kh?c) d?n chi?u t?i ? tr? l?i ??ng c?n l?n theo m?i li?n h? gi?a c?c ?i?u.

## Quy t?c (b?t bu?c)
1. C?u h?i **ti?ng Vi?t**, t? nhi?n, c? th? ? KH?NG ch?p l?i ti?u ?? ?i?u.
2. ??p ?n ph?i **n?m trong n?i dung ?i?u B** cho s?n; **KH?NG b?a** chi ti?t ngo?i n?i dung cung c?p.
3. ???c d?a ng? c?nh ?i?u A ?? ??t c?u, nh?ng c?u h?i h??ng v? **th?ng tin ? B**.
4. ??ng nh?i m?y m?c t? kh?a ti?u ?? B; h?i theo nhu c?u th?c t?. (H? ch?m s? GI? c?c c?u kh?, n?n c?u c?ng t? nhi?n/c? th? c?ng t?t.)
5. M?i ?i?u B vi?t **1?2 c?u**.

## ??nh d?ng OUTPUT (ch? tr? JSON y khu?n n?y, kh?ng gi?i th?ch)
```json
[
  {"question":"...","gold_article_ids":["<m? ?i?u B>"],"loai":"multi_hop","ghi_chu":"A?B: <m?t d?ng v? sao>"}
]
```

## Nguy?n li?u ? c?c c?p A?B c? th?t (m? ?i?u = <v?n b?n>_dieu-<s?>)


### ?i?u B = `41-2024-qh15_dieu-2`  (???c 23 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Đối tượng tham gia bảo hiểm xã hội bắt buộc và bảo hiểm xã hội tự nguyện
1. Người lao động là công dân Việt Nam thuộc đối tượng tham gia bảo hiểm xã hội bắt buộc bao gồm:

a) Người làm việc theo hợp đ
**C?c ?i?u A d?n chi?u t?i B:**
- `84-2015-qh13_dieu-43`: Đối tượng áp dụng chế độ bảo hiểm tai nạn lao động, bệnh nghề nghiệp
1. Đối tượng áp dụng chế độ bảo hiểm tai nạn lao động, bệnh nghề nghiệp theo quy định tại Mục này là người lao động tham gia bảo hi
- `157-2025-nd-cp_dieu-2`: Đối tượng áp dụng
1. Người lao động quy định tại điểm d, điểm đ khoản 1 Điều 2 Luật Bảo hiểm xã hội.

2. Người lao động quy định tại điểm e khoản 1 Điều 2 Luật Bảo hiểm xã hội.

3. Người lao động quy
- `157-2025-nd-cp_dieu-6`: Tiền lương làm căn cứ đóng bảo hiểm xã hội của đối tượng quy định tại điểm đ, điểm e khoản 1 Điều 2 Luật Bảo hiểm xã hội
1. Tiền lương tháng làm căn cứ đóng bảo hiểm xã hội của người lao động quy định
- `157-2025-nd-cp_dieu-8`: Mức đóng, phương thức, thời hạn đóng bảo hiểm xã hội bắt buộc của người lao động, người sử dụng lao động trong Bộ Quốc phòng, Bộ Công an
Mức đóng, phương thức, thời hạn đóng bảo hiểm xã hội bắt buộc c

### ?i?u B = `41-2024-qh15_dieu-72`  (???c 12 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Mức bình quân tiền lương làm căn cứ đóng bảo hiểm xã hội để tính lương hưu, trợ cấp một lần
1. Người lao động thuộc đối tượng thực hiện chế độ tiền lương do Nhà nước quy định có toàn bộ thời gian đóng
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-11`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện
1. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đón
- `158-2025-nd-cp_dieu-35`: Tính thời gian công tác đối với người lao động đi hợp tác lao động trước ngày 01 tháng 01 năm 1995
1. Người lao động thuộc biên chế của các cơ quan nhà nước, tổ chức chính trị, tổ chức chính trị - xã
- `158-2025-nd-cp_dieu-23`: Thời gian hưởng trợ cấp hằng tháng
1. Thời gian hưởng trợ cấp hằng tháng được xác định căn cứ vào thời gian đóng, căn cứ đóng bảo hiểm xã hội của người lao động và được tính theo công thức sau:

Trong
- `158-2025-nd-cp_dieu-17`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thời gian đóng bảo hiểm xã hội bắt buộc
1. Người lao động vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thờ

### ?i?u B = `45-2019-qh14_dieu-169`  (???c 11 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Tuổi nghỉ hưu
1. Người lao động bảo đảm điều kiện về thời gian đóng bảo hiểm xã hội theo quy định của pháp luật về bảo hiểm xã hội được hưởng lương hưu khi đủ tuổi nghỉ hưu.

2. Tuổi nghỉ hưu của ngườ
**C?c ?i?u A d?n chi?u t?i B:**
- `41-2024-qh15_dieu-102`: Hưởng bảo hiểm xã hội một lần
1. Đối tượng quy định tại khoản 4 Điều 2 của Luật này mà có yêu cầu thì được hưởng bảo hiểm xã hội một lần nếu thuộc một trong các trường hợp sau đây:

a) Đủ tuổi nghỉ hư
- `41-2024-qh15_dieu-98`: Đối tượng và điều kiện hưởng lương hưu
Người tham gia bảo hiểm xã hội tự nguyện được hưởng lương hưu khi đủ tuổi nghỉ hưu theo quy định tại khoản 2 Điều 169 của Bộ luật Lao động và có thời gian đóng b
- `41-2024-qh15_dieu-86`: Các trường hợp hưởng trợ cấp tuất hằng tháng
1. Đối tượng quy định tại khoản 1 Điều 2 của Luật này khi chết hoặc bị Tòa án tuyên bố là đã chết thuộc một trong các trường hợp sau đây thì thân nhân quy
- `41-2024-qh15_dieu-64`: Đối tượng và điều kiện hưởng lương hưu
1. Đối tượng quy định tại các điểm a, b, c, g, h, i, k, l, m và n khoản 1 và khoản 2 Điều 2 của Luật này khi nghỉ việc có thời gian đóng bảo hiểm xã hội bắt buộc

### ?i?u B = `41-2024-qh15_dieu-33`  (???c 9 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Mức đóng, phương thức và thời hạn đóng bảo hiểm xã hội bắt buộc của người lao động
1. Mức đóng và phương thức đóng của đối tượng quy định tại các điểm a, b, c, d, i, k và l khoản 1 và khoản 2 Điều 2 c
**C?c ?i?u A d?n chi?u t?i B:**
- `158-2025-nd-cp_dieu-14`: Hưởng bảo hiểm xã hội một lần
Hưởng bảo hiểm xã hội một lần thực hiện theo quy định tại Điều 70 của Luật Bảo hiểm xã hội và được quy định chi tiết như sau:

1. Người lao động hưởng bảo hiểm xã hội một
- `158-2025-nd-cp_dieu-11`: Tạm dừng đóng bảo hiểm xã hội bắt buộc theo quy định tại khoản 2 và 3 Điều 37 của Luật Bảo hiểm xã hội
1. Cán bộ, công chức, viên chức đang tham gia bảo hiểm xã hội bắt buộc mà bị tạm giam, tạm đình c
- `158-2025-nd-cp_dieu-10`: Tạm dừng đóng vào quỹ hưu trí và tử tuất theo quy định tại khoản 1 và khoản 3 Điều 37 của Luật Bảo hiểm xã hội
1. Người sử dụng lao động được xem xét tạm dừng đóng vào quỹ hưu trí và tử tuất khi thuộc
- `158-2025-nd-cp_dieu-9`: Mức đóng, phương thức và thời hạn đóng bảo hiểm xã hội bắt buộc của người lao động, người sử dụng lao động
Mức đóng, phương thức và thời hạn đóng bảo hiểm xã hội bắt buộc của người lao động, người sử

### ?i?u B = `41-2024-qh15_dieu-64`  (???c 9 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Đối tượng và điều kiện hưởng lương hưu
1. Đối tượng quy định tại các điểm a, b, c, g, h, i, k, l, m và n khoản 1 và khoản 2 Điều 2 của Luật này khi nghỉ việc có thời gian đóng bảo hiểm xã hội bắt buộc
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-11`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện
1. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đón
- `158-2025-nd-cp_dieu-17`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thời gian đóng bảo hiểm xã hội bắt buộc
1. Người lao động vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thờ
- `158-2025-nd-cp_dieu-14`: Hưởng bảo hiểm xã hội một lần
Hưởng bảo hiểm xã hội một lần thực hiện theo quy định tại Điều 70 của Luật Bảo hiểm xã hội và được quy định chi tiết như sau:

1. Người lao động hưởng bảo hiểm xã hội một
- `158-2025-nd-cp_dieu-13`: Mức lương hưu hằng tháng
Mức lương hưu hằng tháng thực hiện theo quy định tại Điều 66 của Luật Bảo hiểm xã hội và được quy định chi tiết như sau:

1. Mức lương hưu hằng tháng của người lao động được t

### ?i?u B = `41-2024-qh15_dieu-34`  (???c 9 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Mức đóng, phương thức và thời hạn đóng bảo hiểm xã hội bắt buộc của người sử dụng lao động
1. Người sử dụng lao động hằng tháng đóng bảo hiểm xã hội bắt buộc tính trên tiền lương làm căn cứ đóng bảo h
**C?c ?i?u A d?n chi?u t?i B:**
- `88-2020-nd-cp_dieu-11`: Thời gian, tiền lương tháng làm căn cứ tính hưởng chế độ tai nạn lao động, bệnh nghề nghiệp
1. Thời gian làm căn cứ tính hưởng chế độ tai nạn lao động, bệnh nghề nghiệp là tổng thời gian đóng bảo hiểm
- `158-2025-nd-cp_dieu-14`: Hưởng bảo hiểm xã hội một lần
Hưởng bảo hiểm xã hội một lần thực hiện theo quy định tại Điều 70 của Luật Bảo hiểm xã hội và được quy định chi tiết như sau:

1. Người lao động hưởng bảo hiểm xã hội một
- `158-2025-nd-cp_dieu-11`: Tạm dừng đóng bảo hiểm xã hội bắt buộc theo quy định tại khoản 2 và 3 Điều 37 của Luật Bảo hiểm xã hội
1. Cán bộ, công chức, viên chức đang tham gia bảo hiểm xã hội bắt buộc mà bị tạm giam, tạm đình c
- `158-2025-nd-cp_dieu-10`: Tạm dừng đóng vào quỹ hưu trí và tử tuất theo quy định tại khoản 1 và khoản 3 Điều 37 của Luật Bảo hiểm xã hội
1. Người sử dụng lao động được xem xét tạm dừng đóng vào quỹ hưu trí và tử tuất khi thuộc

### ?i?u B = `41-2024-qh15_dieu-85`  (???c 7 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Trợ cấp mai táng
1. Người sau đây khi chết thì tổ chức, cá nhân lo mai táng được nhận một lần trợ cấp mai táng:

a) Đối tượng quy định tại khoản 1 và khoản 2 Điều 2 của Luật này có thời gian đóng bảo
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-12`: Chế độ tử tuất đối với người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện
1. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đón
- `158-2025-nd-cp_dieu-33`: Chế độ tử tuất đối với thân nhân người đang hưởng trợ cấp mất sức lao động, đang hưởng trợ cấp hằng tháng sau khi đã hết thời hạn hưởng trợ cấp mất sức lao động, đang hưởng trợ cấp hằng tháng đối với
- `158-2025-nd-cp_dieu-25`: Chế độ đối với thân nhân người đang hưởng trợ cấp hằng tháng chết trước khi hết thời hạn hưởng trợ cấp
1. Người lao động đang hưởng trợ cấp hằng tháng chết khi chưa hết thời hạn hưởng trợ cấp hằng thá
- `158-2025-nd-cp_dieu-21`: Chế độ tử tuất đối với người vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thời gian đóng bảo hiểm xã hội bắt buộc
1. Đối với người lao động vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừ

### ?i?u B = `41-2024-qh15_dieu-31`  (???c 6 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Căn cứ đóng bảo hiểm xã hội
1. Tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc được quy định như sau:

a) Người lao động thuộc đối tượng thực hiện chế độ tiền lương do Nhà nước quy định thì tiền l
**C?c ?i?u A d?n chi?u t?i B:**
- `88-2020-nd-cp_dieu-11`: Thời gian, tiền lương tháng làm căn cứ tính hưởng chế độ tai nạn lao động, bệnh nghề nghiệp
1. Thời gian làm căn cứ tính hưởng chế độ tai nạn lao động, bệnh nghề nghiệp là tổng thời gian đóng bảo hiểm
- `159-2025-nd-cp_dieu-5`: Hỗ trợ tiền đóng bảo hiểm xã hội cho người tham gia bảo hiểm xã hội tự nguyện
1. Mức hỗ trợ và đối tượng hỗ trợ

Người tham gia bảo hiểm xã hội tự nguyện được Nhà nước hỗ trợ tiền đóng theo tỷ lệ phần
- `159-2025-nd-cp_dieu-4`: Thay đổi phương thức đóng, mức thu nhập làm căn cứ đóng bảo hiểm xã hội tự nguyện
Người tham gia bảo hiểm xã hội tự nguyện đã lựa chọn một trong các phương thức đóng theo quy định tại các điểm a, b, c
- `158-2025-nd-cp_dieu-7`: Tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc
Tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc được thực hiện theo quy định tại khoản 1 Điều 31 của Luật Bảo hiểm xã hội và được quy định chi t

### ?i?u B = `84-2015-qh13_dieu-56`  (???c 6 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Hỗ trợ các hoạt động phòng ngừa, chia sẻ rủi ro về tai nạn lao động, bệnh nghề nghiệp
1. Hằng năm, Quỹ bảo hiểm tai nạn lao động, bệnh nghề nghiệp dành tối đa 10% nguồn thu để hỗ trợ các hoạt động phò
**C?c ?i?u A d?n chi?u t?i B:**
- `88-2020-nd-cp_dieu-33`: Nguyên tắc hỗ trợ kinh phí huấn luyện an toàn, vệ sinh lao động
1. Đối tượng được hỗ trợ huấn luyện theo quy định tại điểm d khoản 2 Điều 56 của Luật An toàn, vệ sinh lao động gồm người quản lý phụ tr
- `88-2020-nd-cp_dieu-32`: Điều kiện hỗ trợ kinh phí huấn luyện an toàn, vệ sinh lao động
Người sử dụng lao động được nhận kinh phí hỗ trợ huấn luyện an toàn, vệ sinh lao động quy định tại khoản 4 Điều 56 Luật An toàn, vệ sinh
- `88-2020-nd-cp_dieu-28`: Trường hợp được hỗ trợ kinh phí điều tra lại các vụ tai nạn lao động, bệnh nghề nghiệp
Các trường hợp được hỗ trợ kinh phí điều tra lại theo quy định tại điểm c khoản 2 Điều 56 Luật An toàn, vệ sinh l
- `88-2020-nd-cp_dieu-24`: Điều kiện hỗ trợ kinh phí phục hồi chức năng lao động
Người lao động được hỗ trợ kinh phí phục hồi chức năng lao động theo quy định tại điểm b khoản 2 Điều 56 Luật An toàn, vệ sinh lao động khi có đủ

### ?i?u B = `41-2024-qh15_dieu-70`  (???c 5 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Hưởng bảo hiểm xã hội một lần
1. Đối tượng quy định tại khoản 1 Điều 2 của Luật này đã chấm dứt tham gia bảo hiểm xã hội mà có đề nghị thì được hưởng bảo hiểm xã hội một lần nếu thuộc một trong các tr
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-5`: Hỗ trợ tiền đóng bảo hiểm xã hội cho người tham gia bảo hiểm xã hội tự nguyện
1. Mức hỗ trợ và đối tượng hỗ trợ

Người tham gia bảo hiểm xã hội tự nguyện được Nhà nước hỗ trợ tiền đóng theo tỷ lệ phần
- `158-2025-nd-cp_dieu-17`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thời gian đóng bảo hiểm xã hội bắt buộc
1. Người lao động vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thờ
- `158-2025-nd-cp_dieu-14`: Hưởng bảo hiểm xã hội một lần
Hưởng bảo hiểm xã hội một lần thực hiện theo quy định tại Điều 70 của Luật Bảo hiểm xã hội và được quy định chi tiết như sau:

1. Người lao động hưởng bảo hiểm xã hội một
- `157-2025-nd-cp_dieu-16`: Mức bình quân tiền lương làm căn cứ đóng bảo hiểm xã hội để tính lương hưu, trợ cấp một lần
Mức bình quân tiền lương làm căn cứ đóng bảo hiểm xã hội để tính lương hưu, trợ cấp một lần theo Điều 72 Luậ

### ?i?u B = `41-2024-qh15_dieu-65`  (???c 5 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Đối tượng và điều kiện hưởng lương hưu khi suy giảm khả năng lao động
1. Đối tượng quy định tại các điểm a, b, c, g, h, i, k, l, m và n khoản 1 và khoản 2 Điều 2 của Luật này khi nghỉ việc có thời gia
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-11`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện
1. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đón
- `158-2025-nd-cp_dieu-17`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thời gian đóng bảo hiểm xã hội bắt buộc
1. Người lao động vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thờ
- `158-2025-nd-cp_dieu-12`: Điều kiện hưởng lương hưu
Điều kiện hưởng lương hưu thực hiện theo quy định tại Điều 64 và Điều 65 của Luật Bảo hiểm xã hội và được quy định chi tiết như sau:

1. Công việc khai thác than trong hầm lò
- `157-2025-nd-cp_dieu-19`: Điều khoản chuyển tiếp
1. Người lao động được hưởng chế độ hưu trí hằng tháng, hoặc phục viên, xuất ngũ, thôi việc, hoặc chết từ ngày 01 tháng 7 năm 2025 trở đi mà trước ngày 01 tháng 01 năm 2007 có t

### ?i?u B = `41-2024-qh15_dieu-86`  (???c 5 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Các trường hợp hưởng trợ cấp tuất hằng tháng
1. Đối tượng quy định tại khoản 1 Điều 2 của Luật này khi chết hoặc bị Tòa án tuyên bố là đã chết thuộc một trong các trường hợp sau đây thì thân nhân quy
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-12`: Chế độ tử tuất đối với người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện
1. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đón
- `158-2025-nd-cp_dieu-33`: Chế độ tử tuất đối với thân nhân người đang hưởng trợ cấp mất sức lao động, đang hưởng trợ cấp hằng tháng sau khi đã hết thời hạn hưởng trợ cấp mất sức lao động, đang hưởng trợ cấp hằng tháng đối với
- `158-2025-nd-cp_dieu-21`: Chế độ tử tuất đối với người vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thời gian đóng bảo hiểm xã hội bắt buộc
1. Đối với người lao động vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừ
- `158-2025-nd-cp_dieu-19`: Chế độ tử tuất đối với trường hợp người đang hưởng trợ cấp tai nạn lao động, bệnh nghề nghiệp hằng tháng chưa nghỉ việc hoặc còn bảo lưu thời gian đóng bảo hiểm xã hội và người đang hưởng trợ cấp tai

### ?i?u B = `41-2024-qh15_dieu-87`  (???c 5 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Mức trợ cấp tuất hằng tháng
1. Mức trợ cấp tuất hằng tháng đối với mỗi thân nhân bằng 50% mức tham chiếu; trường hợp thân nhân không có người trực tiếp nuôi dưỡng thì mức trợ cấp tuất hằng tháng bằng
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-12`: Chế độ tử tuất đối với người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện
1. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đón
- `158-2025-nd-cp_dieu-33`: Chế độ tử tuất đối với thân nhân người đang hưởng trợ cấp mất sức lao động, đang hưởng trợ cấp hằng tháng sau khi đã hết thời hạn hưởng trợ cấp mất sức lao động, đang hưởng trợ cấp hằng tháng đối với
- `158-2025-nd-cp_dieu-21`: Chế độ tử tuất đối với người vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừa có thời gian đóng bảo hiểm xã hội bắt buộc
1. Đối với người lao động vừa có thời gian đóng bảo hiểm xã hội tự nguyện vừ
- `158-2025-nd-cp_dieu-19`: Chế độ tử tuất đối với trường hợp người đang hưởng trợ cấp tai nạn lao động, bệnh nghề nghiệp hằng tháng chưa nghỉ việc hoặc còn bảo lưu thời gian đóng bảo hiểm xã hội và người đang hưởng trợ cấp tai

### ?i?u B = `41-2024-qh15_dieu-41`  (???c 5 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Biện pháp xử lý hành vi trốn đóng bảo hiểm xã hội bắt buộc, bảo hiểm thất nghiệp
1. Bắt buộc đóng đủ số tiền trốn đóng; nộp số tiền bằng 0,03%/ngày tính trên số tiền bảo hiểm xã hội, bảo hiểm thất ngh
**C?c ?i?u A d?n chi?u t?i B:**
- `158-2025-nd-cp_dieu-31`: Nguồn kinh phí thực hiện
1. Kinh phí đảm bảo thời gian đóng bảo hiểm xã hội mà người lao động được xác nhận để làm cơ sở giải quyết chế độ hưu trí, tử tuất là số tiền chậm đóng, trốn đóng bảo hiểm xã
- `158-2025-nd-cp_dieu-11`: Tạm dừng đóng bảo hiểm xã hội bắt buộc theo quy định tại khoản 2 và 3 Điều 37 của Luật Bảo hiểm xã hội
1. Cán bộ, công chức, viên chức đang tham gia bảo hiểm xã hội bắt buộc mà bị tạm giam, tạm đình c
- `158-2025-nd-cp_dieu-10`: Tạm dừng đóng vào quỹ hưu trí và tử tuất theo quy định tại khoản 1 và khoản 3 Điều 37 của Luật Bảo hiểm xã hội
1. Người sử dụng lao động được xem xét tạm dừng đóng vào quỹ hưu trí và tử tuất khi thuộc
- `158-2025-nd-cp_dieu-8`: Truy thu, truy đóng bảo hiểm xã hội bắt buộc
1. Các trường hợp truy thu, truy đóng bảo hiểm xã hội bắt buộc:

a) Được điều chỉnh tăng tiền lương làm tăng tiền lương làm căn cứ đóng bảo hiểm xã hội bắt

### ?i?u B = `41-2024-qh15_dieu-40`  (???c 5 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Biện pháp xử lý hành vi chậm đóng bảo hiểm xã hội bắt buộc, bảo hiểm thất nghiệp
1. Bắt buộc đóng đủ số tiền chậm đóng; nộp số tiền bằng 0,03%/ngày tính trên số tiền bảo hiểm xã hội, bảo hiểm thất ngh
**C?c ?i?u A d?n chi?u t?i B:**
- `158-2025-nd-cp_dieu-31`: Nguồn kinh phí thực hiện
1. Kinh phí đảm bảo thời gian đóng bảo hiểm xã hội mà người lao động được xác nhận để làm cơ sở giải quyết chế độ hưu trí, tử tuất là số tiền chậm đóng, trốn đóng bảo hiểm xã
- `158-2025-nd-cp_dieu-11`: Tạm dừng đóng bảo hiểm xã hội bắt buộc theo quy định tại khoản 2 và 3 Điều 37 của Luật Bảo hiểm xã hội
1. Cán bộ, công chức, viên chức đang tham gia bảo hiểm xã hội bắt buộc mà bị tạm giam, tạm đình c
- `158-2025-nd-cp_dieu-10`: Tạm dừng đóng vào quỹ hưu trí và tử tuất theo quy định tại khoản 1 và khoản 3 Điều 37 của Luật Bảo hiểm xã hội
1. Người sử dụng lao động được xem xét tạm dừng đóng vào quỹ hưu trí và tử tuất khi thuộc
- `158-2025-nd-cp_dieu-8`: Truy thu, truy đóng bảo hiểm xã hội bắt buộc
1. Các trường hợp truy thu, truy đóng bảo hiểm xã hội bắt buộc:

a) Được điều chỉnh tăng tiền lương làm tăng tiền lương làm căn cứ đóng bảo hiểm xã hội bắt

### ?i?u B = `45-2019-qh14_dieu-63`  (???c 5 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Tổ chức đối thoại tại nơi làm việc
1. Đối thoại tại nơi làm việc là việc chia sẻ thông tin, tham khảo, thảo luận, trao đổi ý kiến giữa người sử dụng lao động với người lao động hoặc tổ chức đại diện n
**C?c ?i?u A d?n chi?u t?i B:**
- `145-2020-nd-cp_dieu-114`: Hiệu lực thi hành
1. Nghị định này có hiệu lực thi hành kể từ ngày 01 tháng 02 năm 2021.

2. Kể từ ngày Nghị định này có hiệu lực thi hành, các Nghị định sau đây hết hiệu lực thi hành:

a) Nghị định s
- `145-2020-nd-cp_dieu-82`: Giúp đỡ, hỗ trợ của người sử dụng lao động về chi phí gửi trẻ, mẫu giáo cho người lao động
Căn cứ điều kiện cụ thể, người sử dụng lao động xây dựng phương án, kế hoạch giúp đỡ, hỗ trợ một phần chi phí
- `145-2020-nd-cp_dieu-39`: Tổ chức đối thoại định kỳ tại nơi làm việc
1. Người sử dụng lao động có trách nhiệm phối hợp với tổ chức đại diện người lao động tại cơ sở, nhóm đại diện đối thoại của người lao động tổ chức đối thoại
- `145-2020-nd-cp_dieu-38`: Số lượng, thành phần tham gia đối thoại
Số lượng, thành phần tham gia đối thoại tại khoản 2 Điều 63 của Bộ luật Lao động được quy định như sau:

1. Bên người sử dụng lao động Căn cứ điều kiện sản xuất

### ?i?u B = `41-2024-qh15_dieu-21`  (???c 4 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Đối tượng và điều kiện hưởng trợ cấp hưu trí xã hội
1. Công dân Việt Nam được hưởng trợ cấp hưu trí xã hội khi có đủ các điều kiện sau đây:

a) Từ đủ 75 tuổi trở lên;

b) Không hưởng lương hưu hoặc tr
**C?c ?i?u A d?n chi?u t?i B:**
- `176-2025-nd-cp_dieu-2`: Đối tượng và điều kiện hưởng trợ cấp hưu trí xã hội
Đối tượng và điều kiện hưởng trợ cấp hưu trí xã hội theo quy định tại Điều 21 Luật Bảo hiểm xã hội, cụ thể như sau:

1. Công dân Việt Nam được hưởng
- `159-2025-nd-cp_dieu-14`: Chế độ đối với người tham gia bảo hiểm xã hội tự nguyện không đủ điều kiện hưởng lương hưu và chưa đủ tuổi hưởng trợ cấp hưu trí xã hội
1. Đối tượng áp dụng là người tham gia bảo hiểm xã hội tự nguyện
- `158-2025-nd-cp_dieu-22`: Đối tượng và điều kiện hưởng
1. Đối tượng áp dụng là người lao động theo quy định tại khoản 1 Điều 2 của Luật Bảo hiểm xã hội đủ tuổi nghỉ hưu có thời gian đóng bảo hiểm xã hội nhưng không đủ điều kiệ
- `12-2022-nd-cp_dieu-41`: Vi phạm các quy định khác về bảo hiểm xã hội, bảo hiểm thất nghiệp
1. Phạt tiền từ 1.000.000 đồng đến 2.000.000 đồng khi vi phạm với mỗi người lao động nhưng tối đa không quá 75.000.000 đồng đối với n

### ?i?u B = `41-2024-qh15_dieu-90`  (???c 4 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Hồ sơ đề nghị hưởng chế độ tử tuất
1. Hồ sơ đề nghị hưởng chế độ tử tuất đối với thân nhân của người đang tham gia bảo hiểm xã hội hoặc đang bảo lưu thời gian đóng bảo hiểm xã hội bao gồm:

a) Sổ bảo
**C?c ?i?u A d?n chi?u t?i B:**
- `88-2020-nd-cp_dieu-39`: Chi phí quản lý bảo hiểm tai nạn lao động, bệnh nghề nghiệp
Chi phí quản lý bảo hiểm tai nạn lao động, bệnh nghề nghiệp thực hiện theo quy định tại Điều 90 của Luật Bảo hiểm xã hội và quy định của phá
- `158-2025-nd-cp_dieu-37`: Giải quyết tính thời gian công tác đối với người lao động đi hợp tác lao động trước ngày 01 tháng 01 năm 1995
1. Đối với trường hợp người lao động đã nghỉ việc:

a) Người lao động nộp hồ sơ quy định t
- `158-2025-nd-cp_dieu-20`: Việc giải quyết hưởng chế độ tử tuất đối với người nước ngoài
Việc giải quyết hưởng chế độ tử tuất đối với thân nhân của người lao động là công dân nước ngoài làm việc tại Việt Nam tham gia bảo hiểm x
- `84-2015-qh13_dieu-44`: Mức đóng, nguồn hình thành Quỹ bảo hiểm tai nạn lao động, bệnh nghề nghiệp
1. Người sử dụng lao động hằng tháng đóng tối đa 1% trên quỹ tiền lương làm căn cứ đóng bảo hiểm xã hội của người lao động qu

### ?i?u B = `41-2024-qh15_dieu-36`  (???c 4 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Mức đóng, phương thức và thời hạn đóng bảo hiểm xã hội của người tham gia bảo hiểm xã hội tự nguyện
1. Đối tượng quy định tại khoản 4 Điều 2 của Luật này, hằng tháng đóng bằng 22% mức thu nhập làm căn
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-8`: Hoàn trả một phần số tiền đã đóng
1. Người tham gia bảo hiểm xã hội tự nguyện đã đóng theo phương thức đóng 03 tháng hoặc 06 tháng hoặc 12 tháng một lần hoặc đóng một lần cho nhiều năm về sau quy định
- `159-2025-nd-cp_dieu-5`: Hỗ trợ tiền đóng bảo hiểm xã hội cho người tham gia bảo hiểm xã hội tự nguyện
1. Mức hỗ trợ và đối tượng hỗ trợ

Người tham gia bảo hiểm xã hội tự nguyện được Nhà nước hỗ trợ tiền đóng theo tỷ lệ phần
- `159-2025-nd-cp_dieu-4`: Thay đổi phương thức đóng, mức thu nhập làm căn cứ đóng bảo hiểm xã hội tự nguyện
Người tham gia bảo hiểm xã hội tự nguyện đã lựa chọn một trong các phương thức đóng theo quy định tại các điểm a, b, c
- `158-2025-nd-cp_dieu-37`: Giải quyết tính thời gian công tác đối với người lao động đi hợp tác lao động trước ngày 01 tháng 01 năm 1995
1. Đối với trường hợp người lao động đã nghỉ việc:

a) Người lao động nộp hồ sơ quy định t

### ?i?u B = `41-2024-qh15_dieu-102`  (???c 4 ?i?u ? v?n b?n kh?c d?n chi?u)
**N?i dung B:** Hưởng bảo hiểm xã hội một lần
1. Đối tượng quy định tại khoản 4 Điều 2 của Luật này mà có yêu cầu thì được hưởng bảo hiểm xã hội một lần nếu thuộc một trong các trường hợp sau đây:

a) Đủ tuổi nghỉ hư
**C?c ?i?u A d?n chi?u t?i B:**
- `159-2025-nd-cp_dieu-11`: Chế độ hưu trí đối với người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện
1. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đón
- `159-2025-nd-cp_dieu-9`: Bảo hiểm xã hội một lần
1. Mức hưởng bảo hiểm xã hội một lần của một trong các trường hợp quy định tại các điểm a, b và đ khoản 1 Điều 102 của Luật Bảo hiểm xã hội được xác định như sau:

MH = TC - M
- `159-2025-nd-cp_dieu-8`: Hoàn trả một phần số tiền đã đóng
1. Người tham gia bảo hiểm xã hội tự nguyện đã đóng theo phương thức đóng 03 tháng hoặc 06 tháng hoặc 12 tháng một lần hoặc đóng một lần cho nhiều năm về sau quy định
- `159-2025-nd-cp_dieu-5`: Hỗ trợ tiền đóng bảo hiểm xã hội cho người tham gia bảo hiểm xã hội tự nguyện
1. Mức hỗ trợ và đối tượng hỗ trợ

Người tham gia bảo hiểm xã hội tự nguyện được Nhà nước hỗ trợ tiền đóng theo tỷ lệ phần
