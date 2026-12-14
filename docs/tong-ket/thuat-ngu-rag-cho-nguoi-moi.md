# 📖 Từ điển thuật ngữ RAG — cho người mới

> Giải thích bằng lời thường + ví dụ trong chính dự án chatbot luật Lao động – BHXH.
> Bản đi sâu hơn (đối chiếu code, công thức): [`../thuat-ngu-ky-thuat.md`](../thuat-ngu-ky-thuat.md).
> Đọc theo thứ tự các nhóm = đi theo đúng đường đi của 1 câu hỏi trong hệ thống.

## 🗺️ Bức tranh chung trước

```
Câu hỏi người dùng
   │
   ▼  ① HIỂU CÂU HỎI    (viết lại câu hỏi, HyDE, tách ý...)
   ▼  ② TÌM TÀI LIỆU    (retrieval: dense, graph, rerank...)  → ra ~10 điều luật
   ▼  ③ VIẾT TRẢ LỜI    (generation: LLM đọc 10 điều luật rồi trả lời + trích dẫn)
   ▼  ④ KIỂM TRA        (hậu xử lý: chặn bịa, gắn nhãn căn cứ...)
Câu trả lời
            ⑤ ĐO CHẤT LƯỢNG (eval) — chạy riêng để chấm cả hệ thống
```

Ví von: hệ thống giống **một thủ thư + một luật sư**. Thủ thư (②) chạy vào kho lấy đúng mấy cuốn sách; luật sư (③) đọc mấy cuốn đó rồi trả lời và ghi rõ "theo Điều mấy".

---

## 0. Khái niệm nền

| Thuật ngữ | Giải thích dễ hiểu | Trong dự án |
|---|---|---|
| **RAG** (Retrieval-Augmented Generation) | "Tìm rồi mới trả lời": thay vì để AI trả lời theo trí nhớ (dễ bịa), ta tìm tài liệu thật trước rồi đưa cho AI đọc | Toàn bộ chatbot luật là một hệ RAG |
| **LLM** (Large Language Model) | Mô hình ngôn ngữ lớn — "bộ não" biết đọc và viết như ChatGPT | `qwen2.5:7b-instruct` chạy trên máy qua Ollama |
| **7b / 14b** | Số tỷ tham số của model — càng lớn càng thông minh nhưng càng nặng, chậm | 7b vừa card 6GB; 14b không vừa → chậm 3,4× |
| **Ollama** | Phần mềm chạy LLM ngay trên máy mình (không gửi dữ liệu ra ngoài) | Chạy qwen2.5, gemma3, Vi-Qwen2... |
| **Quantization / Q4_K_M** | "Nén" model: lưu mỗi số bằng ít bit hơn để nhẹ hơn, đổi lại kém chính xác chút xíu | Vi-Qwen2 bản Q4_K_M (4-bit) nặng 4,7 GB thay vì ~15 GB |
| **VRAM** | Bộ nhớ của card đồ họa — model phải nằm trong đây mới chạy nhanh | RTX 3050 có 6 GB → chỉ chứa 1 model 7b mỗi lúc |
| **Token** | Mẩu chữ nhỏ mà LLM đọc (khoảng 1 âm tiết tiếng Việt) | — |
| **Prompt** | Lời dặn + dữ liệu mình gửi cho LLM | Prompt gồm quy tắc + 10 điều luật + câu hỏi |
| **Context / ngữ cảnh** | Phần tài liệu đưa vào prompt cho LLM đọc | 10 điều luật tìm được |
| **num_ctx** (context window) | Số token tối đa LLM đọc được 1 lần; vượt quá → bị cắt | 8192; từng bị khối luật 45.000 ký tự làm tràn → Ollama cắt mất câu hỏi |

## ① Hiểu câu hỏi (query side)

