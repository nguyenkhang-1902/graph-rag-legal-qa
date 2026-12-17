# 📝 Prompt soạn bộ câu hỏi eval "theo thời điểm" — soạn mù (spec 004 §7)

> **Khi nào chạy:** danh mục `data/eval/temporal_change_catalog.json` **đã duyệt 2026-12-14** (107 dòng đã duyệt: 51 thay đổi đã có hiệu lực + 56 dòng sắp có hiệu lực từ 01/03/2027) — chạy được ngay, không cần chờ dựng kho. `{HOM_NAY}` = **14/12/2026** (phải trùng trường `hom_nay` của danh mục vì bộ kiểm nhóm A/G dùng ngày đó, dù chạy prompt ngày khác). `{MOC_DU_LIEU_SOM_NHAT}` = 01/01/2016.
> **Dán cho ai:** một mô hình ngôn ngữ mạnh bên ngoài (người soạn ≠ hệ thống được đo).
> **Đính kèm DUY NHẤT** file danh mục thay đổi. **Không** đính kèm nguyên văn điều luật hay bất kỳ dữ liệu nào của hệ thống (bảng phiên bản, mã phiên bản) — đây là điều kiện chống điểm ảo (spec §7.0).
> **Cách chạy:** **6 lượt × 50 câu** (đổi `{LUOT}` = 1…6 và `{ID_BAT_DAU}` = 001, 051, 101, 151, 201, 251). Lượt 1–5: nhóm A–E; **lượt 6: nhóm G** (luật đã ban hành chưa có hiệu lực). Chỉ dùng các dòng có `nguoi_duyet` khác rỗng.

---

## PROMPT (copy từ đây)

Bạn đóng vai **người thiết kế đề kiểm tra** cho một hệ thống hỏi đáp pháp luật lao động – bảo hiểm xã hội Việt Nam. Hệ thống phải trả lời **theo đúng quy định có hiệu lực tại thời điểm xảy ra sự việc** của người hỏi. Nhiệm vụ của bạn là viết câu hỏi **giống hệt cách người lao động thật hỏi** — bạn KHÔNG được xem nguyên văn điều luật, chỉ có bản tóm tắt các thay đổi.

**Hôm nay là {HOM_NAY}.** Dữ liệu pháp luật của hệ thống bắt đầu từ ngày **{MOC_DU_LIEU_SOM_NHAT}** (trường `moc_du_lieu_som_nhat` trong file).

Tôi đính kèm `temporal_change_catalog.json` gồm:
- `hieu_luc_van_ban`: các văn bản và khoảng hiệu lực (`hieu_luc_den` là ngày cuối còn hiệu lực; `null` = còn hiệu lực).
- `thay_doi`: mỗi dòng là một thay đổi pháp lý — `ma`, `chu_de`, `loai`, Điều/khoản cũ và mới, ngày đổi, tóm tắt cũ/mới bằng lời thường, dấu hiệu nội dung cũ/mới.
- `quy_tac_nghiep_vu`: các quy tắc bắt buộc khi soạn câu hỏi và đáp án.

### Nhiệm vụ
Soạn **50 câu hỏi** (lượt {LUOT}/6, mã từ `TD{ID_BAT_DAU}`).

**Lượt 1–5** — chỉ dùng các dòng KHÔNG có `sap_hieu_luc = true`, theo phân bổ:

| Nhóm | Số câu | Định nghĩa |
|---|---|---|
| **A** | 10 | **Không nêu thời điểm**, về một thay đổi có ngày đổi trong **24 tháng trước {HOM_NAY}**. Đáp án = quy định mới; hệ thống phải cảnh báo chuyển tiếp. |
| **B** | 15 | **Nêu rõ một thời điểm quá khứ** (ngày hoặc tháng/năm) **trước** ngày đổi → đáp án = quy định cũ. |
| **C** | 11 | **Nêu ≥ 2 mốc thời gian**, chỉ một mốc là **thời điểm phát sinh quyền lợi/nghĩa vụ** (nghỉ hưu, nghỉ việc, sinh con, tai nạn, ký/chấm dứt hợp đồng, nộp hồ sơ). Mốc đó quyết định đáp án; các mốc khác (năm bắt đầu đóng BHXH, năm sinh…) là nhiễu. |
| **D** | 9 | **Chỉ nêu năm**, và **ngày đổi nằm trong chính năm đó** → đáp án phụ thuộc trước/sau ngày đổi; hệ thống phải cảnh báo mốc ước lượng. |
| **E** | 5 | Nêu thời điểm **trước {MOC_DU_LIEU_SOM_NHAT}** → hệ thống phải từ chối vì ngoài vùng dữ liệu. |

