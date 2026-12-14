# Research & Quyết định kỹ thuật: Bộ eval multi-hop + graph cross-doc
**Feature**: `002-multihop-eval-cross-doc` | **Date**: 2026-12-07

## 📐 ADR

### ADR-001 — Vì sao cần bộ eval multi-hop RIÊNG (làm khó dense)
- **Bối cảnh**: bộ `bhxh_graph_set.json` cho graph ≈ +0 nhưng dense-only đã 100% ở nhóm multi_hop → câu có đủ manh mối cho dense tìm thẳng, KHÔNG kiểm được multi-hop (sổ bẫy I1). Trong khi Giai đoạn 0.5 (bộ khác) đo graph +14pp.
- **Quyết định**: dựng bộ mà đáp án ở Điều B nhưng câu chỉ khớp Điều A; **lọc giữ câu dense-only trượt**. Đây là điều kiện cần để đo giá trị graph trung thực.
- **Hệ quả**: recall dense-only trên bộ này SẼ thấp — đó là mục tiêu (SC-001), không phải lỗi.

### ADR-002 — Giữ Chroma + Neo4j, KHÔNG đổi pgvector, KHÔNG gỡ graph
- **Bối cảnh**: draft trước (pgvector + gỡ graph) dựa trên tiền đề sai (chưa đọc ROADMAP). Thực tế: recall@5=100% (retrieval không phải nút thắt); graph là luận điểm CV + đã chứng minh giá trị ở 0.5; guardrail/temporal/eval đã có.
- **Quyết định**: không re-platform; tập trung đo & cải thiện multi-hop. Không đụng hiến pháp.

### ADR-003 — Soạn câu bán tự động, gold từ REFERENCES thật
- Lấy cặp A→B từ Neo4j (REFERENCES cross-doc, B còn hiệu lực), ưu tiên B in-degree cao (nhiều Điều dẫn chiếu → đáng hỏi). Khung câu do script gợi ý, người/LLM tinh chỉnh. Gold = B, verify tồn tại (tái dùng `validate_graph_eval.py`).

## 🪤 Sổ bẫy (PHẢI đọc trước khi làm)
- **Bẫy I1 (gốc)**: bộ eval soạn từ chuỗi trích dẫn KHÔNG tự kiểm multi-hop nếu câu đủ manh mối cho dense. → BẮT BUỘC bước lọc dense-fail (T012).
- **Bẫy — số build in ra ≠ số thật trong DB**: khi đếm cạnh/đánh giá, đếm trực tiếp trong Neo4j (`count(r)`), đừng tin số script in (bài học REFERENCES 1756-in-ra vs 1184-thật).
- **Bẫy — graph vá chắp vs rebuild sạch**: số đo phụ thuộc trạng thái graph; ghi dấu cấu hình + nêu rõ graph ở trạng thái nào khi đo.
- **Bẫy — Windows/PowerShell**: luôn `PYTHONUTF8=1`; corpus tiếng Việt dễ lỗi encoding.
- **Bẫy — RAM/VRAM**: bge-m3 + qwen-7b tranh VRAM 6GB → Ollama reload giữa batch, vượt timeout; chạy nặng ở thiết bị 32GB RAM, tăng `OLLAMA_TIMEOUT_SECONDS` khi chạy batch.

## 📊 Phương pháp đo
- Thước đo: Recall@5/@10, MRR trên `bhxh_multihop_set.json`, tách theo loại.
- Cấu hình: A) dense-only · B) dense+graph · C) +rerank — như `eval_bhxh_ablation.py`.
- Ghi kèm dấu cấu hình (model embedding/rerank, top-k, ngưỡng, MAX_HOP, trạng thái graph) để tái lập.


---

# 🔬 PHÁT HIỆN LỚN (2026-12-07): Graph KHÔNG nâng recall trên câu thực tế — nghịch lý mật độ cạnh

> Kết luận trung thực sau khi đo bằng bộ câu trung lập (AI ngoài soạn) + bộ câu đa-điều thật.
> Đây là tài sản tri thức quan trọng nhất của feature này — đọc trước khi định "tối ưu graph cho recall".

## Cách đo (trung lập, chống overrated)
- 31 câu multi-hop do **AI khác soạn** (người soạn ≠ người đo), + 7 câu **đa-điều thật** (6 từ ALQAC `bhxh_qa_set`, 1 từ `bhxh_eval_set`).
- Lọc dense-fail bằng `validate_graph_eval.py`; đo "lấy đủ cả bộ gold trong top-10" dense vs dense+graph.

## Số liệu
| Phép đo | dense | dense+graph | graph 2 chiều+edge-aware | graph xen kẽ |
|---|---|---|---|---|
| 31 câu: dense tự tìm ra gold | 30/31 | — (0 câu graph cứu) | — | — |
| 7 câu đa-điều: lấy đủ bộ | 4/7 | 4/7 | 4/7 | **3/7 ⬇** |
| 7 câu: recall từng điều | 71% | 71% | 71% | 43–57% ⬇ |

→ Mọi biến thể graph **ngang hoặc kém** dense. Sửa cho graph mạnh tay hơn → recall TỤT.

## 3 cơ chế graph thất bại (đã xác minh từng cái)
1. **Dense "dịch chuyển tức thời"**: câu hỏi mà đáp án là Điều B thường mang ngữ nghĩa của chính B → bge-m3 tìm thẳng B, không cần hop. (30/31 câu)
2. **Ranking chôn node graph**: `rank_article_ids` xếp mọi node dense TRƯỚC, node graph xếp đuôi. VD Điều 102 graph với tới nhưng ở hạng #29, cắt top-10 loại. Khi dense đã trả đủ 10 node → graph còn 0 chỗ.
3. **Chiều cạnh**: traversal chỉ đi xuôi A→B. Nhiều khi điều cần (B) lại là điều VIỆN DẪN điều tìm được (B→A) → đi xuôi không tới. VD câu "trợ cấp hưu trí xã hội": Điều 3 → Điều 2, từ Điều 2 không lần ngược được.

## ⚠️ NGHỊCH LÝ MẬT ĐỘ CẠNH (phản trực giác — điểm cốt lõi)
Từ ~15 điểm vào dense, đi **2 hop** (cả 2 chiều) chạm tới:
| Câu | 2-hop reach | % của 1098 Điều |
|---|---|---|
| 1 | 209 | 19% |
| 5 | 183 | 17% |
| 4 | 125 | 11% |
| trung bình | 77–209 | 7–19% |

> **Luật liên kết CÀNG CHẶT thì graph retrieval CÀNG KÉM.** Mỗi điều nối hàng chục điều → 2 hop chạm gần 1/5 corpus → vùng lân cận quá lớn và loãng. Graph có RECALL cao (với tới gold) nhưng PRECISION thấp: muốn nhét gold vào top-10 phải cho điểm cao, kéo theo cả trăm điều nhiễu, đẩy văng kết quả đúng của dense. Khớp HubLink: "thêm hub → recall tăng, precision giảm".

## Ba giả thuyết ban đầu — phán quyết
- H1 "liên kết chặt → graph tốt hơn": **NGƯỢC LẠI** (nghịch lý mật độ cạnh).
- H2 "corpus nhỏ (chỉ BHXH)": đúng một phần (dense dễ hơn), nhưng KHÔNG phải thủ phạm chính — lỗi là mật độ cạnh, corpus lớn hơn còn tệ hơn.
- H3 "câu hỏi chưa tốt": **KHÔNG** — câu thật, trung lập; metric mới chạy đúng, bộc lộ trần precision của graph.

