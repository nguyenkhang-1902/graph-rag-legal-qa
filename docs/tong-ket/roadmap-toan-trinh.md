# 🗺️ Roadmap toàn trình — graph-rag-legal-qa

> Hồi tưởng **cả chặng đã đi → hướng tới**, thật cụ thể từng giai đoạn: *thời gian · mục tiêu · việc làm · quyết định & vì sao · số liệu · kết quả*.
> Phạm vi: **03/08/2026 → nay** · 295 commit · 4 feature (001→004).
> Đi kèm: [`bao-cao-lich-su-phat-trien.md`](bao-cao-lich-su-phat-trien.md) (báo cáo khoa học), [`../../ROADMAP.md`](../../ROADMAP.md) (roadmap nhìn tới trước), các `specs/00N/research.md`.

---

## 🎯 Tầm nhìn & nguyên tắc xuyên suốt

**Tầm nhìn:** trợ lý luật **lao động – BHXH – tiền lương** cho người lao động phổ thông — hỏi bằng ngôn ngữ đời thường, trả lời **đúng luật đang hiệu lực**, luôn kèm **trích dẫn Điều/Khoản**, **thà từ chối còn hơn bịa**. Chạy **hoàn toàn cục bộ** (không gửi dữ liệu cá nhân ra ngoài).

**4 nguyên tắc (bất biến qua mọi giai đoạn):**
1. 🕰️ **Temporal-first** — chỉ trả lời theo luật hiện hành, phân biệt luật cũ/mới.
2. 🛡️ **Chống bịa nhiều lớp** — prompt guardrail + reranker + hậu xử lý chặn trích dẫn ngoài ngữ cảnh.
3. 📏 **Đo được** — mọi thay đổi phải qua eval có kiểm soát nhiễu, không "cảm tính".
4. ✅ **Validate trước khi scale** — chứng minh giá trị kiến trúc trước khi mở rộng dữ liệu.

**Ràng buộc phần cứng (định hình mọi quyết định):** GPU 6GB VRAM + 32GB RAM (máy đo) / 16GB RAM (máy phát triển). Model 14B không vừa VRAM → cố định ở **qwen2.5:7b**.

---

## 🧱 Kiến trúc hiện tại (một luồng câu hỏi)

`condense (gộp hội thoại) → bắc cầu thuật ngữ (39 cặp) → HyDE (tùy chọn) → truy hồi dày bge-m3/ChromaDB cosine 0.60, 15 ứng viên → duyệt đồ thị Neo4j REFERENCES ≤2 bước (bổ trợ) → reranker bge-reranker-v2-m3 (CPU, giữ 10) → bộ tính tất định (thuế/tuổi hưu) → sinh qwen2.5:7b (ctx 8192, temp 0.2, trích [N]) → hậu xử lý (đổi [N]→Điều, chống bịa, cảnh báo hiệu lực, nhãn căn cứ)`

| Thành phần | Công nghệ |
|---|---|
| Nhúng | `BAAI/bge-m3` (1024 chiều), ChromaDB cosine |
| Đồ thị | Neo4j: Văn bản→Chương→Điều→Khoản; cạnh `REFERENCES`/`SUPERSEDES` |
| Xếp hạng lại | `bge-reranker-v2-m3` (cross-encoder, CPU) |
| Sinh | `qwen2.5:7b-instruct` qua Ollama |
| Phục vụ | FastAPI `/chat` (Bearer token) + Next.js 15 |
| Kho | 24 văn bản · 1.148 Điều (BHXH 2024, BLLĐ 2019, Việc làm 2025, Công đoàn 2024, Thuế TNCN 2025 + nghị định/thông tư) |

---

## 🕰️ Dòng thời gian chi tiết

### 🧪 GĐ1 — Dựng engine trên kho đa lĩnh vực (03–10/08)
- **🎯 Mục tiêu:** dựng engine Graph RAG trên kho Zalo (61.068 văn bản), kiểm giả thuyết "duyệt đồ thị vượt Hybrid+Reranker nhờ multi-hop".
- **🔧 Việc làm:** quy trình spec-driven + TDD; ingest theo lô có checkpoint nguyên tử (60.679 Điều, 3.203 văn bản, 37.875 cạnh); truy hồi vector→duyệt N bước chống vòng→cắt 10 Điều; trích quan hệ thuật ngữ (luật/regex) + sửa đổi (LLM).
- **📊 Số liệu (793 câu, Recall@4):** dense 82.1% · Hybrid+Reranker **87.6%** (MRR 0.751) · Graph 69.5–81.8%. Đồ thị chỉ **+3.1đ** trên 32 câu đa bước.
- **💡 Quyết định:** Hybrid+Reranker là baseline mạnh; đồ thị đóng góp ít. Tối ưu hạ tầng: embed GPU nhanh 7.3–8.5×; giải phóng model nhúng trước rerank → 28s↓5s/câu.

