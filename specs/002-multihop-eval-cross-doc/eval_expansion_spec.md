# 🧪 Spec soạn bộ eval multi-article (giao cho AI ngoài — giữ trung lập)

> Mục đích: mở rộng bộ câu hỏi **đa-điều** để kiểm chứng kết quả POC (PPR+blend thắng dense,
> nhưng hiện chỉ dựa **1/7 câu** → cần mẫu lớn hơn mới tin được).
> Giao thức trung lập: **AI ngoài soạn câu, KHÔNG thấy cấu trúc graph** → nhóm làm Graph RAG
> chỉ lọc + đo như trọng tài. Tránh "overrated".

## 🎯 Yêu cầu
Soạn **20 câu hỏi** mà một người dân/NLĐ Việt Nam thật sự có thể hỏi về **lao động + BHXH**,
mỗi câu để trả lời ĐẦY ĐỦ cần **từ 2 điều luật trở lên** (lý tưởng là 2 điều ở **2 văn bản khác nhau**
— vd điều kiện ở Luật, mức/thủ tục ở Nghị định).

## 🔒 Ràng buộc TRUNG LẬP (bắt buộc — đọc kỹ)
1. ✅ Viết như **người dùng thật hỏi**: tình huống đời thường, giọng tự nhiên.
2. ❌ **KHÔNG** nhắc số điều/số khoản trong câu hỏi (không viết "theo Điều 85…"). Người dùng không biết số điều.
3. ❌ **KHÔNG** chép nguyên văn/cụm từ đặc trưng của điều luật vào câu hỏi (sẽ làm vector "teleport" thẳng tới điều đó → mất ý nghĩa đo multi-hop).
4. ✅ Câu phải cần **tổng hợp nhiều điều** mới trả lời trọn: vd vừa cần *điều kiện hưởng* vừa cần *mức hưởng/thủ tục* nằm ở điều khác.
5. ✅ Dùng **nguyên liệu `_corpus_index.json`** (đính kèm) để biết corpus có những điều nào → đảm bảo `gold` là điều CÓ THẬT trong corpus.
6. ❌ **KHÔNG** dùng kiến thức luật ngoài corpus. Nếu một điều cần thiết không có trong `_corpus_index.json` → bỏ câu đó.
7. ⚖️ Đa dạng chủ đề: thai sản, hưu trí, tử tuất, BHXH một lần, kỷ luật/sa thải, HĐLĐ, lao động chưa thành niên, ATVSLĐ, làm thêm giờ, trợ cấp thất nghiệp… Không dồn hết vào 1 nhóm.

## 📦 Nguyên liệu
Chỉ dùng file đính kèm **`_corpus_index.json`** — gồm 984 điều nội bộ, nhóm theo 18 văn bản,
mỗi điều có `so_dieu`, `article_id`, `topic` (dòng đầu nội dung). **Không được cấp sơ đồ tham chiếu** —
tự suy luận điều nào liên quan điều nào từ nội dung, như người đọc luật bình thường.

## 📋 Schema output (JSON array, đúng định dạng này)
```json
[
  {
    "q": "Câu hỏi tự nhiên của người dùng (không nhắc số điều).",
    "gold": ["<article_id-1>", "<article_id-2>"],
    "ghi_chu": "Vì sao cần cả 2 điều: điều A cho X, điều B cho Y."
  }
]
```
- `gold`: lấy **đúng `article_id`** từ `_corpus_index.json` (vd `41-2024-qh15_dieu-85`).
- 2–3 `gold`/câu. Ưu tiên câu mà 2 gold nằm ở **2 văn bản khác nhau**.

## 🚫 Ví dụ SAI (đừng làm)
- ❌ "Theo Điều 85 Luật BHXH, trợ cấp mai táng là bao nhiêu?" → nhắc số điều + chỉ 1 điều.
- ❌ "Người lao động được hưởng 'trợ cấp mai táng bằng 10 lần mức tham chiếu' khi nào?" → chép nguyên văn.

## ✅ Ví dụ ĐÚNG (mẫu từ bộ 7 hiện có)
- ✅ "Bố tôi mất, ông đóng BHXH bắt buộc 20 năm. Gia đình được hưởng những chế độ gì?"
  `gold = ["41-2024-qh15_dieu-85", "41-2024-qh15_dieu-86"]` (mai táng + tuất hằng tháng — 2 điều).

---
Sau khi có 20 câu → lưu vào `data/eval/_multi_expanded.json`. Nhóm Graph RAG sẽ:
1. Xác minh mọi `gold` tồn tại trong Neo4j.
2. Gán nhãn dense-hit / cần-graph (chạy dense-only vs PPR+blend).
3. Đo lại complete-set recall để xem "thắng" có bền trên mẫu lớn không.
