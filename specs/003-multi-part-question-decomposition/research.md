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

## 6. ⚖️ A/B v2 — tách để TRUY HỒI, sinh 1 lần (2026-12-14, commit `1024490`)

Spec: `spec-v2-multi-query.md`. Cùng 94 lượt + 15 câu multipart; cờ TẮT dùng lại số đo 2026-12-13 (luồng 1 ý không đổi code). Lượt longconv bị ngắt ở 84/94 → chạy tiếp bằng `--resume` (cùng commit, working tree sạch).

| Nhóm | Chỉ số | Cờ TẮT | v1 (trả lời từng ý) | **v2 (multi-query)** |
|---|---|---|---|---|
| 36 lượt nhiều ý | trích ĐỦ gold | **19/36** | 16/35 | 16/36 ❌ |
| | gold được trích | **48/72** | 44/70 | 44/72 ❌ |
| | câu có "chưa tìm thấy" | 11 | 14 | **6** ✅ |
| 50 lượt 1 ý bị đẩy nhầm | trích ĐỦ gold | **26/50** | 23/50 | 23/50 ❌ |
| Toàn longconv | retrieval (gold vào ngữ cảnh) | 123/155 | 121/155 | **125/155** |
| | gold được trích | **100/155** | 93/155 | 93/155 ❌ |
| Multipart 15 câu | trích ĐỦ | 6/15 | 5/15 | **7/15** |
| | Ý ĐƯỢC TRẢ LỜI | 23/32 | 24/32 | 24/32 ≈ |
| Ngoài phạm vi | từ chối đúng | 8/8 | 7/8 | **8/8** ✅ |
| Thời gian multipart (chạy liền, không ngắt) | tổng | **760 s** | 1353 s | **2840 s (3,7×)** ❌ |

### 🎯 Đối chiếu SC (spec v2)

| SC | Kết quả |
|---|---|
| SC-001 nhiều ý > 19/36 | ❌ 16/36 |
| SC-002 1 ý ≥ 26/50 − 3 | ⚠️ 23/50 — đúng mép ngưỡng nhiễu, cùng chiều xấu |
| SC-003 thời gian ≤ 1,5× | ❌ 3,7× (rerank (1 + số ý) lượt × pool 15 + 5/ý trên CPU) |
| SC-004 ngoài phạm vi 8/8, 0 lỗi | ✅ |
| SC-005 multipart ≥ 23/32 | ✅ 24/32 |

> [!IMPORTANT]
> 💡 **Quyết định: giữ `DECOMPOSE_ENABLED=false`.** v2 sửa được 2 tác dụng phụ của v1 (từ chối giảm 11 → 6, ngoài phạm vi về 8/8) và đưa thêm gold vào ngữ cảnh, nhưng **số gold được trích không tăng** (93 vs 100) và chậm 3,7×.

### 🐛 Vì sao vẫn không thắng
1. **Retrieval không phải nút thắt của câu nhiều ý**: gold vào ngữ cảnh đã 85% (spec 002) — v2 chỉ thêm +2 gold. Nút thắt là **model 7b dùng ngữ cảnh** (trần utilization ~63–77%).
2. Ngữ cảnh xen kẽ theo từng ý đẩy bớt điều "tổng hợp" mà câu gốc xếp cao → model trích ít hơn dù ngữ cảnh "đủ ý" hơn.
3. Chi phí rerank tăng tuyến tính theo số ý trên CPU.

### 📌 Kết luận cả spec 003
Hai cách tách câu (trả lời từng ý / truy hồi từng ý) đều **không vượt** luồng 1 ý hiện tại trên bộ đo này. Luồng 1 ý + hậu xử lý từ chối (spec 002) đã xử lý câu nhiều ý ở mức tương đương. Đòn bẩy còn lại cho câu nhiều ý nằm ở **generation/model**, không ở retrieval.