### 🔀 Pivot — Chuyển sang miền BHXH–Lao động (20–25/08)
- **💡 Lý do:** kho Zalo lỗi thời (dừng 2021, thiếu Luật BHXH 2024 hiệu lực 01/7/2025); nhiễu đa lĩnh vực; thiếu thông tin hiệu lực.
- **💡 Quyết định:** **giữ engine, xây lại tầng dữ liệu + eval**. Gỡ bỏ hoàn toàn kho Zalo. Nguyên tắc: *dữ liệu nhỏ + đúng > lớn + lỗi thời*.

### 🏗️ GĐ2 — Nền dữ liệu có yếu tố thời gian (21–28/08)
- **🔧 Việc làm:** crawler Playwright cho vbpl.vn (trang cần JS); siêu dữ liệu hiệu lực (ngày hiệu lực/hết hiệu lực/trạng thái) + quan hệ `SUPERSEDES`; dựng kho một lệnh (xóa→nạp→nhúng→dẫn chiếu→đối soát, lũy đẳng); chuẩn hóa dẫn chiếu chéo (bảng bí danh văn bản).
- **📊 Số liệu:** kho 11→18 văn bản (984 Điều, 3.194 Khoản); cạnh NĐ→Luật **1→171**; recall@10 = **100%** (30 câu); QA 110 câu **86.4%** (Đúng/Sai 96.8% · trắc nghiệm 82.8% · tự luận 74.3% · ngoài phạm vi 100%).

### ⚖️ GĐ3 — Hiệu lực văn bản & sản phẩm hóa (26/08–02/12)
- **🔧 Việc làm:** công cụ phát hiện độ mới (3/19 hết hiệu lực toàn bộ + 5 một phần) → thay Luật Việc làm 2013→74/2025, NĐ 75/2024→162/2026, gỡ TT 20/2023; **temporal resolver cấp văn bản** (cảnh báo chưa/đã hết hiệu lực, gợi ý thay thế); Bearer auth fail-closed; hậu kiểm số liệu + nhãn căn cứ 3 mức.
- **💡 Quyết định:** hạ ngưỡng tương đồng 0.65→0.60 (ngưỡng cũ loại mất 2 điều điểm 0.62–0.64) → QA 82.7%→83.6%. Chính sách EXPIRED (thay/gỡ) vs PARTIAL (giữ).

### 🕸️ GĐ4 — Kiểm chứng lại vai trò đồ thị (07–08/12) · spec 002
- **🎯 Câu hỏi:** đồ thị có cải thiện truy hồi đa-điều trên **dữ liệu trung lập** không?
- **🔧 Việc làm:** bộ câu do bên không thấy cấu trúc hệ thống soạn; so 4 hướng (dense, RRF, PPR+trộn điểm, tách câu+hai chiều).
- **📊 Số liệu:** 31 câu single dense **96.8%** (0 câu graph cứu); 20 câu đa-điều dense 13/20 → PPR 14/20 (**chỉ +1/20**); graph "mạnh tay" **giảm** còn 3/7.
- **💡 Quyết định (LẬT lại kết luận cũ):** **nghịch lý mật độ cạnh** — luật liên kết càng chặt, 2-hop chạm 7–19% toàn kho → loãng ngữ cảnh. → **dense là xương sống**; đồ thị chỉ để giải thích dẫn chiếu + xử lý hiệu lực.