| Thuật ngữ | Giải thích dễ hiểu | Trong dự án |
|---|---|---|
| **Query** | Câu truy vấn dùng để đi tìm | Câu hỏi sau khi đã chỉnh sửa |
| **Query rewriting** | Viết lại câu hỏi cho dễ tìm hơn | Gồm condense, HyDE, từ điển đời thường |
| **Condense** (query condensation) | Gộp câu hỏi nối tiếp với lịch sử chat thành 1 câu đầy đủ. Vd "thế còn nam thì sao?" → "Lao động nam được nghỉ thai sản bao lâu?" | Giúp hỏi nối tiếp: trích đủ 2/10 → 5/10 |
| **Few-shot** | Cho LLM xem vài ví dụ mẫu trong prompt để nó bắt chước | Prompt condense v2 có 3 ví dụ |
| **HyDE** (Hypothetical Document Embeddings) | Cho AI viết **một câu trả lời giả** theo văn phong luật, rồi dùng câu giả đó để tìm. Vì câu giả "giống luật" hơn câu hỏi đời thường nên tìm trúng hơn | Gold được trích 53% → 67% |
| **Lay terms** (từ đời thường) | Bảng đổi từ dân dã sang thuật ngữ luật | "nghỉ không phép" → "tự ý bỏ việc" (39 cặp) |
| **Multi-query** | Tìm bằng **nhiều câu truy vấn** rồi gộp kết quả | Câu hỏi gốc + chuỗi thuật ngữ; hướng A của spec 003 |
| **Decompose** (tách câu hỏi) | Chia câu hỏi nhiều ý thành các câu nhỏ | Spec 003: thử 2 cách, đều không thắng |
| **Router** | Bộ "phân luồng": đọc câu hỏi rồi quyết định đi đường nào | Router tách ý (don / doc_lap / noi_tiep), router bộ tính thuế |
| **Prefilter** | Bộ lọc rẻ (luật đơn giản, không gọi AI) chạy trước để khỏi tốn công | Có chữ "và/hay..." hoặc ≥2 dấu "?" mới gọi router |
| **Tool calling** | LLM không tự tính mà **gọi một hàm code** (như bấm máy tính) | Hàm tính thuế TNCN, tuổi nghỉ hưu: 0/2 → 4/4 đúng |

## ② Tìm tài liệu (retrieval)

| Thuật ngữ | Giải thích dễ hiểu | Trong dự án |
|---|---|---|
| **Retrieval** | Bước tìm tài liệu liên quan trong kho | Tìm ~10 điều luật cho mỗi câu hỏi |
| **Corpus** | Toàn bộ kho tài liệu | 24 văn bản, 1.148 Điều |
| **Chunk** | Một mẩu tài liệu được cắt ra để tìm (không tìm cả văn bản dài) | Mỗi **Điều luật** là 1 chunk |
| **Ingest** | Nạp tài liệu vào hệ thống (tải, cắt, lưu) | Tải từ vbpl.vn |
| **Embedding** | Biến 1 đoạn chữ thành **dãy số** (vector) thể hiện ý nghĩa. Hai câu cùng nghĩa → hai dãy số gần nhau | Model `bge-m3`, mỗi đoạn → 1024 số |
| **Vector** | Chính cái dãy số đó — như "tọa độ" của ý nghĩa trên bản đồ | — |
| **Dense retrieval** (tìm vector) | Tìm theo **ý nghĩa**: so tọa độ câu hỏi với tọa độ các điều luật, lấy cái gần nhất. Hiểu được "nghỉ đẻ" ≈ "thai sản" | **Xương sống** của dự án, tự tìm đúng 30/31 câu |
| **Sparse / BM25** | Tìm theo **từ khóa trùng** (như Ctrl+F thông minh). Giỏi mã số, tên riêng; kém khi khác từ | Thử rồi, kém hơn dense vì người dân dùng từ đời thường |
| **Hybrid search** | Kết hợp dense + BM25 | Thử, không dùng |
| **RRF** (Reciprocal Rank Fusion) | Cách **gộp 2 bảng xếp hạng** thành 1: mục nào đứng cao ở cả 2 bảng thì được điểm cao. Giống gộp 2 bảng xếp hạng bóng đá theo thứ hạng chứ không theo điểm | Dùng để gộp dense + BM25 → 93,5% (kém hơn dense một mình 96,8%) → loại |
| **Vector DB** (Chroma) | Cơ sở dữ liệu chuyên lưu và tìm vector | ChromaDB |
| **Entry point** | Các điều luật tìm được **đầu tiên** bằng vector — "cửa vào" để từ đó đi tiếp trên graph | `find_entry_points` |
| **Top-k** | Lấy k kết quả đầu bảng | Lấy 15, giữ 10 |
| **Similarity threshold** | Ngưỡng điểm giống tối thiểu, dưới ngưỡng thì bỏ | 0,60 |
| **Knowledge graph** (Neo4j) | Lưu tài liệu dạng **mạng lưới**: mỗi điều luật là 1 nút, các mũi tên nối điều này "dẫn chiếu" tới điều kia | Neo4j: Nghị định → hướng dẫn → Luật |
| **Edge / REFERENCES** | Mũi tên nối 2 nút. REFERENCES = "điều A có nhắc tới điều B" | — |
| **Traversal / hop** | Đi theo mũi tên từ nút này sang nút khác; mỗi bước là 1 "hop" | MAX_HOP: đi tối đa mấy bước |
| **Multi-hop** | Câu hỏi cần **nhảy qua nhiều điều** mới trả lời được (A → B → C) | Bộ 31 câu nhắm vào kiểu này |
| **Bidirectional** | Đi theo mũi tên **cả 2 chiều** (A trỏ B, và B được ai trỏ) | Một mình: 0 tác dụng |
| **PPR** (Personalized PageRank) | Thuật toán "lan tỏa điểm" trên graph: bắt đầu từ các entry point, điểm loang dần sang hàng xóm; nút nào được nhiều đường dẫn tới thì điểm cao. Giống tin đồn lan trong mạng bạn bè — người nhiều quan hệ với "người gốc" nghe nhiều nhất | Bộ 7: 71% → 86%, nhưng bộ 20 chỉ +1 câu |
| **HippoRAG** | Một phương pháp nghiên cứu (2024) dùng PPR trên graph cho RAG | Cách PPR mình thử lấy ý từ đây |
| **Blend** | Trộn điểm PPR với điểm vector gốc (không bỏ hẳn vector) | PPR không blend → tệ hơn (71%) |
| **Clause-vectors** | Tạo vector cho từng **Khoản** (nhỏ hơn Điều) | Thử → hại vì các Khoản chiếm hết chỗ → rollback |
| **Crowd-out** | Bị "chen lấn" ra khỏi danh sách | Lý do clause-vectors thất bại |
| **Reranker / rerank** | Bước **chấm lại kỹ** sau khi tìm: lấy rộng 15 ứng viên, cho một model chuyên chấm đọc từng cặp (câu hỏi, điều luật) rồi xếp lại, giữ 10. Như vòng phỏng vấn sau vòng lọc CV | `bge-reranker-v2-m3`: 44% → 53% |
| **Bi-encoder vs Cross-encoder** | Bi-encoder (embedding): mã hóa câu hỏi và tài liệu **riêng rẽ** → nhanh, hơi thô. Cross-encoder (reranker): đọc **cả hai cùng lúc** → chậm, chính xác hơn | Embedding = bi; reranker = cross |
| **ANN / HNSW / IVF / PQ** | Các cách tìm **gần đúng** cho kho rất lớn (triệu vector) — không so hết mà đi tắt. Kho mình nhỏ nên không cần bận tâm | Chroma dùng HNSW bên trong |
| **Pool** | Tập ứng viên trước khi rerank | 15 điều |
| **Interleave** (xen kẽ) | Gộp nhiều bảng xếp hạng bằng cách lấy lần lượt: hạng 1 bảng A, hạng 1 bảng B, hạng 2 bảng A... | Gộp kết quả câu hỏi gốc + thuật ngữ |