## Hệ quả thiết kế
- Graph **không phải lớp retrieval chính** cho tra cứu điều luật. Dùng nó cho: giải thích chuỗi trích dẫn, lọc có cấu trúc (hiệu lực/thời gian, sửa đổi–bãi bỏ), lớp hậu kiểm/điều hướng.
- Nếu vẫn muốn graph nâng recall → BẮT BUỘC dùng phương pháp **ưu tiên theo khoảng cách tới query** (không BFS mù): PPR, edge-weighting query-aware, spreading activation. Xem catalog dưới.

---

# 📚 CATALOG 24 PHƯƠNG PHÁP TỐI ƯU GRAPH RAG (có nguồn)

> Gắn cờ mức hợp với bài toán của mình (corpus luật liên kết dày, máy 16–32GB, Ollama local):
> 🟢 nên thử trước · 🟡 cân nhắc · 🔴 nặng/không hợp bây giờ.

## A. Phía query (trước khi tìm)
1. 🟢 **Query decomposition** — tách câu multi-hop thành sub-question, tìm từng cái rồi gộp. Cho recall cao hơn tìm thẳng câu gốc. (DeFT-RAG; Survey Query Optimization 2412.17558)
2. 🟢 **Query rewrite/expansion** — viết lại câu về dạng chuẩn, thêm từ khóa (đã có T0 bên support; dự án mình là T031).
3. 🟡 **Iterative retrieval / IRCoT** — xen kẽ tìm kiếm với suy luận từng bước; mạnh nhất cho multi-hop nhưng tốn nhiều lần gọi LLM. (Trivedi 2023; 2502.11371)
4. 🟡 **HyDE** — sinh câu trả lời giả định rồi embed nó để tìm (hợp khi câu hỏi ngắn/mơ hồ).
5. 🟡 **Adaptive routing (AT-RAG)** — lọc chủ đề + tự chọn số hop theo độ khó câu. (2410.12886)

## B. Điều khiển traversal — SÂN CHÍNH để sửa nghịch lý mật độ cạnh
6. 🟢 **Personalized PageRank từ seed là concept trong câu** — multi-hop 1 bước, xếp theo độ gần query; hub xa seed tự bị điểm thấp. Rẻ hơn IRCoT 10–30×. (HippoRAG, 2405.14831; HippoRAG2 2502.14802)
7. 🟢 **Query-aware edge weighting** — LLM chấm điểm cạnh đi ra từ seed, chặn cạnh lạc; cap ~15 cạnh/bước. Trực tiếp chống "bị hút vào hub". (Context-aware traversal 2602.01965)
8. 🟢 **Spreading activation** — kích hoạt lan tỏa, suy giảm theo khoảng cách → hub không áp đảo. (2512.15922)
9. 🟢 **Hub pruning / degree capping** — chặn hoặc hạ điểm node bậc cao (nhiều cạnh). (HubLink, CEUR Vol-4079)
10. 🟢 **Lọc theo LOẠI cạnh** — chỉ đi cạnh hợp ý định câu (vd chỉ theo "định nghĩa/điều kiện" thay vì mọi REFERENCES). Rẻ, hợp luật.
11. 🟡 **Adaptive hop depth** — vùng dày thì ít hop, vùng thưa thì nhiều hop.
12. 🟡 **Query-aware flow diffusion** — gán trọng số cạnh theo query, có bảo đảm lý thuyết tách tín hiệu/nhiễu. (2605.18775)
13. 🟢 **Bidirectional traversal** — đi cả A→B và B→A (đã chứng minh với tới mọi điều thiếu; cần kèm scoring tốt). Sửa cơ chế thất bại #3.

## C. Chấm điểm lại / rerank pool sau khi gộp
14. 🟢 **Cross-encoder rerank trên TOÀN pool dense+graph** — đã có reranker; chìa khóa là đưa cả node graph vào pool TRƯỚC khi rerank (không để ranking chôn trước). Sửa cơ chế #2.
15. 🟡 **GNN re-ranker (G-RAG)** — GNN chấm ứng viên qua message passing trên document graph, loss pairwise. (ACL/arXiv G-RAG)
16. 🔴 **Relation-aware graph attention (QSRAG/QR-GAT)** — nhúng query+relation vào attention để chấm triple. Cần train, nặng. (ACL 2026 Findings)
17. 🟡 **Dependency-aware reranking (PankRAG)** — xếp theo mức liên quan tới sub-question đã giải. (2506.11106)
18. 🟢 **LLM/semantic pruning subgraph** — bỏ node/cạnh không liên quan query sau khi lấy về. (Survey 2501.00309)

## D. Cấu trúc index (build-time)
19. 🔴 **Community detection + community summaries (Microsoft GraphRAG, Leiden)** — cho câu tổng hợp/toàn cục; overkill cho tra cứu điều cụ thể. (2404.16130)
20. 🟡 **Dual-level retrieval (LightRAG)** — tầng thấp (entity+quan hệ) + tầng cao (chủ đề). (2410.05779, HKUDS)
21. 🟢 **Structure-aware chunking** — tôn trọng phân cấp Điều/Khoản/Mục, thêm cạnh cha–con; giữ ngữ cảnh.
22. 🟢 **Multi-anchor / ontology-guided expansion** — chỉ mở rộng 2 hop từ top-k anchor, dùng cạnh có kiểu. (TrafficOmni-RAG 2606.11910; LegalGraphRAG 2605.28120)

## E. Hợp nhất / ensemble
23. 🟢 **Hybrid dense + BM25/full-text, trộn bằng RRF** — BM25 bắt đúng "Điều 102", "khoản 4" mà dense bỏ; RRF trộn theo điểm (không nối đuôi) → sửa luôn cơ chế chôn #2. Đây đúng cái support làm. (RAG-vs-GraphRAG 2502.11371)
24. 🟢 **Reciprocal Rank Fusion của 3 danh sách (dense | graph | lexical)** — thay vì "dense trước, graph sau"; mỗi nguồn vote theo thứ hạng.

## 🎯 Khuyến nghị thứ tự thử (hợp máy + bài toán)
1. **RRF hybrid dense+BM25 (23,24) + rerank toàn pool (14)** — rẻ, sửa trực tiếp cơ chế #2, giống support đã chứng minh.
2. **Personalized PageRank (6)** — phép thử sòng phẳng nhất cho "graph có giúp không" khi đã ưu tiên theo khoảng cách query; chống nghịch lý mật độ cạnh.
3. **Query decomposition (1) + lọc loại cạnh (10) + bidirectional (13)** — cho câu đa-điều thật.
4. Để sau/nặng: GNN rerank (15,16), community (19).


---

## 🧪 POC 3 hướng tối ưu + eval mở rộng (2026-12-08) — KẾT QUẢ ĐỊNH ĐOẠT

Chạy thật 3 POC (retrieval-only, RERANK tắt, không generation) trên bộ câu trung lập, so baseline dense-only.

### Kết quả 3 hướng (bộ 31 single-gold + bộ 7 multi-article)
| Hướng | Bộ 31 recall@10 | Bộ 7 đủ/điều | Chi phí thêm/câu |
|---|---|---|---|
| dense-only (baseline) | 30/31 (96.8%) | 4/7 · 10/14 (71%) | — |
| 1· RRF hybrid (dense+BM25) | 29/31 (93.5%) 🔴 | chưa đo | +42ms |
| 2· **PPR+blend** (HippoRAG) | 30/31 (96.8%) | 5/7 · 12/14 (86%) 🟢 | <10ms |
| 3· Decompose+bidirectional | 29/31 (93.5%) 🔴 | 5/7 · 12/14 (86%) 🟢 | +4.71s (LLM) |