### ✍️ GĐ5 — Tối ưu khâu sinh câu trả lời (08–11/12)
- **🎯 Phát hiện nút thắt:** 71% gold vào ngữ cảnh nhưng chỉ **16%** được trích, **0/20** trích đủ → nút thắt ở **sinh**, không phải truy hồi.
- **📊 Số liệu (gold-được-trích theo thứ tự cải tiến):** 16% → **44%** (trích theo `[N]` + từ chối sạch) → **53%** (reranker) → **67%** (HyDE) → **69%** (từ điển thuật ngữ + kho 24 văn bản); độ chính xác trích **48%** (thu gọn trích dồn).
- **💡 Mô hình hai trần:** `gold-được-trích ≈ khả-năng-truy-hồi × tận-dụng-ngữ-cảnh`. 7B: 0.84×0.63≈53% · 14B: 0.80×0.74≈59%. → kỹ thuật chỉ chạm truy hồi không cải thiện kết quả cuối.
- **➕ Thêm:** bộ tính tất định thuế/tuổi hưu (câu tính toán 0/2→**4/4**); viết lại câu nối tiếp (trích đủ 2/10→5/10).

### 💬 GĐ6 — Hội thoại dài, từ chối, tách câu (12–14/12) · spec 003
- **📊 Hội thoại dài:** 69 thoại/428 lượt, trích đủ chung **51%**; yếu nhất *giải thích lại* (35%) & *nhiều ý* (44%); vị trí lượt không ảnh hưởng đáng kể.
- **🔧 Từ chối thừa:** hậu xử lý loại câu "chưa tìm thấy" khi đã có trích dẫn → **45→0** câu (trích đủ 39→44/95).
- **⚖️ Giám khảo tự động:** thiết kế lời nhắc (không gợi đáp án, bắt trích bằng chứng trước) nâng cùng model 13→**19/23** (83%); cặp gemma3:4b + Vi-Qwen2 đồng thuận **89%**.
- **💡 Tách câu nhiều ý:** router 87.2% nhưng **cả 2 biến thể không vượt gốc** (trích đủ 19/36) → **tắt** (khớp mô hình hai trần).

### 🗓️ 004 — Temporal versioning (14–24/12) · *mới nhất*
- **🎯 Mục tiêu:** nâng từ *cảnh báo hiệu lực cấp văn bản* (GĐ3) lên **lọc phiên bản điều luật theo đúng ngày sự việc** — lưu hiệu lực từ–đến cấp Điều, không xóa bản cũ; bộ phân giải ngày (T015) suy `ngay_ap_dung` từ câu hỏi.
- **🔧 Các bước:** vá catalog thay đổi độc lập → siết bộ phân giải ngày (hướng A prompt + B guard tất định) → vá regression (đập chuột).
- **📊 Số liệu (SC-001 trích sai thời điểm, dev/test):** gốc 16.2%/6.9% → vá catalog 9.4%/1.38% → resolver A+B **4.31%/2.25%**. **SC-001 theo dấu hiệu** (số câu có nội dung trả lời theo luật sai thời điểm): **dev 0% (0/55) · test 1% (2/200)**. SC-004 trích đủ gold 69.2%/60.4% (= trần 7B).
- **💡 Bài học riêng:** nửa "regression" trên test là **nhiễu sinh văn bản 7B** (cùng `as_of`, khác citation), không phải code; verify bằng **resolver probe tất định** thay vì full eval 4h. Chi tiết: [`../../specs/004-temporal-versioning/tong-ket-004.md`](../../specs/004-temporal-versioning/tong-ket-004.md).

---

## 📈 Tiến hóa qua các trục

**Dữ liệu (corpus):**

| Mốc | Kho | Ghi chú |
|---|---|---|
| GĐ1 | 61.068 văn bản (Zalo) | đa lĩnh vực, lỗi thời 2021 |
| Pivot | → gỡ bỏ | "nhỏ + đúng > lớn + lỗi thời" |
| GĐ2 | 11 → **18** văn bản | BHXH hiện hành, có hiệu lực |
| GĐ5 | → **24** văn bản | thêm lao động–tiền lương |
| 004 | kho v2 (tu/den cấp Điều) | lưu phiên bản điều luật |

**Số liệu chính qua các giai đoạn:**

| Trục | Điểm đầu | Điểm hiện tại |
|---|---|---|
| Retrieval recall | Recall@4 87.6% (Zalo) | recall@10 100% (BHXH 30 câu) |
| Gold-được-trích (đa-điều) | **16%** | **69%** |
| QA kiểu ALQAC (110 câu) | — | **86.4%** |
| Trích đủ hội thoại dài | — | 51% |
| SC-001 trích sai thời điểm (test) | 6.9% | **2.25%** (theo dấu hiệu 1%) |

---

## ❌ Các hướng đã thử & LOẠI (giá trị âm tính có số đo)

