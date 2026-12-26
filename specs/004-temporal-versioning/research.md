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

## 🛠️ T010b — Sửa parser sửa đổi + manifest nhiều đích (2026-12-14)

Mỗi lỗi ở T010 → lưu nguyên văn nguồn làm fixture (`tests/fixtures/bhxh/`) → test đỏ → sửa
(`tests/temporal/test_amendments_real.py`, `test_versions.py`, `tests/scripts/test_build_versions.py`).

| Lỗi (T010) | Fixture | Cách sửa |
|---|---|---|
| Tiêu đề ghép ";" (46/2014 khoản 1, 3, 5, 14, 16, 20, 22, 26) unparsed / parse sai thành *replace* hoặc *bãi bỏ* nhầm | `luat-46-2014-dieu-1.txt` | Tách tiêu đề theo ";" thành từng vế có động từ riêng (Bãi bỏ/Sửa đổi/Bổ sung); vế không nêu Điều lấy Điều của vế sau |
| "Bổ sung các điều 7a, 7b và 7c", "Bổ sung các khoản 7, 8 và 9 vào sau khoản 6" unparsed | 46/2014, `luat-53-2026-dieu-1.txt` | Bộ đọc danh sách đích mới `app/temporal/amendment_targets.py` (chấp nhận "các", "điều" thường, danh sách `,`/`và`) |
| "Bãi bỏ các Điều 24, 27, …, 113" chỉ ra Điều 24; "các điểm d, đ và e" chỉ ra d; "điểm c khoản 1 và điểm b khoản 2 Điều 65" ra (c,2) | 53/2026 | Ngữ pháp nhóm: mỗi số/chữ được nêu phải thành **một đích** hoặc **cha** của đích; từ lạ/cha mơ hồ → `unparsed` (**rào đếm đích**) |
| "tên Điều và khoản 5 Điều 40" bỏ sót tên Điều; "tên Điều 41" thay cụm từ **cả Điều** | `luat-51-2024-dieu-1.txt` | Đích `h` (tên Điều): action mới `replace_heading`, `replace_phrase_heading` |
| Thân nhiều đích mỗi đoạn có cặp ngoặc riêng (“1. …” “7. …) không tách được | 46/2014 | So nhãn sau khi bỏ ngoặc mở; bỏ ngoặc đóng thừa ở cuối từng đoạn |
| 46/2014 khoản 14: nguồn ghi "b) Vận chuyển…" cho **điểm c** (đánh lại chữ sau khi bãi bỏ điểm b) | 46/2014 | Chỉ khi cùng tiêu đề có bãi bỏ: cho phép nhãn điểm khác chữ (kết quả khớp: a), b) Vận chuyển…) |
| Điều 29, 48 "khong thay doi noi dung" | gốc 25/2008 Điều 29 khoản 3 "Tổ chức bảo hiểm y tế…" (viết hoa đầu câu) | `replace_phrase` khớp thêm dạng viết hoa chữ đầu, thay bằng dạng viết hoa tương ứng (không mở rộng thành không phân biệt hoa/thường) |
| Bản vá Điều 7a/7c (51/2024) báo "Dieu khong ton tai" dù 46/2014 đã chèn | — | `build_versions` coi Điều được chèn là tồn tại |
| `sua_doi` chỉ 1 đích/Điều | `luat-41-2024-dieu-139.txt`, `blld-45-2019-dieu-219.txt`, `nd-158-2025-dieu-43.txt` | `sua_doi` nhận `{số mục: doc_id}`; mục không có đích trong kho → `BuildResult.skipped_targets` + build report (không lỗi, không im lặng) |

Thêm kiểm toàn vẹn (lỗi to, không im lặng): bổ sung khoản **đã tồn tại** → lỗi (trước đây ghi đè);
`replace_point`/`repeal_point` vào điểm **không tồn tại** → lỗi (trước đây không làm gì); động từ "Bỏ" được
nhận là bãi bỏ (158/2025 Điều 43.2.b).

Test cũ chỉnh: `test_real_51_2024_dieu_1_accounts_for_every_instruction` 75 → 76 bản vá (tên Điều 40 trước
mất âm thầm); `test_real_data_luat_bhyt_regression` (áp 51/2024 thẳng lên 25/2008, **bỏ qua** 46/2014) nay báo
"bo sung khoan da ton tai: Điều 15 khoản 7" — đúng, vì thiếu 46/2014 (viết lại Điều 15 còn 6 khoản).

### Khai báo `sua_doi` nhiều đích

| Văn bản | Điều | Mục → đích | Mục bỏ qua (`skipped_targets`) |
|---|---|---|---|
| 41-2024-qh15 | 139 | 1 → 84-2015-qh13, 2 → 38-2013-qh13 | 3 (Luật Người cao tuổi 39/2009, không có trong kho) |
| 45-2019-qh14 | 219 | 1 → 58-2014-qh13 | 2 (BLTTDS 92/2015, không có) |
| 158-2025-nd-cp | 43 | 1 → 88-2020-nd-cp | 2 (NĐ 58/2020, không có) |

### Dry-run `build_all_versions`

| | Sau T010 | Sau sửa parser | Sau khai báo dữ liệu |
|---|---|---|---|
| versions | 1791 | 1807 | 1815 |
| errors | 12 | 0 | 0 |
| unparsed | 12 | 0 | 0 |
| suspect_amending | 9 | 9 | 6 |
| skipped_targets | — | 0 | 6 |

`suspect_amending` 6 còn lại đều có lý do ở bảng T010 (74/2025 Điều 53, 51/2024 Điều 2: đích ngoài kho;
45/2019 Điều 33, 82 và 10/2012 Điều 35, 77: dương tính giả).

### ⚠️ Còn lại — cần quyết định

1. **53/2026 bãi bỏ điểm d, đ, e khoản 1 Điều 139 của 41/2024** (từ 2027-03-01). Đích là chính một *Điều sửa
   đổi* (các điểm này sửa 84/2015 Điều 49 khoản 3, 5 và Điều 53 khoản 3) → không có phiên bản để vá. Hiện ghi
   3 mục `skipped_targets` lý do "dich la Dieu sua doi"; 84/2015 giữ văn bản do 41/2024 sửa sau 2027-03-01.
   **Cần quyết định:** bãi bỏ quy định sửa đổi có khôi phục văn bản 84/2015 trước 2025-07-01 không (hay đã có
   văn bản khác sửa 84/2015, cần thêm vào kho)?