- **RRF: loại.** BM25 yếu hơn hẳn (80.6%), fusion cân bằng chỉ dìm câu dense borderline, cứu 0.
- **Bidirectional một mình = 0 tác dụng; decompose một mình làm HẠI** (30→28). Hướng 3 chỉ thắng nhờ synergy, nhưng regress single-gold + chậm ~500×.
- Đòn bẩy thật là **cách xếp hạng kiểu PPR (lan truyền toàn cục)**, KHÔNG phải chiều cạnh. Câu `dieu-102` reachable nhưng bị đẩy khỏi top-10 ở khâu ranking (append-theo-hop ngây thơ).

### ⚠️ "Embed bug" là báo động nhầm
114 điều Chroma "thiếu" = đúng 114 node `is_external=true` (preview_len=0, stub điều của luật khác chỉ để nối REFERENCES) → không có toàn văn, không thể/không nên embed. Dense đã phủ **100% corpus thật** (984/984 nội bộ). Clause-vectors (`#khoan-N`): Chroma có 0, `entry_point.py` hỗ trợ sẵn nhưng chưa build — đây là HƯỚNG tăng recall riêng, không phải bug.

### 📊 Eval mở rộng bộ 20 câu multi-article trung lập (AI ngoài soạn, giấu hệ thống)
Giao thức trung lập: AI ngoài soạn câu từ `_corpus_index.json` (không thấy graph structure) → ta lọc + đo. 55 gold, 100% tồn tại nội bộ, đa số chéo tài liệu (Luật ↔ Nghị định).

| Config | đủ bộ | số điều |
|---|---|---|
| **dense-only** | 13/20 | 44/55 (80%) |
| PPR uniform (không blend) | 10/20 | 39/55 (71%) 🔴 tệ hơn |
| **PPR uniform+blend** | 14/20 | 45/55 (82%) |

**Bong bóng mẫu nhỏ đã xẹp:** bộ 7 cho +15đ%/+1-câu (14%), bộ 20 chỉ còn **+2đ%/+1-câu (5%)**. Toàn bộ "71%→86%" trước là ảo do mẫu nhỏ dồn vào 1 câu tử tuất. Câu duy nhất được cứu ở bộ 20 là ca chéo tài liệu thật (BLLĐ Đ146 ↔ NĐ12/2022 Đ29).

### 🎯 KHUYẾN NGHỊ CHỐT
1. ❌ **KHÔNG** đưa graph làm tầng retrieval chính — +1/20 không đáng độ phức tạp.
2. 🟢 **Dense là xương sống** (80% câu đa-điều chéo tài liệu). PPR+blend chỉ là boost nhỏ có điều kiện cho câu nghi đa-điều, **bắt buộc giữ dense floor** (không blend thì hại).
3. 🔜 Dư địa thật: **clause-vectors** (11/55 điều cả dense+PPR đều trượt, nhiều câu cần 3 gold/điều mịn cấp khoản) — thí nghiệm riêng, chạy trên thiết bị có GPU. KHÔNG phải graph traversal.

Script POC (không commit): `scripts/poc_rrf_recall.py`, `poc_ppr_recall.py`, `poc_decomp_recall.py`.
Bộ eval: `data/eval/_multi_expanded.json` (20 câu), `_multi7.json` (7 câu), `_corpus_index.json` (nguyên liệu).


---

## 🧪 Thí nghiệm clause-vectors (2026-12-08, thiết bị RTX 3050) — ÂM TÍNH, đã rollback

Viết `scripts/backfill_clause_embeddings.py` (chưa có từ trước dù entry_point T028 thiết kế sẵn), embed 3194 Khoản id `{article_id}#khoan-N` vào collection `legal_articles` (984→4178 vector), đo lại, rồi ROLLBACK.

| Bộ | Trước clause | Sau clause |
|---|---|---|
| Bộ 20 dense | 44/55 (80%), 13/20 đủ | 45/55 (82%), 13/20 — +1 điều, 0 câu đủ |
| Bộ 20 PPR+blend | 45/55 (82%), 14/20 | 45/55 (82%), 13/20 🔴 mất 1 câu đủ |
| Bộ 7 dense | 10/14 (71%) | 9/14 (64%) 🔴 |
| Bộ 7 PPR+blend | 12/14 (86%) | 9/14 (64%) 🔴 |

**Vì sao hại dù max-pool "chỉ thêm":** `find_entry_points` fetch `top_k×6` VECTOR rồi mới gộp về Điều. 3194 khoản làm cửa sổ fetch bị nhiều khoản của cùng 1 Điều dài chiếm chỗ → đẩy Điều khác ra khỏi cửa sổ → GIẢM số Điều phân biệt. Floor max-pool chỉ cứu vector nằm trong cửa sổ; Điều bị crowd-out thì mất. Pilot cũ (+4.9đ% Recall@4) đo single-gold → KHÔNG generalize sang multi-article.

**Kết luận:** clause-vectors như hiện wiring KHÔNG dùng được cho câu đa-điều. Muốn dùng phải retune (dedup khoản cùng điều trước khi cắt top_k, hoặc tăng FETCH_MULTIPLIER, hoặc tách collection khoản riêng) — việc lớn hơn, chưa đáng. Đã rollback về 984 vector. Script giữ lại (có `--rollback`) nhưng KHÔNG chạy vào production.


---

## 🧪 Phần (c) — Tối ưu GENERATION + trích dẫn (2026-12-08) — CẢI THIỆN ĐO ĐƯỢC

Sau khi 3 hướng retrieval + clause-vectors đều marginal/âm, chuyển sang đo & tối ưu chất lượng CÂU TRẢ LỜI (trước giờ chỉ đo retrieval recall).

### Baseline chất lượng trả lời (bộ 20 câu đa-điều, full pipeline /chat)
Dựng `scripts/eval_answer_quality.py` (gọi thẳng `chat()`, chấm khách quan). Baseline phơi ra: **gold được LLM trích chỉ 9/55 (16%), 0/20 câu trích đủ**, và 4 lỗi generation thật:
1. LLM 7B **bịa/sai slug văn bản** khi trích (vd "55-2024-qh15" thay vì gold "41-2024-qh15").
2. **Từ chối rồi vẫn bịa tiếp** (in dòng "Chưa tìm thấy..." rồi vẫn trả lời).
3. Retrieval trượt → LLM **bịa trích dẫn trơn tru** thay vì nói không biết.
4. Chỉ trả lời 1 điều dù ngữ cảnh có nhiều điều gold.

### Đã sửa (app/serving/api.py)
- **① Trích dẫn bằng SỐ KHỐI [N]**: prompt đánh số khối ngữ cảnh, LLM chỉ chép [N]; hệ thống map [N]→article_id + tự viết lại "(Điều X, doc)" → **hết lỗi bịa slug**. Thêm `_resolve_citations`, trả field `cited_article_ids` = điều THỰC SỰ được trích.
- **② Từ chối sạch**: `_truncate_at_refusal` cắt bỏ phần sau dòng từ chối; không nối cảnh báo khi đã từ chối.
- **③ Trả lời đủ nhiều điều**: nới rule "ngắn gọn" → câu nhiều phần phải dùng mọi khối liên quan.
- **④ Nhãn trung thực hơn**: metric eval đếm theo `cited_article_ids`; live label hạ 🟢→🟡 khi answer không trích khối nào.

### Kết quả before→after (bộ 20)
| Chỉ số | Baseline | Sau sửa |
|---|---|---|
| gold được LLM trích | 9/55 (16%) | **24/55 (44%)** 🟢 +28đ% |
| câu trích ĐỦ gold | 0/20 | **5/20 (25%)** 🟢 |
| bịa trích dẫn | 0 | 0 (và hết bịa slug) |
| số liệu không căn cứ | 6/20 | 4/20 |
| từ chối "chưa tìm thấy" | 5/20 | 3/20 (sạch) |

