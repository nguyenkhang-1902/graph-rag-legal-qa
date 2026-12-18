# Định hướng phát triển

> Từ hỏi-đáp **BHXH** → nền tảng hỏi-đáp **pháp luật lao động – tiền lương** cho người lao động Việt Nam, dựa trên Graph RAG, ưu tiên **đúng luật hiện hành** và **có trích dẫn kiểm chứng được**.

## Tầm nhìn
Một trợ lý pháp luật đáng tin cho **người lao động phổ thông**: hỏi bằng ngôn ngữ đời thường, nhận câu trả lời **đúng luật đang có hiệu lực**, luôn kèm trích dẫn Điều/Khoản, và **thà từ chối còn hơn bịa**.

Nguyên tắc xuyên suốt:
- **Temporal-first**: chỉ trả lời theo luật hiện hành; phân biệt được luật cũ/mới.
- **Chống bịa nhiều lớp**: prompt guardrail + reranker + hậu xử lý chặn trích dẫn ngoài ngữ cảnh.
- **Đo được**: mọi thay đổi phải qua bộ eval (retrieval + QA kiểu ALQAC), không "cảm tính".
- **Validate trước khi scale**: chứng minh giá trị kiến trúc trước khi mở rộng dữ liệu.

## Trạng thái hiện tại (2026-08-27)
| | |
|---|---|
| Domain | BHXH (5 chế độ + thất nghiệp + TNLĐ-BNN + y tế liên quan) |
| Corpus | 18 văn bản · 984 Điều · 3.194 Khoản — **luật hiện hành, 0 văn bản hết hiệu lực toàn bộ** (Luật Việc làm 2013→2025, NĐ 75/2024→162/2026, gỡ TT 20/2023 — xem GĐ2) |
| Retrieval | recall@5 = 100% (bộ 30 câu, cả có/không rerank) |
| QA (110 câu, kiểu ALQAC) | TỔNG **86.4%** (95/110) · Đúng/Sai 96.8% · guardrail out-of-scope 100% — xem README mục "Vì sao 89.1%→86.4%" cho phân tích nguyên nhân đầy đủ |
| Engine | ChromaDB (bge-m3) + Neo4j + reranker (bge-reranker-v2-m3) + Ollama (qwen2.5:7b) |

## Lộ trình

### ✅ Giai đoạn 0 — Nền tảng BHXH (xong)
- [x] Pivot từ corpus Zalo (2021, hết hiệu lực) → BHXH hiện hành, temporal-first
- [x] Crawler Playwright (vbpl.vn) + ingest graph + embed + trích dẫn chéo
- [x] Reranker + 3 lớp guardrail chống bịa
- [x] Bộ eval retrieval + QA kiểu ALQAC (92 câu) + đo guardrail

### ✅ Giai đoạn 0.5 — Validate kiến trúc (xong)
- [x] **Cross-doc name-alias**: trích "Điều X của Luật BHXH" (không kèm năm) trước đây bị gán nhầm cho văn bản hiện tại → thêm `doc_aliases` map tên luật → doc_id. Cross-doc NĐ→Luật resolve: **1 → 171 cạnh**.
- [x] **Ablation dense-only vs có-graph**: graph **thêm giá trị thật ở multi-hop** — recall@10 (câu multi-hop) **57% → 71%** khi bật graph; MRR 0.41 → 0.51 khi thêm reranker. → **Giữ graph** (xứng đáng, nhất là khi corpus nhiều tham chiếu chéo hơn).

### 🎯 Giai đoạn 1 — Mở rộng domain: lao động – tiền lương
- [x] Thêm văn bản lõi: NĐ 145/2020 (hướng dẫn Bộ luật Lao động), NĐ 293/2025 (lương tối thiểu vùng), NĐ 219/2025 (NLĐ nước ngoài) → corpus 16 → **19 văn bản**
- [x] Mở rộng bộ eval tương ứng (giữ chuẩn ALQAC): **+18 câu lao động–tiền lương** (92 → 110 câu) — TỔNG accuracy giữ **89.1%** (đã đo lại **86.4%** sau khi cập nhật Luật Việc làm 2013→2025, xem GĐ2 + README)
- [ ] Nâng bộ QA lên quy mô ~200–500 câu để chỉ số đáng tin ở mức trình bày/công bố
- [ ] **Known-issue:** NĐ 145/2020 `dieu-1..11` bị phụ lục "Mẫu HĐLĐ" ghi đè (structure parser bắt nhầm phụ lục là Điều) — cần lọc phụ lục "Mẫu số…"