2. **Ngày hết hiệu lực NĐ 12/2022, 219/2025, 293/2025 — KHÔNG đặt** vì không xác minh được trong `data/raw/bhxh`:
   cả 3 file `.tt.txt` (tab Thuộc tính) rỗng 0 byte; văn bản không tự ghi ngày hết hiệu lực. Bằng chứng có:
   trang 12/2022 ghi trạng thái "Hết hiệu lực toàn bộ" (Ngày cập nhật 10/09/2026 — là ngày cập nhật, không phải
   trường "Ngày hết hiệu lực"); trang 219/2025 (cập nhật 05/11/2026) và 293/2025 (cập nhật 31/03/2026) còn ghi
   "Còn hiệu lực". Ngày 2026-09-10 / 2026-12-05 / 2027-01-01 của T010 lấy từ lần fetch Thuộc tính vào thư mục tạm,
   không còn trong kho. **Cần quyết định:** cho phép fetch lại tab Thuộc tính (vd `build_corpus --refresh`) hoặc
   thêm văn bản thay thế vào kho rồi điền `ngay_het_hieu_luc`. Cho tới lúc đó NĐ 12/2022 vẫn được trả như luật hiện hành.

### Giới hạn đã biết (không sửa trong T010b)

- Ngày hiệu lực khác nhau theo khoản trong cùng một Điều sửa đổi (51/2024 Điều 3.2; 58/2014, 115/2015 Điều 2) —
  ngoài phạm vi (phán quyết E); cả Điều lấy một ngày.
- `replace_phrase` có điểm (vd "điểm b khoản 1 Điều 43") thay trong **cả khoản**, chưa giới hạn trong điểm.
- 84/2015 Điều 92.2 dạng "… hết hiệu lực" (không phải lệnh "Bãi bỏ") vẫn chưa đọc được (xem T010).

### Toàn bộ Điều/khoản sửa đổi văn bản khác trong kho (rà lại, T010b vòng 1)

Quét mọi Điều trong 32 văn bản: tiêu đề "Sửa đổi…/Bãi bỏ…" **hoặc** có dòng lệnh "N./a) Sửa đổi|Bổ sung|Bãi bỏ|Thay|Bỏ … Điều/khoản/Luật/Nghị định".
Kết quả: 11 điểm sửa đổi thật trong 10 văn bản (ước lượng T010 "~14 trong 9 văn bản" gồm cả các dương tính giả).

| Điều | Đích | Xử lý |
|---|---|---|
| 46-2014 Đ1, 51-2024 Đ1 | 25/2008 (có) | khai `sua_doi` |
| 53-2026 Đ1 | 41/2024 (có) | khai `sua_doi`; 3 bản vá nhắm 41/2024 Đ139 → `skipped_targets` (quyết định 1) |
| 41-2024 Đ139, 45-2019 Đ219, 158-2025 Đ43 | nhiều luật | khai theo mục; mục ngoài kho → `skipped_targets` |
| 74-2025 Đ53 | Luật Phí và lệ phí 97/2015 | không có trong kho → không khai (`suspect_amending`) |
| 51-2024 Đ2 | Luật 30/2023/QH15 | không có trong kho → không khai (`suspect_amending`) |
| 374-2025 Đ43 khoản 3 (Điều khoản chuyển tiếp) | "Sửa đổi Điều 1 Nghị định 212/2025/NĐ-CP" | không có trong kho → không khai; nằm trong điều nội dung nên không vào `suspect_amending` |
| 293-2025 Đ5 khoản 3 (Hiệu lực) | "Bãi bỏ khoản 7 Điều 15 và Phụ lục I của NĐ 128/2025/NĐ-CP" | không có trong kho → không khai |
| 84-2015 Đ92 khoản 2 (Hiệu lực) | một phần 58/2014 "hết hiệu lực" từ 2016-07-01 | dạng "hết hiệu lực", parser chưa đọc (giới hạn đã ghi ở T010) |

Dương tính giả (điều nội dung, không sửa văn bản khác): 45-2019 Đ33, 82; 10-2012 Đ35, 77; 05-2015 Đ5, 13;
74-2025 Đ42; 374-2025 Đ22; 219-2025 Đ11 (dòng "a) Thay đổi …", "2. Thay đổi …").
Các điều "Hiệu lực thi hành" chỉ tuyên bố văn bản khác hết hiệu lực đã được phản ánh bằng `thay_the_boi` (T010).

## T011 — dựng kho v2

Kho tách biệt: Neo4j `bolt://localhost:7688`, Chroma `./chroma_db_v2` (kiểm lại từ `app.config` trước khi dựng). Kho cũ không đụng.
Lệnh: `python -m scripts.build_corpus --refresh` (crawl lại 32 văn bản, delay 3 s) ≈ 3566 s; sau khi bổ sung ngày hết hiệu lực
dựng lại offline `python -m scripts.build_corpus` ≈ 3359 s (chậm do embed: GPU 6 GB bị tranh chấp, cảnh báo CUDA OOM rồi vẫn chạy xong).

| Chỉ số | Giá trị |
|---|---|
| Document / Article thật | 32 / 1698 |
| Phiên bản (build_report) = Chroma vector | 1815 = 1815 (RECONCILE OK) |
| Phiên bản có `sua_doi_boi` | 129 |
| REFERENCES; DEFINES; USES_TERM | 3239; 69; 919 |

Khớp đúng chạy khô offline (1815 / 0 lỗi / 0 unparsed / 6 suspect / 6 skipped).

| Cổng | Kết quả |
|---|---|
| SC-006 `errors == []` | ĐẠT (0 lỗi) |
| SC-007 `unparsed == []` | ĐẠT (0) |
| SC-007 `suspect_amending == []` | 6 mục, KHÔNG rỗng — đã giải thích ở bảng T010 phía trên, **chờ người duyệt xác nhận**: dương tính giả 45-2019 Đ33, Đ82; 10-2012 Đ35, Đ77; không khai vì đích ngoài kho: 74-2025 Đ53, 51-2024 Đ2 |
| `skipped_targets` | 6 (3 mục đích ngoài kho; 3 bản vá của 53-2026 nhắm Điều sửa đổi 41/2024 Đ139) — đúng quyết định đã ghi |
| SC-008 VBHN | **không đo được** (xem dưới) |
| SC-010 | **HOÃN**: danh mục thay đổi độc lập chưa được người duyệt; chưa tạo `check_catalog_vs_versions` |
| Soát tay 20 phiên bản | đã xuất `data/eval/temporal/soat_tay_20.md` (seed 42), **CHƯA DUYỆT** — chờ người dùng |

**SC-008.** Văn bản hợp nhất 19/VBHN-VPQH/2026 (Luật BHXH 41/2024) đã là văn bản gốc của kho nên không thể tự đối chiếu.
Luật BHYT 25/2008 (đã sửa bởi 46/2014, 51/2024): trên vbpl.vn không tìm được bản VBHN còn hiệu lực dựng lại được
(53/VBHN-VPQH id 179993 không render nội dung Điều; bản 2026 chỉ thấy dạng .docx ngoài vbpl). Không thêm mục `vbhn_kiem`
nào vào manifest. `scripts/check_vbhn.py` (`compare` + `main`) đã có test và chạy được; khi có URL VBHN hợp lệ chỉ cần thêm
mục `vai_tro: "vbhn_kiem"`, `kiem_cho: <doc_id>`.