**Kết luận:** generation là nút thắt thật (retrieval đưa 71% gold vào ngữ cảnh, LLM giờ trích 44% = 62% cái khả dĩ, từ chỗ gần như bỏ hết). Đây là cải thiện ĐO ĐƯỢC đầu tiên của cả arc.

DoD: nk-test 399 pass + /code-review (4 finding đã sửa). Chưa commit. (Bộ 7 eval flake Ollama timeout — không chặn.)
Test mới: `tests/serving/test_citation.py` + 3 test trong `test_api.py`.


---

## Phần (c) tiếp — Dư địa generation + RERANKER (2026-12-09)

Mục tiêu người dùng: gold-được-trích > 70%. Thử 3 đòn bẩy, đo kèm **precision trích dẫn** (chống tăng giả):

| Cấu hình | gold vào ngữ cảnh | gold được trích | precision trích |
|---|---|---|---|
| Baseline ①②③④ (ctx10, rerank off) | 71% | 44% | — |
| Nới ctx 14 + ép "mỗi phần một [số]" | 80% | 45% | 24% 🔴 nhồi |
| **RERANKER ON (ctx10)** | **84%** | **53%** | **39%** |

**Nút thắt tìm ra:** khi tắt rerank, `chat()` chỉ fetch **5** entry dense (`else 5`) → sửa thành `MAX_CONTEXT_ARTICLES`. Nhưng nới context (ctx14) làm model 7B **loạn → nhồi trích dẫn** (103 khối cho 55 gold, precision sụp 24%), recall KHÔNG lên. Reranker (lấy rộng 15 → chấm lại → giữ ít-mà-tinh) mới là lực đẩy thật: 44%→53%, in-context 84%, precision hồi 24%→39%.

**Kết luận trung thực về mục tiêu 70%:** với **qwen2.5:7b**, 70% gold-cited KHÔNG đạt lành mạnh. Giờ 84% gold đã vào ngữ cảnh nhưng model chỉ trích 53% (tỉ lệ dùng 63%) → nút thắt là **khả năng phân biệt của 7B**, không phải dữ liệu. Mọi cách ép recall không đụng model đều làm precision sụp. Đường tới 70% = model mạnh hơn (14b không đủ VRAM RTX 3050 6GB → phải CPU/chậm, hoặc API ngoài). 53% là trần thực tế của 7B — adopt reranker-ON (vốn là mặc định) làm cấu hình chính thức.

Eval harness nâng cấp: đo precision trích dẫn + chịu lỗi per-câu (Ollama timeout không crash cả run, nới timeout 300s).


---

## Thử model mạnh hơn: qwen2.5:14b (2026-12-09)

Kiểm chứng giả thuyết "nút thắt là khả năng phân biệt của model" bằng cách **chỉ đổi model** (7b→14b), giữ nguyên pipeline (reranker ON, ctx10). 14b (9GB) > VRAM RTX 3050 6GB → offload CPU.

| Chỉ số (bộ 20) | 7b+reranker | **14b** | Đổi |
|---|---|---|---|
| gold vào ngữ cảnh | 84% | 78%* | ~ngang |
| **gold ĐƯỢC TRÍCH** | 53% | **58%** | +5đ |
| precision trích | 39% | **49%** | +10đ ✅ |
| câu trích đủ gold | 25% | 30% | +5đ |
| bịa trích dẫn | 0 | 0 | — |
| câu lỗi (Ollama timeout) | 0 | 1 | +1 ⚠️ |
| thời gian | ~26 phút | **87 phút** (3ph/câu) | 3.4× chậm |

\*retrieval về lý thuyết y hệt 7b; chênh 6đ là do đúng 1 câu timeout 300s (`answer` rỗng, 3 gold không tính được), không phải khác biệt tìm kiếm.

### Phân tích 2 trần (vì sao model mạnh hơn vẫn < 70%)
Gold-được-trích bị chặn bởi **tích của 2 trần độc lập**:
- **Trần retrieval ≈ 80%**: không trích được điều không nằm trong ngữ cảnh. 14b không đụng khâu này.
- **Trần tận dụng (utilization)**: trong gold đã có trong ngữ cảnh, model trích được bao nhiêu. 7b = 53/46 ≈ **63%**; 14b = 58/43 ≈ **74%**. ← 14b thắng ở đây (đọc kỹ hơn, trích sạch hơn: precision 39%→49%).

→ Trần cuối ≈ 0.80 × 0.74 ≈ **59%**, khớp số đo 58%. Muốn qua 70% phải nâng **cả hai** (retrieval ~90% VÀ utilization ~80%) — không đòn bẩy hiện tại nào làm được.

> [!IMPORTANT]
> **Chốt mục tiêu 70%:** 14b xác nhận model là 1 phần nút thắt (nâng utilization + precision thật) nhưng **không đủ gỡ cả 2 trần**, lại chậm 3.4× → không dùng production trên hardware này. **Giữ qwen2.5:7b + reranker (53% cited, 39% precision, ~26 phút)** làm cấu hình chính thức. 14b chỉ dùng làm oracle đo trần.

Số liệu kiểm chứng lại từ `scripts/.eval_answer_quality.json` (27 câu chi tiết), khớp 100% với log tóm tắt.


---

## Dư địa mới — 3 hướng tối ưu (2026-12-09)

Công thức chốt: `gold-cited = retrieval × utilization`. Baseline 7b+reranker = `0.84 × 0.63 ≈ 53%`. Thử 3 đòn bẩy nhắm 2 trần, đo precision kèm (chống nhồi):

| Hướng | gold vào ngữ cảnh | gold ĐƯỢC TRÍCH | precision | Kết luận |
|---|---|---|---|---|
| Baseline 7b+reranker | 84% | 53% | 39% | — |
| **① Reranker tuning** (fetch30, thr0.50) | 84% | 53% | 31% 🔴 | **ÂM** — bỏ |
| **② HyDE** | 87% | **67%** 🟢 | 37% | **WIN — giữ** |
| **③ HyDE + trích 2 pha (verify)** | 89%* | 67% | 40% | verify không thêm — revert |

\*retrieval 87→89 là nhiễu giữa 2 lần chạy (HyDE sinh câu-giả stochastic), không phải do verify.

### ① Reranker tuning — ÂM
Nới `RERANK_FETCH_K` 15→30 và hạ `SIMILARITY_THRESHOLD` 0.60→0.50 **không** nâng retrieval (vẫn giữ `MAX_CONTEXT_ARTICLES=10` khối cuối → top-10 gần như không đổi), chỉ thả thêm rác vào → precision 39→31%, +1 câu bịa, +5 câu từ chối. **Trần retrieval 84% bị khóa bởi số khối giữ cuối, không gỡ bằng tham số reranker.** Giữ `.env` mặc định.

### ② HyDE — WIN (đòn bẩy thật đầu tiên)
Sinh câu-trả-lời-giả văn phong luật rồi **ghép** vào câu hỏi trước khi embed (`_hyde_query` trong `api.py`, cờ `HYDE_ENABLED`). Thu hẹp khoảng cách từ-vựng câu-hỏi-đời-thường vs văn-bản-luật:
- retrieval 84→**87%** (+3đ — đòn duy nhất nâng được trần này)
- gold-cited 53→**67%** (+14đ), tỉ lệ tận dụng 63→**77%**
- precision 39→37% (**không sập** như ctx14/few-shot trước đây)
- 0 timeout, ~35 phút (so 26 phút baseline)

Vì sao HyDE nâng cả utilization? Câu-giả giúp entry-point sạch/đúng chủ đề hơn → context đỡ nhiễu → model trích tự tin hơn. **ĐÁNH ĐỔI: +1 call Ollama/câu.**