### 🔄 Giai đoạn 2 — Cập nhật luật tự động
- [x] **Nền discovery** (`scripts/discover_vbpl.py`): resolver số hiệu → URL chi tiết vbpl.vn (tìm theo "Số hiệu" chính xác), kèm `trạng_thái` hiệu lực — human-in-the-loop. Crawler thêm retry/backoff + bỏ nhanh trang "không tồn tại" (`fetch_bhxh_corpus.py`).
- [x] **Phát hiện văn bản hết hiệu lực** (`scripts/check_corpus_freshness.py`): soát từng văn bản corpus ↔ trạng_thái LIVE vbpl.vn. **Chạy thật (2026-08-26): 3/19 hết hiệu lực TOÀN BỘ** — Luật Việc làm 38/2013, TT 20/2023, NĐ 75/2024 — + 5 hết hiệu lực một phần.
- [x] **Luật Việc làm 38/2013 → 74/2025** đã thay xong thủ công (2026-08-27): fetch + ingest + embed + cập nhật gold 2 bộ eval, RECONCILE OK. Xem README "Vì sao 89.1%→86.4%".
- [x] **NĐ 75/2024 → NĐ 162/2026** đã thay xong (2026-08-27): điều chỉnh lương hưu +15%/01·7·2024 (hết hiệu lực) → +8%/01·7·2026 (hiện hành); rewrite 1 câu eval MC, RECONCILE OK.
- [x] **TT 20/2023 đã GỠ** (2026-10): TT hệ số điều chỉnh tiền lương đóng BHXH cho năm 2024, hết hiệu lực toàn bộ, chưa có bản 2025/2026 rõ trên vbpl, 0 câu eval → gỡ khỏi corpus (temporal-first). Thêm lại khi có TT hệ số mới. **→ 0 văn bản hết hiệu lực TOÀN BỘ còn trong corpus (18 văn bản).**
- [x] **Chính sách EXPIRED vs PARTIAL** (trong `check_corpus_freshness`): hết hiệu lực TOÀN BỘ → thay/gỡ; hết hiệu lực MỘT PHẦN → **GIỮ** (vẫn là luật lõi hiện hành, chỉ vài Điều bị sửa). 5 văn bản một phần (BLLĐ 45/2019, BHYT 25/2008, ATVSLĐ 84/2015, NĐ 145/2020, NĐ 88/2020) → giữ, theo dõi Điều bị sửa.
- [x] **Temporal Resolver** (`api._temporal_warnings`, 2026-10): lúc trả lời, soát `ngay_hieu_luc`/`ngay_het_hieu_luc`/`trang_thai` của văn bản trong ngữ cảnh → gắn ⚠️ nếu CHƯA hiệu lực (ngày tương lai), ĐÃ quá ngày hết hiệu lực, hoặc bị thay thế. Verified thật: NĐ 12/2022 (het 2026-09-10) → cảnh báo "đã quá ngày hết hiệu lực"; giả lập trước 01/7/2026 → NĐ 162/2026 cảnh báo "chưa áp dụng". Trả về field `temporal_warnings`. `TEMPORAL_TODAY` override để test.
- [x] **Freshness → gợi ý thay thế** (option B, 2026-10): khi văn bản hết hiệu lực toàn bộ, `check_corpus_freshness` tự suy keyword từ slug URL → `suggest_replacements` liệt kê ứng viên **còn hiệu lực** (khác số hiệu cũ) để người duyệt. Verified: chủ đề TT 20/2023 → 3 ứng viên còn hiệu lực. **KHÔNG auto-ingest** (human-in-the-loop — tránh nuốt nhầm luật).
- [ ] (Đã loại) auto-ingest đầy đủ — nguy hiểm (máy chọn nhầm luật → trả lời sai); giữ human duyệt.
- [x] **Sự cố hạ tầng thật, đã fix (2026-09-03/04)**: (1) `check_corpus_freshness` soát 19 văn bản liên tiếp không nghỉ → vbpl.vn chặn IP — thêm `SEARCH_DELAY_SECONDS` (3s→6s sau khi tinh chỉnh) + retry/backoff cho `discover_vbpl.py`. (2) Eval batch (rerank bật) bị `httpx.ReadTimeout` — bge-m3 + qwen-7b tranh VRAM 6GB khiến Ollama thỉnh thoảng reload model giữa các lần gọi, vượt timeout cứng 120s — chuyển `OLLAMA_TIMEOUT_SECONDS` sang `.env` (mặc định vẫn 120s, tăng lên khi chạy batch).

