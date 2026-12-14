# Xây dựng hệ thống hỏi đáp pháp luật Lao động – Bảo hiểm xã hội dựa trên Graph RAG: lịch sử phát triển và kết quả thực nghiệm

> **Phạm vi:** 2026-08-03 → 2026-12-14 · **Kho mã:** `graph-rag-legal-qa` · **Loại tài liệu:** báo cáo tổng kết kỹ thuật
> Tài liệu chi tiết đi kèm: `specs/001-graph-rag-core/research.md`, `specs/002-multihop-eval-cross-doc/research.md`, `specs/003-multi-part-question-decomposition/research.md`, `ROADMAP.md`.

---

## 📝 Tóm tắt

Báo cáo trình bày quá trình xây dựng và đánh giá một hệ thống hỏi đáp pháp luật tiếng Việt trong lĩnh vực lao động, tiền lương và bảo hiểm xã hội (BHXH), theo kiến trúc *Retrieval-Augmented Generation* (RAG) có kết hợp đồ thị tri thức (Graph RAG). Hệ thống chạy hoàn toàn cục bộ trên một thiết bị có GPU 6 GB VRAM, gồm: mô hình nhúng `bge-m3`, cơ sở dữ liệu vector ChromaDB, đồ thị Neo4j mô hình hóa quan hệ dẫn chiếu giữa các điều luật, bộ xếp hạng lại (*cross-encoder reranker*) và mô hình ngôn ngữ `qwen2.5:7b-instruct` qua Ollama.

Qua sáu giai đoạn trong khoảng bốn tháng, dự án ghi nhận ba kết quả chính. **Thứ nhất**, giả thuyết ban đầu cho rằng duyệt đồ thị cải thiện truy hồi đa điều luật không được xác nhận trên bộ đánh giá trung lập: mức cải thiện quan sát trên mẫu 7 câu (+15 điểm phần trăm) giảm còn +1/20 câu khi mở rộng mẫu. **Thứ hai**, nút thắt chất lượng nằm ở khâu sinh câu trả lời chứ không ở khâu truy hồi; tỷ lệ điều luật đúng được trích dẫn tăng từ 16% lên khoảng 69% chủ yếu nhờ cải tiến khâu sinh (trích dẫn theo số khối, xếp hạng lại, HyDE, từ điển thuật ngữ). **Thứ ba**, tỷ lệ trích dẫn đúng có thể mô hình hóa bằng tích của hai "trần" độc lập — *khả năng truy hồi* × *khả năng tận dụng ngữ cảnh của mô hình* — giải thích vì sao các kỹ thuật chỉ tác động vào truy hồi (như tách câu hỏi nhiều ý) không cải thiện kết quả cuối.

**Từ khóa:** Retrieval-Augmented Generation, Graph RAG, hỏi đáp pháp luật tiếng Việt, đánh giá hệ thống RAG, xếp hạng lại, HyDE, LLM-as-a-judge.

---

## 🎯 1. Giới thiệu

### 1.1. Bối cảnh

Người lao động thường gặp khó khăn khi tra cứu quy định về BHXH, thai sản, nghỉ hưu, thuế thu nhập cá nhân vì ba lý do: văn bản nằm rải rác ở nhiều tầng (Luật – Nghị định – Thông tư), thường xuyên được sửa đổi và thay thế, và dùng thuật ngữ pháp lý khác xa cách diễn đạt đời thường. Một mô hình ngôn ngữ lớn (LLM) trả lời bằng tri thức tham số dễ đưa ra thông tin lỗi thời hoặc bịa đặt; vì vậy cách tiếp cận RAG — truy hồi văn bản gốc rồi mới sinh câu trả lời kèm trích dẫn — được lựa chọn.

### 1.2. Bài toán

Cho câu hỏi tiếng Việt (có thể nằm trong hội thoại nhiều lượt), hệ thống cần:

1. **Truy hồi** — tìm các điều luật có hiệu lực liên quan trong kho văn bản.
2. **Trả lời** — sinh câu trả lời đúng, dễ hiểu với người lao động phổ thông.
3. **Trích dẫn** — chỉ rõ từng ý dựa trên Điều nào, văn bản nào, để người đọc kiểm chứng.
4. **Từ chối đúng lúc** — nói rõ "chưa tìm thấy quy định" khi không có căn cứ, thay vì suy đoán.

### 1.3. Ràng buộc

1. **Chạy cục bộ** — không gửi câu hỏi (có thể chứa thông tin cá nhân như mức lương) ra dịch vụ bên ngoài, không phát sinh chi phí API.
2. **Phần cứng hạn chế** — thiết bị thử nghiệm có GPU 6 GB VRAM và 32 GB RAM; thiết bị phát triển 16 GB RAM. Mô hình 14B không vừa VRAM.
3. **Đúng luật hiện hành** — ưu tiên dữ liệu nhỏ nhưng đúng hiệu lực hơn dữ liệu lớn nhưng lỗi thời.

### 1.4. Đóng góp của báo cáo