| Hướng | Kết quả | Quyết định |
|---|---|---|
| Ngưỡng tương đồng 0.65 | 69.5% vs 81.8% (793 câu) | Bỏ ngưỡng cao |
| Hybrid BM25 + RRF | Thấp hơn chỉ-vector ở cả 2 kho | Loại |
| Đồ thị làm tầng truy hồi chính | +1/20 câu (trung lập) | Loại |
| Vector cấp Khoản | 71%→64% | Hoàn tác |
| Nới ngữ cảnh 14 khối | Độ chính xác trích 24% (nhồi) | Loại |
| Model 14B | 58%, chậm 3.4× (không vừa VRAM) | Chỉ làm mốc trần |
| Tách câu hỏi nhiều ý | 16/35 < 19/36 | Không bật |
| NLI phát hiện từ chối mâu thuẫn | ≈50% | Không bật |

---

## 🧠 Bài học phương pháp (xương sống của dự án)

1. 📉 **Mẫu nhỏ <35 câu → kết luận sai** — xảy ra ≥3 lần (ngưỡng 0.65, đồ thị GĐ2, PPR GĐ4). Không quyết định kiến trúc trên bộ <20 câu; luôn so với mức nhiễu (~5đ).
2. 🎯 **Đo kết quả cuối, không chỉ đo truy hồi** — GĐ1–4 tối ưu recall trong khi nút thắt ở sinh; chỉ khi đo gold-được-trích mới lộ ra.
3. 🔍 **Luôn đo kèm độ chính xác trích dẫn** — nhiều "cải thiện" chỉ là nhồi trích dẫn; precision chặn cải thiện giả.
4. 🧮 **Tính toán tất định thay vì để LLM tính** — 7B đọc đúng luật nhưng sai phép tính nhiều bước.
5. ✍️ **Thiết kế lời nhắc > số lượng model** — cùng model, đổi prompt nâng 13→19/23 câu.
6. 🎲 **Tách nhiễu sinh-văn-bản khỏi lỗi code tất định** (004) — cùng `as_of` mà khác citation ⇒ nhiễu, không phải code.

---

## 🔭 Hướng tới (nối [`ROADMAP.md`](../../ROADMAP.md))

| Ưu tiên | Việc | Vì sao |
|---|---|---|
| 🥇 | **Vi-Qwen2-7B-RAG** thay qwen2.5 ở khâu sinh | nâng thừa số "tận dụng ngữ cảnh" — trần thật của gold-được-trích |
| 🥈 | Giữ ngữ cảnh pháp lý khi viết lại câu hỏi | khắc phục mất "diện đối tượng" (33 lượt truy hồi trượt) |
| 🥈 | Chia khối luật sửa đổi theo từng Điều | luật "Điều 1 sửa nhiều điều" hiện trích đúng chỉ 4% |
| 🥉 | Mở eval lên 200–500 câu + nhãn giám khảo ≥50 câu có người duyệt | chỉ số đạt mức công bố |
| 🥉 | Tự động hóa phát hiện văn bản mới | hiện bán thủ công |
| ⏳ | Cân nhắc LLM API (Claude/GPT) khi cần chất lượng cao | vượt trần 7B trên phần cứng hạn chế |

---

## 📅 Bảng mốc tóm tắt (một nhìn)

| Giai đoạn | Thời gian | Dấu ấn |
|---|---|---|
| GĐ1 Engine Zalo | 03–10/08 | Hybrid+Reranker 87.6%; đồ thị thắng ít |
| Pivot BHXH | 20–25/08 | nhỏ+đúng > lớn+lỗi thời |
| GĐ2 Nền temporal | 21–28/08 | 18 văn bản, recall 100%, QA 86.4% |
| GĐ3 Hiệu lực + sản phẩm | 26/08–02/12 | thay luật hết hiệu lực, resolver cảnh báo |
| GĐ4 Kiểm chứng đồ thị | 07–08/12 | đồ thị KHÔNG nâng recall (lật kết luận cũ) |
| GĐ5 Tối ưu sinh | 08–11/12 | gold-cited 16%→69%; mô hình hai trần |
| GĐ6 Hội thoại + tách câu | 12–14/12 | trích đủ 51%; tách câu không vượt gốc |
| **004 Temporal versioning** | **14–24/12** | SC-001 theo dấu hiệu dev 0%/test 1% |
