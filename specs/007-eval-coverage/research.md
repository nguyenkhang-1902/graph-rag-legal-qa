# Research: 007 — Bộ đề sản phẩm & độ phủ kho

## 🔎 T001 — Spike nguồn câu thật (đang làm, 2026-12-26)

### Truy cập
| Cách truy cập | Kết quả |
|---|---|
| Từ mạng phát triển: curl, công cụ fetch, tab Chrome do agent mở | ❌ Reset kết nối (cả trang Hỏi–Đáp lẫn robots.txt). Các trang .gov.vn khác (chinhphu.vn, vbpl.vn, pbgdpl.gov.vn) vào bình thường |
| Chrome của Khang (ảnh chụp 2026-12-26) | ✅ Vào được trang Hỏi–Đáp |

→ ⚠️ **Không chạy được crawler từ máy phát triển.** Nếu thu tự động thì phải chạy từ mạng/trình duyệt truy cập được.

### Cấu trúc trang Hỏi–Đáp (từ ảnh chụp)
- 2 tab: **"Phản ánh, kiến nghị đã trả lời"** và **"Hỏi – đáp đã trả lời"** → lấy được riêng câu đã có trả lời.
- Bộ lọc tìm kiếm: tiêu đề, người gửi, nội dung, **lĩnh vực**, **từ ngày – đến ngày** → lọc được đúng cửa sổ từ 01/7/2025 theo từng lĩnh vực.
- Câu hỏi do các đơn vị nghiệp vụ của BHXH Việt Nam trả lời.
- **10 chuyên mục** của trang và cách map sang 10 chủ đề của spec:

| Chuyên mục trang | Chủ đề spec |
|---|---|
| Ốm đau, thai sản | `om_dau_thai_san` |
| Tai nạn lao động, bệnh nghề nghiệp | `tnld_bnn` |
| Hưu trí, tử tuất | `huu_tri_tu_tuat` |
| Bảo hiểm y tế | `bhyt` |
| BHXH tự nguyện | `bhxh_tu_nguyen` |
| BHXH một lần | `bhxh_mot_lan_bao_luu` |
| BH thất nghiệp | `that_nghiep` |
| Thu – nộp BHXH, BHYT, BHTN | ⚠️ **chưa có chủ đề tương ứng** |
| Sổ BHXH – Thẻ BHYT | ⚠️ **chưa có chủ đề tương ứng** |
| Câu hỏi khác | map từng câu |

- ⚠️ 3 chủ đề của spec **không có chuyên mục** trên trang này: `hop_dong_lao_dong`, `tien_luong_lam_them_nghi_phep`, `thue_tncn` → cần nguồn khác.

### Điều khoản sử dụng
- Chân trang: "©2016 – 2017 – Bản quyền thuộc về Bảo hiểm xã hội Việt Nam" và yêu cầu **ghi rõ nguồn** "Cổng thông tin điện tử BHXH Việt Nam" hoặc "baohiemxahoi.gov.vn" khi phát hành lại thông tin.
- Chưa thấy dòng cấm thu thập tự động ở chân trang. Chưa đọc được robots.txt.
- → Áp dụng: mỗi câu lưu URL nguồn; README/báo cáo bộ đề ghi nguồn theo đúng câu chữ trên.

### Còn thiếu
- [ ] robots.txt (Khang mở trên Chrome truy cập được).
- [ ] 10 câu "Đã trả lời" mẫu: câu trả lời có dẫn văn bản căn cứ không, có ngày đăng không.
- [ ] Ước lượng số câu đã trả lời từ 01/7/2025 theo lĩnh vực (dùng bộ lọc ngày).
- [ ] Nguồn cho 3 chủ đề lao động / tiền lương / thuế TNCN.
- [ ] Quyết định crawler hay bán thủ công.