1. **Mô tả kiến trúc** — một pipeline Graph RAG hoàn chỉnh cho văn bản pháp luật tiếng Việt, có xử lý hiệu lực văn bản, hậu kiểm số liệu và nhãn mức độ căn cứ.
2. **Bộ đánh giá** — 11 bộ dữ liệu đánh giá xây dựng dần, gồm bộ 69 hội thoại dài / 428 lượt, cùng quy trình đo có kiểm soát nhiễu.
3. **Kết quả âm tính có số đo** — ghi nhận đầy đủ các hướng không hiệu quả (graph làm tầng truy hồi chính, hybrid BM25, vector cấp Khoản, tách câu hỏi nhiều ý) để tránh lặp lại.
4. **Mô hình hai trần** — một khung phân tích đơn giản giúp định vị nút thắt và chọn hướng tối ưu.

---

## 📚 2. Công trình liên quan

1. **RAG** — Lewis và cộng sự [1] đề xuất kết hợp truy hồi văn bản với mô hình sinh để giảm bịa đặt và cập nhật tri thức không cần huấn luyện lại.
2. **Graph RAG** — Edge và cộng sự [2] dùng đồ thị tri thức để tổng hợp thông tin toàn cục; HippoRAG [3] dùng Personalized PageRank (PPR) [4] trên đồ thị để truy hồi đa bước (*multi-hop*). Dự án thử nghiệm ý tưởng PPR ở giai đoạn 4.
3. **Truy hồi lai và hợp nhất thứ hạng** — BM25 [5] cho khớp từ khóa; Reciprocal Rank Fusion (RRF) [6] hợp nhất nhiều bảng xếp hạng dựa trên thứ hạng thay vì điểm số.
4. **Xếp hạng lại** — cross-encoder [7] đọc đồng thời câu hỏi và văn bản, chính xác hơn bi-encoder nhưng tốn chi phí, nên chỉ áp dụng cho tập ứng viên nhỏ.
5. **Viết lại truy vấn** — HyDE [8] sinh một tài liệu giả định để thu hẹp khoảng cách từ vựng giữa câu hỏi và văn bản; viết lại truy vấn theo ngữ cảnh hội thoại [9]; tách câu hỏi phức thành câu con [10] và truy hồi đa truy vấn [11].
6. **Mô hình nhúng đa ngôn ngữ** — BGE-M3 [12] hỗ trợ tiếng Việt, dùng làm mô hình nhúng chính.
7. **Giới hạn ngữ cảnh dài** — Liu và cộng sự [13] chỉ ra LLM dễ bỏ sót thông tin nằm giữa ngữ cảnh dài, là cơ sở để giới hạn số khối ngữ cảnh.
8. **Đánh giá** — MTRAG [14] đề xuất đánh giá hội thoại RAG nhiều lượt với lịch sử chuẩn; LLM-as-a-judge [15] và hội đồng nhiều giám khảo PoLL [16] cho chấm tự động, với yêu cầu hiệu chuẩn theo nhãn người.
9. **Dữ liệu pháp luật tiếng Việt** — Zalo AI Challenge 2021 Legal Text Retrieval [17] và ALQAC [18].
10. **Dự án tiền nhiệm** — `rag-chatbot-document-QA` [19]: chatbot RAG cục bộ cho tài liệu nội bộ (LangChain + Chroma + Ollama, hybrid search + reranker). Dự án hiện tại kế thừa kinh nghiệm về `bge-m3`, Ollama, cross-encoder và bộ dữ liệu Zalo; điểm khác biệt là bổ sung đồ thị dẫn chiếu, xử lý hiệu lực văn bản và tập trung vào miền pháp luật.

---

## 🏗️ 3. Kiến trúc hệ thống (trạng thái 2026-12-14)

### 3.1. Luồng xử lý một câu hỏi

1. **Viết lại câu hỏi (condense)** — nếu có lịch sử hội thoại, LLM gộp câu hỏi nối tiếp thành câu hỏi độc lập (few-shot, 3 ví dụ).
2. **Bắc cầu thuật ngữ** — từ điển 39 cặp đổi cách nói đời thường sang thuật ngữ pháp lý (vd "nghỉ không phép" → "tự ý bỏ việc"), kèm một truy vấn thứ hai chỉ gồm thuật ngữ.
3. **HyDE (tùy chọn)** — sinh đoạn trả lời giả định theo văn phong pháp lý rồi ghép vào truy vấn.
4. **Truy hồi dày (dense)** — nhúng bằng `bge-m3`, tìm trong ChromaDB (khoảng cách cosine, ngưỡng tương đồng 0,60), lấy 15 điều ứng viên làm điểm vào.
5. **Duyệt đồ thị** — Neo4j mở rộng theo cạnh `REFERENCES` tối đa 2 bước; giữ vai trò bổ trợ, không phải tầng truy hồi chính.
6. **Xếp hạng lại** — `bge-reranker-v2-m3` (chạy CPU) chấm lại, giữ tối đa 10 khối, mỗi khối tối đa 3.000 ký tự.
7. **Bộ tính tất định** — câu hỏi cần tính thuế TNCN hoặc tuổi nghỉ hưu được định tuyến qua *tool calling* tới hàm Python; LLM chỉ diễn giải kết quả.
8. **Sinh câu trả lời** — `qwen2.5:7b-instruct` (ngữ cảnh 8.192 token, nhiệt độ 0,2) trả lời và trích dẫn theo số khối `[N]`.
9. **Hậu xử lý** — đổi `[N]` thành "(Điều X, văn bản)", thu gọn chuỗi trích dẫn dồn, cắt phần sinh sau câu từ chối, bỏ câu từ chối thừa, cảnh báo trích dẫn ngoài ngữ cảnh, hậu kiểm số liệu không có căn cứ, cảnh báo hiệu lực văn bản, gán nhãn mức độ căn cứ (có căn cứ / cần kiểm chứng / chưa đủ căn cứ).