### ③ Trích 2 pha (extractive verify) — revert
Sau khi soạn trả lời, hỏi lại model "khối nào thực sự được dùng" rồi union vào danh sách trích. Pha này có union thêm khối nhưng **không nhặt được gold MỚI** (toàn khối đã trích hoặc không-gold) → gold-cited y nguyên 67%, chỉ gấp đôi latency. Code đã gỡ (giữ lại refactor `_numbered_blocks` dùng chung cho prompt).

> [!IMPORTANT]
> **Chốt mục tiêu 70%:** HyDE đưa gold-cited lên **67% — kết quả lành mạnh cao nhất từ trước tới nay** (precision giữ nguyên), vượt xa baseline 53% nhưng **vẫn chưa chạm 70% trên bộ 20** (trên bộ 7 nhỏ đạt 71%). Đây là trần thực tế của qwen2.5:7b + HyDE trên hardware hiện tại. Giữ HyDE làm cấu hình khuyến nghị (bật qua `HYDE_ENABLED=true` khi ưu tiên chất lượng, chấp nhận +1 call/câu). verify và reranker-tuning đã loại.

Test mới: 4 test `_hyde_query` trong `tests/serving/test_citation.py` (403 pass toàn repo).

## 🐛 Vá câu hỏi đời thường + mở rộng kho (2026-12-10)

Nguồn: 4 câu demo của người dùng. Câu 3 in rác `[1]..[100]`, câu 2 ("nghỉ không phép") bị từ chối dù luật có.

### A — Tràn `num_ctx` (căn nguyên câu 3)
Khối `51-2024-qh15_dieu-1` (luật sửa đổi) dài **45.328 ký tự** → prompt vượt `num_ctx=8192` → Ollama **âm thầm cắt ĐẦU prompt** (mất luôn quy tắc + câu hỏi) → model lặp chuỗi nhiễu vbpl "Điều khoản được sửa đổi, bổ sung". Vá:
- `MAX_BLOCK_CHARS=3000` + gỡ chuỗi nhiễu vbpl khỏi mọi khối (`_block_body`, dùng chung cho prompt và kiểm số liệu).
- Trích khối không tồn tại (`[57]` khi chỉ có 10 khối) → cảnh báo ⚠️ + ép nhãn 🔴 (trước đây bị lọc im lặng → nhãn 🟢 giả).
- Dòng từ chối không được kèm trích dẫn (gỡ `[N]` từ cụm "Chưa tìm thấy..." trở đi).

### B2 — Từ điển đời thường → thuật ngữ luật (`app/retrieval/lay_terms.py`)
39 cặp (vd "nghỉ không phép" → "tự ý bỏ việc", "nghỉ không hưởng lương"), khớp có dấu với có dấu, không dấu với khóa bỏ dấu (tránh "để" ≡ "đẻ"). Mọi thuật ngữ đã kiểm có thật trong kho. Khi khớp: (1) nối "(thuật ngữ luật: ...)" vào câu hỏi, (2) **truy vấn thứ 2 chỉ bằng thuật ngữ**, xen kẽ theo hạng với kết quả câu hỏi, (3) prompt quy tắc 6: không từ chối chỉ vì luật dùng chữ khác.
> Vì sao cần truy vấn thứ 2: chỉ nối thuật ngữ thì chữ "nghỉ" vẫn kéo embedding về các Điều thời giờ nghỉ ngơi; truy vấn chỉ-thuật-ngữ đưa Điều 125 BLLĐ lên hạng 1.

### B1 — Mở rộng kho 18 → 24 văn bản (984 → **1148** Điều, reconcile sạch)
Luật Công đoàn 50/2024, NĐ 135/2020 (tuổi nghỉ hưu), TT 10/2020/TT-BLĐTBXH, Luật Thuế TNCN 109/2025, NĐ 253/2026, TT 87/2026/TT-BTC. Sổ bẫy: vbpl.vn có popup `.ida_modal` chặn click → tiêm CSS ẩn qua `add_init_script` (`HIDE_POPUP_SCRIPT`).

### Kết quả bộ 20 (HyDE bật)
| | HyDE baseline | A+B2 | **A+B2+B1 + review fixes** |
|---|---|---|---|
| gold vào ngữ cảnh | 87% | 87% | **89%** |
| gold ĐƯỢC TRÍCH | 67% | 64% | **69%** |
| precision | 37% | 46% | 37% |
| câu trích ĐỦ gold | 7 | 7 | 7 |
| số liệu không căn cứ | 11 | 9 | 11 |
| câu có cụm "chưa tìm thấy" | 2 | 3 | 11 ⚠️ |

⚠️ 11 câu "từ chối" đều là **từ chối một phần** (câu nào cũng còn ≥2 trích dẫn): model trả lời phần có căn cứ rồi ghi "chưa tìm thấy" cho phần thiếu. Eval chỉ lưu 700 ký tự đầu nên chưa phân loại được đâu là trung thực, đâu là quá thận trọng.

### Demo 8 câu — giới hạn còn lại
- ✅ "nghỉ không phép" → Điều 125 BLLĐ; họp kỷ luật → Điều 70 NĐ 145; đoàn phí → nói đúng là luật không quy định mức.
- ❌ **Câu tính toán sai nhưng vẫn nhãn 🟢**: lương 20tr/thuế TNCN (lẫn quy định trúng thưởng >20tr, bỏ qua giảm trừ 15,5tr có trong Điều 10); nữ sinh 1975 nghỉ hưu (trả 55 tuổi 4 tháng = mốc 2021). Phụ lục bảng tra tuổi hưu của NĐ 135 không có trong bản vbpl.
- ⚠️ Câu nhiều ý (ốm đau + tiền thuốc) vẫn dồn trích dẫn và trả lời lệch ý.
- 🔜 Hướng: bộ tính toán tất định (thuế TNCN, tuổi hưu) gọi như tool, LLM chỉ diễn giải; chunk theo Khoản thay vì cắt cứng 3000 ký tự.

## 🧮 Bộ tính tất định qua tool calling (2026-12-11)

LLM 7b **đọc đúng Điều nhưng tính nhiều bước sai** (thuế lương 20tr lẫn "trúng thưởng >20tr"; tuổi hưu nữ 1975 ra 55t4th). Chuẩn ngành: **code tính, LLM diễn giải**. `app/serving/calculators.py`:
- `personal_income_tax`: lương − BH 10,5% (8% BHXH Đ33 Luật BHXH 2024 + 1,5% BHYT + 1% BHTN) − giảm trừ 15,5tr/6,2tr (Đ10) → biểu 5 bậc (Đ9 Luật 109/2025). Kiểm web: Luật 09/2026/QH16 **không** sửa giảm trừ/biểu thuế; Luật 33/2026/QH16 (thông qua 20/11/2026, hiệu lực 01/01/2027) cũng **không** — chỉ sửa cho cá nhân kinh doanh (miễn thuế suất ăn trường/bệnh viện; ngưỡng chọn phương pháp tính 3→10 tỷ từ kỳ 2027). Kiểm qua bài tóm tắt LuatVietnam + MISA, chưa đọc nguyên văn Điều 3.
- `retirement_age`: lộ trình Đ4 NĐ 135/2020 (nam +3th/năm → 62t năm 2028; nữ +4th/năm → 60t năm 2035), có/không tháng sinh.
- **Router** = tool calling qua endpoint OpenAI-compatible (mặc định Ollama `/v1`; đổi `CALC_ROUTER_BASE_URL/MODEL/API_KEY` để dùng LLM cloud — ⚠️ câu hỏi chứa lương/PII sẽ ra ngoài). Cổng từ khóa (thuế/tncn/hưu) chặn trước → câu thường không tốn thêm call.
- Kết quả tính → prompt quy tắc 7 + Điều căn cứ đẩy lên đầu ngữ cảnh; số liệu bộ tính được coi là có căn cứ.

