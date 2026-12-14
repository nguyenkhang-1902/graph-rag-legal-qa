# ✅ Bảng duyệt danh mục thay đổi pháp lý (bản nháp lần 2)

> Nguồn: `data/eval/temporal_change_catalog.draft.json` · **49 thay đổi, 36 văn bản** · mốc dữ liệu sớm nhất **2016-01-01** (đã chốt).
> Kiểm tự động: mọi đoạn trích và dấu hiệu nội dung là **nguyên văn** trong Điều nguồn (kể cả điều của luật sửa đổi); ngày cũ/mới nối liền. **0 lỗi.**
> Cách duyệt: với mỗi dòng xác nhận 4 điều — (1) thay đổi có thật, tóm tắt đúng ý; (2) đúng Điều/khoản; (3) đúng ngày; (4) không có chuyển tiếp làm sai câu trả lời. Đánh ✅/❌ ở cột *Duyệt*.

## 🔄 Đã xử lý theo rà soát 2026-12-14

| # | Rà soát yêu cầu | Đã làm |
|---|---|---|
| 1 | Chốt mốc 2016-01-01 | ✅ Đã chốt |
| 2 | Bổ sung văn bản thay thế + ngày hết hiệu lực NĐ 12/2022, NĐ 219/2025 | ✅ Ngày xác nhận từ nguyên văn văn bản thay thế (10/09/2026; 05/12/2026); đã thêm NĐ 283/2026, NĐ 393/2026 vào danh sách nguồn (commit `d04ff4a`). ⏸️ **Chờ dựng lại kho** để có hiệu lực |
| 3 | Luật BHYT: dùng bản đã gộp Luật 46/2014 cho BHYT-03/06/07/08/12 | ✅ vbpl không có văn bản hợp nhất → phía cũ lấy nguyên văn từ **Luật 46/2014** (đã thêm vào nguồn kho) |
| 4 | Tách mốc Luật BHXH 2024: Đ53 (Luật Dân số, 01/7/2026), Đ66 k3a (Luật Nhà giáo, 01/01/2026) | ✅ Thêm BHXH-15, BHXH-16 (trích từ bản gốc 41/2024 và chính luật sửa đổi) |
| 5 | Hiệu đính BHXH-03, BHXH-06, VL-07; loại BLLD-12 | ✅ Ghi chú `[Hiệu đính 2026-12-14]`; BLLD-12 đã loại |

## 📋 Danh mục thay đổi

### Luật BHXH 58/2014 → 41/2024 (01/7/2025) và các sửa đổi sau đó