### 3.2. Thành phần

| Vai trò | Thành phần |
|---|---|
| Mô hình nhúng | `BAAI/bge-m3` (1.024 chiều) |
| Cơ sở dữ liệu vector | ChromaDB, collection `legal_articles`, cosine |
| Đồ thị tri thức | Neo4j: Văn bản → Chương → Điều → Khoản; cạnh `REFERENCES`, `DEFINES`/`USES_TERM`, `SUPERSEDES` |
| Xếp hạng lại | `BAAI/bge-reranker-v2-m3` (cross-encoder, CPU) |
| Mô hình sinh | `qwen2.5:7b-instruct` qua Ollama |
| Phục vụ | FastAPI `/chat` (xác thực Bearer token, đóng khi thiếu cấu hình); giao diện Next.js 15 qua proxy phía máy chủ |
| Kho văn bản | 24 văn bản, 1.148 Điều (Luật BHXH 2024, Bộ luật Lao động 2019, Luật Việc làm 2025, Luật Công đoàn 2024, Luật Thuế TNCN 2025 và các nghị định, thông tư hướng dẫn) |

### 3.3. Các cờ tính năng chính

| Cờ | Mặc định | Ghi chú |
|---|---|---|
| `RERANK_ENABLED` | true | Cải thiện đo được (mục 5.6) |
| `HYDE_ENABLED` | false | Cải thiện đo được nhưng thêm 1 lời gọi LLM/câu |
| `CALC_TOOLS_ENABLED` | true | Bộ tính thuế, tuổi hưu |
| `DECOMPOSE_ENABLED` | false | Không cải thiện (mục 5.7) |
| `REFUSAL_NLI_ENABLED` | false | Độ chính xác chưa đạt (mục 5.7) |

---

## 🧪 4. Phương pháp đánh giá

### 4.1. Bộ dữ liệu

| # | Bộ | Kích thước | Cách xây dựng | Mục đích đo |
|---|---|---|---|---|
| 1 | Zalo gold *(đã gỡ)* | 793 câu, 1 điều đúng/câu | Bộ công khai [17] | Recall@4, MRR |
| 2 | Multi-hop Zalo *(đã gỡ)* | 32 câu | Sinh từ chuỗi dẫn chiếu thật | Truy hồi đa bước |
| 3 | `bhxh_eval_set` | 30 câu | Điều đúng xác minh thủ công | Recall@k |
| 4 | `bhxh_qa_set` | 110 câu (Đúng/Sai, trắc nghiệm, tự luận, ngoài phạm vi) | Theo định dạng ALQAC [18] | Độ đúng câu trả lời |
| 5 | `bhxh_graph_set` | 31 câu (18 đa bước + 13 định nghĩa) | Điều đúng kiểm tồn tại trong đồ thị | Giá trị của đồ thị |
| 6 | `_multi7` | 7 câu đa điều | Trích từ bộ 3 và 4 | Lấy đủ bộ điều đúng |
| 7 | `_multi_expanded` | 20 câu / 55 điều đúng, chéo Luật ↔ Nghị định | Soạn độc lập, người soạn không thấy cấu trúc hệ thống | Lấy đủ bộ điều đúng |
| 8 | `multi_part_questions` | 15 câu / 32 ý | Soạn thủ công | Số ý được trả lời |
| 9 | `followup_conversations` | 10 hội thoại | Soạn thủ công | Câu hỏi nối tiếp |
| 10 | `long_conversations` | 69 hội thoại / 428 lượt, 8 loại lượt | Soạn độc lập, đã hiệu đính 53 nhãn | Hội thoại dài |
| 11 | `refusal_judge_labels` | 31 câu (23 nhãn rõ) | Nhãn sơ bộ, chưa duyệt | Hiệu chuẩn giám khảo tự động |

### 4.2. Chỉ số

1. **Recall@k / MRR** — điều đúng có nằm trong k kết quả đầu; nghịch đảo thứ hạng của điều đúng đầu tiên.
2. **Gold vào ngữ cảnh** — tỷ lệ điều đúng có mặt trong ngữ cảnh đưa cho LLM (đo truy hồi).
3. **Gold được trích** — tỷ lệ điều đúng xuất hiện trong trích dẫn của câu trả lời (đo kết quả cuối).
4. **Trích đủ** — tỷ lệ câu hỏi mà câu trả lời trích đủ mọi điều đúng.
5. **Độ chính xác trích dẫn** — số trích dẫn đúng / tổng số trích dẫn; là cận dưới vì mô hình có thể trích thêm điều liên quan hợp lệ. Dùng để phát hiện cải thiện giả do "nhồi" trích dẫn.
6. **Từ chối đúng** — tỷ lệ câu ngoài phạm vi được từ chối.

### 4.3. Quy trình