| Đo | Kết quả |
|---|---|
| Spike tool calling qwen2.5:7b (12 câu đời thường) | **11/12** đúng hàm + tham số (tự suy "mẹ"→nữ, "15 triệu rưỡi"→15,5), ~4,5s/câu; câu sai bị chặn bởi kiểm tham số |
| Demo 4 câu tính (thuế 20tr, 35tr+2 con, nữ 1975, nam 8/1966) | **4/4 đúng đáp số** + đủ bước (trước: 0/2 câu thuế/hưu đúng) |
| Eval bộ 20 | bộ tính **không kích hoạt câu nào** (kiểm router từng câu) → gold-cited 62% / retrieval 85% là **dao động HyDE** (các lần trước 64–69% / 85–89%) |

Bẫy rút ra (review): (a) kết quả tính phải ghi **KẾT LUẬN + mọi số trung gian** — thiếu thì 7b tự tính lại & bịa mốc; (b) router tự suy năm sinh từ "62 tuổi" → bắt buộc năm sinh xuất hiện trong câu hỏi; (c) thêm tham số kỳ tháng/năm (không để LLM tự chia 12); (d) lương > 20×2,34tr vượt trần đóng BH → kết quả đánh dấu ƯỚC TÍNH (chưa áp trần vì mức 2026 chưa kiểm); (e) tin "giảm 30% thuế TNCN" (tờ trình QH 21/8/2026, chưa thấy nguồn xác nhận thông qua) chỉ áp **thu nhập kinh doanh** doanh thu ≤10 tỷ, kỳ 2026–2027 — **không** áp cho lương, bộ tính không trừ 30%.

Còn lại: 7b vẫn dồn trích dẫn (cả 10 khối một dòng) và đôi khi thêm câu từ chối thừa; câu chung "tuổi hưu nữ quy định thế nào" (không năm sinh) vẫn đi luồng thường và còn đọc sai lộ trình.

## ✂️ Thu gọn trích dẫn dồn (2026-12-11)

7b hay mở đầu bằng 1 dòng `[1][2]…[10]` (liệt kê mọi khối "cho chắc") → mọi khối bị tính là "đã trích", precision tụt. Sửa 2 lớp: (A) hậu xử lý `_collapse_citation_dumps` — chuỗi > 3 `[N]` liền nhau cắt còn 3 cái đầu; dòng chỉ còn trích dẫn thì bỏ nếu phần còn lại vẫn có `[N]`; chỉ bắt số 1–2 chữ số (không ăn `[2026]`); (B) luật 3 prompt: mỗi ý 1–3 khối, không mở đầu bằng dãy `[số]`.

| Bộ 20 | Trước | Sau |
|---|---|---|
| Độ chính xác trích | 37% (34/91) | **48% (36/75)** |
| Gold được trích | 62% | 65% |
| Câu trích đủ gold | 5/20 | 7/20 |
| Retrieval | 85% | 89% |

Gold-cited **không giảm** → điều luật đúng thường nằm trong 3 khối đầu của chuỗi dồn. Gold-cited/retrieval vẫn trong dải dao động HyDE (bộ 20: 1 câu = 5 điểm) — precision tăng 11 điểm là vượt dao động.

## 📊 Eval lớn + câu nhiều ý + hỏi nối tiếp (2026-12-11, HyDE + reranker bật)

### Eval lớn (`--sets big`, 145 câu có gold + 15 ngoài phạm vi)
| Bộ | Retrieval | Gold được trích | Câu trích ĐỦ | Bịa trích | Số liệu không căn cứ | Precision |
|---|---|---|---|---|---|---|
| QA BHXH (95) | 94% | 86% | **88%** | 1 | 6 | 46% |
| EVAL BHXH (30) | 100% | 94% | **93%** | 0 | 1 | 36% |
| Bộ 20 đa-điều (chạy lại) | 84% | 69% | **45%** | 0 | ⚠️ 9 | 51% |
| Ngoài phạm vi (15) | — | — | **từ chối đúng 15/15** | — | — | — |

- Câu 1 ý đã tốt (~90% trích đủ); câu cần ghép nhiều Điều còn yếu ở **generation** (retrieval 84% → trích 69%).
- Precision thấp là **cận dưới**: gold thường 1 Điều/câu, model trích 2–3 Điều liên quan thật.
- ⚠️ Bộ 20: 9/20 câu có số liệu không căn cứ — câu đa-điều hay phải suy luận số → 🔜 soát từng câu.
- 🐛 Lần chạy đầu bộ 20 có 11/20 câu `timed out` do thiết bị cạn RAM (ứng dụng khác chạy song song, Ollama bị nạp lại) → luôn kiểm dòng "câu lỗi" trước khi đọc số.

### Câu nhiều ý (`--sets multipart`, 15 câu / 32 ý)
Ý được trả lời **27/32 (84%)**; câu trích đủ mọi ý 8/15; 0 bịa, 0 số liệu không căn cứ.

### Hỏi nối tiếp (`--sets followup`, 10 hội thoại) — query condensation
| | Không lịch sử | Có lịch sử v1 | **Có lịch sử v2 (few-shot)** |
|---|---|---|---|
| Gold được trích | 25% | 42% | **50%** |
| Câu trích ĐỦ | 2/10 | 4/10 | **5/10** |
| Viết lại đúng ý | — | 6/10 | **8/10** |

v2 = prompt condense thêm 3 ví dụ (chủ đề KHÁC bộ eval để tránh rò đáp án) + luật "GIỮ NGUYÊN điều tin nhắn mới đang hỏi" + nhãn "Câu hỏi đã viết lại:" cũng bị lọc. Sửa được: hỏi lương bị viết lại thành câu thời hạn thử việc cũ; nhãn dính; chữ "Cada" lạc ngôn ngữ. Còn lại: 1 câu đổi nghĩa (quỹ BHTNLĐ → "quỹ BHYT"), 2 câu viết đúng nhưng **retrieval** trượt (nghỉ 2 ngày → Điều 125; chăm con ốm → Điều 45). Mẫu 10 câu = mỗi câu 10 điểm → chỉ là tín hiệu.

### Độ dài hội thoại thực tế → bộ eval hội thoại dài
| Nguồn | Lượt/hội thoại |
|---|---|
| LMSYS-Chat-1M, WildChat (log thật) | 2,0–2,5 (~3,7% > 10 lượt) |
| QReCC / MTRAG (bộ chuẩn) | ~6 / 7,7 |

→ Đa số hội thoại thật ngắn; 5–10 lượt là phần đuôi khó mà benchmark ngành nhắm vào. ⚠️ Điểm mù: condense chỉ thấy 6 tin nhắn gần nhất (~3 lượt) → "quay lại chuyện lúc đầu" ở lượt 7+ sẽ mất. Đã soạn `prompt_soan_hoi_thoai_dai.md` (20 hội thoại × 5–10 lượt, loại lượt: hỏi tiếp / đổi chủ đề / quay lại / giải thích lại / đính chính / nhiều ý / ngoài phạm vi) và dựng lại `data/eval/_corpus_index.json` đủ 24 văn bản / 1148 Điều.

### Kết quả hội thoại dài (`--sets longconv`, 24 hội thoại / 153 lượt, 2026-12-12)
Lịch sử mỗi lượt = câu trả lời **mẫu** của bộ eval (kiểu MTRAG, không cộng dồn lỗi). ⚠️ Câu trả lời mẫu do AI ngoài soạn, chưa kiểm số liệu. 0 lỗi/timeout, ~2,5h.