### 🕸️ Giai đoạn 3 — Cross-doc multi-hop
- [ ] Name-alias resolution (trích "Luật Bảo hiểm xã hội" theo tên → nối đúng node)
- [ ] Đo lại đóng góp multi-hop sau khi cross-doc resolve tốt

### 🖥️ Giai đoạn 4 — Sản phẩm hóa
- [ ] Giao diện hỏi-đáp (hiển thị câu trả lời + trích dẫn + cảnh báo)
- [ ] Cảnh báo pháp lý rõ ràng ("không thay thế tư vấn chính thức")
- [ ] Cân nhắc nâng tầng LLM (Claude/GPT qua API) khi cần chất lượng cao hơn (7b bị giới hạn phần cứng 8GB VRAM)

## Quyết định kiến trúc đã chốt (rationale)
- **Thu hẹp domain thay vì 61k văn bản tả pí lù (Zalo)**: dữ liệu nhỏ + đúng > dữ liệu lớn + lỗi thời. recall@5 = 100% chứng minh hướng này.
- **doc_id slugified thống nhất**: để reference/embedding/graph cùng một khóa (giải quyết mismatch cross-doc).
- **Reranker chạy CPU**: GPU 8GB đã cạn với bge-m3 + Ollama; reranker CPU (~vài giây/câu) chấp nhận được.
- **Guardrail hậu xử lý**: LLM 7b vẫn bịa dù prompt cấm → cần lớp deterministic ngoài LLM cho sản phẩm luật.

## Giới hạn đang có (trung thực)
- Bộ eval 110 câu **curated** — đủ cho POC, chưa phải chỉ số production.
- Corpus 18 văn bản — đã có lõi lao động–tiền lương, chưa phủ hết (thiếu Luật Công đoàn, NĐ tuổi nghỉ hưu, thang bảng lương, TT hệ số điều chỉnh tiền lương năm 2025).
- Discovery vbpl.vn: resolver số-hiệu→URL đã chạy, nhưng **tìm văn bản MỚI diện rộng** vẫn thủ công (search theo từ khóa, chưa quét danh mục tự động).
- LLM 7b có trần năng lực: đôi khi **trích sai số** (trắc nghiệm) hoặc **viện dẫn văn bản ngoài corpus** (tự luận — đã bị guardrail flag).
- NĐ 145/2020 `dieu-1..11` lẫn phụ lục "Mẫu HĐLĐ" (xem GĐ1 known-issue).

---
*Tài liệu này cập nhật theo tiến độ. Thiết kế chi tiết ở [`docs/design/`](docs/design/).*


---

## 🔬 Giai đoạn 3 — Cross-doc multi-hop: KẾT LUẬN TRUNG THỰC (2026-12-07)

**Đo bằng bộ câu trung lập** (31 câu do AI ngoài soạn + 7 câu đa-điều thật từ ALQAC): graph **KHÔNG nâng recall** trên câu hỏi thực tế.

| Phép đo | dense | dense+graph | graph "mạnh tay" |
|---|---|---|---|
| 31 câu single: dense tự tìm gold | 30/31 | 0 câu graph cứu | — |
| 7 câu đa-điều: lấy đủ bộ top-10 | 4/7 | 4/7 | 3/7 ⬇ |