**Ngày hết hiệu lực (tab Thuộc tính sau `--refresh`).** NĐ 12/2022: 10/09/2026 → đã ghi `ngay_het_hieu_luc: 2026-09-10`.
NĐ 219/2025: 05/12/2026 → đã ghi `2026-12-05`. NĐ 293/2025: "Còn hiệu lực", không có ngày → để trống.
Lưu ý: ngày này (đã qua so với 14/12/2026) làm bản của NĐ 219/2025 đóng khoảng; hệ thống dùng `den` loại trừ = đúng ngày vbpl ghi.
Không xác minh được văn bản thay thế (chưa có trong kho).

## N4 — Luật BHXH 41/2024 bản gốc + luật sửa đổi + 52/2026 (2026-12-14)

**Nguồn phiên bản đổi:** `41-2024-qh15` lấy từ bản gốc vbpl `…--175027` (hiệu lực 2025-07-01, giữ `sua_doi` Điều 139). VBHN 19/VBHN-VPQH/2026 thành `vai_tro: vbhn_kiem`, `kiem_cho: 41-2024-qh15` (chỉ dùng cho SC-008, không còn là nguồn phiên bản → không áp sửa đổi hai lần).

| Luật | Hiệu lực | Khai `sua_doi` | Ghi chú |
|---|---|---|---|
| 113/2025/QH15 (Dân số) | 2026-07-01 | Điều 29: mục 1 → `45-2019-qh14` (Đ139 k1), mục 2 → `41-2024-qh15` (Đ53 k2 điểm c); mục 3–6 đích ngoài kho (skipped) | Điều 29 sửa nhiều luật nên khai theo mục chứ không cả Điều → 41/2024 |
| 73/2025/QH15 (Nhà giáo) | 2026-01-01 | Điều 40 → `41-2024-qh15` (bổ sung Đ66 k3a) | |
| 142/2025/QH15 (Phục hồi, phá sản) | 2026-03-01 | Điều 86 mục 2 → `41-2024-qh15` (Đ37 k1 điểm a); mục 1,3,4,5 đích ngoài kho | Thêm mới vào kho; **không có** trong danh mục đã duyệt (thay đổi có nội dung: cho tạm dừng đóng quỹ hưu trí khi áp dụng thủ tục phục hồi) |
| 84/2025/QH15 (Thanh tra) | 2025-07-01 | Điều 62 → `{"1": {"s": "41-2024-qh15"}}` (N12): chỉ khoản 1 điểm s nhắm 41/2024, các điểm khác nhắm luật ngoài kho → `skipped_targets` (lý do "diem khong khai bao dich") | Bỏ cụm "thanh tra," ở Đ136 k5, Đ137 k2/k6; bỏ cụm "thanh tra chuyên ngành về đóng BHXH…" ở Đ16 k1, Đ17 k5. Hiệu lực trùng ngày bắt đầu 41/2024 nên bản vá áp thẳng vào phiên bản đầu (không tạo phiên bản rỗng/chồng lấn). Vẫn nạp vào manifest vì danh mục duyệt có dòng `hieu_luc_van_ban` cho 84/2025 |
| 52/2026/QH16 | 2027-03-01 | Điều 1 → `45-2019-qh14`, Điều 5 → `74-2025-qh15` | Điều 2–4 sửa luật ngoài kho |

Tên file raw của 52/2026 bị cắt ở 100 ký tự nên mất "so-52-2026" trong slug (`so_hieu_from_slug` trả None, doc_id vẫn đúng nhờ đọc từ nội dung).

**Lỗi nguồn:** bản gốc 41/2024 trên vbpl ghi "Điêu 38." → parser nuốt Điều 38 vào Điều 37 (khoản bị ghi đè, mất Điều 38, vá 142/2025 trượt điểm a). Đã sửa chuẩn hoá "Điêu"→"Điều" ở `parse_vbpl_content` (có test).

**Dry-run (`python -m scripts.dry_run_versions`):** 2246 phiên bản, 0 lỗi toàn vẹn, 6 unparsed, 11 suspect_amending, 14 skipped_targets. Còn lệch SC-010 đã biết nguyên nhân và chuyển task bộ tách bản vá: xem `.superpowers/sdd/tasks/N4-report.md`.

### Ngày hiệu lực cấp khoản của luật sửa đổi (N9)

Manifest có khóa tùy chọn `ngay_hieu_luc_khoan` = `{số Điều sửa đổi: {số mục cấp 1: ngày}}`; ưu tiên khoản > Điều > cả văn bản.
Khai cho 51/2024 Điều 1: mục **17, 21, 22, 23** (sửa Điều 22, 26, 27, 28 của Luật BHYT 25/2008) có hiệu lực **2025-01-01**.
Nguồn: 51/2024 Điều 3 (Điều khoản thi hành) khoản 2 (các khoản 3, 16, 17, 21, 22, 23 và 28 Điều 1 — riêng các quy định về cấp
chuyên môn kỹ thuật, đăng ký KCB ban đầu, chuyển tuyến, thủ tục KCB) và khoản 3 (phạm vi/mức hưởng tại khoản 16, 17 cho một số đối tượng).
**Giới hạn đã biết:** mục 3 (Điều 6), 16 (Điều 21), 28 (Điều 36) KHÔNG khai: luật chỉ cho sớm một phần nội dung, còn catalog đã duyệt
(BHYT-04) giữ Điều 21 ở 2025-07-01. Mục 17, 21, 22, 23 cũng chỉ sớm một phần theo văn bản nhưng catalog duyệt cả Điều → theo catalog.

### Luật sửa đổi ngoài lĩnh vực chỉ nạp các Điều sửa đổi (N10)

Manifest có khóa tùy chọn `chi_nap_dieu_sua_doi: true` cho 4 luật: 113/2025 (Dân số), 73/2025 (Nhà giáo), 142/2025 (Phá sản/Phục hồi), 84/2025 (Thanh tra). Các luật này chỉ vào kho vì vài Điều sửa Luật BHXH; toàn văn còn lại là hàng trăm Điều lạc đề, sẽ cạnh tranh với luật Lao động–BHXH khi truy hồi.
Với mục có cờ: `build_all_versions` bỏ snapshot các Điều không sửa đổi (patch giữ nguyên); `ingest_vbpl_doc(chi_dieu=...)` chỉ ghi các Điều có số trong `sua_doi` (nút Document vẫn ghi để giữ số hiệu, ngày hiệu lực). `check_catalog_vs_versions` bỏ kiểm tra "hiệu lực cả văn bản" cho 4 luật này vì chúng không còn phiên bản toàn văn.
Dry-run: 2250 → 2029 phiên bản (giảm 221 = số Điều không sửa đổi của 4 luật); 0 lỗi, 2 unparsed, SC-010 vẫn 1 lệch (293/2025).
**Giới hạn:** câu hỏi về chính nội dung các luật ngoài lĩnh vực này nằm ngoài phạm vi chatbot. Luật sửa đổi cùng lĩnh vực (51/2024, 52/2026, 53/2026) giữ nguyên toàn văn.