1. **Hai tầng** — truy hồi đo tất định; sinh câu trả lời đo bằng trích dẫn so với điều đúng.
2. **Lịch sử chuẩn kiểu MTRAG [14]** — ở hội thoại dài, lịch sử mỗi lượt là câu trả lời mẫu, tránh lỗi lượt trước lan sang lượt sau.
3. **Kiểm soát nhiễu** — chạy lặp cùng dữ liệu cho chênh lệch khoảng **5 điểm phần trăm**; mọi khác biệt nhỏ hơn ngưỡng này được coi là không có ý nghĩa.
4. **Giám khảo tự động** — mô hình sinh không tự chấm; giám khảo phải được hiệu chuẩn với nhãn người trước khi sử dụng.
5. **Tái lập** — mỗi lần chạy lưu cấu hình; có checkpoint theo lượt để tiếp tục khi bị gián đoạn.

---

## 🕰️ 5. Quá trình phát triển

### 5.1. Giai đoạn 1 — Dựng engine trên kho đa lĩnh vực (2026-08-03 → 08-10)

**Mục tiêu.** Xây dựng engine Graph RAG trên kho Zalo Legal Text Retrieval (61.068 văn bản) và kiểm định giả thuyết rằng duyệt đồ thị vượt baseline Hybrid + Reranker nhờ truy hồi đa bước.

**Thực hiện.**
1. **Quy trình** — phát triển theo đặc tả (constitution → spec → plan → tasks) và kiểm thử trước (TDD).
2. **Nạp dữ liệu** — ingest theo lô có điểm lưu nguyên tử, đã thử ngắt cưỡng bức và khôi phục đúng; kết quả 60.679 Điều, 3.203 văn bản, 37.875 cạnh dẫn chiếu.
3. **Truy hồi** — điểm vào bằng vector, duyệt N bước có chống vòng, xếp hạng và cắt ngữ cảnh 10 Điều.
4. **Trích xuất quan hệ** — thuật ngữ (DEFINES/USES_TERM) bằng luật và biểu thức chính quy; quan hệ sửa đổi/thay thế bằng LLM.

**Kết quả** (793 câu, Recall@4).

| Cấu hình | Recall@4 | MRR |
|---|---|---|
| Chỉ vector (dense) | 82,1% | 0,668 |
| Hybrid BM25 + dense (RRF) | 78,6–79,2% | — |
| Hybrid + Reranker | **87,6%** | 0,751 |
| Graph RAG, ngưỡng tương đồng 0,65 | 69,5% | — |
| Graph RAG, tắt ngưỡng | 81,8% | — |

**Nhận xét.**
1. **Ngưỡng tối ưu trên mẫu nhỏ không khái quát** — ngưỡng 0,65 cho 90,6% trên 32 câu nhưng làm mất 12,3 điểm trên 793 câu.
2. **Đồ thị đóng góp rất ít** — chỉ +3,1 điểm trên bộ 32 câu đa bước; chỉ vector đã đạt 87,5%.
3. **Tối ưu hạ tầng** — tăng tốc nhúng trên GPU từ 1,1 lên 7,3–8,5 lần so với CPU nhờ bỏ kiểm tra mạng lúc khởi tạo và sắp lô theo độ dài; giải phóng mô hình nhúng trước khi xếp hạng lại giảm thời gian từ 28 s xuống 5 s mỗi câu.

### 5.2. Chuyển hướng sang miền BHXH – Lao động (2026-08-20 → 08-25)

**Lý do.**
1. **Dữ liệu lỗi thời** — kho Zalo dừng ở năm 2021, không có Luật BHXH 2024 (hiệu lực 01/7/2025).
2. **Nhiễu đa lĩnh vực** — nhiều văn bản ngoài phạm vi người lao động quan tâm.
3. **Thiếu thông tin hiệu lực** — không xác định được văn bản còn hay hết hiệu lực.

**Quyết định.** Giữ nguyên engine (độc lập miền), xây lại tầng dữ liệu, đặc tả và đánh giá. Nguyên tắc định hướng: *dữ liệu nhỏ và đúng tốt hơn dữ liệu lớn và lỗi thời*. Kho Zalo được gỡ bỏ hoàn toàn.

### 5.3. Giai đoạn 2 — Nền dữ liệu có yếu tố thời gian (2026-08-21 → 08-28)

**Thực hiện.**
1. **Thu thập** — bộ thu thập dùng trình duyệt tự động cho cổng văn bản pháp luật quốc gia (trang cần hiển thị JavaScript).
2. **Siêu dữ liệu hiệu lực** — ngày hiệu lực, ngày hết hiệu lực, trạng thái, chế độ BHXH; quan hệ `SUPERSEDES`.
3. **Dựng kho bằng một lệnh** — xóa → nạp → nhúng → dẫn chiếu → đối soát, có tính lũy đẳng.
4. **Chống bịa trích dẫn** — chặn trích dẫn văn bản ngoài ngữ cảnh.
5. **Chuẩn hóa dẫn chiếu chéo** — bảng bí danh văn bản, nâng số cạnh Nghị định → Luật phân giải đúng từ 1 lên 171.