## ③ Viết trả lời (generation)

| Thuật ngữ | Giải thích dễ hiểu | Trong dự án |
|---|---|---|
| **Generation** | Bước LLM đọc ngữ cảnh rồi viết câu trả lời | Nút thắt chính của dự án |
| **Citation** (trích dẫn) | Ghi rõ câu trả lời dựa trên điều luật nào | "(Điều 139, 45-2019-qh14)" |
| **Block [N]** | Đánh số các khối ngữ cảnh; LLM chỉ ghi [1], [2], hệ thống tự đổi ra tên điều luật | Hết bịa số hiệu văn bản |
| **Hallucination** (bịa) | AI nói chắc nịch điều không có thật | Bịa số hiệu "55-2024-qh15" |
| **Grounding / grounded** | Câu trả lời **có căn cứ** trong tài liệu | Nhãn 🟢 có căn cứ / 🟡 cần kiểm chứng / 🔴 chưa đủ căn cứ |
| **Ungrounded numbers** | Con số trong câu trả lời không tìm thấy trong tài liệu | Cảnh báo "số liệu không căn cứ" |
| **Refusal** (từ chối) | AI nói "Chưa tìm thấy quy định..." khi không có căn cứ | Sửa từ chối thừa 45 → 0 |
| **Temperature** | Độ "ngẫu hứng" của AI; 0 = luôn trả lời giống nhau | Router dùng 0 |
| **Utilization** (tận dụng) | Trong số điều đúng **đã có trước mặt**, AI trích được bao nhiêu | 7b ~63–77%; đây là trần thật hiện nay |

## ④ Kiểm tra / chấm tự động