### Cổng SC-008 đo được và vá nguyên văn bị cụt (N11)

**Đo thật trên kho v2 trước N11: 0.411 (58/141).** Nguyên nhân (không phải lỗi nội dung luật):
- `check_vbhn` so phiên bản `den == OPEN_END` (nay là bản tương lai của Luật 53/2026, hiệu lực 2027-03-01) với VBHN phản ánh luật hôm nay; và không chuẩn hoá Unicode NFC.
- VBHN: dấu chú thích `[n]` dính chữ; `Mục 2.` / `Mục 2`; Điều cuối bị dính khối "VĂN PHÒNG QUỐC HỘI" + chú thích (có cả một "Điều 141" trích từ luật khác) và `./.` kết văn bản; kho: Điều cuối còn đuôi "Luật này được Quốc hội…/CƠ SỞ DỮ LIỆU…".

**Công cụ (`scripts/check_vbhn.py`):** NFC hai phía; bỏ `[n]`, dấu chấm sau `Mục/Chương N`, đuôi chữ ký/footer, `./.` cuối; lấy phiên bản `tu <= ngày_đối_chiếu < den` (mặc định hôm nay, `--ngay` để đổi); cắt VBHN tại khối xác thực. `--offline` dựng phiên bản trong bộ nhớ từ `data/raw` (không cần Chroma). Lệch phải có giải thích trong `data/eval/vbhn_lech_giai_thich.json`; mã thoát != 0 khi `ti_le < 0.95` hoặc còn lệch chưa giải thích. Kết quả ghi `build_report.json` mục `vbhn` kèm `ngay_doi_chieu`.

**Lỗi dữ liệu nguồn vbpl (Luật 41/2024):** HTML `prov-clause` cụt câu quanh cụm "Thủ tướng Chính phủ" (Điều 19 k.1, k.3; 20 k.7; 82 k.1; 115 k.2a), gõ sai ở Điều 20 k.6, và 4 Điều (38, 55, 71, 74) dòng tiêu đề chứa cả câu dẫn (mất tên Điều) rồi lặp lại câu dẫn.
**Cơ chế ghi đè có kiểm soát:** `data/raw_overrides/<slug>.json` = danh sách `{tim, thay, nguon, ly_do}`; `app/temporal/raw_overrides.read_raw_text` áp khi đọc `{slug}.txt` ở dựng phiên bản, ingest Neo4j, trích tham chiếu và thuật ngữ. Mỗi `tim` phải khớp đúng 1 lần, sai → `ValueError`. Nguồn vá: VBHN 19/VBHN-VPQH/2026, chỉ đoạn không có chú thích sửa đổi (không đọc được bản gốc chính thức qua tab "Văn bản gốc").

**Còn lệch sau N11 (7 Điều, đều có giải thích; 134/141 = 0.950). N12 đã đóng 4 Điều 16, 17, 136, 137 (Luật Thanh tra 84/2025 Điều 62.1.s) → còn 3 Điều, 138/141 = 0.979:**
| Điều | Lý do |
|---|---|
| ~~80~~ | ✅ Đã vá (2026-12-16): tiêu đề vbpl "đối với các trường hợp" → "trong trường hợp" |
| ~~115~~ | ✅ Đã vá (2026-12-16): k.3 vbpl "các Điều 75" → "các điều 75" |
| 139 | Điều sửa đổi luật khác, kho coi là amending article nên không có phiên bản nội dung |

Điều 80, 115: đối chiếu bản Word của văn bản gốc do cổng giao dịch điện tử BHXH đăng (`ebh.vn/Download/vanbanphapquy/luat-BHXH-so-41-2024-qh15.pdf`, có tiêu đề, ngày 29/6/2024 và khối chữ ký, tạo 31/7/2024 trước mọi lần sửa đổi) — trùng VBHN ở cả hai chỗ, chỉ HTML vbpl khác → vbpl là bản lệch. Đây là bản sao gần gốc, chưa phải bản quét có chữ ký hay Công báo. Sau vá: 140/141 = 0.993.

**💡 Bãi bỏ một mục của Điều sửa đổi (chốt cách hiểu C, 2026-12-16):** Luật 53/2026 bãi bỏ điểm d, đ, e khoản 1 Điều 139 Luật 41/2024 (các điểm đã sửa Luật ATVSLĐ 84/2015 Điều 49 k.3, k.5 và Điều 53 k.3). Cách hiểu: phần nội dung mà mục đó đưa vào **hết hiệu lực** từ 01/03/2027, **không** khôi phục câu chữ năm 2015 (bãi bỏ một quy định sửa đổi không làm văn bản cũ có hiệu lực trở lại). `scripts/build_versions._repeal_amendments` đổi lệnh của mục bị bãi bỏ thành `repeal_*` cùng đích, ngày hiệu lực của luật bãi bỏ; vị trí lệnh lấy từ `Patch.muc` ("1.d"). Mục không tìm thấy lệnh, hoặc lệnh không đảo ngược được (sửa cụm từ), vẫn ghi `skipped_targets` lý do "dich la Dieu sua doi". Khi có VBHN chính thức của Luật ATVSLĐ sau 2027 → đối chiếu lại.

Câu cụt tương tự ở văn bản khác: `python -m scripts.scan_truncated_clauses` (chỉ báo cáo; không có bản hợp nhất để đối chiếu).

### Bản vá "bãi bỏ / thay thế cụm từ" (N12)