| Duyệt | Mã | Chủ đề | Cũ → Mới | Hiệu lực mới | Cũ | Mới | Tin cậy |
|---|---|---|---|---|---|---|---|
| ⬜ | BHXH-01 | Điều kiện số năm đóng BHXH bắt buộc để hưởng lương hưu | 58/2014/QH13 Đ54 k1 → 41/2024/QH15 Đ64 k1 | 2025-07-01 | Phải đóng BHXH bắt buộc đủ 20 năm trở lên (và đủ tuổi) mới được hưởng lương hưu. | Chỉ cần đóng BHXH bắt buộc đủ 15 năm trở lên (và đủ tuổi) là được hưởng lương hưu. | 🟢 |
| ⬜ | BHXH-02 | Tỷ lệ lương hưu của lao động nam có 15–dưới 20 năm đóng | 58/2014/QH13 Đ56 k2 → 41/2024/QH15 Đ66 k1 | 2025-07-01 | Nam (từ 2022) cần 20 năm, nữ 15 năm để được 45% bình quân lương; mỗi năm thêm 2%, tối đa 75%. | Giữ 45%/20 năm (nam), 45%/15 năm (nữ); bổ sung: nam đóng 15–dưới 20 năm được 40% ứng 15 năm, mỗi năm thêm 1%. | 🟢 |
| ⬜ | BHXH-03 | Mức lương hưu thấp nhất | 58/2014/QH13 Đ56 k5 → 41/2024/QH15 Đ141 k11 | 2025-07-01 | Lương hưu thấp nhất của người tham gia BHXH bắt buộc bằng mức lương cơ sở. | Không còn mức sàn chung; chỉ người tham gia trước 01/7/2025 và đóng đủ 20 năm mới có sàn bằng mức tham chiếu. | 🟡 |
| ⬜ | BHXH-04 | Lương hưu BHXH tự nguyện — số năm đóng | 58/2014/QH13 Đ73 k1 → 41/2024/QH15 Đ98 | 2025-07-01 | Người đóng BHXH tự nguyện phải đủ tuổi và đủ 20 năm đóng mới được hưởng lương hưu. | Người đóng BHXH tự nguyện đủ tuổi nghỉ hưu và có từ đủ 15 năm đóng là được hưởng lương hưu. | 🟢 |
| ⬜ | BHXH-05 | Điều kiện rút BHXH một lần khi đủ tuổi nghỉ hưu | 58/2014/QH13 Đ60 k1 → 41/2024/QH15 Đ70 k1 | 2025-07-01 | Đủ tuổi hưởng lương hưu mà chưa đủ 20 năm đóng thì được rút BHXH một lần nếu có yêu cầu. | Đủ tuổi mà chưa đủ 15 năm đóng mới được rút một lần; không rút có thể chọn trợ cấp hằng tháng (Điều 23). | 🟢 |
| ⬜ | BHXH-06 | Ốm đau do bệnh cần chữa trị dài ngày | 58/2014/QH13 Đ26 k2 → 41/2024/QH15 Đ43 k2 | 2025-07-01 | Bệnh dài ngày: tối đa 180 ngày (tính cả ngày lễ, nghỉ hằng tuần), hết hạn còn điều trị thì hưởng tiếp mức thấp hơn. | Bệnh dài ngày: hết thời gian ốm đau thường trong năm thì hưởng tiếp mức 65/55/50%, tính theo ngày làm việc. | 🟡 |
| ⬜ | BHXH-07 | Trợ cấp ốm đau khi nghỉ nửa ngày | 58/2014/QH13 Đ28 k4 → 41/2024/QH15 Đ45 k5 | 2025-07-01 | Trợ cấp ốm đau một ngày bằng mức tháng chia 24; luật không quy định nghỉ nửa ngày. | Bổ sung trợ cấp nửa ngày: nghỉ dưới nửa ngày tính nửa ngày; từ nửa ngày đến dưới một ngày tính một ngày. | 🟢 |
| ⬜ | BHXH-08 | Lao động nam nghỉ khi vợ sinh con — thời hạn bắt đầu nghỉ | 58/2014/QH13 Đ34 k2 → 41/2024/QH15 Đ53 k3 | 2025-07-01 | Chồng được nghỉ 5–14 ngày làm việc, phải nghỉ trong 30 ngày đầu kể từ ngày vợ sinh. | Ngày bắt đầu nghỉ phải trong 60 ngày kể từ ngày vợ sinh; được nghỉ nhiều lần, tổng không vượt mức quy định. | 🟢 |
| ⬜ | BHXH-09 | Trợ cấp một lần khi sinh con — trường hợp người chồng nhận | 58/2014/QH13 Đ38 → 41/2024/QH15 Đ58 k1 | 2025-07-01 | Trợ cấp 2 lần lương cơ sở/con; cha chỉ được nhận khi chỉ có cha tham gia BHXH. | Trợ cấp 2 lần mức tham chiếu/con; vợ có tham gia nhưng không đủ điều kiện mà chồng đủ điều kiện thì chồng được nhận. | 🟢 |
| ⬜ | BHXH-10 | Điều kiện hưởng thai sản khi phải nghỉ để điều trị vô sinh | 58/2014/QH13 Đ31 k3 → 41/2024/QH15 Đ50 k5 | 2025-07-01 | Chỉ có ngoại lệ nghỉ dưỡng thai: đã đóng đủ 12 tháng thì cần đóng đủ 3 tháng trong 12 tháng trước sinh. | Bổ sung: phải nghỉ việc điều trị vô sinh thì chỉ cần đóng đủ 6 tháng trong 24 tháng liền kề trước khi sinh. | 🟡 |
| ⬜ | BHXH-11 | Trợ cấp thai sản cho người tham gia BHXH tự nguyện | 58/2014/QH13 Đ4 k2 → 41/2024/QH15 Đ95 k1 | 2025-07-01 | BHXH tự nguyện chỉ có chế độ hưu trí và tử tuất, không có thai sản. | Người tham gia BHXH tự nguyện sinh con được trợ cấp thai sản 2.000.000 đồng mỗi con (do ngân sách bảo đảm). | 🟢 |
| ⬜ | BHXH-12 | Trợ cấp mai táng — căn cứ tính | 58/2014/QH13 Đ66 k2 → 41/2024/QH15 Đ85 k2 | 2025-07-01 | Trợ cấp mai táng bằng 10 lần mức lương cơ sở tại tháng người đó chết. | Trợ cấp mai táng bằng 10 lần mức tham chiếu tại tháng người đó chết. | 🟢 |
| ⬜ | BHXH-13 | Mở rộng đối tượng tham gia BHXH bắt buộc | 58/2014/QH13 Đ2 k1 → 41/2024/QH15 Đ2 k1 | 2025-07-01 | Bắt buộc với HĐLĐ từ 1 tháng; người quản lý doanh nghiệp/HTX chỉ tham gia nếu có hưởng tiền lương. | Thêm: lao động không trọn thời gian lương đủ mức thấp nhất, chủ hộ kinh doanh có đăng ký, người quản lý không lương. | 🟡 |
| ⬜ | BHXH-14 | Tiền lương làm căn cứ đóng BHXH bắt buộc | 58/2014/QH13 Đ89 k2 → 41/2024/QH15 Đ31 k1 | 2025-07-01 | Lương đóng BHXH gồm mức lương, phụ cấp và các khoản bổ sung khác theo pháp luật lao động; trần 20 lần lương cơ sở. | Gồm mức lương, phụ cấp và khoản bổ sung được thỏa thuận trả thường xuyên, ổn định mỗi kỳ; sàn/trần theo mức tham chiếu. | 🟢 |
| ⬜ | BHXH-15 | Thời gian nghỉ thai sản của lao động nam khi vợ sinh đôi / sinh con thứ hai | 41/2024/QH15 Đ53 k2 điểm c → 41/2024/QH15 Đ53 k2 điểm c | 2026-07-01 | Chồng được nghỉ 10 ngày làm việc chỉ khi vợ sinh đôi; sinh ba trở lên thêm 3 ngày mỗi con từ con thứ ba. | Chồng được nghỉ 10 ngày làm việc khi vợ sinh đôi hoặc sinh con thứ hai; sinh ba trở lên thêm 3 ngày mỗi con. | 🟢 |
| ⬜ | BHXH-16 | Lương hưu của nhà giáo mầm non nghỉ hưu ở tuổi thấp hơn | — → 41/2024/QH15 Đ66 k3a | 2026-01-01 | Chưa có khoản riêng cho nhà giáo; ai nghỉ hưu trước tuổi theo Điều 65 bị giảm 2% lương hưu mỗi năm nghỉ sớm. | Nhà giáo mầm non xin nghỉ hưu sớm (tối đa 5 tuổi) được tính lương hưu như thường, không bị giảm tỷ lệ. | 🟢 |

