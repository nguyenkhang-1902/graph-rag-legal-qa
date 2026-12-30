# ⚖️ Graph RAG — Hỏi đáp pháp luật Lao động & Bảo hiểm xã hội

Chatbot hỏi đáp **pháp luật lao động, tiền lương, bảo hiểm xã hội** tiếng Việt. Người dùng hỏi bằng lời thường; hệ thống tìm đúng Điều luật **đang có hiệu lực tại thời điểm được hỏi**, trả lời dễ hiểu và **trích dẫn từng ý** để người đọc tự kiểm chứng. Toàn bộ chạy **cục bộ** trên một GPU 6 GB, không gửi câu hỏi ra dịch vụ bên ngoài.

> **TL;DR (EN)** — Local-first Graph RAG for Vietnamese labor & social-insurance law: `bge-m3` + ChromaDB for dense retrieval, Neo4j for cross-reference/amendment graph, cross-encoder reranking, HyDE, and `qwen2.5:7b-instruct` via Ollama. Answers cite article-level sources; every article is stored as **time-versioned snapshots** so answers follow the law in force on the relevant date. Built eval-first: 11 datasets, dual citation metrics (recall *and* precision) and documented negative results.

---

## ✨ Điểm nổi bật

| | |
|---|---|
| 🎯 **Trích dẫn đúng Điều** | Tỷ lệ Điều đúng được trích tăng **16% → ~69%**. Câu hỏi một ý trích đủ **88–93%**, từ chối đúng **100%** câu ngoài phạm vi |
| 🕰️ **Luật theo thời gian** | Mỗi Điều lưu nhiều **phiên bản có khoảng hiệu lực**; luật sửa đổi được tách thành bản vá xuống từng Điều bị sửa; truy hồi lọc theo ngày áp dụng |
| 🛡️ **Chống bịa** | Prompt chỉ dùng ngữ cảnh → hậu kiểm trích dẫn ngoài ngữ cảnh → hậu kiểm số liệu không có căn cứ → nhãn mức độ căn cứ |
| 🧮 **Tính toán tất định** | Thuế TNCN, tuổi nghỉ hưu chạy bằng hàm Python qua *tool calling*; LLM chỉ diễn giải (0/2 → 4/4 ca thử) |
| 📏 **Đánh giá trung thực** | 11 bộ eval, đo cả độ phủ lẫn độ chính xác trích dẫn, ghi lại **các hướng thất bại có số đo** (graph làm tầng truy hồi chính, BM25 hybrid, vector cấp Khoản, tách câu hỏi) |
| ✅ **Kỷ luật kỹ thuật** | Spec-driven development, TDD, **780 test**, dựng kho idempotent có cổng toàn vẹn dữ liệu |

---

## 🧩 Bài toán

Văn bản pháp luật Việt Nam **thay đổi liên tục**: một luật mới có thể sửa vài khoản của luật cũ, một nghị định mới thay nghị định cũ từ ngày 01/01. Chatbot RAG thông thường chỉ "tìm đoạn giống câu hỏi nhất", nên dễ:

- trích **bản luật cũ** đã bị sửa mà không biết;
- trả lời theo luật hôm nay cho một sự việc xảy ra **năm ngoái**;
- **bịa** số liệu hoặc viện dẫn văn bản không có trong kho.

Ràng buộc thiết kế: chạy cục bộ (câu hỏi có thể chứa mức lương, thông tin cá nhân), phần cứng khiêm tốn (GPU 6 GB VRAM, máy phát triển 16 GB RAM), và **ưu tiên kho nhỏ nhưng đúng hiệu lực** hơn kho lớn nhưng lỗi thời.

---

## 🏗️ Kiến trúc