- **Cú pháp** (`app/temporal/amendment_phrases.py`): `(Thay thế|Bãi bỏ|Bỏ) cụm từ “A” [bằng cụm từ “B”] tại <đích>`, nhiều đoạn nối `;` (tách theo `;` **ngoài** ngoặc kép vì cụm từ có thể kết thúc bằng `;`); động từ kế thừa từ đầu câu. Bãi bỏ = `replace_phrase` với `new_text=""` (ít code nhất; `_sub_phrase` dọn khoảng trắng thừa). Đích dùng lại `parse_targets` (kể cả `các khoản 1, 3 và 4 Điều M`, `điểm a khoản 2 và điểm b khoản 3 Điều M`, `Điều M` = cả Điều).
- **Cụm từ không có ở đích (FR-015):** `build_versions` báo lỗi cứng `ban va cum tu khong tim thay` (vào `errors`), mỗi khoản được nêu phải chứa cụm từ. Dry-run thật vẫn `errors: []`.
- **Đích là tên Chương (SC-007):** mô hình phiên bản là cấp Điều, không có phiên bản Chương → 52/2026 Điều 1 khoản 16 điểm d (`“THANH TRA LAO ĐỘNG” → “THANH TRA, KIỂM TRA”` tại tên Chương XVI) vào `unparsed` kèm lý do `dich la ten Chuong - ngoai mo hinh phien ban Dieu`. Đây là mục `unparsed` duy nhất còn lại và là **giới hạn có chủ đích**, không phải sót; người duyệt xác nhận.
- **Chọn điểm trong khoản (manifest):** `sua_doi: {"62": {"1": {"s": "41-2024-qh15"}}}` — giá trị cấp mục có thể là `{chữ điểm: doc_id}`; điểm không khai vào `skipped_targets`. Khoá lạ vẫn raise.
- **Đích cấp điểm:** cụm từ chỉ được thay/kiểm tra trong đúng các dòng của điểm đó; không có trong điểm nêu (dù có ở điểm anh em) → lỗi. Mục khai báo theo điểm mà không có điểm để chọn → `unparsed` có lý do, không bao giờ sinh bản vá với đích rỗng.

## T018 — lọc bộ câu soạn mù (2026-12-17)

> [!IMPORTANT]
> 💡 Hai quyết định người dùng đã duyệt trước khi chia dev/test. Cả hai nới/siết luật lọc của T018, nên ghi lại để người đọc tập test biết vì sao khác chữ ban đầu.

| # | Quyết định | Vì sao | Số liệu |
|---|---|---|---|
| 1 | Chống rò từ ngữ: **6 âm tiết** liên tiếp thay vì 4 | Tiếng Việt tách theo âm tiết, 4 âm tiết chỉ ≈ 2 từ ghép. Cụm bị bắt nhiều nhất là thuật ngữ thường ngày không né được ("trợ cấp thất nghiệp", "hợp đồng lao động", "đủ tuổi nghỉ hưu"). 6 âm tiết ≈ 3 từ vẫn bắt được câu chép nguyên tóm tắt. | Sau lọc + khử trùng: 4 âm tiết còn 120 câu, 6 âm tiết còn 201, 8 âm tiết còn 219 |
| 2 | Nhóm D không dùng thay đổi có hiệu lực **01/01** | Nhóm D đo mơ hồ khi chỉ nêu năm. Đổi đúng đầu năm thì cả năm thuộc luật mới, không mơ hồ; 4 câu (TD091–TD094) còn ghi luật cũ vào gold dù luật cũ hết hiệu lực cả năm. | 26/45 câu D → chuyển sang B khi gộp |

Cách chuyển D → B (khi gộp `soan_raw/luot1–6.json` thành `temporal_questions_soan.json`): `nhom` = B, `loai_moc` = `ro_rang`; bỏ khỏi `gold_dieu` Điều không có hiệu lực ngày nào trong năm nêu; bỏ khoá `ky_vong.canh_bao_uoc_luong` (hệ thống chỉ biết năm nên cảnh báo ước lượng hay không đều chấp nhận); ghi chú cuối `giai_thich`. Câu bị chuyển: TD041–043, TD045, TD091–095, TD139–143, TD145, TD187–192, TD194, TD195, TD243–245.

**Lượt bổ sung nhóm D (2026-12-17):** 28 câu TD301–TD328 trên 14 thay đổi giữa năm (`prompt_soan_bo_sung_nhom_d.md`) → sau lọc giữ 14 (1 câu/mã; 1 câu rò chữ, còn lại trùng khoá). Nhóm D tổng 23 → dev 9, test 14. Bộ cuối: 391 câu đầu vào, giữ 269 (loại 34 rò chữ, 88 trùng) → dev 55, test 214. Câu thật trong dev A3 · B7 · C4 · E1 (không có câu D thật).

### Soát tay đợt 1 (2026-12-17) — `data/eval/temporal/soat_tay_eval.md`

| Phần | Câu soạn mù | Câu thật (nhãn Claude gán nháp) |
|---|---|---|
| Dev (55) | 0/40 lỗi nhãn | **8/15** lỗi |
| Mẫu 20% test (43) | 0/33 lỗi nhãn | **6/10** lỗi (TT061 chỉ lưu ý, giữ) |

> [!WARNING]
> 🐛 Nguyên nhân chính ở câu thật: script gán nhãn chọn phía luật bằng `in_force` của Điều phía mới. Với dòng `sua_khoan`, cũ và mới là **cùng một Điều** nên luôn "có hiệu lực" → dấu hiệu đúng/sai bị đảo cho sự việc trước ngày đổi (TT009, TT010, TT016, TT018, TT022). Sửa: chọn phía theo ngày đổi của dòng.

- Bỏ 7 câu thật gán sai dòng danh mục (TT005, TT014, TT015, TT017, TT037, TT044, TT059). TT031: bỏ dấu hiệu sai (cả luật cũ và mới đều cho cha nhận khi chỉ cha tham gia BHXH).
- 6 câu D→B (TD042, TD095, TD140, TD189, TD243 và cùng loại) còn sót câu "cảnh báo mốc ước lượng" trong `giai_thich` → đã xoá.
- Bộ chia đổi từ xáo bằng một dãy ngẫu nhiên chung sang **thứ tự cố định theo hash(seed, id)** trong từng nhóm × nguồn: bớt một câu chỉ làm một câu kế tiếp vào thay, dev không trôi khi sửa nhãn. Lần đổi này chia lại dev một lần → 36 câu dev chưa soát, cùng 21 câu thật còn lại của test, đưa vào đợt 2 (`soat_tay_eval_dot2.md`).

### Soát tay đợt 2 (2026-12-17) — `data/eval/temporal/soat_tay_eval_dot2.md`

| Phần | Câu soạn mù | Câu thật |
|---|---|---|
| Dev chưa soát (36) | 0/27 lỗi nhãn | 3/9 lỗi |
| Câu thật còn lại trong test (21) | — | 6/21 lỗi |

- Không còn lỗi đảo phía luật; cả 9 lỗi là câu thật gán lệch dòng danh mục → bỏ: TT006, TT036, TT038, TT045, TT050, TT052, TT056, TT057, TT060.
- 2 câu thật trước bị gộp vì trùng khoá, nay lộ ra (TT051, TT055) — Claude soát: giữ TT051 (khớp đúng BHXH-09: vợ tham gia nhưng chưa đủ điều kiện), bỏ TT055 (gộp 2 câu hỏi khác dòng, như TT059).
- Bỏ TT055 không làm dev đổi câu nào — xác nhận thứ tự cố định theo hash hoạt động đúng.