### Bộ luật Lao động 10/2012 → 45/2019 (01/01/2021)

| Duyệt | Mã | Chủ đề | Cũ → Mới | Hiệu lực mới | Cũ | Mới | Tin cậy |
|---|---|---|---|---|---|---|---|
| ⬜ | BLLD-01 | Thời gian thử việc tối đa | 10/2012/QH13 Đ27 → 45/2019/QH14 Đ25 k1 | 2021-01-01 | Tối đa 60 ngày (cao đẳng trở lên), 30 ngày (trung cấp), 6 ngày làm việc (việc khác); không có mức riêng cho quản lý. | Thêm mức tối đa 180 ngày cho người quản lý doanh nghiệp; các mức 60/30/6 ngày giữ nguyên. | 🟢 |
| ⬜ | BLLD-02 | Giới hạn giờ làm thêm theo tháng | 10/2012/QH13 Đ106 k2 → 45/2019/QH14 Đ107 k2 | 2021-01-01 | Làm thêm không quá 30 giờ/tháng, 200 giờ/năm (trường hợp đặc biệt do Chính phủ quy định: 300 giờ/năm). | Làm thêm không quá 40 giờ/tháng, 200 giờ/năm; 300 giờ/năm cho các ngành, trường hợp liệt kê tại khoản 3. | 🟢 |
| ⬜ | BLLD-03 | Số ngày nghỉ lễ, tết (Quốc khánh) | 10/2012/QH13 Đ115 k1 → 45/2019/QH14 Đ112 k1 | 2021-01-01 | Tổng 10 ngày nghỉ lễ, tết hưởng nguyên lương; Quốc khánh nghỉ 1 ngày (2/9). | Tổng 11 ngày; Quốc khánh nghỉ 2 ngày (2/9 và 1 ngày liền kề trước hoặc sau). | 🟢 |
| ⬜ | BLLD-04 | Loại hợp đồng lao động | 10/2012/QH13 Đ22 k1 → 45/2019/QH14 Đ20 k1 | 2021-01-01 | Ba loại: không xác định thời hạn; xác định thời hạn 12–36 tháng; mùa vụ/công việc nhất định dưới 12 tháng. | Chỉ còn hai loại: không xác định thời hạn và xác định thời hạn tối đa 36 tháng; bỏ HĐ mùa vụ. | 🟢 |
| ⬜ | BLLD-05 | NLĐ đơn phương chấm dứt HĐ: có cần lý do không | 10/2012/QH13 Đ37 k1 → 45/2019/QH14 Đ35 k1 | 2021-01-01 | NLĐ làm HĐ xác định thời hạn/mùa vụ chỉ được đơn phương chấm dứt khi thuộc một trong các lý do luật liệt kê. | Mọi NLĐ được đơn phương chấm dứt HĐ không cần lý do, chỉ cần báo trước đúng thời hạn (45/30/3 ngày làm việc). | 🟢 |
| ⬜ | BLLD-06 | NLĐ nghỉ việc ngay không cần báo trước | 10/2012/QH13 Đ37 k2 → 45/2019/QH14 Đ35 k2 | 2021-01-01 | Kể cả khi bị nợ lương, ngược đãi, bố trí sai công việc, NLĐ vẫn phải báo trước ít nhất 3 ngày làm việc. | Bị nợ lương, ngược đãi, quấy rối tình dục, bố trí sai việc, đủ tuổi hưu…: được nghỉ ngay, không cần báo trước. | 🟢 |
| ⬜ | BLLD-07 | HĐLĐ bằng lời nói | 10/2012/QH13 Đ16 k2 → 45/2019/QH14 Đ14 k2 | 2021-01-01 | Được giao kết HĐLĐ bằng lời nói với công việc tạm thời dưới 3 tháng. | Chỉ được giao kết bằng lời nói với hợp đồng dưới 1 tháng (trừ một số trường hợp). | 🟢 |
| ⬜ | BLLD-08 | Tuổi nghỉ hưu | 10/2012/QH13 Đ187 k1 → 45/2019/QH14 Đ169 k2 | 2021-01-01 | Tuổi nghỉ hưu cố định: nam đủ 60 tuổi, nữ đủ 55 tuổi. | Tăng dần theo lộ trình từ 2021 (nam 60 tuổi 3 tháng, nữ 55 tuổi 4 tháng) đến nam 62 (2028), nữ 60 (2035). | 🟢 |
| ⬜ | BLLD-09 | Thời hạn thanh toán khi chấm dứt HĐ | 10/2012/QH13 Đ47 k2 → 45/2019/QH14 Đ48 k1 | 2021-01-01 | Hai bên thanh toán đầy đủ trong 7 ngày làm việc kể từ khi chấm dứt HĐ; đặc biệt kéo dài tối đa 30 ngày. | Thời hạn thanh toán là 14 ngày làm việc; chỉ một số trường hợp liệt kê được kéo dài tối đa 30 ngày. | 🟢 |
| ⬜ | BLLD-10 | Sa thải do tự ý bỏ việc | 10/2012/QH13 Đ126 k3 → 45/2019/QH14 Đ125 k4 | 2021-01-01 | Sa thải khi tự ý bỏ việc 5 ngày cộng dồn trong 1 tháng hoặc 20 ngày trong 1 năm. | Sa thải khi tự ý bỏ việc 5 ngày cộng dồn trong 30 ngày hoặc 20 ngày trong 365 ngày. | 🟢 |
| ⬜ | BLLD-11 | Lao động nữ mang thai: chuyển việc nhẹ / giảm 1 giờ | 10/2012/QH13 Đ155 k2 → 45/2019/QH14 Đ137 k2 | 2021-01-01 | Lao động nữ làm việc nặng nhọc, từ tháng thứ 7 thai kỳ, được chuyển việc nhẹ hơn hoặc giảm 1 giờ/ngày, đủ lương. | Việc nặng nhọc, độc hại…: mang thai và báo chủ là được chuyển việc nhẹ/giảm 1 giờ đến khi con đủ 12 tháng. | 🟢 |