```mermaid
flowchart LR
    Q[Câu hỏi + lịch sử hội thoại] --> C[Viết lại câu hỏi nối tiếp]
    C --> D[Xác định ngày áp dụng]
    D --> T[Bắc cầu thuật ngữ đời thường → pháp lý<br/>+ HyDE tùy chọn]
    T --> V[Dense search bge-m3<br/>ChromaDB, lọc theo ngày]
    V --> G[Mở rộng đồ thị Neo4j<br/>REFERENCES ≤ 2 bước]
    G --> R[Rerank cross-encoder<br/>bge-reranker-v2-m3]
    R --> L[Sinh câu trả lời<br/>qwen2.5:7b-instruct]
    L --> P[Hậu xử lý: trích dẫn, hậu kiểm số liệu,<br/>cảnh báo hiệu lực, nhãn căn cứ]
    P --> A[Câu trả lời + trích dẫn]
    D -. thuế TNCN / tuổi hưu .-> K[Bộ tính tất định] --> L
```

| Vai trò | Thành phần |
|---|---|
| Embedding | `BAAI/bge-m3` (1.024 chiều) |
| Vector DB | ChromaDB, cosine, mỗi **phiên bản Điều** là một vector có metadata `tu`/`den` |
| Knowledge graph | Neo4j: Văn bản → Chương → Điều → Khoản; cạnh `REFERENCES`, `DEFINES`/`USES_TERM`, `SUPERSEDES`, quan hệ sửa đổi giữa phiên bản |
| Reranker | `BAAI/bge-reranker-v2-m3` (cross-encoder, CPU) |
| LLM | `qwen2.5:7b-instruct` qua Ollama (ctx 8.192, temperature 0,2) |
| Serving | FastAPI `POST /chat` (Bearer token, *fail-closed* khi chưa cấu hình) |
| Crawler | Playwright (vbpl.vn render bằng JavaScript) |

---

## 🕰️ Phiên bản điều luật theo thời gian (spec 004)

Phần kỹ thuật mới nhất, nằm trên nhánh `004-temporal-versioning`.

1. **Danh mục nguồn** (`data/corpus_manifest.json`) khai báo từng văn bản: ngày hiệu lực, văn bản thay thế, Điều nào là Điều sửa đổi và sửa văn bản nào.
2. **Tách luật sửa đổi thành bản vá** (`app/temporal/amendments.py`): câu lệnh kiểu *"Sửa đổi, bổ sung khoản 2 Điều 52…"* được tách xuống đúng Điều/khoản/điểm bị sửa, kể cả ngày hiệu lực riêng từng khoản. Mỗi câu lệnh **hoặc thành bản vá, hoặc vào danh sách chưa tách được** — không bỏ sót lặng lẽ.
3. **Ghép phiên bản**: mỗi Điều có chuỗi phiên bản nửa mở `[tu, den)`. Bộ kiểm toàn vẹn (`app/temporal/validate.py`) **dừng cứng** khi có khoảng rỗng, chồng lấn, hở hoặc vượt khoảng hiệu lực của văn bản.
4. **Truy hồi theo ngày**: LLM xác định ngày áp dụng từ câu hỏi (mặc định hôm nay); ChromaDB lọc `tu ≤ ngày < den` ngay trong truy vấn.
5. **Cảnh báo sinh bằng code, không để LLM tự viết**: cảnh báo chuyển tiếp khi luật vừa đổi trong 24 tháng; khối *⚠️ Lưu ý* cho luật đã ban hành nhưng chưa có hiệu lực. Câu hỏi về ngày tương lai vẫn được trả lời theo luật hiện hành.
6. **Dựng kho blue/green**: kho v2 (Chroma + Neo4j riêng) dựng song song, kho đang phục vụ không bị đụng tới cho tới khi chuyển.

Kết quả chạy thử dựng: **41 văn bản → 2.034 phiên bản Điều, 0 lỗi toàn vẹn**; mốc phiên bản khớp **100%** với danh mục thay đổi do người duyệt độc lập.

**Chống chấm điểm cao giả:** đáp án chuẩn lấy từ một *danh mục thay đổi pháp lý* soạn từ nguyên văn vbpl.vn và được người duyệt, **không** lấy từ đầu ra của bộ dựng kho. Câu hỏi eval được soạn mù, có thêm câu hỏi thật, và tập test được đóng băng trước khi tinh chỉnh.

---

## 📊 Kết quả thực nghiệm