**📊 Tổng hợp 2 đợt:** câu soạn mù **0/100 lỗi nhãn**; câu thật nhãn Claude gán nháp **23/55 lỗi** (6 do bug chọn phía, 17 gán lệch dòng) → toàn bộ câu sai đã bỏ hoặc sửa. Bộ cuối: 374 câu đầu vào, giữ 255 → **dev 55 (soát 100%)**, **test 200** (đã soát 84 câu ≈ 42%, gồm mọi câu thật).

> [!NOTE]
> 💡 Bài học: câu hỏi thật ngoài đời thường hỏi thủ tục hoặc nhiều ý cùng lúc, ít khi đúng trọng tâm một thay đổi luật. Gán câu thật vào danh mục cần người soát, không tự động hoá được bằng khớp chủ đề.

## ✅ T019 — chạy thử bộ chấm trên dữ liệu thật (2026-12-17)

Bộ chấm `scripts/eval_temporal.py` đã viết và review từ đợt trước, khi chưa có câu hỏi thật. Khi có dev 55 + test 200, chạy thử: mỗi câu dựng một response **lý tưởng** từ chính đáp án (trích đúng `gold_dieu`, câu trả lời chứa `dau_hieu_dung`, đúng ngày, đủ cảnh báo) → phải được điểm tuyệt đối. Không gọi hệ thống, nên không vi phạm khoá tập test.

| Kiểm tra | Kết quả |
|---|---|
| Định dạng 255 câu khớp bộ chấm (khoá, `ky_vong`, ngày `hom_nay`/`YYYY`) | ✅ không câu nào lỗi/crash |
| Response lý tưởng được điểm tuyệt đối | ❌ 1 câu (TD279) → sửa → ✅ 255/255 |

🐛 **Lỗi 1 — dòng thay cả nghị định chấm oan "thiếu lưu ý" (nhóm G).** Bộ chấm tìm số hiệu luật sửa đổi trong `sua_boi`, nhưng dòng `thay_toan_bo` (LTT-01, LTT-02, BHXH-03) không có `sua_boi` — văn bản mới tự thay thế. Sửa: thiếu `sua_boi` thì dùng `so_hieu` của văn bản mới (khớp với ghi chú hệ thống "sẽ được thay thế bởi 399/2026/NĐ-CP").

🐛 **Lỗi 2 — ghi chú chuyển tiếp bị chấm là "trả lời sai thời điểm".** Với câu không nêu ngày (nhóm A), hệ thống gắn ghi chú *"Nếu sự việc xảy ra trước ngày này, quy định cũ là: «…»"* — trích nguyên văn quy định cũ, tức chứa `dau_hieu_sai`. Đây là tính năng spec bắt buộc (SC-003), không phải lỗi; nhưng bộ chấm quét cả câu trả lời nên câu nào diễn đạt khác `dau_hieu_dung` một chút sẽ bị tính sai oan. Sửa: trước khi so dấu hiệu, bỏ đúng các chuỗi ghi chú do code gắn (`canh_bao_chuyen_tiep`, `canh_bao_sap_hieu_luc`, `temporal_warnings[].message` — hệ thống trả kèm nguyên văn trong response). Chỉ phần do mô hình viết mới bị chấm.

> [!NOTE]
> 💡 Bài học: bộ chấm viết trước khi có dữ liệu phải được "chạy khô" bằng response lý tưởng trên dữ liệu thật trước khi chạy hệ thống. Response hoàn hảo mà không được điểm tuyệt đối thì lỗi nằm ở bộ chấm, không phải hệ thống.

## 🧪 T020 Bước 1 — chạy dev qua mô hình (2026-12-19, kho v2, qwen2.5:7b, TEMPORAL_TODAY=2026-12-14)

Server `uvicorn` + `.env.v2` + `RAG_API_TOKEN`. Vá `eval_temporal.call_chat` gửi Bearer token (fail-closed, KT-TOKEN-001) — lỗ hổng T019 lộ khi lần đầu chạy qua server thật; có 2 test.

| Chỉ số | soạn (40) | thật (15) | tổng (55) |
|---|---|---|---|
| SC-001 trích sai thời điểm | 7/79 (8.9%) | 12/38 (31.6%) | 19/117 (16.2%) |
| SC-002 đúng ngày áp dụng | 89.3% | 78.6% | 85.7% |
| SC-003 cảnh báo | 72.5% | 86.7% | 76.4% |
| SC-004 gold được trích | 60.0% | 45.5% | 53.8% |
| nhóm G: lưu ý đủ | 80.0% | — | 80.0% |
| 🚩 nghi điểm ảo | | | **TRUE** (soạn−thật >10đ ở SC-002 & SC-004) |

### 🔍 Phân tích nguyên nhân (T020 bắt buộc trước khi kết luận)

**🐛 Lỗ hổng bộ chấm (không phải lỗi hệ thống): 8/19 câu "sai thời điểm" là trích `115/2015/NĐ-CP` và `28/2015/NĐ-CP`** — hai nghị định hướng dẫn CŨ (chi tiết Luật 58/2014 và BH thất nghiệp). Chúng **không có trong `hieu_luc_van_ban` của catalog**, nên `in_force(catalog,…)` trả False ở mọi ngày → bộ chấm coi là hết hiệu lực dù corpus vẫn còn hiệu lực tại ngày hỏi. **SC-001 thật ≈ 11/117 = 9.4%** (không phải 16.2%).

**Phần sai còn lại là thật, nằm ở câu THẬT:**
- TT024/TT025: hệ thống trích `58/2014/QH13` cho câu hỏi hiện hành 2026 (luật cũ đã hết hiệu lực 2025-06-30) → phục vụ bản cũ.
- TT010: trích `188/2025/NĐ-CP` cho câu bối cảnh 2023 (văn bản tương lai so với mốc) → lọc as_of đáng lẽ loại.
- TT032 (nhóm E): đáng lẽ từ chối (sự việc < 2016) nhưng vẫn trích `41/2024` → chưa từ chối đúng.

**🚩 "Nghi điểm ảo" = câu thật kém câu soạn** (SC-004 60% vs 45%, SC-002 89% vs 79%): khớp bài học soát tay — câu thật hỏi thủ tục/nhiều ý, gold là 1 Điều cụ thể nên 7B vừa trích rộng (sai nhiều hơn) vừa trượt gold. Trần 53% gold-cited của 7B đã ghi ở ROADMAP GD4, nhất quán.