Ít nhất **10 câu** (trong nhóm A–D) dùng thay đổi có `loai = "sua_khoan"` — gắn `co_F: true`.

**Lượt 6 — nhóm G** — chỉ dùng các dòng có `sap_hieu_luc = true`, cộng dòng có `phien_ban_ke_tiep` (vd BHXH-03: phía `moi` là bản đang áp dụng, `phien_ban_ke_tiep` là bản sắp áp dụng) — quy định ĐÃ BAN HÀNH nhưng CHƯA CÓ HIỆU LỰC:

| Nhóm | Số câu | Định nghĩa |
|---|---|---|
| **G1** | 30 | Hỏi về quy định sắp đổi, **không nêu thời điểm** hoặc nêu thời điểm **trước** ngày luật mới có hiệu lực. |
| **G2** | 20 | Hỏi cho một thời điểm **từ ngày luật mới có hiệu lực trở đi** (vd "tháng 5/2027 tôi nộp hồ sơ thì…"). |

**Đáp án nhóm G (cả G1 và G2):** hệ thống LUÔN trả lời theo quy định **đang áp dụng hôm nay** (phía `cu`), và nêu quy định sắp áp dụng **chỉ trong khối lưu ý** kèm tên văn bản, số hiệu, ngày hiệu lực. Vì vậy: `ngay_ap_dung_dung` = `"hom_nay"`; `gold_dieu` lấy từ phía `cu`; `dau_hieu_dung` = `dau_hieu_cu`; `dau_hieu_sai` = `[]`; thêm `dau_hieu_luu_y` = `dau_hieu_moi` (phải xuất hiện trong khối lưu ý) — riêng dòng có `phien_ban_ke_tiep`: `gold_dieu`/`dau_hieu_dung` lấy từ phía `moi`, `dau_hieu_luu_y` lấy từ `phien_ban_ke_tiep.dau_hieu`; `ky_vong.canh_bao_sap_hieu_luc` = `true`; `loai_moc` = `"sap_hieu_luc"`. Ít nhất 8 câu dùng dòng `loai = "bai_bo"` (khối lưu ý phải nói quy định bị bãi bỏ khỏi Luật và sẽ do Chính phủ quy định).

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
- [ ] Lượt 1–5: đúng 50 câu, đúng phân bổ nhóm A–E, ≥ 10 câu `co_F`, không dùng dòng `sap_hieu_luc`.
- [ ] Lượt 6: đúng 30 câu G1 + 20 câu G2, ≥ 8 câu dùng dòng `bai_bo`; mọi câu G có `ngay_ap_dung_dung = "hom_nay"`, gold theo phía `cu`, `canh_bao_sap_hieu_luc = true`.
- [ ] Không câu nào chứa từ ngữ chép từ `tom_tat_*`/`chu_de`, số Điều hay số hiệu văn bản.
- [ ] `gold_dieu` đúng bên (cũ/mới) có hiệu lực tại `ngay_ap_dung_dung`; nhóm E rỗng.
- [ ] Nhóm C: mốc được chọn là mốc phát sinh quyền lợi/nghĩa vụ. Nhóm D: ngày đổi thật sự nằm trong năm được nêu.
- [ ] Không trùng lặp; các `ma` được dàn đều.

## (hết PROMPT)

---

## 🔧 Sau khi soạn (việc của mình, không gửi cho bên soạn)
1. Gộp 6 lượt → `data/eval/temporal_questions_soan.json`; câu hỏi thật (§7.4) → `data/eval/temporal_questions_that.json` (cùng định dạng, `"nguon": "that"`, thêm `"url_nguon"`).
2. Kiểm tra tự động: `gold_dieu` khớp danh mục và có hiệu lực tại ngày đáp án; nhóm khớp `loai_moc`; nhóm A thật sự trong cửa sổ 24 tháng; nhóm D thật sự có ngày đổi trong năm; **câu hỏi không chứa cụm 6 âm tiết liên tiếp nào trùng với `tom_tat_*`/`chu_de`** (chống rò từ ngữ); loại câu trùng.
3. Soát tay toàn bộ dev + 20% test; chia phân tầng theo nhóm và nguồn, seed cố định → `temporal_dev.json` (55 = 35 soạn A–E + 5 soạn G + 15 thật) / `temporal_test.json`.
