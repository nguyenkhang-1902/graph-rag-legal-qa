# Research - 004 temporal versioning

## 📜 Lịch sử danh mục nguồn

Chuyển từ comment trong `scripts/fetch_bhxh_corpus.py` (nay đọc từ `data/corpus_manifest.json`).

```text
 --- Luat truc tiep (3 che do) ---
 Trang VBHN co "Ngay co hieu luc: --" -> override bang su that trong
 chinh van ban: "co hieu luc ke tu ngay 01/7/2025".
 --- Nghi dinh/Thong tu huong dan Luat BHXH 2024 (2025) ---
 --- Luat lien quan ---
 Luat Viec lam 2025 (74/2025/QH15) - hieu luc 01/01/2026, THAY THE
 Luat Viec lam 2013 (38/2013/QH13, da het hieu luc toan bo - phat
 hien qua scripts/check_corpus_freshness.py 2026-08-26). BH that
 nghiep: dieu kien Dieu 38, muc huong Dieu 39, doi tuong Dieu 31.
 --- Mo rong dot 2 (2026-08-22): van ban hien hanh bo sung ---
 ND 162/2026 dieu chinh luong huu (+8% tu 01/7/2026), THAY THE ND
 75/2024 (+15% tu 01/7/2024, da het hieu luc toan bo - phat hien
 qua check_corpus_freshness 2026-08-27).
 (Da GO TT 20/2023/TT-BLĐTBXH: he so dieu chinh tien luong dong BHXH cho
  NAM 2024 - het hieu luc toan bo (phat hien qua check_corpus_freshness
  2026-09), chua co ban 2025/2026 ro tren vbpl, 0 cau eval. Them lai khi
  co TT he so moi.)
 --- Mo rong dot 3 (2026-08-23): lao dong - tien luong ---
 --- Mo rong dot 4 (2026-12-10): cau hoi pho thong ngoai BHXH ---
 URL lay qua discover_vbpl (xac minh that, trang thai ghi ben canh).
```

## 🗓️ T010 — Thế hệ luật liền trước, ngày hiệu lực, đích sửa đổi (2026-12-14)

Nguồn: văn bản gốc trên vbpl.vn (fetch bằng `scripts/fetch_bhxh_corpus.py`, URL tìm bằng
`search_vbpl(..., search_in="number")`), đọc **điều hiệu lực của chính văn bản** và đối chiếu
**tab "Thuộc tính"**. Không dùng catalog eval độc lập.

### Văn bản thêm mới (8)

| doc_id | Hiệu lực | Nguồn ngày | `thay_the_boi` | Căn cứ thay thế (văn bản thay thế tự ghi) |
|---|---|---|---|---|
| 58-2014-qh13 (Luật BHXH 2014) | 2016-01-01 | Điều 124.1 + Thuộc tính (hết HL 01/07/2025) | 41-2024-qh15 | VBHN 41/2024 Điều 140.2: Luật 58/2014 hết hiệu lực khi Luật này có hiệu lực |
| 10-2012-qh13 (BLLĐ 2012) | 2013-05-01 | Điều 240.1 + Thuộc tính (hết HL 01/01/2021) | 45-2019-qh14 | BLLĐ 2019 Điều 220: "Bộ luật Lao động số 10/2012/QH13 hết hiệu lực…" |
| 38-2013-qh13 (Luật Việc làm 2013) | 2015-01-01 | Điều 61.1 + Thuộc tính (hết HL 01/01/2026) | 74-2025-qh15 | Luật 74/2025 Điều 54.2 (trừ chuyển tiếp khoản 1–3 Điều 55) |
| 46-2014-qh13 (sửa Luật BHYT) | 2015-01-01 | Điều 2.1 + Thuộc tính | — | `sua_doi {"1": "25-2008-qh12"}` |
| 53-2026-qh16 (sửa Luật BHXH) | 2027-03-01 | Điều 2.1 + Thuộc tính ("Chưa có hiệu lực") | — | `sua_doi {"1": "41-2024-qh15"}` |
| 115-2015-nd-cp (BHXH bắt buộc) | 2016-01-01 | Điều 29.1 + Thuộc tính (hết HL 01/07/2025) | 158-2025-nd-cp | NĐ 158/2025 Điều 44.2.a |
| 05-2015-nd-cp (hướng dẫn BLLĐ 2012) | 2015-03-01 | Điều 37.1 + Thuộc tính | 145-2020-nd-cp | NĐ 145/2020 Điều 114.2.b (bãi bỏ cả NĐ 05/2015 và NĐ 148/2018 sửa nó) |
| 28-2015-nd-cp (BHTN) | 2015-05-01 | Điều 41.1 + Thuộc tính (hết HL 01/01/2026) | 374-2025-nd-cp | NĐ 374/2025 Điều 45.2.a (cùng NĐ 61/2020 sửa nó) |