**Kết quả.** Kho tăng từ 11 lên 18 văn bản (984 Điều, 3.194 Khoản). Truy hồi đạt recall@10 = 100% trên bộ 30 câu. Bộ hỏi đáp 110 câu đạt 86,4% (Đúng/Sai 96,8%, trắc nghiệm 82,8%, tự luận 74,3%, ngoài phạm vi 100%).

### 5.4. Giai đoạn 3 — Hiệu lực văn bản và sản phẩm hóa (2026-08-26 → 12-02)

**Thực hiện.**
1. **Kiểm tra độ mới** — công cụ phát hiện 3/19 văn bản hết hiệu lực toàn bộ và 5 văn bản hết hiệu lực một phần; thay Luật Việc làm 2013 bằng Luật 74/2025 và cập nhật các nghị định liên quan.
2. **Bộ phân giải thời gian** — trả cảnh báo khi văn bản trong ngữ cảnh chưa có hoặc đã hết hiệu lực, gợi ý văn bản thay thế.
3. **Bảo mật** — xác thực Bearer token, đóng khi thiếu cấu hình; giao diện giữ token phía máy chủ.
4. **Tín hiệu tin cậy** — hậu kiểm số liệu không có trong nguồn; nhãn căn cứ ba mức.
5. **Hiệu chỉnh ngưỡng** — hạ ngưỡng tương đồng từ 0,65 xuống 0,60 (ngưỡng cũ loại mất hai điều đúng có điểm 0,62–0,64); độ đúng hỏi đáp 82,7% → 83,6%.

### 5.5. Giai đoạn 4 — Kiểm chứng lại vai trò của đồ thị (2026-12-07 → 12-08)

**Câu hỏi nghiên cứu.** Duyệt đồ thị có cải thiện truy hồi cho câu hỏi cần nhiều điều luật hay không, khi đánh giá trên dữ liệu trung lập?

**Phương pháp.** Bộ câu hỏi được soạn bởi bên không thấy cấu trúc hệ thống. So sánh bốn hướng: chỉ vector, RRF (vector + BM25), PPR + trộn điểm vector, tách câu + duyệt hai chiều.

**Kết quả.**

| Hướng | Bộ 31 câu (1 điều đúng) | Bộ 7 câu (đa điều) | Bộ 20 câu (đa điều) | Chi phí thêm |
|---|---|---|---|---|
| Chỉ vector | 96,8% | 71% | 13/20 · 80% | — |
| RRF | 93,5% | — | — | +42 ms |
| PPR + trộn điểm | 96,8% | 86% | 14/20 · 82% | < 10 ms |
| Tách câu + hai chiều | 93,5% | 86% | — | +4,7 s |
| Vector cấp Khoản | — | 64% | 13/20 · 82% | — |

**Nhận xét.**
1. **Hiệu ứng mẫu nhỏ** — mức tăng +15 điểm của PPR trên 7 câu chỉ còn +1/20 câu trên bộ lớn hơn; toàn bộ chênh lệch đến từ một câu.
2. **Truy hồi dày đã đủ mạnh** — câu hỏi về Điều B thường mang ngữ nghĩa của chính Điều B, nên tìm trực tiếp mà không cần đi qua đồ thị.
3. **Nghịch lý mật độ cạnh** — từ khoảng 15 điểm vào, hai bước duyệt chạm tới 7–19% toàn kho; tăng độ phủ nhưng làm loãng ngữ cảnh.
4. **Vector cấp Khoản gây hại** — nhiều Khoản của cùng một Điều dài chiếm chỗ trong cửa sổ kết quả, đẩy các Điều khác ra ngoài.

**Quyết định.** Truy hồi dày là xương sống; đồ thị dùng để giải thích chuỗi dẫn chiếu và xử lý hiệu lực, không làm tầng truy hồi chính.

### 5.6. Giai đoạn 5 — Tối ưu khâu sinh câu trả lời (2026-12-08 → 12-11)

**Phát hiện mở đầu.** Trên bộ 20 câu đa điều, 71% điều đúng đã có trong ngữ cảnh nhưng chỉ **16%** được trích dẫn, và **0/20** câu trích đủ. Mô hình còn bịa số hiệu văn bản và tiếp tục sinh nội dung sau câu từ chối. Nút thắt vì vậy nằm ở khâu sinh.

**Các cải tiến theo thứ tự.**

| # | Cải tiến | Gold vào ngữ cảnh | Gold được trích | Độ chính xác trích |
|---|---|---|---|---|
| 0 | Ban đầu | 71% | 16% | — |
| 1 | Trích dẫn theo số khối `[N]`, từ chối sạch, yêu cầu dùng đủ các khối liên quan | 71% | 44% | — |
| 2 | Bật xếp hạng lại (lấy 15, giữ 10) | 84% | 53% | 39% |
| 3 | HyDE | 87% | 67% | 37% |
| 4 | Giới hạn độ dài khối, từ điển thuật ngữ, mở rộng kho lên 24 văn bản | 89% | 69% | 37% |
| 5 | Thu gọn chuỗi trích dẫn dồn | 89% | 65% | **48%** |