| Thuật ngữ | Giải thích dễ hiểu | Trong dự án |
|---|---|---|
| **Post-processing** (hậu xử lý) | Code sửa/kiểm câu trả lời **sau** khi AI viết xong | Bỏ dòng từ chối thừa, thu gọn trích dẫn dồn |
| **NLI** (Natural Language Inference) | Model nhỏ trả lời "câu B có suy ra được từ đoạn A không?" | mDeBERTa — thất bại vì không hiểu phủ định |
| **LLM-as-judge** | Dùng một LLM làm "giám khảo" chấm câu trả lời | gemma3, Vi-Qwen2 làm giám khảo |
| **Judge panel** (hội đồng) | Nhiều giám khảo cùng chấm rồi lấy kết quả chung | Kết luận: "ít mà tốt > nhiều mà nhiễu" |
| **Agreement-gated** | Chỉ tin khi **các giám khảo cùng đồng ý**; bất đồng → để người xem | Cặp gemma + Vi-Qwen2: đúng 89% khi đồng ý |
| **Kappa** | Chỉ số đo 2 giám khảo đồng ý **thật** hay chỉ đồng ý **do may**. 0 = như tung xu, 1 = hoàn toàn nhất trí | SeaLLM kappa ≈ 0 → vô dụng |

## ⑤ Đo chất lượng (eval)

| Thuật ngữ | Giải thích dễ hiểu | Trong dự án |
|---|---|---|
| **Eval** (evaluation) | Chạy cả bộ câu hỏi có đáp án qua hệ thống rồi chấm điểm tự động | `scripts/eval_answer_quality.py` |
| **Gold** | Đáp án chuẩn: những điều luật **bắt buộc** phải dựa vào | Như đáp án của thầy |
| **Single-gold / multi-article** | Câu chỉ cần 1 điều luật / câu cần ≥2 điều luật | Bộ 31 / bộ 7, bộ 20 |
| **Gold vào ngữ cảnh** (retrieval recall) | % điều đúng **được tìm thấy** | ~80–85% |
| **Gold được trích** | % điều đúng **được AI ghi trong câu trả lời** | ~65% |
| **Trích ĐỦ** | Câu trả lời trích **đủ tất cả** gold của câu đó | Câu 1 ý ~90%, câu nhiều ý ~50% |
| **Precision** (độ chính xác trích) | Trong những gì AI trích, bao nhiêu % là đúng (chống "nhồi" trích dẫn cho chắc) | 37% → 48% sau khi thu gọn |
| **Recall@k** | Trong top-k kết quả, có chứa đáp án đúng không | Bộ 31: recall@10 = 96,8% |
| **Baseline** | Kết quả **gốc** để so sánh trước khi sửa | — |
| **A/B test** | Chạy 2 phiên bản (A: cũ, B: mới) trên cùng bộ câu rồi so | Tách câu bật vs tắt |
| **Ablation** | Tắt từng bộ phận để xem bộ phận đó đóng góp bao nhiêu | Tắt graph xem có mất gì không |
| **Oracle** | Dùng thứ "xịn hơn mức dùng được" chỉ để biết **trần** đạt tối đa | qwen2.5:14b làm oracle |
| **Noise** (nhiễu) | Chạy lại y hệt mà điểm vẫn lệch do ngẫu nhiên | ~5 điểm → chênh < 5 coi như bằng nhau |
| **MTRAG-style** (gold history) | Khi chấm hội thoại nhiều lượt, lịch sử dùng **câu trả lời mẫu** chứ không dùng câu bot đã trả lời → lỗi lượt trước không kéo sai lượt sau | Bộ 69 hội thoại |
| **Out-of-scope** (ngoài phạm vi) | Câu hỏi ngoài lĩnh vực — bot phải từ chối | 8/8 |
| **Success Criteria (SC)** | Mục tiêu đo được đặt **trước** khi làm, để không tự lừa mình | SC-001 ... SC-006 trong spec |
| **Latency / p95** | Thời gian trả lời; p95 = 95% câu nhanh hơn mức này | — |

## 🛠️ Thuật ngữ kỹ thuật làm việc

| Thuật ngữ | Giải thích dễ hiểu | Trong dự án |
|---|---|---|
| **Flag** (cờ tính năng) | Công tắc bật/tắt một tính năng bằng cấu hình, không cần sửa code | `DECOMPOSE_ENABLED=false` |
| **Checkpoint / --resume** | Lưu tiến độ từng bước; bị ngắt thì chạy tiếp từ chỗ dừng | Eval 7,5h không phải chạy lại |
| **Cache** | Lưu kết quả đã tính để lần sau lấy lại ngay | — |
| **Rollback / revert** | Quay về trạng thái trước khi thử | Clause-vectors, verify 2 pha |
| **Spec / plan / tasks** | Mô tả *làm gì* / *làm thế nào* / *danh sách việc* — viết trước khi code | specs/003 |
| **Commit / push** | Lưu một mốc thay đổi trên máy / đẩy lên GitHub | Commit trên máy rồi push lên PR #2 |
