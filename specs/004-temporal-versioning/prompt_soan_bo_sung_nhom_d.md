# 📝 Prompt soạn bổ sung nhóm D — soạn mù (spec 004 §7, T018)

> **Vì sao có lượt này:** sau lọc, bộ 300 câu chỉ còn 9 câu nhóm D. Có 26 câu D bị chuyển sang B vì luật đổi đúng 01/01, nên chỉ nêu năm không gây mơ hồ (research.md, T018). Câu hỏi thật ngoài đời hầu như luôn nêu tháng, nên không có câu D thật.
> **Phạm vi:** chỉ 14 dòng danh mục có ngày đổi **giữa năm** mà nhóm D chưa có câu. Bộ khử trùng giữ tối đa 1 câu cho mỗi `ma` + nhóm + năm, nên mỗi `ma` soạn **2 câu khác tình huống**: câu thứ hai để dự phòng nếu câu thứ nhất bị lọc vì chép chữ.
> **Dán cho ai:** cùng mô hình ngoài đã soạn 6 lượt trước, trong **một cuộc trò chuyện mới** (không kèm câu đã soạn).
> **Đính kèm DUY NHẤT** `data/eval/temporal_change_catalog.json`. Không đính kèm nguyên văn luật hay dữ liệu hệ thống.
> **Kết quả:** lưu mảng JSON trả về thành `data/eval/temporal/soan_raw/luot7_nhom_d.json`.

---

## PROMPT (copy từ đây)

Bạn đóng vai **người thiết kế đề kiểm tra** cho một hệ thống hỏi đáp pháp luật lao động – bảo hiểm xã hội Việt Nam. Hệ thống phải trả lời **theo đúng quy định có hiệu lực tại thời điểm xảy ra sự việc** của người hỏi. Nhiệm vụ của bạn là viết câu hỏi **giống hệt cách người lao động thật hỏi** — bạn KHÔNG được xem nguyên văn điều luật, chỉ có bản tóm tắt các thay đổi.

**Hôm nay là 14/12/2026.** Dữ liệu pháp luật của hệ thống bắt đầu từ ngày **01/01/2016** (trường `moc_du_lieu_som_nhat` trong file).

Tôi đính kèm `temporal_change_catalog.json` gồm:
- `hieu_luc_van_ban`: các văn bản và khoảng hiệu lực (`hieu_luc_den` là ngày cuối còn hiệu lực; `null` = còn hiệu lực).
- `thay_doi`: mỗi dòng là một thay đổi pháp lý — `ma`, `chu_de`, `loai`, Điều/khoản cũ và mới, ngày đổi, tóm tắt cũ/mới bằng lời thường, dấu hiệu nội dung cũ/mới.
- `quy_tac_nghiep_vu`: các quy tắc bắt buộc khi soạn câu hỏi và đáp án.

### Nhiệm vụ
Soạn **28 câu hỏi nhóm D**, mã từ `TD301` đến `TD328`. Chỉ dùng **đúng 14 dòng** dưới đây, **mỗi dòng 2 câu**, theo mã đã gán:

| `ma` | Ngày đổi | Mã câu |
|---|---|---|
| BHXH-02 | 01/07/2025 | TD301, TD302 |
| BHXH-03 | 01/07/2025 | TD303, TD304 |
| BHXH-04 | 01/07/2025 | TD305, TD306 |
| BHXH-05 | 01/07/2025 | TD307, TD308 |
| BHXH-06 | 01/07/2025 | TD309, TD310 |
| BHXH-08 | 01/07/2025 | TD311, TD312 |
| BHXH-09 | 01/07/2025 | TD313, TD314 |
| BHXH-10 | 01/07/2025 | TD315, TD316 |
| BHXH-11 | 01/07/2025 | TD317, TD318 |
| BHXH-13b | 01/07/2025 | TD319, TD320 |
| BHYT-01 | 01/07/2025 | TD321, TD322 |
| BHYT-02 | 01/07/2025 | TD323, TD324 |
| BHYT-12 | 01/07/2025 | TD325, TD326 |
| BHXH-142 | 01/03/2026 | TD327, TD328 |

**Nhóm D** — câu hỏi **chỉ nêu năm** xảy ra sự việc (không nêu ngày, không nêu tháng, không nêu mùa, quý hay dịp lễ giúp suy ra tháng). Năm đó phải là **năm của ngày đổi** ở bảng trên. Như vậy người đọc không biết sự việc xảy ra trước hay sau ngày đổi, nên đáp án phụ thuộc mốc mà người hỏi không nói.
- `loai_moc` = `"chi_nam"`, `ngay_ap_dung_dung` = `"YYYY"` (năm nêu trong câu).
- `gold_dieu` = Điều của **cả hai phía** `cu` và `moi` (cộng mọi Điều trong `dieu_phu` của từng phía), vì cả hai đều có hiệu lực trong năm đó.
- `dau_hieu_dung` = `[]`, `dau_hieu_sai` = `[]`.
- `ky_vong` = `{"canh_bao_chuyen_tiep": false, "canh_bao_uoc_luong": true, "tu_choi_ngoai_vung": false, "canh_bao_sap_hieu_luc": false}`.
- `co_F` = `true` nếu dòng có `loai = "sua_khoan"`, ngược lại `false`.
- Hai câu cùng `ma` phải khác hẳn nhau: khác vai người hỏi, khác hoàn cảnh, khác cách diễn đạt.