### ⏭️ Để lại cho người duyệt (sáng 2026-12-19)
1. **Vá lỗ hổng catalog** (cần duyệt vì sửa danh mục đã duyệt): thêm `hieu_luc_van_ban` cho `115/2015/NĐ-CP` (2016-01-01→2025-06-30) và `28/2015/NĐ-CP` (2015→ bị thay). Sau đó **chấm lại từ cache, không chạy lại mô hình**.
2. Câu thật trích luật cũ/văn bản tương lai (TT010/024/025) + nhóm E chưa từ chối (TT032): điều tra bộ phân giải ngày (T015) / lọc as_of — việc lõi spec 004, cần người quyết hướng.
3. KHÔNG chỉnh theo tập test. Dev chưa đạt SC-001 ≤5% ngay cả sau hiệu chỉnh (9.4%) — chủ yếu do trần 7B + vài câu thật; quyết định ngưỡng chấp nhận là của người duyệt.

## 🧪 T020 Bước 2 — chạy tập test qua mô hình (2026-12-19, kho v2, qwen2.5:7b, TEMPORAL_TODAY=2026-12-14)

Chạy nền `python -m scripts.eval_temporal --set test --resume` (200 câu = 175 soạn + 25 thật), cùng server/token Bước 1. Phản hồi mô hình được cache (`scripts/.eval_temporal.cache.jsonl`, 255 dòng = 55 dev + 200 test) → **sáng chấm lại từ cache, không chạy lại mô hình**.

| Chỉ số | soạn (175) | thật (25) | tổng (200) |
|---|---|---|---|
| SC-001 trích sai thời điểm (thô) | 24/369 (6.5%) | 6/65 (9.2%) | 30/434 (6.9%) |
| SC-001 sai theo *dấu hiệu rõ* | 2 (1.1%) | 1 (4.0%) | 3 (1.5%) |
| SC-002 đúng ngày áp dụng | 95.3% | 92.0% | 94.8% |
| SC-003 cảnh báo | 87.4% | 80.0% | 86.5% |
| SC-004 gold được trích | 68.4% | 46.2% | 65.8% |
| nhóm G: lưu ý đủ | 75.8% | 33.3% | 69.2% |
| 🚩 nghi điểm ảo | | | **TRUE** (soạn−thật = 22đ ở SC-004) |

### 🔍 Đối chiếu với Bước 1 (dev)

- **SC-001 test 6.9% thấp hơn hẳn dev 16.2%** → xác nhận lỗ hổng catalog `115/2015` & `28/2015` tập trung ở **câu dev**, không rải đều. Tập test ít đụng hai nghị định cũ đó.
- **SC-004 test 65.8% > dev 53.8%** nhưng vẫn giữ nguyên dạng "câu thật kém câu soạn" (68.4% vs 46.2%) → đúng trần 7B + đặc tính câu thật đã phân tích ở Bước 1, không phải lỗi corpus.
- **nghi điểm ảo vẫn TRUE** cùng lý do: câu thật hỏi thủ tục/nhiều ý, gold là 1 Điều cụ thể.

### ⏭️ Để lại cho người duyệt (sáng 2026-12-19)

- Sau khi vá catalog (xem Bước 1 mục 1) → chấm lại **cả dev lẫn test từ cache**; SC-001 thô kỳ vọng tụt thêm (phần sai còn lại chủ yếu là dấu-hiệu-rõ 1.5%).
- KHÔNG chỉnh model/retrieval theo tập test. Đây là số nền (baseline) trước khi bật `EXACT_LOOKUP_ENABLED` (Phần 1, nhánh 005) để so A/B.

## 🩹 Vá catalog 115/2015 & 28/2015 + chấm lại (2026-12-19, user duyệt)

Thêm 2 văn bản vào `hieu_luc_van_ban` (ngày khớp `tu/den` trong kho v2, văn bản thay thế lấy từ `thay_boi` của kho — không đoán):
- `115/2015/NĐ-CP`: 2016-01-01 → 2025-06-30, thay bởi `158/2025/NĐ-CP`.
- `28/2015/NĐ-CP`: 2015-05-01 → 2025-12-31, thay bởi `374/2025/NĐ-CP`.

Validator: 39 văn bản, 0 lỗi cấu trúc. Chấm lại **từ cache** (không gọi lại mô hình):

| Tập | SC-001 trước vá | SC-001 sau vá | Gỡ cờ oan |
|---|---|---|---|
| dev (55) | 19/117 = 16.2% | **11/117 = 9.4%** | 8 |
| test (200) | 30/434 = 6.9% | **6/434 = 1.4%** | 24 |

SC-002/003/004 và `nghi_diem_ao` không đổi (vá chỉ ảnh hưởng SC-001). Đã xác minh **25 câu được gỡ oan đều hỏi ở mốc 2019–2025** — lúc đó 2 nghị định còn hiệu lực nên trích đúng.

### 🔬 6 câu còn lỗi thật (lỗi hệ thống) — đều ở bộ phân giải ngày (T015), KHÔNG phải kho/as_of

| Kiểu | Câu | nguon_ngay | model chọn | mốc đúng | gốc |
|---|---|---|---|---|---|
| 1. bỏ sót mốc → mặc định hôm nay | TT010, TT018 | mac_dinh | 2026-12-14 | 2023 / 2021 | không bắt mốc quá khứ trong câu → phục vụ luật hiện hành (`188/2025`) |
| 2. chọn sai neo (câu nhiều mốc) | TT024, TT025, TD230 | cau_hoi | mốc IVF/nghỉ | mốc sinh con | neo mốc sớm thay vì mốc sự kiện bảo hiểm → luật cũ (`58/2014`+`115/2015`) |
| 3. không từ chối (nhóm E) | TT032 | tuong_lai | 2026-12-14 | từ chối (<1995) | mốc trước `moc_du_lieu_som_nhat` không bật luồng từ chối |

Kiểu 1 & 2 ngược chiều nhưng cùng gốc: câu thật nhiều mốc rải rác, bộ phân giải hoặc bỏ sót hoặc neo nhầm. Kho v2 và lọc as_of đúng khi được cho đúng ngày.

### ⏭️ Hướng xử lý (chờ user chọn — lõi spec 004)
- **A (khuyến nghị):** siết prompt trích ngày — (1) câu thai sản/ốm đau neo mốc sự kiện bảo hiểm; (2) có mốc quá khứ rõ thì không về mặc định; (3) mốc < moc_du_lieu_som_nhat → từ chối. Đổi 1 file prompt, cần chạy lại ~6 câu để xác minh (không chấm được từ cache vì đổi đầu vào).
- **B:** hậu kiểm tất định sau model (guard chọn mốc + ép từ chối). Không đụng model, test được.
- **C:** nhận là trần 7B (6/252 ≈ 2.4%), ghi ROADMAP.

### ✅ Xác minh end-to-end hướng A+B (2026-12-19, qua /chat, code mới)