**Nghịch lý mật độ cạnh** (phản trực giác, có số liệu): luật liên kết càng chặt → graph càng kém. Từ 15 điểm vào, 2 hop chạm **7–19% toàn corpus** → vùng lân cận quá loãng, dìm chết kết quả đúng của dense. Recall cao, precision thấp.

3 cơ chế thất bại: (1) dense dịch chuyển thẳng tới đáp án; (2) ranking chôn node graph xuống đuôi; (3) traversal chỉ đi xuôi A→B, bỏ chiều B→A. Chi tiết + số liệu + catalog 24 phương pháp tối ưu: [`specs/002-multihop-eval-cross-doc/research.md`](specs/002-multihop-eval-cross-doc/research.md).

**💡 Quyết định**: graph KHÔNG dùng làm lớp retrieval chính; giữ cho giải thích chuỗi trích dẫn + lọc cấu trúc (hiệu lực/thời gian). Con số +14pp cũ là đặc thù bộ câu cũ, KHÔNG khái quát.

**🔜 Hướng tối ưu tiếp theo (xếp ưu tiên)**:
1. RRF hybrid dense + BM25/full-text + rerank toàn pool — rẻ, giống support, sửa trực tiếp cơ chế chôn.
2. Personalized PageRank (HippoRAG) từ seed concept — phép thử sòng phẳng cho graph khi ưu tiên theo khoảng cách query.
3. Query decomposition + lọc loại cạnh + bidirectional — cho câu đa-điều.


---

## Giai đoạn 3b — CHỐT SAU EVAL MỞ RỘNG (2026-12-08)

Đã thử 3 hướng tối ưu (RRF hybrid, Personalized PageRank, query decomposition) + mở rộng bộ eval từ 7 → 20 câu multi-article trung lập (AI ngoài soạn, giấu hệ thống).

| | dense | PPR+blend | graph thêm |
|---|---|---|---|
| Bộ 7 (mẫu nhỏ) | 71% điều, 4/7 | 86% điều, 5/7 | +15đ%, +1/7 (ẢO) |
| **Bộ 20 (trung lập)** | 80% điều, 13/20 | 82% điều, 14/20 | **+2đ%, +1/20** |

**Kết luận định đoạt:** graph (kể cả PPR tốt nhất) chỉ cứu thêm ~1 câu/20 trên mẫu trung lập. Dense-only đã mạnh (80%). Lợi ích graph là MARGINAL và FRAGILE (PPR không giữ dense floor thì recall tụt còn 71%).

**Quyết định:**
- Giữ **dense làm tầng retrieval chính**. Graph chỉ dùng cho giải thích/trích dẫn cấu trúc, không làm tầng truy hồi chính.
- Nếu cần: PPR+blend bật có điều kiện cho câu đa-điều, dense floor bắt buộc.
- "Embed bug" (114 điều) là báo động nhầm — đó là external stub, dense đã phủ 100% corpus thật.

**Hướng tiếp theo (ưu tiên):**
1. 🔜 Clause-vectors (`#khoan-N`) — 11/55 điều bị trượt do câu cần điều mịn cấp khoản; job embed lớn → chạy trên thiết bị có GPU.
2. 🔜 Xử câu cần 3 gold (nhiều câu bộ 20 thiếu 1 điều).
3. ⏸️ Graph traversal cho retrieval: dừng, đã chứng minh marginal.


---

## Giai đoạn 3c — clause-vectors ÂM TÍNH (2026-12-08)

Thử backfill vector cấp Khoản (3194 khoản) → đo bộ 20 & bộ 7 → ÂM TÍNH (bộ 7 tụt 71%→64%, 86%→64%; bộ 20 gần như đứng yên). Nguyên nhân: cửa sổ fetch `top_k×6` bị khoản của điều dài chiếm chỗ, đẩy điều khác ra → giảm số điều phân biệt. Đã ROLLBACK về 984 vector.