**Thí nghiệm bị loại.**
1. **Nới ngữ cảnh lên 14 khối** — độ chính xác trích dẫn giảm còn 24% vì mô hình "nhồi" trích dẫn, gold được trích không tăng.
2. **Tinh chỉnh tham số xếp hạng lại** — độ chính xác giảm 39% → 31%.
3. **Trích dẫn hai pha** — không thêm điều đúng nào, gấp đôi thời gian.
4. **Mô hình 14B** — 58% trích, độ chính xác 49%, nhưng chậm 3,4 lần do không vừa VRAM; chỉ dùng làm mốc đo trần.

**Mô hình hai trần.** Tỷ lệ trích đúng xấp xỉ tích của hai đại lượng độc lập:

> *gold được trích ≈ khả năng truy hồi × khả năng tận dụng ngữ cảnh*

Với mô hình 7B: 0,84 × 0,63 ≈ 53%; với 14B: 0,80 × 0,74 ≈ 59%, khớp số đo. Muốn vượt 70% phải nâng đồng thời cả hai thừa số.

**Các bổ sung khác.**
1. **Bộ tính tất định** — thuế TNCN theo Luật 109/2025 và tuổi nghỉ hưu theo Nghị định 135/2020, gọi qua tool calling: bộ định tuyến chọn đúng hàm và tham số 11/12 câu; câu hỏi tính toán đúng từ 0/2 lên 4/4.
2. **Câu hỏi nối tiếp** — viết lại câu hỏi theo lịch sử với ví dụ mẫu: trích đủ từ 2/10 lên 5/10, viết lại đúng ý 8/10.
3. **Đánh giá diện rộng** — 95 câu hỏi đáp BHXH trích đủ 88%; 30 câu bộ đánh giá 93%; bộ 20 câu đa điều 45%; ngoài phạm vi từ chối đúng 15/15.

### 5.7. Giai đoạn 6 — Hội thoại dài, câu từ chối và câu hỏi nhiều ý (2026-12-12 → 12-14)

**Hội thoại dài.** Mở rộng bộ đánh giá lên 69 hội thoại / 428 lượt. Tỷ lệ trích đủ chung **51%** (215/420), ổn định giữa các lần chạy. Hai loại lượt yếu nhất: *giải thích lại* (35%) và *câu hỏi nhiều ý* (44%). Vị trí lượt trong hội thoại không ảnh hưởng đáng kể (lượt 1: 54%, lượt 7 trở đi: 48%).

**Xử lý câu từ chối thừa.** Hậu xử lý loại câu "chưa tìm thấy quy định" khi câu trả lời đã có trích dẫn: số câu từ chối chêm sau nội dung đã trích giảm **45 → 0**, trích đủ 39 → 44/95.

**Phát hiện từ chối tự mâu thuẫn bằng giám khảo tự động.**

| Phương pháp | Khớp nhãn tham chiếu (23 câu) |
|---|---|
| NLI (mDeBERTa) | 10–11 |
| Giám khảo v1 (3 mô hình) | 10–13 |
| Giám khảo v2: gemma3:4b | 19 (83%) |
| Giám khảo v2: Vi-Qwen2-7B-RAG | 19 (83%) |
| Cặp gemma + Vi-Qwen2, chỉ tính khi đồng thuận | đồng thuận 19/23, đúng 17/19 (89%) |

Thay đổi quyết định là thiết kế lời nhắc (không gợi ý đáp án, bắt trích bằng chứng trước khi kết luận), không phải số lượng giám khảo. Do nhãn tham chiếu chưa được người duyệt, phương pháp chỉ dùng cho đánh giá, chưa đưa vào vận hành.

**Tách câu hỏi nhiều ý (spec 003).** Bộ định tuyến đạt độ chính xác 87,2%. Hai biến thể được so sánh với cấu hình không tách:

| Chỉ số | Không tách | Trả lời từng ý | Tách để truy hồi, sinh một lần |
|---|---|---|---|
| Trích đủ — 36 lượt nhiều ý | **19/36** | 16/35 | 16/36 |
| Trích đủ — 50 lượt một ý | **26/50** | 23/50 | 23/50 |
| Gold vào ngữ cảnh (155) | 123 | 121 | **125** |
| Gold được trích (155) | **100** | 93 | 93 |
| Ngoài phạm vi từ chối đúng | 8/8 | 7/8 | 8/8 |
| Thời gian (bộ 15 câu) | 1× | 1,8× | 3,7× |

Cả hai biến thể đều không vượt cấu hình gốc. Biến thể thứ hai đưa được nhiều điều đúng vào ngữ cảnh nhất nhưng số điều được trích không tăng — phù hợp với mô hình hai trần: tác động vào thừa số truy hồi không cải thiện kết quả khi thừa số tận dụng là giới hạn. Tính năng được giữ ở trạng thái tắt.

---

## 📊 6. Tổng hợp kết quả thực nghiệm