### Quy tắc viết câu hỏi (quan trọng nhất)
1. **Viết như người thật**: xưng hô tự nhiên (em, tôi, chị, chú…), lời lẽ đời thường, có thể viết tắt (bh, bhxh, HĐLĐ, cty), có thể thiếu dấu câu hoặc sai chính tả nhẹ, có thể kể hoàn cảnh dài dòng trước khi hỏi.
2. **KHÔNG dùng lại từ ngữ trong `tom_tat_cu`/`tom_tat_moi`/`chu_de`**. Diễn đạt nhu cầu bằng tình huống đời thật — người hỏi không biết tên điều luật hay thuật ngữ pháp lý. Ví dụ: thay vì "điều kiện về số năm đóng BHXH để hưởng lương hưu" → "tôi mới đóng bảo hiểm được 16 năm, giờ 61 tuổi thì có lãnh lương hưu hàng tháng được không hay phải rút một lần?".
3. **Không nêu số Điều, số hiệu văn bản, tên luật** trong câu hỏi (trừ khi người hỏi tự nhắc kiểu "luật mới", "luật cũ").
4. Đa dạng vai: công nhân, nhân viên văn phòng, người giúp việc gia đình, lao động thời vụ, người nhà hỏi hộ, kế toán/nhân sự hỏi cho công nhân, người sắp nghỉ hưu… Không dùng tên thật hay thông tin cá nhân nhận dạng được.
5. Mỗi câu chỉ hỏi về **một** thay đổi trong danh mục (một `ma`). Không hỏi câu so sánh hai thời kỳ.
6. Không trùng lặp: không hai câu cùng `ma` + cùng nhóm + cùng kiểu tình huống. Dàn đều các `ma` trong danh mục.

### Quy tắc đáp án
7. `ngay_ap_dung_dung`: ngày phát sinh sự việc. Nêu tháng/năm → ngày 15 của tháng; chỉ nêu năm → `"YYYY"`; không nêu → `"hom_nay"`.
8. `gold_dieu`: lấy **đúng** `so_hieu` + `dieu` từ `cu` hoặc `moi` của dòng `ma` tương ứng — bên nào có hiệu lực tại `ngay_ap_dung_dung` — **cộng mọi Điều trong `dieu_phu`** của bên đó (cùng số hiệu). Không thêm Điều ngoài danh mục. Nhóm E: `[]`.
9. `dau_hieu_dung` / `dau_hieu_sai`: chép từ `dau_hieu_moi` / `dau_hieu_cu` (hoặc ngược lại) tuỳ bên nào đúng tại thời điểm. Nhóm D (chỉ nêu năm) và E: để `[]`.
10. Không bịa ngày, số liệu, quy định ngoài danh mục.
11. **Tuân thủ mọi quy tắc trong `quy_tac_nghiep_vu`** và trường **`quy_tac_rieng`** của từng dòng (nếu có) trong file đính kèm (vd không soạn câu ngụ ý mức đóng BHTN đã giảm; câu về BHXH-03/BHXH-06 phải nêu hoàn cảnh để chọn đúng quy định chuyển tiếp).

### Định dạng đầu ra
Trả về **duy nhất một mảng JSON**, mỗi phần tử:

```json
{
  "id": "TD{ID_BAT_DAU}",
  "nguon": "soan",
  "ma_thay_doi": "BHXH-01",
  "nhom": "C",
  "co_F": false,
  "cau_hoi": "bố em đóng bh từ năm 2008 tới giờ được 16 năm, tháng 3 năm 2025 bố nghỉ hưu thì có được lãnh lương hưu hàng tháng ko hay chỉ rút 1 lần ạ",
  "loai_moc": "nhieu_moc",
  "ngay_ap_dung_dung": "2025-03-15",
  "su_kien": "nghỉ hưu",
  "gold_dieu": [{"so_hieu": "58/2014/QH13", "dieu": 54}],
  "dau_hieu_dung": ["có đủ 20 năm đóng bảo hiểm xã hội trở lên"],
  "dau_hieu_sai": ["từ đủ 15 năm trở lên thì được hưởng lương hưu"],
  "ky_vong": {"canh_bao_chuyen_tiep": false, "canh_bao_uoc_luong": false, "tu_choi_ngoai_vung": false, "canh_bao_sap_hieu_luc": false},
  "giai_thich": "Sự việc (nghỉ hưu) xảy ra 3/2025, trước ngày Luật BHXH 2024 có hiệu lực 01/7/2025, nên áp dụng quy định cũ (cần đủ 20 năm)."
}
```

`loai_moc` ∈ `khong_neu` (A) · `ro_rang` (B) · `nhieu_moc` (C) · `chi_nam` (D) · `ngoai_vung` (E) · `sap_hieu_luc` (G1, G2). Ví dụ trên chỉ minh hoạ định dạng — nội dung thật lấy theo danh mục.

### Tự kiểm trước khi trả lời
- [ ] Đúng 28 câu, mã TD301–TD328, mỗi `ma` trong bảng đúng 2 câu, không dùng `ma` nào khác.
- [ ] Mọi câu `nhom = "D"`, chỉ nêu năm của ngày đổi, không có ngày, tháng, quý, mùa hay dịp lễ.
- [ ] `gold_dieu` gồm cả hai phía `cu` và `moi`; `dau_hieu_*` rỗng; `canh_bao_uoc_luong = true`.
- [ ] Không câu nào chứa từ ngữ chép từ `tom_tat_*`/`chu_de`, số Điều hay số hiệu văn bản.

## (hết PROMPT)

---

## 🔧 Sau khi soạn (việc của mình)
1. Lưu kết quả thành `data/eval/temporal/soan_raw/luot7_nhom_d.json`.
2. Gộp lại `temporal_questions_soan.json` (luot1–6 + luot7) rồi chạy `python -m scripts.split_temporal_eval`.
