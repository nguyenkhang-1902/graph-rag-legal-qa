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
