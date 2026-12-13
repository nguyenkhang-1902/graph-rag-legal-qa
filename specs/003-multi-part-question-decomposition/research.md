# 🔬 Research — 003 Tách câu hỏi nhiều ý

> 📅 2026-12-13 · Máy công ty (RTX 3050) · qwen2.5:7b-instruct · gold history (MTRAG-style) · nhiễu run-to-run ~5 điểm

## 1. 🧭 Bộ phân luồng (router) — T006

430 lượt longconv đã gán nhãn, prompt v2:

| Chỉ số | Kết quả | SC-005 |
|---|---|---|
| Accuracy | 87,2% | ✅ ≥ 85% |
| Recall lượt nhiều ý | 32/36 (89%) | — |
| Câu 1 ý bị đẩy nhầm sang nhiều ý | 12,9% (51 lượt) | ❌ ≤ 5% |

> [!NOTE]
> Nhiều lượt "đẩy nhầm" thực ra hỏi 2 thông tin thật — nhãn gold theo *kiểu lượt hội thoại*, không theo *cấu trúc câu hỏi*. Prompt v1 quá bảo thủ (8/8 mẫu nhiều ý → `don`), đã bỏ.

## 2. ⚖️ A/B — T007 (94 lượt longconv + 15 câu multipart)

| Nhóm | Chỉ số | Cờ TẮT | Cờ BẬT | Δ |
|---|---|---|---|---|
| 36 lượt nhiều ý | trích ĐỦ gold | 19/36 (53%) | 16/35 (46%) + 1 timeout | ❌ −7 |
| | gold được trích | 48/72 (67%) | 44/70 (63%) | ❌ |
| | câu có "chưa tìm thấy" | 11 | 14 (12 do 1 ý bị từ chối) | ❌ |
| 50 lượt 1 ý bị đẩy nhầm | trích ĐỦ gold | 26/50 (52%) | 23/50 (46%) | ❌ −6 |
| Multipart 15 câu | trích ĐỦ gold | 6/15 | 5/15 | ≈ |
| | Ý ĐƯỢC TRẢ LỜI | 23/32 (72%) | 24/32 (75%) | ≈ +1 |
| 8 câu ngoài phạm vi | từ chối đúng | 8/8 | 7/8 | ❌ |
| Toàn bộ longconv | trích đủ | 45/86 | 39/86 | ❌ |
| Thời gian (tổng, gồm cả chấm) | longconv | 4438 s | 6504 s | 1,47× |
| | multipart | 760 s | 1353 s | 1,78× |

### 🎯 Đối chiếu Success Criteria

| SC | Kết quả |
|---|---|
| SC-001 nhiều ý ≥ 60% | ❌ 46% (bản tắt đã 53%) |
| SC-002 câu 1 ý không giảm quá nhiễu | ❌ −6 điểm (sát ngưỡng nhiễu nhưng cùng chiều xấu) |
| SC-003 ≤ 1,8× | ✅ 1,47–1,78× |
| SC-004 từ chối tự mâu thuẫn giảm | ❌ tăng (ý từ chối riêng trong section) |
| SC-005 router | ⚠️ đạt accuracy, không đạt tỉ lệ đẩy nhầm |
| SC-006 ngoài phạm vi 8/8, 0 lỗi | ❌ 7/8 + 1 timeout |

> [!IMPORTANT]
> 💡 **Quyết định: giữ `DECOMPOSE_ENABLED=false` (mặc định).** Mọi chênh lệch cùng chiều xấu; không SC chất lượng nào đạt.

## 3. 🐛 Vì sao kém hơn (giả thuyết, chưa tách riêng từng yếu tố)

1. **Mỗi ý chỉ 5 điều luật** (`DECOMPOSE_PART_ARTICLES`) — ít hơn ngữ cảnh luồng 1 ý → ý dễ "chưa tìm thấy" (12/35 câu nhiều ý có ≥1 ý bị từ chối).
2. **Hồ sơ người hỏi nối vào câu truy vấn retrieval** — làm nhiễu embedding/rerank (review đã nêu, smoke test ý 1 bị từ chối).
3. **Câu ngoài phạm vi bị tách** → một ý nhỏ khớp được điều luật thuế → trả lời bừa (lượt "căn chung cư cho sinh viên thuê").
4. Luồng 1 ý hiện tại **đã xử lý nhiều ý khá tốt** nhờ hậu xử lý từ chối theo ý (feature trước) → dư địa nhỏ.

> [!NOTE]
> Lượt cờ BẬT longconv chạy trên code trước commit `926144f` (cô lập lỗi theo ý); lỗi timeout duy nhất có thể đã được fix đó che, nhưng không đổi kết luận.

## 4. 🔜 Hướng tiếp (chưa làm)

- **Multi-query retrieval** (khuyến nghị): dùng các ý tách được chỉ để *truy hồi* (mỗi ý lấy top-k, hợp ngữ cảnh), vẫn **1 lần sinh** câu trả lời → giữ mạch lạc, tránh từ chối riêng từng ý, rẻ hơn.
- Thử lại per-ý với `DECOMPOSE_PART_ARTICLES=8` + bỏ hồ sơ khỏi truy vấn retrieval (chỉ chạy 36 + 15 câu, ~1h).
- Chặn tách khi câu bị đánh giá ngoài phạm vi.

## 5. 🪤 Bài học nền tảng PHẢI tuân

- **5a.** Prompt phân loại "khi phân vân chọn X" + ví dụ biên → model chọn X gần như tuyệt đối. Ví dụ phải cân bằng.
- **5b.** Console Windows cp1252 → script in tiếng Việt cần `PYTHONIOENCODING=utf-8`.
- **5c.** Eval không ghi latency từng câu → so tổng thời gian chạy (có lẫn thời gian chấm). Nếu cần SC-003 chính xác, thêm `elapsed` vào từng dòng kết quả.