| Loại lượt | n | Retrieval | Trích ĐỦ |
|---|---|---|---|
| Quay lại | 16 | 91% | **69%** |
| Đính chính | 6 | 88% | 67% |
| Hỏi tiếp | 73 | 75% | 55% |
| Mở đầu | 22 | 94% | 50% |
| Đổi chủ đề | 17 | 82% | 41% |
| Giải thích lại | 9 | 69% | 22% |
| Nhiều ý | 6 | 86% | 17% |
| **Tổng** | 149 | 81% | **51%** |
| Ngoài phạm vi | 4 | — | từ chối đúng 4/4 |

- ✅ **Điểm mù cửa sổ 6 tin nhắn KHÔNG lộ ra**: trích đủ theo vị trí lượt 1 → 46%, 2–3 → 50%, 4–6 → 52%, 7+ → 58%. Người dùng khi quay lại thường tự nhắc chủ đề → condense không cần lịch sử xa. Chưa cần nới cửa sổ.
- 🐛 **Condense làm rơi "diện pháp lý"** — căn nguyên chính của 13 lượt retrieval 0 gold (10 ở hỏi tiếp): giữ tên riêng/đời thường ("chủ nhà", "công ty A/nhà máy B", "chồng em") mà bỏ diện từ hội thoại ("người giúp việc gia đình", "lao động thuê lại", "thử việc", "thai sản vợ sinh mổ") → vector kéo về Điều chung. 🔜 Hướng: luật + 1 ví dụ "thay tên riêng bằng diện pháp lý, mang diện từ hội thoại sang".
- 🐛 **Câu từ chối thừa ở cuối**: 16 câu chứa "Chưa tìm thấy quy định", chỉ 3 là từ chối thật (cả 3 đều có gold trong ngữ cảnh → 7b quá dè dặt); 13 câu đã trả lời đúng + có trích dẫn rồi chêm câu từ chối ở cuối → người đọc mất tin. 🔜 Hướng: hậu xử lý bỏ câu từ chối khi câu trả lời đã có trích dẫn.
- ⚠️ Giải thích lại (9) và nhiều ý (6) quá ít lượt để kết luận; precision trích ~46–50% (vẫn trích thêm Điều liên quan).
- 💡 Quyết định (2026-12-12): **chưa sửa 2 lỗi trên**, ưu tiên mở rộng bộ eval lên 50–100 hội thoại trước để số đáng tin hơn (mỗi loại lượt hiếm cần ≥20 lượt).

### Kết quả hội thoại dài MỞ RỘNG (`--sets longconv`, 69 hội thoại / 428 lượt, 2026-12-12)
HT25–HT69 do AI ngoài soạn theo `prompt_soan_hoi_thoai_dai_mo_rong.md`, đã soát gold (53 lượt sửa id, 3 câu trả lời mẫu sửa số liệu). HyDE + reranker bật, 0 lỗi/timeout, **7,5h** (~64 s/lượt). Từ lần này có checkpoint từng lượt (`--resume`).

| Loại lượt | n | Retrieval | Trích ĐỦ | (24 HT cũ) |
|---|---|---|---|---|
| Quay lại | 40 | 78% | **57%** | 69% |
| Mở đầu | 54 | 91% | 56% | 50% |
| Hỏi tiếp | 148 | 80% | 53% | 55% |
| Đính chính | 34 | 85% | 53% | 67% |
| Đổi chủ đề | 52 | 82% | 52% | 41% |
| Xác nhận (mới) | 22 | 72% | 45% | — |
| Nhiều ý | 36 | 85% | 44% | 17% |
| Giải thích lại | 34 | 78% | **35%** | 22% |
| **Tổng** | 420 | 82% | **51%** (215/420) | 51% |
| Ngoài phạm vi | 8 | — | từ chối đúng 8/8 | 4/4 |

- 📌 **Nhiễu giữa 2 lần chạy ~5 điểm**: chính 24 hội thoại cũ lần này chỉ 46% (lần trước 51%) dù dữ liệu y hệt → chênh lệch < ~5 điểm giữa các thử nghiệm là KHÔNG có ý nghĩa. Mức tổng 51% ổn định.
- ✅ Số loại lượt hiếm giờ đủ dày (≥22) → xếp hạng đáng tin hơn: **giải thích lại (35%) và nhiều ý (44%) là 2 điểm yếu thật**, không phải do mẫu ít. Xác nhận (45%) có retrieval thấp nhất (72%) — câu "vậy là … đúng không?" ít từ khóa pháp lý.
- ✅ Cửa sổ 6 tin nhắn vẫn không lộ vấn đề: vị trí lượt 1 → 54%, 2–3 → 50%, 4–6 → 51%, 7+ → 48%.
- 🐛 **Condense rơi diện pháp lý — vẫn còn**: 33 lượt retrieval 0 gold (18 ở hỏi tiếp); mẫu cũ lặp lại ("chủ nhà", "công ty A/nhà máy B") + dạng mới: câu condense mang ví dụ cụ thể ("chuyến du lịch", "thưởng 30 triệu", "tiền mừng cưới") thay vì tên khoản thu nhập pháp lý.
- 🐛 **Câu từ chối thừa — vẫn còn, rõ hơn**: 69/420 câu chứa "Chưa tìm thấy quy định"; chỉ 12 là từ chối thật (10/12 có gold trong ngữ cảnh), **57 câu đã trích dẫn rồi vẫn chêm câu từ chối** (26 trong số đó trích đủ gold).
- ⚠️ **Văn bản sửa đổi kiểu "Điều 1" (51-2024-qh15, Luật BHYT sửa đổi)**: 23 gold, retrieval 43%, trích **4%**. Cả luật sửa đổi nằm trong 1 Điều 1 dài → chunk loãng, LLM trích theo số điều được sửa ("Điều 22 Luật BHYT") nên chấm theo id `dieu-1` gần như luôn trượt. Vừa lỗi retrieval vừa lỗi cách chấm.
- Văn bản mới: Luật Công đoàn 50-2024 tốt nhất (ctx 95%, trích 90%); thuế 253-2026 ctx 74% / trích 63%; Luật Thuế TNCN 109-2025 ctx 75% / trích 44%; Luật Việc làm 74-2025 ctx 86% / trích 55%.
- 🔜 Thứ tự sửa đề xuất: (1) hậu xử lý bỏ câu từ chối khi đã có trích dẫn — rẻ, ảnh hưởng 57 câu; (2) condense giữ diện pháp lý; (3) tách luật sửa đổi Điều 1 theo khoản/điều được sửa.

### 🔧 Sửa câu từ chối thừa (2026-12-13, commit `bfbec94`)
- Hậu xử lý `_drop_bare_refusal`: bỏ dòng "Chưa tìm thấy…" **trơn** khi câu trả lời đã có [N]. **Giữ**: từ chối toàn phần; từ chối có nêu ý thiếu ("… về <ý>") — câu hỏi 2–3 ý mà 1 ý không có căn cứ; từ chối ngay sau tiêu đề ý ("2. Về ký quỹ:").
- Prompt quy tắc 4: thiếu căn cứ 1 phần → viết "{từ chối} về <phần đó>" tại phần đó, không gắn dòng trơn ở cuối.
- Eval lại 95 lượt (nhóm nhiều ý + mọi lượt từng có câu từ chối) + 8 ngoài phạm vi, ~1h40:

| | Trước | Sau |
|---|---|---|
| Câu chứa cụm từ chối | 69 | **29** |
| — từ chối trơn chêm sau câu đã trích dẫn | 45 | **0** |
| — từ chối có nêu ý thiếu ("về …") | 12 | 21 |
| — từ chối toàn phần | 12 | 7 |
| Trích ĐỦ gold | 39/95 | 44/95 (+5, sát ngưỡng nhiễu) |
| Ngoài phạm vi từ chối đúng | 8/8 | 8/8 |

