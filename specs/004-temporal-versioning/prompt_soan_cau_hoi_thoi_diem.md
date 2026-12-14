# 📝 Prompt soạn bộ câu hỏi eval "theo thời điểm" (spec 004)

> **Khi nào chạy:** sau khi kho mới có phiên bản đã dựng xong và xuất được 2 file đính kèm bên dưới.
> **Dán cho ai:** một mô hình ngôn ngữ mạnh bên ngoài (người soạn ≠ hệ thống được đo — giữ tính trung lập như các bộ eval trước).
> **Cách chạy:** chạy **6 lượt**, mỗi lượt yêu cầu 50 câu (đổi `{LUOT}` = 1…6 và `{ID_BAT_DAU}`), để tránh vượt giới hạn độ dài đầu ra. Tổng ~300 câu → lọc → chia dev 50 / test ~150 (spec §7).
> **Đính kèm mỗi lượt:**
> - `bang_phien_ban.json` — mọi Điều có ≥ 2 phiên bản hoặc thuộc văn bản bị thay thế: `article_id`, `van_ban` (số hiệu + tên), `so_dieu`, `tieu_de`, `phien_ban[]` gồm `version_id`, `tu`, `den`, `nguon`, `noi_dung`.
> - `danh_muc_van_ban.json` — mọi văn bản trong kho: số hiệu, tên, ngày hiệu lực, ngày hết hiệu lực, bị thay bởi.

---

## PROMPT (copy từ đây)

Bạn là chuyên gia pháp luật lao động – bảo hiểm xã hội Việt Nam và là người thiết kế bộ đánh giá cho một hệ thống hỏi đáp pháp luật. Hệ thống trả lời câu hỏi của **người lao động phổ thông** và phải chọn đúng **phiên bản điều luật có hiệu lực tại thời điểm của sự việc**.

**Hôm nay là 14/12/2026.** Dữ liệu pháp luật của hệ thống bắt đầu từ ngày **{MOC_DU_LIEU_SOM_NHAT}**.

Tôi đính kèm:
- `bang_phien_ban.json`: các Điều luật và các phiên bản của chúng, mỗi phiên bản có khoảng hiệu lực `[tu, den)` (`den` rỗng = còn hiệu lực).
- `danh_muc_van_ban.json`: danh mục văn bản và ngày hiệu lực.

### Nhiệm vụ
Soạn **50 câu hỏi** (lượt {LUOT}/6, mã câu bắt đầu từ `TD{ID_BAT_DAU}`) theo phân bổ nhóm sau:

| Nhóm | Số câu/lượt | Định nghĩa |
|---|---|---|
| **A** | 10 | Câu **không nêu thời điểm**, hỏi về Điều có phiên bản hiện hành **bắt đầu trong 24 tháng trước 14/12/2026**. Đáp án = phiên bản hiện hành; hệ thống phải cảnh báo chuyển tiếp. |
| **B** | 15 | Câu **nêu rõ một thời điểm trong quá khứ** (ngày, tháng/năm) mà tại đó áp dụng **phiên bản cũ**. |
| **C** | 11 | Câu **nêu từ hai mốc thời gian trở lên**, trong đó chỉ một mốc là **thời điểm phát sinh quyền lợi/nghĩa vụ** (vd "đóng BHXH từ 2010, nghỉ hưu tháng 6/2025" → mốc là 6/2025). |
| **D** | 9 | Câu **chỉ nêu năm**, và trong năm đó Điều liên quan **có thay đổi** (vd năm 2025 với Luật BHXH đổi ngày 01/7/2025). |
| **E** | 5 | Câu nêu thời điểm **trước {MOC_DU_LIEU_SOM_NHAT}** → hệ thống phải từ chối vì ngoài vùng dữ liệu. |

Ngoài ra, **ít nhất 10 câu** trong lượt (thuộc bất kỳ nhóm A–D) phải hỏi về Điều bị **sửa đổi từng khoản** (phiên bản có `nguon = "sua_doi"`) — gắn thêm cờ `F`.