Ghi chú từng văn bản:
- VBHN 19/VBHN-VPQH (ngày 12/02/2026) — bản đang dùng cho 41-2024-qh15 — **chưa** chứa Luật 53/2026/QH16
  (thông qua 21/11/2026), nên khai `sua_doi` cho 53/2026 không bị áp hai lần.
- 58/2014: điểm b khoản 1 và khoản 2 Điều 2 chỉ có hiệu lực từ **2018-01-01**; 115/2015: điểm b khoản 1 Điều 2
  cũng từ 2018-01-01. Manifest chỉ có ngày theo **Điều** (`ngay_hieu_luc_dieu`), không theo khoản → để
  ngày của cả Điều 2 là 2016-01-01 (đặt 2018 sẽ làm mất cả Điều 2 trong 2016–2017). Sai lệch đã biết.
- 28/2015: "Các chế độ … được thực hiện từ ngày 01 tháng 01 năm 2015" (hồi tố) — giữ ngày hiệu lực 2015-05-01.
- 05/2015: tab Thuộc tính ghi "Hết hiệu lực một phần", không có ngày hết hiệu lực; nhưng văn bản thay thế
  NĐ 145/2020 Điều 114.2.b bãi bỏ **toàn bộ** NĐ 05/2015 từ 2021-02-01 → dùng văn bản chính thức.
- Không có văn bản nào trong bảng brief bị loại: cả 3 nghị định thay thế đều xác minh được.

### Ngày hiệu lực bổ sung cho 13 văn bản đang có (điền tay `ngay_hieu_luc`)

Sidecar Thuộc tính trong `data/raw/bhxh` của các văn bản này rỗng; fetch lại Thuộc tính vào thư mục tạm
(không ghi đè raw) để đối chiếu — **13/13 khớp** điều hiệu lực trong văn bản.

| doc_id | Ngày | Điều hiệu lực |
|---|---|---|
| 157-2025-nd-cp, 158-2025-nd-cp, 159-2025-nd-cp, 176-2025-nd-cp | 2025-07-01 | khoản 1 điều hiệu lực (158: Điều 44.1) |
| 45-2019-qh14 | 2021-01-01 | Điều 220.1 |
| 145-2020-nd-cp | 2021-02-01 | Điều 114.1 |
| 374-2025-nd-cp | 2026-01-01 | Điều 45.1 |
| 293-2025-nd-cp | 2026-01-01 | khoản 1 điều hiệu lực |
| 60-2025-tt-byt | 2026-02-15 | khoản 1 điều hiệu lực |
| 88-2020-nd-cp | 2020-09-15 | khoản 1 điều hiệu lực |
| 162-2026-nd-cp | 2026-07-01 | Điều 5.1 |
| 12-2022-nd-cp | 2022-01-17 | khoản 1 điều hiệu lực |
| 219-2025-nd-cp | 2025-08-07 | khoản 1 điều hiệu lực |

⚠️ Phát hiện khi đối chiếu Thuộc tính (ngoài phạm vi T010, **chưa** sửa manifest — cần quyết định):
- **NĐ 12/2022**: "Hết hiệu lực toàn bộ", ngày hết hiệu lực **10/09/2026**.
- **NĐ 219/2025**: "Hết hiệu lực toàn bộ", ngày hết hiệu lực **05/12/2026**.
- **NĐ 293/2025**: còn hiệu lực, ngày hết hiệu lực **01/01/2027** (đã có văn bản thay thế lương tối thiểu).
→ Kho đang phục vụ 2 nghị định đã hết hiệu lực như văn bản hiện hành. Cần tìm văn bản thay thế rồi khai
`thay_the_boi` (hoặc `ngay_het_hieu_luc`) — chạy `scripts/check_corpus_freshness.py`.

### Khai báo `sua_doi`