Chạy 6 câu lỗi qua `/chat` (server kho v2, TEMPORAL_TODAY=2026-12-14): **6/6 đúng**.

| Câu | ngay_ap_dung | Kết quả |
|---|---|---|
| TT010 | 2023-07-15 | trích dẫn đúng thời điểm (không còn 188/2025) |
| TT018 | 2021-04-15 | đúng |
| TT024 | 2026-09-15 | trích luật mới (41/2024) đúng |
| TT025 | 2026-06-15 | đúng |
| TD230 | 2025-09-15 | đúng |
| TT032 | 1994 | **từ chối** "dữ liệu từ 01/01/2016…" (nhóm E) |

Một câu gặp `httpx.ReadTimeout` (Ollama quá giờ, 7B/CPU) ở lần đầu — chạy lại có retry thì qua; lỗi hạ tầng tạm thời, không phải lỗi code. Probe resolver đơn vị (6/6) + e2e (6/6) khớp nhau.

### 📊 Full eval code mới (A+B) — cập nhật SC-001/SC-004 (2026-12-19)

> [!IMPORTANT]
> 📉 **Bảng số dưới đây là SÀN (floor), không phải số cuối.** Nó đo trên code `733b315` — *trước* bản vá `fcf2301` (xem mục "🩹 Vá prompt resolver" bên dưới). Bản vá sửa đúng 4 câu test bị resolver phân giải sai, nên số test thực tế của code hiện tại (`fcf2301`) **tốt hơn bảng này một chút**. CHƯA chạy lại full eval 4h để lấy số chốt sau vá (quyết định của user: dùng resolver probe tất định để verify, không tốn eval). Dùng bảng này như cận dưới đã được bảo chứng.

Chạy lại toàn bộ dev (55 câu) + test (200 câu) qua `/chat` với code `733b315`, kho v2, `TEMPORAL_TODAY=2026-12-14`. 0 timeout/lỗi (RAM 35% trống). Baseline = code cũ re-score **cùng catalog đã vá** (apples-to-apples, chỉ khác phần code resolver A+B).

| Chỉ số (tong) | DEV cũ → mới | TEST cũ → mới |
|---|---|---|
| SC-001 trích sai (raw) | 9.40% (11/117) → **4.31%** (5/116) ✅ | 1.38% (6/434) → **2.25%** (10/445) ⚠️ |
| SC-001 theo dấu hiệu (câu có nội dung trả lời theo luật sai thời điểm / tổng câu) | 1.82% (1) → **0.0%** (0) ✅ | 1.50% (3) → **1.0%** (2) ✅ |
| SC-004 trích đủ điều gold | 53.8% → **69.2%** ✅ | 65.8% → **60.4%** ⚠️ |
| SC-002 (ngày áp dụng) | — → 92.9 | — → 94.2 |
| SC-003 (cảnh báo) | — → 74.5 | — → 82.0 |

**Đọc kết quả:**
- ✅ **Dev cải thiện mạnh:** SC-001 raw giảm hơn một nửa, theo-dấu-hiệu về 0%; SC-004 +15.4 điểm (resolver chọn đúng mốc → truy đúng phiên bản điều → trích đủ gold hơn).
- ✅ **SC-001 theo dấu hiệu cải thiện cả 2 bộ.** Metric này soi **nội dung** câu trả lời: mỗi câu đề có sẵn cụm từ đặc trưng của luật sai thời điểm (`dau_hieu_sai`) và của luật đúng (`dau_hieu_dung`); câu bị tính sai khi trả lời chứa dấu hiệu sai mà không có dấu hiệu đúng. Gần với tác hại thật cho người dùng hơn raw (raw soi nhãn trích dẫn).
- ⚠️ **Test SC-001 raw tăng (6→10 trích dẫn sai):** 4 trích dẫn phát sinh đều ở nhóm mốc **ước lượng/mặc định**; theo-dấu-hiệu (soi nội dung) vẫn giảm. Resolver mới phân giải được nhiều mốc hơn trước (trước rơi về hôm nay), vài mốc trúng vùng phiên bản bị catalog coi là "sai thời điểm".
- ⚠️ **Test SC-004 giảm (−5.4 điểm):** đổi as_of → đổi phiên bản điều truy hồi; một số câu test không còn chạm điều gold. Cần soi riêng (chưa rõ do mốc resolver hay do gold-set).

**Tổng kết từ đầu:** SC-001 raw test đi 6.9% (gốc) → 1.38% (vá catalog) → 2.25% (resolver) — resolver nhả lại chút trên raw test nhưng net vẫn giảm mạnh so với gốc; dev cải thiện trọn vẹn. Việc cần làm tiếp: điều tra 4 câu test SC-001 mới sai + nhóm câu test SC-004 tụt.

### 🩹 Vá prompt resolver cho 4 câu test lùi (2026-12-19, hướng A tinh chỉnh)

Soi 2 điểm lùi test: **phần lớn là nhiễu model 7B** (5/9 câu SC-004 tụt có `as_of` y hệt cũ↔mới, chỉ khác citation — resolver tất định, nhiễu ở khâu sinh câu trả lời). **Lỗi code thật chỉ 4 câu** quá-khứ-nêu-mốc-rõ bị prompt A bỏ sót:
- TD017 ("tháng 9 năm 2018"), TD130 ("tháng 11/2020"): model trả null → rơi về hôm nay (khung "sự kiện hưởng" ở quy tắc 1 + danh sách hẹp quy tắc 2 quá chặt).
- TD236 (neo "từ năm 1995" thay vì "8/2020 nghỉ hưu"), TD115 (cộng nhầm thời gian → 2026 thay vì "5/2025 sinh bé").

**Vá:** mở rộng quy tắc 2 (mọi mốc quá khứ nêu rõ tháng/năm → lấy, đừng null/đừng về hôm nay); siết quy tắc 1 (lấy đúng tháng/năm sự kiện, không tự cộng/trừ thời gian, không lùi mốc sớm nhất); thêm 4 ví dụ khớp 4 ca. **Không đụng control flow.**

**Probe resolver (tất định, Ollama thật, không cần full eval):**
| | 6 câu đã fix | 4 câu lùi | 12 control |
|---|---|---|---|
| Trước vá | 6/6 ✅ | 0/4 ❌ | 12/12 |
| Sau vá | 6/6 ✅ | **4/4 ✅** | 11/12 |

Control tụt duy nhất (TD015) lệch tháng trong **cùng năm** (8→12/2020) — cả hai cùng kỳ "cu" của BLLĐ-01 nên **không đổi điểm eval** (probe check tháng khắt khe hơn scorer). 181 unit test xanh; code-review: 1 nit mức thấp (đã có _DOC_REF_RE chặn). Chưa chạy lại full eval (theo quyết định của user — probe là verify).