### Luật Việc làm 38/2013 → 74/2025 (01/01/2026) — bảo hiểm thất nghiệp

| Duyệt | Mã | Chủ đề | Cũ → Mới | Hiệu lực mới | Cũ | Mới | Tin cậy |
|---|---|---|---|---|---|---|---|
| ⬜ | VL-01 | Đối tượng tham gia BHTN: hợp đồng lao động ngắn hạn | 38/2013/QH13 Đ43 k1 → 74/2025/QH15 Đ31 k1 | 2026-01-01 | Hợp đồng mùa vụ/công việc nhất định phải từ đủ 03 tháng trở lên mới bắt buộc tham gia BHTN. | Mọi hợp đồng lao động xác định thời hạn từ đủ 01 tháng trở lên đều thuộc đối tượng tham gia BHTN. | 🟢 |
| ⬜ | VL-02 | Đối tượng tham gia BHTN: người quản lý doanh nghiệp, HTX có hưởng lương | 38/2013/QH13 Đ43 k1 → 74/2025/QH15 Đ31 k1 | 2026-01-01 | Chỉ người làm việc theo hợp đồng lao động hoặc hợp đồng làm việc mới thuộc diện tham gia BHTN. | Thêm người quản lý doanh nghiệp, kiểm soát viên, chức danh quản lý HTX có hưởng tiền lương vào diện tham gia BHTN. | 🟢 |
| ⬜ | VL-03 | Điều kiện thời gian đóng BHTN với hợp đồng ngắn hạn (khung 36 tháng) | 38/2013/QH13 Đ49 k2 → 74/2025/QH15 Đ38 k1 | 2026-01-01 | HĐ mùa vụ/công việc 03–dưới 12 tháng: cần đóng đủ 12 tháng trong 36 tháng trước khi nghỉ. | HĐ có thời hạn từ đủ 01 đến dưới 12 tháng: cần đóng đủ 12 tháng trong 36 tháng trước khi nghỉ. | 🟢 |
| ⬜ | VL-04 | Điều kiện hưởng: thời gian chờ chưa có việc làm sau khi nộp hồ sơ | 38/2013/QH13 Đ49 k4 → 74/2025/QH15 Đ38 k1 | 2026-01-01 | Phải chưa tìm được việc làm sau 15 ngày kể từ ngày nộp hồ sơ hưởng BHTN. | Trong 10 ngày làm việc kể từ ngày nộp đủ hồ sơ, không có việc làm thuộc diện đóng BHXH bắt buộc. | 🟢 |
| ⬜ | VL-05 | Thời điểm bắt đầu hưởng trợ cấp thất nghiệp | 38/2013/QH13 Đ50 k3 → 74/2025/QH15 Đ39 k3 | 2026-01-01 | Bắt đầu hưởng từ ngày thứ 16 kể từ ngày nộp đủ hồ sơ. | Bắt đầu hưởng từ ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ. | 🟢 |
| ⬜ | VL-06 | Mức hưởng trợ cấp thất nghiệp tối đa và căn cứ tính | 38/2013/QH13 Đ50 k1 → 74/2025/QH15 Đ39 k1 | 2026-01-01 | Trần: 5 lần lương cơ sở (khu vực nhà nước) hoặc 5 lần lương tối thiểu vùng (doanh nghiệp). | Trần thống nhất 5 lần lương tối thiểu vùng tại tháng cuối đóng BHTN; bình quân 06 tháng đã đóng gần nhất. | 🟢 |
| ⬜ | VL-07 | Mức đóng BHTN của người lao động và người sử dụng lao động | 38/2013/QH13 Đ57 k1 → 74/2025/QH15 Đ33 k1 | 2026-01-01 | Người lao động đóng 1% tiền lương tháng; người sử dụng lao động đóng 1% quỹ lương. | Luật ghi mức đóng tối đa 1%; thực tế NĐ 374/2025 vẫn quy định mỗi bên đóng 1% | 🟡 |
| ⬜ | VL-08 | Hỗ trợ học nghề / đào tạo kỹ năng nghề cho người lao động thất nghiệp | 38/2013/QH13 Đ55 k2 → 74/2025/QH15 Đ37 k2 | 2026-01-01 | Được hỗ trợ học nghề nếu đóng BHTN đủ 09 tháng trong 24 tháng trước khi nghỉ. | Đóng đủ 09 tháng trong 36 tháng; người đang hưởng trợ cấp thất nghiệp mặc nhiên được hỗ trợ; nộp hồ sơ trong 12 tháng. | 🟢 |
| ⬜ | VL-09 | Chấm dứt hưởng trợ cấp thất nghiệp khi có việc làm | 38/2013/QH13 Đ53 k3 → 74/2025/QH15 Đ41 k4 | 2026-01-01 | Bị chấm dứt hưởng khi tìm được việc làm (bất kỳ). | Chỉ bị chấm dứt khi có việc làm thuộc diện tham gia BHXH bắt buộc. | 🟢 |
| ⬜ | VL-10 | Bảo lưu thời gian đóng BHTN khi chấm dứt hưởng theo đề nghị của người lao động | 38/2013/QH13 Đ53 k4 → 74/2025/QH15 Đ41 k5 | 2026-01-01 | Bảo lưu chỉ khi chấm dứt vì có việc, nghĩa vụ quân sự, đi học, bị giam...; tự xin dừng không được bảo lưu. | Thêm trường hợp người lao động tự đề nghị chấm dứt hưởng vẫn được bảo lưu thời gian đóng cho lần sau. | 🟡 |