| Văn bản | Điều | Đích |
|---|---|---|
| 51-2024-qh15 | 1 | 25-2008-qh12 |
| 46-2014-qh13 | 1 | 25-2008-qh12 |
| 53-2026-qh16 | 1 | 41-2024-qh15 |

Điều có tiêu đề "Sửa đổi, bổ sung…/Bãi bỏ…" **không** khai (`suspect_amending` còn 9, đều có lý do):

| Điều | Lý do không khai |
|---|---|
| 41-2024-qh15 Điều 139 | Sửa **nhiều** văn bản trong một Điều: khoản 1 → Luật ATVSLĐ 84/2015 (có trong kho), khoản 2 → Luật Việc làm 38/2013 (có), khoản 3 → Luật Người cao tuổi 39/2009 (không có). `sua_doi` chỉ cho 1 đích/Điều → khai 1 đích sẽ áp sai các khoản kia (vd "Bãi bỏ khoản 2 Điều 17" sẽ xoá nhầm Điều 17 của đích) |
| 45-2019-qh14 Điều 219 | Nhiều đích: khoản 1 → Luật BHXH 58/2014 (Điều 54, 55, khoản 1 Điều 73), khoản 2 → BLTTDS 92/2015 (không có). Cùng lý do trên |
| 158-2025-nd-cp Điều 43 | Nhiều đích: khoản 1 → NĐ 88/2020 (có), khoản 2 → NĐ 58/2020 (không có) |
| 74-2025-qh15 Điều 53 | Sửa Luật Phí và lệ phí 97/2015 — không có trong kho |
| 51-2024-qh15 Điều 2 | Sửa Luật 30/2023/QH15 (Lực lượng bảo vệ ANTT ở cơ sở) — không có trong kho |
| 45-2019-qh14 Điều 33, 82; 10-2012-qh13 Điều 35, 77 | Dương tính giả: điều nội dung ("Sửa đổi, bổ sung hợp đồng lao động/thỏa ước lao động tập thể"), không sửa văn bản khác |

Khoảng trống phiên bản do giới hạn trên (cần quyết định — đề xuất cho phép khoá `sua_doi` theo khoản,
vd `"219.1": "58-2014-qh13"`, đổi code ở task sau):
- 58/2014 Điều 54, 55, khoản 1 Điều 73 không có phiên bản mới từ 2021-01-01 (BLLĐ 2019 Điều 219.1).
- 84/2015 Điều 42, 43, 44, 49, 53 và 38/2013 Điều 57 không có phiên bản mới từ 2025-07-01 (41/2024 Điều 139).
- 88/2020 Điều 2, 11, 39 không có phiên bản mới từ 2025-07-01 (158/2025 Điều 43.1).
- 84/2015 Điều 92.2 tuyên bố Mục 3 Chương III, khoản 4 Điều 84, … các điều 104–107, 116, 117 của Luật 58/2014
  **hết hiệu lực từ 2016-07-01** — nằm trong điều hiệu lực, không phải điều "Sửa đổi" → parser không đọc được
  dạng "… hết hiệu lực"; manifest không có ngày hết theo Điều. Các Điều đó của 58/2014 vẫn mở tới 2025-07-01.
- 25/2008 còn được sửa bởi Luật 32/2013, 97/2015, 35/2018, 68/2020 (không có trong kho) — chỉ thêm 46/2014 theo phán quyết.
- 51/2024 Điều 3.2: các khoản 3, 16, 17, 21, 22, 23, 28 Điều 1 có hiệu lực **2025-01-01** (sớm hơn 2025-07-01);
  `ngay_hieu_luc_dieu` chỉ theo Điều → cả Điều 1 lấy 2025-07-01.

### Dry-run `build_all_versions` (offline)

| | Trước T010 | Sau T010 |
|---|---|---|
| versions | 508 | 1791 |
| errors | 13 | 12 |
| unparsed | 0 | 12 |
| suspect_amending | 4 | 9 |

13 lỗi "thieu ngay hieu luc" đã hết. **12 lỗi còn lại** đều do parser `app/temporal/amendments.py` (không sửa
trong T010 theo phán quyết) — cần task sửa parser:

| Lỗi | Gốc |
|---|---|
| `25-2008-qh12_dieu-7a` ×1, `_dieu-7c` ×4 không tồn tại (51/2024 sửa 7a, 7c) | 46/2014 "Bổ sung các điều 7a, 7b và 7c vào sau Điều 7" → unparsed (regex chỉ nhận "Điều" số ít) |
| `_dieu-2 khoan 8`, `_dieu-43 khoan 8` không tồn tại | 46/2014 "Sửa đổi, bổ sung khoản 1; bổ sung khoản 7 và khoản 8 Điều 2/43" → unparsed (tiêu đề ghép bằng ";") |
| `_dieu-8 khoan 3` không tồn tại ×2 (46/2014 và 51/2024) | 46/2014 "Sửa đổi, bổ sung khoản 2; bổ sung khoản 3 Điều 8" → parse **sai** thành *replace* khoản 3 (phải là *insert*) |
| `_dieu-23 khoan 7` không tồn tại (51/2024) | 46/2014 "Bãi bỏ khoản 10 và khoản 12 Điều 23; sửa đổi, bổ sung khoản 7 và khoản 9 Điều 23" → parse **sai** thành *bãi bỏ* cả khoản 7, 9 |
| `_dieu-29`, `_dieu-48` "khong thay doi noi dung" (51/2024) | Thay cụm "tổ chức bảo hiểm y tế" nhưng gốc viết hoa đầu câu "Tổ chức bảo hiểm y tế" → so khớp phân biệt hoa/thường |

`unparsed` (12, nguyên văn):

```text
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung khoản 1; bổ sung khoản 7 và khoản 8 Điều 2 như sau:
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung khoản 3; bổ sung khoản 10 Điều 6 như sau:
46-2014-qh13_dieu-1 | Bổ sung các điều 7a, 7b và 7c vào sau Điều 7 như sau:
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung khoản 3 và khoản 5 Điều 16 như sau:
46-2014-qh13_dieu-1 | Bổ sung điểm c khoản 1 Điều 20 như sau:
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung điểm a khoản 2 và khoản 4 Điều 25 như sau:
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung khoản 2; bổ sung khoản 5 Điều 31 như sau:
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung khoản 1; bổ sung khoản 3 Điều 34 như sau:
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung khoản 2 và khoản 10 Điều 41 như sau:
46-2014-qh13_dieu-1 | Sửa đổi, bổ sung khoản 2; bổ sung khoản 7 và khoản 8 Điều 43 như sau:
53-2026-qh16_dieu-1 | Sửa đổi, bổ sung tên Điều như sau:
53-2026-qh16_dieu-1 | Bổ sung các khoản 7, 8 và 9 vào sau khoản 6 Điều 137 như sau:
```

🚨 **Parse sai âm thầm** (không vào `errors`/`unparsed`, chỉ thấy khi soi bản vá) — nguy hiểm hơn unparsed:
- 46/2014 khoản 14: "Bãi bỏ điểm b khoản 1 Điều 21; sửa đổi, bổ sung điểm c khoản 1 và khoản 2 Điều 21" → sinh
  *bãi bỏ* điểm b, điểm c khoản 1 **và điểm c khoản 2** Điều 21 (đúng: chỉ bãi bỏ điểm b; sửa điểm c và khoản 2).
- 46/2014 khoản 16 (Điều 23): bãi bỏ nhầm khoản 7, 9 (xem bảng lỗi).
- 53/2026 khoản 33.a "Bãi bỏ các điểm d, đ và e khoản 1 Điều 139" → chỉ bãi bỏ điểm **d** (mất đ, e).
- 53/2026 khoản 33.c "Bãi bỏ các Điều 24, 27, 29, 47, … 112 và 113" → chỉ bãi bỏ Điều **24** (mất 23 Điều).
- 53/2026 khoản 34.c "điểm c khoản 1 và điểm b khoản 2 Điều 65" → sinh điểm c khoản 2 (đúng: điểm b khoản 2).
- 51/2024 khoản 35.a "tên Điều và khoản 5 Điều 40" → bỏ sót tên Điều 40.

### `TEMPORAL_COVERAGE_START`

= **2016-01-01** — ngày hiệu lực muộn nhất trong các luật nền thế hệ cũ đã thêm (58/2014: 2016-01-01;
38/2013: 2015-01-01; 10/2012: 2013-05-01). Đã ghi vào `.env.v2.example` (khớp mặc định `app/config.py`).