| # | Thí nghiệm | Kết quả chính | Quyết định |
|---|---|---|---|
| 1 | Ngưỡng tương đồng 0,65 (793 câu) | 69,5% so với 81,8% khi tắt | Bỏ ngưỡng cao |
| 2 | Hybrid BM25 + RRF | Thấp hơn chỉ vector ở cả hai kho | Loại |
| 3 | Đồ thị làm tầng truy hồi chính | +1/20 câu trên bộ trung lập | Loại |
| 4 | PPR + trộn điểm | +1/20 câu | Không bật |
| 5 | Vector cấp Khoản | 71% → 64% | Hoàn tác |
| 6 | Trích dẫn theo số khối | 16% → 44% | Áp dụng |
| 7 | Xếp hạng lại | 44% → 53% | Áp dụng |
| 8 | HyDE | 53% → 67% | Khuyến nghị, bật theo cờ |
| 9 | Nới ngữ cảnh 14 khối | Độ chính xác 24% | Loại |
| 10 | Mô hình 14B | 58%, chậm 3,4× | Chỉ làm mốc trần |
| 11 | Từ điển thuật ngữ + mở rộng kho | 69% | Áp dụng |
| 12 | Bộ tính tất định | 0/2 → 4/4 | Áp dụng |
| 13 | Thu gọn trích dẫn dồn | Độ chính xác 37% → 48% | Áp dụng |
| 14 | Viết lại câu hỏi nối tiếp | 2/10 → 5/10 | Áp dụng |
| 15 | Loại câu từ chối thừa | 45 → 0 câu | Áp dụng |
| 16 | NLI phát hiện từ chối mâu thuẫn | ≈ 50% | Không bật |
| 17 | Giám khảo v2 theo đồng thuận | 89% khi đồng thuận | Chỉ dùng đánh giá |
| 18 | Tách câu, trả lời từng ý | 16/35 < 19/36 | Không bật |
| 19 | Tách câu, truy hồi đa truy vấn | 16/36, chậm 3,7× | Không bật |

---

## 💬 7. Thảo luận

1. **Mẫu nhỏ dẫn tới kết luận sai** — ít nhất ba lần trong dự án (ngưỡng 0,65; đồ thị ở giai đoạn 2; PPR ở giai đoạn 4), một cải thiện lớn trên mẫu dưới 35 câu biến mất khi mở rộng. Bài học phương pháp: không ra quyết định kiến trúc dựa trên bộ dưới 20 câu, và luôn so chênh lệch với mức nhiễu đo được.
2. **Đo kết quả cuối, không chỉ đo truy hồi** — giai đoạn 1–4 tối ưu recall truy hồi trong khi kết quả cuối bị giới hạn ở khâu sinh. Chỉ khi đo tỷ lệ điều đúng được trích, nút thắt thật mới lộ ra.
3. **Luôn đo kèm độ chính xác trích dẫn** — nhiều thay đổi (nới ngữ cảnh, hạ ngưỡng) làm tăng độ phủ trích dẫn một cách giả tạo bằng cách trích tràn lan; chỉ số độ chính xác ngăn các cải thiện giả này.
4. **Tính toán tất định thay vì để LLM tính** — mô hình 7B đọc đúng điều luật nhưng sai ở phép tính nhiều bước; chuyển phép tính sang mã nguồn và để LLM diễn giải cho kết quả đúng hoàn toàn trên các ca thử.
5. **Thiết kế lời nhắc quan trọng hơn số lượng mô hình** — trong chấm tự động, cùng một mô hình tăng từ 13 lên 19/23 câu khớp chỉ nhờ đổi lời nhắc; thêm giám khảo yếu làm giảm độ chính xác của đa số.
6. **Đồ thị vẫn có giá trị ngoài truy hồi** — quản lý quan hệ sửa đổi/thay thế, cảnh báo hiệu lực và giải thích chuỗi dẫn chiếu là những vai trò mà truy hồi vector không đảm nhận được.

---

## ⚠️ 8. Hạn chế và mối đe dọa tính hợp lệ

1. **Kích thước mẫu** — các bộ đa điều (20 câu) và câu hỏi nối tiếp (10 hội thoại) còn nhỏ; mỗi câu tương ứng 5–10 điểm phần trăm.
2. **Nguồn dữ liệu đánh giá** — một phần câu hỏi và câu trả lời mẫu do mô hình ngôn ngữ bên ngoài soạn; đã hiệu đính nhãn nhưng chưa có chuyên gia pháp lý thẩm định toàn bộ.
3. **Nhãn giám khảo chưa duyệt** — kết quả 89% của cặp giám khảo dựa trên nhãn tham chiếu sơ bộ, sai số ước tính ±15 điểm.
4. **Chỉ số dựa trên trích dẫn** — đo việc trích đúng điều luật, chưa đo trực tiếp tính đúng đắn của nội dung diễn giải.
5. **Phần cứng đơn lẻ** — mọi thời gian đo trên một cấu hình thiết bị; khi hai mô hình cùng cần GPU, thời gian bị ảnh hưởng bởi việc nạp lại mô hình.
6. **Phạm vi kho** — 24 văn bản; văn bản sửa đổi dạng "Điều 1 sửa nhiều điều" (Luật BHYT sửa đổi) có tỷ lệ trích đúng chỉ 4% do cách chia khối.

---

## 🔭 9. Hướng phát triển