### Luật BHYT 25/2008 (đã sửa bởi 46/2014) → sửa bởi 51/2024

| Duyệt | Mã | Chủ đề | Cũ → Mới | Hiệu lực mới | Cũ | Mới | Tin cậy |
|---|---|---|---|---|---|---|---|
| ⬜ | BHYT-01 | Đối tượng tham gia: người lao động theo hợp đồng ngắn hạn | 25/2008/QH12 Đ12 k1 → 25/2008/QH12 Đ12 k1 | 2025-07-01 | Người lao động có hợp đồng lao động từ đủ 3 tháng trở lên mới thuộc diện bắt buộc tham gia BHYT. | Người lao động có hợp đồng lao động từ đủ 1 tháng trở lên đã thuộc diện bắt buộc tham gia BHYT. | 🟢 |
| ⬜ | BHYT-02 | Mức đóng khi có nhiều hợp đồng lao động | 25/2008/QH12 Đ13 k2 → 25/2008/QH12 Đ13 k5 | 2025-07-01 | Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng có lương cao nhất. | Người có nhiều hợp đồng lao động đóng BHYT theo hợp đồng đang làm căn cứ đóng BHXH bắt buộc. | 🟢 |
| ⬜ | BHYT-03 | Thời điểm thẻ BHYT có giá trị sử dụng (người tham gia lần đầu/gián đoạn) | 25/2008/QH12 Đ16 k3 → 25/2008/QH12 Đ16 k3 | 2025-07-01 | Nhóm hỗ trợ đóng/hộ gia đình tham gia mới hoặc gián đoạn từ 3 tháng/năm tài chính: thẻ có giá trị sau 30 ngày. | Nhóm tự đóng/được hỗ trợ đóng, tham gia lần đầu hoặc gián đoạn từ 90 ngày: thẻ có giá trị sau 30 ngày. | 🟢 |
| ⬜ | BHYT-04 | Phạm vi được hưởng: khám chữa bệnh từ xa, y học gia đình, tại nhà | 25/2008/QH12 Đ21 k1 → 25/2008/QH12 Đ21 k1 | 2025-07-01 | Quỹ BHYT chi trả khám chữa bệnh, phục hồi chức năng, khám thai định kỳ, sinh con. | Bổ sung: quỹ chi trả cả khám chữa bệnh từ xa, y học gia đình và khám chữa bệnh tại nhà. | 🟢 |
| ⬜ | BHYT-05 | Mức hưởng 100% tại cơ sở cấp ban đầu (trạm y tế) | 25/2008/QH12 Đ22 k1 → 25/2008/QH12 Đ22 k1 | 2025-01-01 | Hưởng 100% khi chi phí một lần khám thấp hơn mức Chính phủ quy định và khám tại tuyến xã. | Hưởng 100% khi khám tại cơ sở cấp ban đầu (trạm y tế...) và khám ngoại trú tại phòng khám đa khoa khu vực. | 🟢 |
| ⬜ | BHYT-06 | Trái tuyến: bệnh viện tuyến tỉnh cũ (nay cấp chuyên sâu) | 25/2008/QH12 Đ22 k3 → 25/2008/QH12 Đ22 k4 | 2025-01-01 | Trái tuyến bệnh viện tuyến tỉnh: nội trú hưởng đủ mức hưởng (từ 2021); ngoại trú không được chi trả. | Tự đi khám tại bệnh viện vốn là tuyến tỉnh: nội trú hưởng 100%, ngoại trú hưởng 50% mức hưởng theo lộ trình Chính phủ. | 🟢 |
| ⬜ | BHYT-07 | Trái tuyến: điều trị nội trú tại cơ sở cấp chuyên sâu (tuyến trung ương cũ) | 25/2008/QH12 Đ22 k3 → 25/2008/QH12 Đ22 k4 | 2025-01-01 | Tự đi điều trị nội trú trái tuyến tại bệnh viện tuyến trung ương được thanh toán 40% (nhân trên mức hưởng). | Tự đi điều trị nội trú tại cơ sở cấp chuyên sâu (trừ ngoại lệ) được hưởng 40% mức hưởng. | 🟢 |
| ⬜ | BHYT-08 | Cấp cứu: khám tại bất kỳ cơ sở nào | 25/2008/QH12 Đ28 k2 → 25/2008/QH12 Đ22 k5 | 2025-01-01 | Cấp cứu được khám tại bất kỳ cơ sở nào, phải xuất trình thẻ và giấy tờ trước khi ra viện. | Cấp cứu tại bất kỳ cơ sở nào được hưởng 100% mức hưởng theo đối tượng. | 🟡 |
| ⬜ | BHYT-09 | Đăng ký và thay đổi nơi khám chữa bệnh ban đầu | 25/2008/QH12 Đ26 k2 → 25/2008/QH12 Đ26 k1 | 2025-01-01 | Được thay đổi cơ sở đăng ký khám chữa bệnh ban đầu vào đầu mỗi quý. | Đăng ký ban đầu tại cơ sở cấp ban đầu hoặc cấp cơ bản; được đổi nơi đăng ký trong 15 ngày đầu mỗi quý. | 🟢 |
| ⬜ | BHYT-10 | Chuyển tuyến / chuyển người bệnh giữa cơ sở khám chữa bệnh | 25/2008/QH12 Đ27 → 25/2008/QH12 Đ27 k1 | 2025-01-01 | Vượt khả năng chuyên môn thì cơ sở chuyển người bệnh theo quy định chuyển tuyến chuyên môn kỹ thuật. | Bỏ khái niệm chuyển tuyến; chuyển người bệnh theo yêu cầu chuyên môn và khả năng đáp ứng của cơ sở. | 🟢 |
| ⬜ | BHYT-11 | Giấy tờ xuất trình khi đi khám chữa bệnh BHYT | 25/2008/QH12 Đ28 k1 → 25/2008/QH12 Đ28 k1 | 2025-01-01 | Phải xuất trình thẻ BHYT có ảnh; thẻ chưa có ảnh thì kèm giấy tờ chứng minh nhân thân. | Xuất trình thông tin thẻ BHYT và giấy tờ nhân thân; trẻ dưới 6 tuổi chưa có thẻ dùng giấy tờ hợp pháp khác. | 🟢 |
| ⬜ | BHYT-12 | Không được hưởng: điều trị lác, cận thị, tật khúc xạ | 25/2008/QH12 Đ23 k7 → 25/2008/QH12 Đ23 k7 | 2025-07-01 | Điều trị lác, cận thị, tật khúc xạ không được BHYT chi trả, trừ trẻ em dưới 6 tuổi. | Chỉ người từ đủ 18 tuổi trở lên không được chi trả điều trị lác, tật khúc xạ; dưới 18 tuổi được hưởng. | 🟢 |