- ⚠️ Mặt trái: 7b chuyển một phần dòng trơn thành "về <ý>" kể cả khi ý đó **đã trả lời** (vd HT57#4 vừa nêu "05 lần, mỗi lần ≤02 ngày" rồi lại "chưa tìm thấy về thời gian nghỉ mỗi lần khám thai"; HT31#4 tương tự). Theo nguyên tắc giữ mọi từ chối có nêu ý thiếu nên không lọc bằng regex được. 🔜 Hướng nếu cần: kiểm tra mâu thuẫn bằng 1 lượt LLM/NLI nhỏ — chưa làm.
- 2 lượt chuyển sang từ chối toàn phần (HT17#3, HT51#1) nhưng tổng từ chối toàn phần giảm 12 → 7.

### ⚖️ Kiểm tra câu từ chối "về <ý>" tự mâu thuẫn: NLI + hội đồng judge (2026-12-13) — ❌ CHƯA DÙNG ĐƯỢC
Bối cảnh: sau khi bỏ từ chối trơn, 7b chuyển sang viết "Chưa tìm thấy … về <ý>" kể cả khi ý đó vừa được trả lời. Thử 2 cách tự động phát hiện trên 31 câu (lấy từ 2 lần eval trước), so với nhãn tham chiếu `data/eval/refusal_judge_labels.json` (Claude gán nháp, 23 câu rõ: 13 tự mâu thuẫn / 10 từ chối đúng / 8 không rõ — ⏸️ chờ người duyệt).

| Cách | Khớp nhãn tham chiếu (23 câu) |
|---|---|
| NLI mDeBERTa-xnli, hypothesis "Có quy định về <ý>." (ngưỡng 0,5 / 0,7 / 0,9) | 10 / 11 / 10 |
| gemma3:4b | 13 |
| llama3.1:8b | 10 |
| qwen2.5:7b | 11 |
| Đa số 3 judge | 11 |

- ❌ Tất cả ≈ **tung đồng xu** (~50%). Hội đồng nghiêng hẳn về "chưa trả lời" (đa số 29/31), kappa giữa các cặp judge 0,00–0,13 → các judge KHÔNG cung cấp thông tin (đồng ý cao chỉ vì cùng mặc định 1 nhãn).
- ❌ NLI không phân biệt được "đoạn trên nói X" với "đoạn trên nói *không có quy định về* X" — cả hai đều cho entailment cao (vd HT37#5 0,99 dù là từ chối đúng). Phủ định tiếng Việt + hypothesis quá chung.
- 💡 Bài học: **judge phải được hiệu chuẩn với nhãn người trước khi tin** (chuẩn ngành: khớp ≥80% với nhãn người). Ở đây chưa model nhỏ nào đạt.
- Hạ tầng giữ lại: `app/serving/refusal_check.py` (cờ `REFUSAL_NLI_ENABLED`, **mặc định TẮT**), `scripts/judge_refusals.py` (hội đồng chạy tuần tự theo model, có cache).
- 🔜 Hướng: (1) xử lý tận gốc bằng **tách câu hỏi nhiều ý** (mỗi ý trả lời riêng → từ chối chỉ gắn đúng ý thiếu); (2) nếu vẫn cần judge: prompt "trích câu làm bằng chứng trước, rồi mới phán", thử model tiếng Việt (Vi-Qwen2-7B-RAG, SeaLLM-7B-v2), đo lại trên nhãn đã duyệt.

#### Lần 2 — prompt judge v2 + thêm 2 model tiếng Việt (2026-12-13)
Prompt v2: **không nhắc câu từ chối** trong đề (v1 "mồi" judge đồng tình) + **trích câu bằng chứng trước rồi mới phán** (không trích được → tính "chưa trả lời").

| Judge | Khớp nhãn tham chiếu (23) |
|---|---|
| **gemma3:4b** | **19 (83%)** |
| **Vi-Qwen2-7B-RAG** (AITeamVN, Q4_K_M) | **19 (83%)** |
| qwen2.5:7b | 15 |
| llama3.1:8b | 12 |
| SeaLLM-7B-v2 | 12 (đồng ý với judge khác ~ngẫu nhiên, kappa ≈ 0) |
| Đa số 5 judge | 17 |
| Đa số gemma + qwen + Vi-Qwen2 | 18 |
| **gemma + Vi-Qwen2 CÙNG kết luận** | đồng ý 19/23, khi đồng ý đúng **17/19 (89%)** |

- ✅ Prompt quan trọng hơn số lượng judge: cùng gemma 13 → 19 chỉ nhờ đổi prompt.
- 💡 Judge yếu kéo đa số xuống → **ít mà tốt > nhiều mà nhiễu**. Cấu hình chọn: **cặp gemma3:4b + Vi-Qwen2-7B-RAG, chỉ tin khi cả 2 cùng kết luận; bất đồng → "không rõ", để người soát** (agreement-gated).
- ⚠️ Mẫu nhỏ (23 câu, ±~15 điểm) và nhãn tham chiếu do Claude gán, **chưa người duyệt** → cần duyệt nhãn + mở rộng ≥50 câu trước khi dùng con số này để ra quyết định.
- ❌ NLI so với đa số mới: precision ~60% → vẫn KHÔNG bật lúc chạy thật.

### 🔄 Thử Vi-Qwen2-7B-RAG làm mô hình SINH câu trả lời (2026-12-14) — ❌ KHÔNG THAY
Giả thuyết: mô hình chuyên RAG tiếng Việt nâng thừa số *tận dụng ngữ cảnh* (mô hình hai trần). Chỉ đổi mô hình ở bước sinh; viết lại câu hỏi, truy hồi, rerank, bộ tính vẫn dùng qwen2.5:7b. Cùng 94 lượt longconv + 15 câu multipart, cờ tách câu tắt; đối chứng = số đo qwen2.5 ngày 2026-12-13.

| Chỉ số | qwen2.5:7b | Vi-Qwen2-7B-RAG |
|---|---|---|
| Retrieval (gold vào ngữ cảnh) | 123/155 | 123/155 (cùng truy hồi) |
| Gold được trích — chấm chuẩn `[N]` | **100/155** | 49/155 |
| Gold được nhắc — chấm nới (`[N]` **hoặc** "Điều X" + văn bản viết bằng chữ) | **101/155 (65%)** | 74/155 (47%) |
| Trích ĐỦ — chấm chuẩn / chấm nới | **45 / 46** /86 | 25 / 32 /86 |
| Câu không dùng `[N]` | 4/86 | **48/86** (39 vẫn nhắc "Điều X" bằng chữ) |
| Câu có cụm từ chối | 23 | 4 |
| Ngoài phạm vi | 8/8 | 8/8 |
| Multipart — ý được trả lời | **23/32** | 17/32 |

- ❌ Vi-Qwen2 **không tuân quy ước trích theo số khối `[N]`** (mở đầu bằng chuỗi trích dẫn rồi diễn giải tự do, ghi "Điều 143 — 45-2019-qh14") → mất cơ chế chống bịa số hiệu và nhãn căn cứ. Ngay cả khi chấm nới vẫn kém 18 điểm phần trăm.
- ⚠️ Từ chối giảm mạnh (23 → 4) nhưng không đi kèm tăng trích đúng → trả lời nhiều hơn mà ít căn cứ hơn, không phải ưu điểm.
- 💡 Mô hình fine-tune cho RAG theo định dạng riêng không tự động hợp với giao thức trích dẫn của hệ thống; muốn dùng phải viết lại lời nhắc theo định dạng huấn luyện của nó (đánh đổi: phải làm lại hậu xử lý). **Giữ qwen2.5:7b-instruct.** Vi-Qwen2 vẫn hữu ích làm **giám khảo** (khớp 83% ở bài toán từ chối mâu thuẫn).