1. **Mô hình sinh chuyên cho RAG tiếng Việt** — đang đánh giá Vi-Qwen2-7B-RAG thay cho qwen2.5 ở khâu sinh, nhằm nâng thừa số tận dụng ngữ cảnh.
2. **Giữ ngữ cảnh pháp lý khi viết lại câu hỏi** — khắc phục lỗi mất "diện đối tượng" (vd người giúp việc gia đình, lao động thuê lại), nguyên nhân của 33 lượt truy hồi trượt hoàn toàn.
3. **Chia khối văn bản sửa đổi** — tách luật sửa đổi theo từng điều được sửa thay vì một khối "Điều 1".
4. **Mở rộng và thẩm định bộ đánh giá** — bộ hỏi đáp 200–500 câu; nhãn giám khảo ≥ 50 câu có người duyệt.
5. **Tự động hóa phát hiện văn bản mới** — hiện còn bán thủ công.
6. **Hoàn thiện bộ tính** — áp trần đóng bảo hiểm, xử lý câu hỏi tuổi hưu không nêu năm sinh.

---

## ✅ 10. Kết luận

Sau bốn tháng, hệ thống đạt khoảng 88–93% trích đủ trên câu hỏi một ý, 45–51% trên câu hỏi đa điều và hội thoại dài, từ chối đúng 100% câu ngoài phạm vi, chạy hoàn toàn cục bộ trên thiết bị GPU 6 GB. Đóng góp quan trọng nhất không nằm ở một kỹ thuật riêng lẻ mà ở quy trình đo có kiểm soát: nhờ bộ đánh giá trung lập, chỉ số kép (độ phủ và độ chính xác trích dẫn) và ngưỡng nhiễu, dự án đã loại bỏ được nhiều hướng tưởng hiệu quả nhưng thực chất không (đồ thị làm tầng truy hồi chính, hybrid BM25, vector cấp Khoản, tách câu hỏi), và xác định đúng nút thắt hiện tại là khả năng tận dụng ngữ cảnh của mô hình sinh.

---

## 📎 Phụ lục A — Bài học kỹ thuật

1. **Ollama cắt đầu lời nhắc khi vượt cửa sổ ngữ cảnh mà không báo lỗi** — một khối 45.328 ký tự đã làm mất toàn bộ quy tắc và câu hỏi; cần giới hạn độ dài từng khối.
2. **ChromaDB mặc định dùng khoảng cách L2** — phải khai báo cosine ngay khi tạo collection.
3. **Nạp lại mô hình nhúng nhiều lần trong một tiến trình gây lỗi bộ nhớ trên Windows** — giữ một thể hiện duy nhất.
4. **Kiểm thử chỉ dùng mock không phát hiện lỗi tích hợp** — một lỗi gọi sai hàm làm hỏng 119 bản ghi vector; cần bước đối soát hai chiều có tính lũy đẳng.
5. **Ký tự Unicode lạ trong tên tệp** — gây trùng định danh và làm 119 Điều không bao giờ được dẫn chiếu.
6. **Checkpoint phải lưu cả tham số chia việc** — tránh tiếp tục sai khi kích thước lô thay đổi.
7. **Lời nhắc phân loại "khi phân vân chọn X"** — khiến mô hình chọn X gần như tuyệt đối; ví dụ minh họa phải cân bằng.
8. **Cạnh tranh VRAM giữa mô hình nhúng và LLM** — gây nạp lại mô hình và hết thời gian chờ; chạy bộ xếp hạng lại trên CPU.

---

## 📖 Tài liệu tham khảo

[1] P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," *NeurIPS*, 2020.
[2] D. Edge et al., "From Local to Global: A Graph RAG Approach to Query-Focused Summarization," arXiv:2404.16130, 2024.
[3] B. J. Gutiérrez et al., "HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Models," *NeurIPS*, 2024.
[4] T. H. Haveliwala, "Topic-Sensitive PageRank," *WWW*, 2002.
[5] S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond," *Foundations and Trends in Information Retrieval*, 2009.
[6] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, "Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods," *SIGIR*, 2009.
[7] R. Nogueira and K. Cho, "Passage Re-ranking with BERT," arXiv:1901.04085, 2019.
[8] L. Gao, X. Ma, J. Lin, and J. Callan, "Precise Zero-Shot Dense Retrieval without Relevance Labels," *ACL*, 2023.
[9] X. Ma et al., "Query Rewriting for Retrieval-Augmented Large Language Models," *EMNLP*, 2023.
[10] D. Zhou et al., "Least-to-Most Prompting Enables Complex Reasoning in Large Language Models," *ICLR*, 2023.
[11] Z. Rackauckas, "RAG-Fusion: A New Take on Retrieval-Augmented Generation," arXiv:2402.03367, 2024.
[12] J. Chen et al., "BGE M3-Embedding: Multi-Lingual, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation," arXiv:2402.03216, 2024.
[13] N. F. Liu et al., "Lost in the Middle: How Language Models Use Long Contexts," *TACL*, 2024.
[14] Y. Katsis et al., "MTRAG: A Multi-Turn Conversational Benchmark for Evaluating Retrieval-Augmented Generation Systems," arXiv:2501.03468, 2025.
[15] L. Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena," *NeurIPS*, 2023.
[16] P. Verga et al., "Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models," arXiv:2404.18796, 2024.
[17] Zalo AI Challenge 2021 — Legal Text Retrieval (bộ dữ liệu công khai).
[18] ALQAC — Automated Legal Question Answering Competition (bộ dữ liệu hỏi đáp pháp luật tiếng Việt).
[19] `rag-chatbot-document-QA` — https://github.com/nguyenkhang-1902/rag-chatbot-document-QA