## 🟡 Ghi chú cần soát (7 dòng tin cậy trung bình + các dòng đã hiệu đính)

- **BHXH-03** 🟡 — [Hiệu đính 2026-12-14] Dẫn chiếu chuyển tiếp: Điều 141 khoản 11 Luật 41/2024 (mức lương hưu hằng tháng thấp nhất cho người đã tham gia BHXH trước 01/7/2025 có từ đủ 20 năm đóng bắt buộc) và Điều 141 khoản 13 (khi chưa bãi bỏ lương cơ sở thì mức tham chiếu bằng mức lương cơ sở). Quy định mới nằm ở Điều 141 (Quy định chuyển tiếp) khoản 11, không nằm trong Điều 66. Điều 66 Luật 41/2024 không quy định mức sàn chung — 'bỏ mức sàn chung' là suy luận từ việc không thấy quy định tương ứng, cần người duyệt xác nhận (có thể có quy định ở Nghị định hướng dẫn). Mức tham chiếu: khoản 13 Điều 141 — khi chưa bãi bỏ lương cơ sở thì mức tham chiếu bằng mức lương cơ sở (số tiền thực tế chưa đổi).
- **BHXH-06** 🟡 — [Hiệu đính 2026-12-14] Mốc chuyển tiếp: Điều 141 khoản 5 Luật 41/2024 — người đang nghỉ hưởng ốm đau do bệnh cần chữa trị dài ngày theo Luật 58/2014 tại ngày 01/7/2025 tiếp tục hưởng theo quy định cũ đến hết thời gian. Diễn giải: luật mới không còn khối 180 ngày hưởng 75% riêng cho bệnh dài ngày; 75% chỉ áp cho thời gian theo khoản 1 Điều 43 (30/40/60 ngày...), sau đó hưởng 65/55/50% theo khoản 3 Điều 45 — đây là đọc hiểu từ đối chiếu văn bản, nên người duyệt kiểm lại. Chuyển tiếp: khoản 5 Điều 141 Luật 41/2024 — người đang nghỉ hưởng ốm đau dài ngày hoặc thai sản theo Luật 58/2014 tại 01/7/2025 tiếp tục hưởng đến hết thời hạn đã được giải quyết.
- **BHXH-10** 🟡 — Luật cũ không có khoản tương ứng cho điều trị vô sinh; cu trỏ tới khoản 3 Điều 31 (ngoại lệ gần nhất về điều kiện đóng) để đối chiếu. Điều kiện chung (đủ 6 tháng trong 12 tháng trước sinh) giữ nguyên ở khoản 2 cả hai luật. Lưu ý: khoản 3 Điều 31 trong file nguồn có một số chữ ở dạng Unicode tổ hợp (NFD, vd "phải nghỉ việc"), trich_cu được cắt nguyên byte từ nguồn nên so khớp chuỗi cần KHÔNG chuẩn hoá hoặc chuẩn hoá NFC cả hai phía.
- **BHXH-13** 🟡 — Gộp 3 điểm mới (l, m, n khoản 1 Điều 2). Điểm m (chủ hộ kinh doanh) 'tham gia theo quy định của Chính phủ' — thời điểm/lộ trình áp dụng thực tế phụ thuộc Nghị định, chưa kiểm trong dữ liệu này. Luật cũ không nói rõ về lao động không trọn thời gian; 'mở rộng' với điểm l là diễn giải. Có thể tách thành 3 dòng nếu cần.
- **VL-07** 🟡 — [Hiệu đính 2026-12-14] Thêm cảnh báo cho người soạn câu hỏi: mức đóng THỰC TẾ không đổi (NĐ 374/2025/NĐ-CP Điều 4: người lao động 1%, người sử dụng lao động 1%) — không soạn câu hỏi ngụ ý mức đóng đã giảm. Mức thực tế KHÔNG đổi: NĐ 374/2025/NĐ-CP Điều 4 (hiệu lực 01/01/2026) vẫn quy định người lao động đóng bằng 1%, người sử dụng lao động 1%. Chỉ khác ở câu chữ Luật (trần 'tối đa'); dễ gây hiểu nhầm là đã giảm. Mới thêm khoản 4 Điều 33: nghỉ không lương từ 14 ngày làm việc trong tháng thì không đóng.
- **VL-10** 🟡 — Suy ra từ đối chiếu danh sách điểm: điểm n khoản 4 Điều 41 mới = 'Theo đề nghị của người lao động' (cũ điểm n khoản 3 Điều 53 = 'Bị tạm giam; chấp hành hình phạt tù'). Mới thêm điều kiện: không thông báo tình trạng thì mất bảo lưu. Cách tính thời gian bảo lưu do Chính phủ quy định (khoản 6 Điều 41).
- **BHYT-08** 🟡 — Đã kiểm: 46/2014 không sửa khoản này (Điều 1 không có khoản nào sửa Điều 28) → giữ bản gốc 2008. Ánh xạ CHÉO điều: cũ khoản 2 Điều 28 -> mới khoản 5 Điều 22 (khoản 17 Điều 1). Phần thủ tục xuất trình khi cấp cứu chuyển sang khoản 1 Điều 28 mới ('trước khi kết thúc đợt điều trị', khoản 23 Điều 1). Cả khoản 17 và 23 đều hiệu lực 01/01/2025. Còn suy luận: trước 2025, khoản 1 Điều 22 (bản 46/2014, khoản 15 Điều 1) đã cho mức hưởng đủ theo đối tượng khi khám 'theo quy định tại các điều 26, 27 và 28' — tức cấp cứu tại bất kỳ cơ sở nào vốn đã hưởng đủ mức; thay đổi 2025 chủ yếu là tách thành khoản riêng ghi rõ 100% mức hưởng. Chưa đối chiếu các luật khác có thể đã sửa Luật BHYT trong 2015–2024 (vd Luật 35/2018/QH14, Luật Cư trú 68/2020/QH14) vì không có dữ liệu.