Tóm tắt 19 thí nghiệm. Đầy đủ trong [báo cáo lịch sử phát triển](docs/tong-ket/bao-cao-lich-su-phat-trien.md).

| Thí nghiệm | Kết quả | Quyết định |
|---|---|---|
| Trích dẫn theo số khối `[N]` | Điều đúng được trích 16% → 44% | ✅ Áp dụng |
| Reranker | 44% → 53% | ✅ Áp dụng |
| HyDE | 53% → 67% | ✅ Bật theo cờ |
| Từ điển thuật ngữ + mở rộng kho | → 69% | ✅ Áp dụng |
| Thu gọn trích dẫn dồn | Độ chính xác trích dẫn 37% → 48% | ✅ Áp dụng |
| Viết lại câu hỏi nối tiếp | 2/10 → 5/10 hội thoại | ✅ Áp dụng |
| Mô hình 14B | 58%, chậm 3,4× | ❌ Chỉ làm mốc trần |
| Đồ thị làm tầng truy hồi chính | +1/20 câu trên bộ trung lập | ❌ Loại |
| Hybrid BM25 + RRF | Thấp hơn chỉ dùng vector | ❌ Loại |
| Vector cấp Khoản | 71% → 64% | ❌ Hoàn tác |
| Tách câu hỏi nhiều ý | 16/35 < 19/36 | ❌ Không bật |

**Ba bài học chính**

1. **Mẫu nhỏ đánh lừa.** Ba lần một cải thiện lớn trên mẫu dưới 35 câu biến mất khi mở rộng mẫu (ví dụ đồ thị: +15 điểm trên 7 câu, chỉ còn +1/20 câu trên bộ trung lập).
2. **Nút thắt nằm ở khâu sinh, không ở truy hồi.** Tỷ lệ trích đúng ≈ *trần truy hồi* × *khả năng tận dụng ngữ cảnh của LLM*. Vì vậy cải tiến chỉ chạm vào truy hồi thì không tăng kết quả cuối.
3. **Luôn đo kèm độ chính xác trích dẫn.** Nếu chỉ đo độ phủ, "nhồi" trích dẫn tràn lan cũng được tính là cải thiện giả.

> ⚠️ **Giới hạn:** bộ eval đa Điều (20 câu) và hội thoại nối tiếp (10 hội thoại) còn nhỏ, mỗi câu tương đương 5–10 điểm %. Một phần đáp án mẫu chưa được chuyên gia pháp lý thẩm định. Chỉ số đo việc trích đúng Điều, chưa đo trực tiếp nội dung diễn giải.

---

## ▶️ Chạy thử