### Quy tắc bắt buộc
1. **Chỉ dùng điều luật trong `bang_phien_ban.json`.** Mọi `gold_version_ids` phải có trong file và **có hiệu lực tại `ngay_ap_dung_dung`** (tức `tu ≤ ngày < den`). Không bịa điều luật, số liệu, ngày.
2. **Ngày áp dụng = thời điểm phát sinh quyền lợi hoặc nghĩa vụ** (nghỉ hưu, nghỉ việc, sinh con, bị tai nạn, ký/chấm dứt hợp đồng, nộp hồ sơ…) — **không** phải năm bắt đầu đóng BHXH hay năm sinh.
3. Câu chỉ nêu tháng/năm → `ngay_ap_dung_dung` là ngày 15 của tháng đó; chỉ nêu năm → ghi `"YYYY"` và đặt `loai_moc = "chi_nam"`. Câu không nêu thời điểm → `"hom_nay"`.
4. **Viết như người thật hỏi**: lời lẽ đời thường, có thể sai chính tả nhẹ hoặc viết tắt (BH, bhxh, HĐLĐ); **không chép nguyên văn** câu chữ trong luật; đa dạng vai người hỏi (công nhân, nhân viên văn phòng, người giúp việc, người nhà hỏi hộ, kế toán, người sắp nghỉ hưu…). Không dùng tên thật hay thông tin cá nhân có thể nhận dạng.
5. Mỗi câu trả lời được từ **tối đa 3 Điều**. Không hỏi câu cần so sánh hai thời kỳ.
6. **Không trùng lặp**: không hai câu cùng hỏi một Điều với cùng nhóm và cùng thời kỳ; các lượt khác nhau phải dùng Điều hoặc tình huống khác nhau khi có thể.
7. `dap_an_mau`: 2–4 câu, trả lời đúng theo phiên bản gold, có trích "(Điều X, số hiệu văn bản)". Với nhóm A, kết thúc bằng 1 câu nêu quy định trước ngày thay đổi. Với nhóm E, ghi đúng câu: "Hệ thống chỉ có dữ liệu pháp luật từ ngày {MOC_DU_LIEU_SOM_NHAT}."
8. `giai_thich`: 1 câu giải thích vì sao chọn ngày áp dụng và phiên bản đó.

### Định dạng đầu ra
Trả về **duy nhất một mảng JSON** (không kèm lời bình), mỗi phần tử:

```json
{
  "id": "TD{ID_BAT_DAU}",
  "nhom": "B",
  "co_F": false,
  "cau_hoi": "em nghỉ việc hồi tháng 3/2025 thì được hưởng trợ cấp thất nghiệp mấy tháng ạ?",
  "loai_moc": "ro_rang",
  "ngay_ap_dung_dung": "2025-03-15",
  "su_kien": "chấm dứt hợp đồng lao động",
  "gold_version_ids": ["38-2013-qh13_dieu-50@20150101"],
  "gold_article_ids": ["38-2013-qh13_dieu-50"],
  "ky_vong": {
    "canh_bao_chuyen_tiep": false,
    "canh_bao_uoc_luong": false,
    "tu_choi_ngoai_vung": false
  },
  "dap_an_mau": "…",
  "giai_thich": "Sự việc (nghỉ việc) xảy ra 3/2025, trước khi Luật Việc làm 2025 có hiệu lực 01/01/2026, nên áp dụng Luật Việc làm 2013."
}
```

`loai_moc` ∈ `khong_neu` (nhóm A) · `ro_rang` (nhóm B) · `nhieu_moc` (nhóm C) · `chi_nam` (nhóm D) · `ngoai_vung` (nhóm E).
Ví dụ trên chỉ minh hoạ định dạng — `version_id` thật lấy từ file đính kèm.

### Tự kiểm trước khi trả lời
- [ ] Đúng 50 câu, đúng phân bổ nhóm, ≥ 10 câu cờ F.
- [ ] Mọi `gold_version_ids` có trong file và hiệu lực tại `ngay_ap_dung_dung`.
- [ ] Nhóm C: mốc được chọn là mốc phát sinh quyền lợi/nghĩa vụ, không phải mốc đầu tiên trong câu.
- [ ] Nhóm D: trong năm được nêu thật sự có phiên bản bắt đầu hoặc kết thúc.
- [ ] Không câu nào chép nguyên văn luật; không trùng lặp.

## (hết PROMPT)

---

## 🔧 Sau khi soạn xong (việc của mình, không gửi cho bên soạn)
1. Gộp 6 lượt → `data/eval/temporal_questions_raw.json`.
2. Chạy kiểm tra tự động (gold tồn tại + hiệu lực đúng ngày; nhóm khớp `loai_moc`; nhóm A thật sự trong cửa sổ 24 tháng; nhóm D thật sự có thay đổi trong năm; loại câu trùng).
3. Soát tay toàn bộ dev + 20% test; chia phân tầng seed cố định → `temporal_dev.json` (50) / `temporal_test.json` (phần còn lại).