## 📄 Hiệu lực cấp văn bản

| Duyệt | Số hiệu | Tên | Từ | Đến (ngày cuối còn hiệu lực) | Trạng thái vbpl | Ghi chú |
|---|---|---|---|---|---|---|
| ⬜ | 10/2012/QH13 | Bộ luật Lao động 2012 | 2013-05-01 | 2020-12-31 | Hết hiệu lực toàn bộ |  |
| ⬜ | 58/2014/QH13 | Luật Bảo hiểm xã hội 2014 | 2016-01-01 | 2025-06-30 | Hết hiệu lực toàn bộ |  |
| ⬜ | 38/2013/QH13 | Luật Việc làm 2013 | 2015-01-01 | 2025-12-31 | Hết hiệu lực toàn bộ | Đ54 k2 Luật 74/2025: khoản 1–3 Đ55 luật cũ (vay vốn, đánh giá kỹ năng) còn áp dụng tiếp |
| ⬜ | 45/2019/QH14 | Bộ luật Lao động 2019 | 2021-01-01 | còn hiệu lực | Hết hiệu lực một phần |  |
| ⬜ | 41/2024/QH15 | Luật Bảo hiểm xã hội 2024 (kho dùng văn bản hợp nhất 19/VBHN-VPQH/2026) | 2025-07-01 | còn hiệu lực | Hết hiệu lực một phần | VBHN đã gộp sửa đổi sau 01/7/2025: Luật Dân số 113/2025 (Đ53 k2 điểm c, hiệu lực 01/7/2026); Luật Nhà giáo 73/2025 (Đ66 k3a, hiệu lực 01/01/2026) — cần mốc phiên bản riêng |
| ⬜ | 74/2025/QH15 | Luật Việc làm 2025 | 2026-01-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 25/2008/QH12 | Luật Bảo hiểm y tế 2008 | 2009-07-01 | còn hiệu lực | Hết hiệu lực một phần | Kho có bản gốc 2008; vbpl KHÔNG có văn bản hợp nhất trước 2024 → phía 'cũ' các dòng BHYT lấy từ Luật 46/2014 (đã thêm vào kho). Ghép nội dung liền mạch theo từng Điều thuộc spec 004. |
| ⬜ | 51/2024/QH15 | Luật sửa đổi Luật Bảo hiểm y tế 2024 | 2025-07-01 | còn hiệu lực | Còn hiệu lực | Ngoại lệ Điều 3: các khoản 3, 16, 17, 21, 22, 23, 28 Điều 1 hiệu lực 01/01/2025 (khoản 16, 17 chỉ cho đối tượng đã có trong Đ12 cũ; khám từ xa/y học gia đình/khám tại nhà vẫn 01/7/2025); khoản 4 chậm nhất 01/01/2027 |
| ⬜ | 84/2015/QH13 | Luật An toàn, vệ sinh lao động | 2016-07-01 | còn hiệu lực | Hết hiệu lực một phần |  |
| ⬜ | 50/2024/QH15 | Luật Công đoàn 2024 | 2025-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 109/2025/QH15 | Luật Thuế thu nhập cá nhân 2025 | 2026-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 12/2022/NĐ-CP | NĐ xử phạt vi phạm hành chính lĩnh vực lao động, BHXH | 2022-01-17 | 2026-09-09 | Hết hiệu lực toàn bộ | Hết hiệu lực từ 10/09/2026 theo khoản 4 điều khoản thi hành NĐ 283/2026. Kho đã ghi ngày hết hiệu lực (commit d04ff4a) — chờ dựng lại kho. |
| ⬜ | 135/2020/NĐ-CP | NĐ quy định về tuổi nghỉ hưu | 2021-01-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 145/2020/NĐ-CP | NĐ hướng dẫn BLLĐ về điều kiện lao động và quan hệ lao động | 2021-02-01 | còn hiệu lực | Hết hiệu lực một phần |  |
| ⬜ | 157/2025/NĐ-CP | NĐ hướng dẫn Luật BHXH (BHXH tự nguyện) | 2025-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 158/2025/NĐ-CP | NĐ hướng dẫn Luật BHXH về BHXH bắt buộc | 2025-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 159/2025/NĐ-CP | NĐ hướng dẫn Luật BHXH | 2025-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 162/2026/NĐ-CP | NĐ điều chỉnh lương hưu, trợ cấp BHXH | 2026-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 176/2025/NĐ-CP | NĐ trợ cấp hưu trí xã hội | 2025-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 219/2025/NĐ-CP | NĐ người lao động nước ngoài làm việc tại Việt Nam | 2025-08-07 | 2026-12-04 | Hết hiệu lực toàn bộ | Hết hiệu lực từ 05/12/2026 theo Điều 36 khoản 2 NĐ 393/2026. Kho đã ghi ngày hết hiệu lực (commit d04ff4a) — chờ dựng lại kho. |
| ⬜ | 253/2026/NĐ-CP | NĐ hướng dẫn Luật Thuế TNCN | 2026-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 293/2025/NĐ-CP | NĐ lương tối thiểu | 2026-01-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 374/2025/NĐ-CP | NĐ hướng dẫn Luật Việc làm về BHTN | 2026-01-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 88/2020/NĐ-CP | NĐ hướng dẫn Luật ATVSLĐ về BH tai nạn lao động, bệnh nghề nghiệp | 2020-09-15 | còn hiệu lực | Hết hiệu lực một phần |  |
| ⬜ | 10/2020/TT-BLĐTBXH | TT hướng dẫn BLLĐ | 2021-01-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 60/2025/TT-BYT | TT bệnh nghề nghiệp được hưởng BHXH | 2026-02-15 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 87/2026/TT-BTC | TT hướng dẫn Luật Thuế TNCN | 2026-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 283/2026/NĐ-CP | NĐ xử phạt vi phạm hành chính lĩnh vực lao động, BHXH (thay NĐ 12/2022) | 2026-09-10 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 393/2026/NĐ-CP | NĐ người lao động nước ngoài làm việc tại Việt Nam (thay NĐ 219/2025) | 2026-12-05 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 46/2014/QH13 | Luật sửa đổi Luật Bảo hiểm y tế 2014 | 2015-01-01 | còn hiệu lực | Hết hiệu lực một phần | Có lộ trình áp dụng nhiều mốc (xem ghi chú các dòng BHYT). |
| ⬜ | 188/2025/NĐ-CP | NĐ hướng dẫn Luật Bảo hiểm y tế | 2025-08-15 | còn hiệu lực | Còn hiệu lực | Một số quy định có hiệu lực 01/07/2025 hoặc chỉ áp dụng đến hết 31/12/2025 — đọc điều khoản thi hành khi dùng. |
| ⬜ | 113/2025/QH15 | Luật Dân số 2025 (sửa Điều 53 Luật BHXH 2024) | 2026-07-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 73/2025/QH15 | Luật Nhà giáo 2025 (bổ sung Điều 66 khoản 3a Luật BHXH 2024) | 2026-01-01 | còn hiệu lực | Còn hiệu lực |  |
| ⬜ | 84/2025/QH15 | Luật Thanh tra 2025 (bỏ cụm từ 'thanh tra' trong Luật BHXH 2024 — Điều 62 khoản 1 điểm s) | 2025-07-01 | còn hiệu lực | Còn hiệu lực | Chỉ sửa câu chữ, không tạo dòng thay đổi nội dung. Lưu ý: Luật Dân số 113/2025 ghi nhầm số hiệu Luật BHXH là '41/2024/QH14'. |
| ⬜ | 52/2026/QH16 | Luật sửa đổi BLLĐ, Luật Lưu trữ, Luật Bình đẳng giới… | 2027-03-01 | còn hiệu lực | Chưa có hiệu lực | Đã ban hành, CHƯA nạp vào kho — thêm cùng spec 004 (cần lọc theo ngày áp dụng). |
| ⬜ | 53/2026/QH16 | Luật sửa đổi Luật Bảo hiểm xã hội | 2027-03-01 | còn hiệu lực | Chưa có hiệu lực | Đã ban hành, CHƯA nạp vào kho — thêm cùng spec 004 (cần lọc theo ngày áp dụng). |