**Cần có:** Python 3.11, Docker, [Ollama](https://ollama.com) đã pull `qwen2.5:7b-instruct`, GPU ≥ 6 GB nếu muốn embed nhanh (chạy CPU vẫn được nhưng chậm).

```bash
pip install -r requirements/base.txt
playwright install chromium            # chỉ cần khi crawl lại vbpl.vn
cp .env.example .env                    # BẮT BUỘC đặt NEO4J_PASSWORD (compose từ chối chạy nếu trống), RAG_API_TOKEN
cp .env.v2.example .env.v2              # kho v2: Neo4j cổng 7688, ./chroma_db_v2, TEMPORAL_ENABLED=true
docker compose --profile v2 up -d neo4j-v2

set -a; source .env.v2; set +a          # mọi lệnh dưới đây chạy trên kho v2
python -m scripts.build_corpus          # dựng kho từ file nguyên văn đã có (idempotent, tự kiểm Chroma == số phiên bản)
python -m scripts.build_corpus --refresh  # crawl lại từ vbpl.vn trước khi dựng

uvicorn app.serving.api:app --port 8000
```

`build_corpus` **xoá sạch** kho mà biến môi trường đang trỏ tới rồi dựng lại, nên nó **từ chối chạy** nếu chưa nạp `.env.v2` (`TEMPORAL_ENABLED=true`): lỡ chạy với `.env` mặc định sẽ xoá mất kho v1 đang phục vụ. Bộ kiểm toàn vẹn phiên bản chạy **trước** bước xoá, nên dựng lỗi thì kho cũ vẫn nguyên. Quay lại kho v1 chỉ cần chạy server với `.env` (`TEMPORAL_ENABLED=false`): bỏ lọc theo ngày và ghi chú phiên bản, phục vụ như trước spec 004.

Gọi API:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Authorization: Bearer $RAG_API_TOKEN" -H "Content-Type: application/json" \
  -d '{"question": "Đóng BHXH 16 năm thì có được hưởng lương hưu hằng tháng không?", "history": []}'
```

Giao diện web đang ở dạng khung thử nghiệm, chưa hoàn thiện: xem [`web/README.md`](web/README.md).

Kiểm thử và công cụ kiểm dữ liệu theo thời gian:

```bash
python -m pytest -q                         # 780 test
python -m scripts.dry_run_versions          # dựng phiên bản offline, không ghi kho
python -m scripts.check_change_catalog data/eval/temporal_change_catalog.json
```

> 💻 Máy 16 GB RAM: đặt `RERANK_ENABLED=false` để tiết kiệm ~2,5 GB, hoặc dùng `qwen2.5:3b-instruct` với `OLLAMA_NUM_CTX=4096`. Các cờ khác (`HYDE_ENABLED`, `CALC_TOOLS_ENABLED`, `EMBED_MAX_BATCH_CHARS`…) có trong `.env.example`.

---

## 📁 Cấu trúc

```
app/
  extraction/   parse văn bản vbpl, trích dẫn chiếu, thuật ngữ
  graph_store/  Neo4j client + upsert
  retrieval/    embed, entry point, mở rộng đồ thị, rerank, từ điển thuật ngữ
  temporal/     manifest, tách bản vá, phiên bản, kiểm toàn vẹn, ngày áp dụng, lưu ý
  serving/      FastAPI /chat, grounding, bộ tính, nhãn căn cứ
scripts/        crawl, dựng kho, eval, công cụ kiểm danh mục
data/eval/      bộ đánh giá + danh mục thay đổi pháp lý đã duyệt
specs/          spec → plan → tasks cho từng tính năng (spec-driven)
web/            khung giao diện Next.js (đang phát triển)
docs/           báo cáo tổng kết, giao thức đánh giá, sơ đồ
```

## 📚 Tài liệu

- [Báo cáo lịch sử phát triển & kết quả thực nghiệm](docs/tong-ket/bao-cao-lich-su-phat-trien.md) (có bản `.docx` / `.tex` kiểu bài báo)
- [Spec 004 — phiên bản điều luật theo thời gian](specs/004-temporal-versioning/spec.md)
- [Kiểm số không có căn cứ: đo và cách chặn](docs/kiem-so-khong-can-cu.md)
- [Giao thức đánh giá](docs/eval-protocol.md) · [Câu hỏi không dấu](docs/cau-hoi-khong-dau.md) · [Thuật ngữ RAG cho người mới](docs/tong-ket/thuat-ngu-rag-cho-nguoi-moi.md) · [Lộ trình](ROADMAP.md)

## 🚧 Trạng thái

- ✅ Pipeline Graph RAG, guardrail, bộ tính, hội thoại nhiều lượt, API `/chat`
- ✅ Spec 004: code xong và qua review, đang dựng kho v2
- 🔜 Soạn và đóng băng tập test theo thời gian, đo eval, chuyển kho phục vụ sang v2
- 🔜 Giao diện web: đã có khung Next.js + proxy giữ token phía server, chưa hoàn thiện
- 🔜 Thử LLM chuyên cho RAG tiếng Việt ở khâu sinh để nâng trần tận dụng ngữ cảnh

---

> ⚠️ Công cụ tham khảo, **không thay thế tư vấn pháp lý chính thức**. Luôn đối chiếu với văn bản gốc tại [vbpl.vn](https://vbpl.vn).

**Tác giả:** [nguyenkhang-1902](https://github.com/nguyenkhang-1902) · Giấy phép [MIT](LICENSE)