**Chốt tổng:** cả 3 đòn bẩy lớn đều KHÔNG nâng recall multi-article đáng kể trên mẫu trung lập:
- Graph traversal (RRF / PPR / decompose): tốt nhất +1/20 (PPR+blend), marginal & fragile.
- Clause-vectors: âm tính như hiện wiring.
→ **Dense-only (~80% điều) là trần thực tế của hướng entry-point hiện tại.** Dư địa thật nếu muốn đi tiếp nằm ở: (a) retune clause (dedup trước cắt top_k), (b) câu cần 3 gold, (c) chấp nhận 80% và tối ưu generation/trích dẫn thay vì retrieval.


---

## Giai đoạn 4 — GENERATION cải thiện đo được (2026-12-08)

Baseline chất lượng trả lời (không chỉ retrieval): LLM chỉ trích 16% gold, 0/20 câu đủ, bịa slug, từ chối-rồi-bịa. Sửa 4 việc ở `app/serving/api.py`: trích dẫn bằng [số khối] (hết bịa slug), từ chối sạch, trả lời đủ nhiều điều, nhãn trung thực.

**Kết quả:** gold được trích 16%→44%, câu đủ 0→25%. Cải thiện ĐO ĐƯỢC đầu tiên. DoD đóng (nk-test 399 pass, /code-review 4 finding đã sửa). Chưa commit.

**Dư địa còn:** của 71% gold vào ngữ cảnh, LLM trích 62% → còn room ở prompt/ngữ cảnh; retrieval 71% là trần. Có thể tiếp: ví dụ few-shot trong prompt, hoặc tăng MAX_CONTEXT_ARTICLES cho câu nhiều phần.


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

## 🔜 Sau spec 004 (T020) — Thử contextual embedding bản tất định

> [!NOTE]
> Ý tưởng từ kỹ thuật *contextual retrieval*: ghép ngữ cảnh vào trước chunk rồi mới embed để chunk không "mồ côi". **Chỉ làm sau T020** — đổi cách embed giữa lúc đo eval thời điểm sẽ lẫn 2 thay đổi vào một số liệu.

**Vấn đề:** mỗi chunk = 1 Điều, nhưng văn bản embed chỉ bắt đầu bằng `Điều 19. Điều khoản chuyển tiếp…` — vector không biết Điều thuộc luật nào, chương nào. Tên luật chỉ nằm ở metadata (dùng để lọc ngày), không vào vector.

**Bản gốc (bài viết):** LLM đọc cả văn bản (prompt caching) rồi viết 1–2 câu ngữ cảnh cho từng chunk. **Không hợp dự án:** Ollama local không có prompt caching kiểu API; một bộ luật dài hàng trăm nghìn token > `num_ctx` 8192.

**Bản tất định (đề xuất):** ghép tiền tố lấy từ cấu trúc sẵn có, không cần LLM:
`Luật Bảo hiểm xã hội 41/2024/QH15 › Chương V. Bảo hiểm thất nghiệp › Điều 64. …`

- [ ] Thêm tiền tố ở bước dựng văn bản phiên bản trước khi embed (chỉ đổi text đem embed; text đưa vào prompt giữ nguyên để không tốn context)
- [ ] Dựng kho thử riêng (vd `chroma_db_v3`), **không** đè kho v2 — cần người dùng duyệt trước khi dựng
- [ ] A/B trên bộ dev thời điểm + bộ 20 câu đa-điều + bộ QA BHXH: độ phủ gold, Recall@k, MRR; giữ nguyên reranker/ngưỡng để chỉ 1 biến thay đổi
- [ ] Kiểm lại `SIMILARITY_THRESHOLD` 0,60 — tiền tố chung làm các Điều cùng luật gần nhau hơn, ngưỡng có thể phải chỉnh
- [ ] Chỉ adopt khi tăng rõ trên **cả** bộ soạn lẫn câu thật; âm tính thì ghi số vào đây như clause-vectors (3c)

**Đánh đổi:** + rẻ, không bịa được, tận dụng cấu trúc luật · − phải embed lại toàn kho (~2 nghìn chunk, chạy ở máy có GPU); tiền tố dài có thể pha loãng phần nội dung → so cả bản ngắn (chỉ số hiệu + tên Điều) và bản đủ (thêm Chương).
