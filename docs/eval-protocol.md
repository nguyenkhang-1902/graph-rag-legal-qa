# Eval Protocol — Graph RAG Legal QA

> Quy trình đánh giá chuẩn cho hệ hỏi–đáp luật lao động/BHXH.
> Mục tiêu: đo **trung thực, tái lập được, chống thiên vị (bias)** — không để con số bị thổi phồng.
> "Khi cần thì lôi ra": đọc mục [§5 Protocol 3 tier](#5-protocol-3-tier) để biết chạy gì; các mục còn lại giải thích *tại sao*.

---

## 0. Nguyên tắc nền

1. **Reference-based trước, judge sau.** Với QA pháp luật, đáp án có *đúng/sai* kiểm được (trích đúng Điều/Khoản không). Luôn ưu tiên metric đối chiếu chuẩn; LLM-as-judge chỉ là *proxy*, không phải nguồn sự thật.
2. **Không bao giờ coi một con số là "done"** nếu chưa qua ít nhất Tier 1 + anchor người (Tier 3 nhỏ). Xem [Definition of Done](#9-checklist-chạy-eval).
3. **Tách bạch 2 tầng eval** — lẫn lộn là lỗi phổ biến nhất (xem §1).

---

## 1. Hai tầng eval — ĐỪNG LẪN

| Tầng | Đo cái gì | Có judge? | Dính bias LLM-judge? |
|---|---|---|---|
| **Retrieval** | Lấy đúng Điều luật liên quan vào top-k không | ❌ Deterministic | **KHÔNG** — miễn nhiễm |
| **Generation** | Câu trả lời cuối: đúng, có dẫn chứng, rõ, đủ | ✅ (hoặc đối chiếu gold) | **CÓ** nếu dùng LLM-as-judge |

> Hệ quả thực tế: mọi "bias của judge" (position, length, self-preference…) **chỉ ảnh hưởng tầng Generation**. Recall@k, MRR ở tầng Retrieval là số *sạch*, không phải nghi ngờ.

---

## 2. Tầng Retrieval (deterministic)

**Metric:** `recall@k`, `MRR`, `hit@k`, tách theo loại câu hỏi (`term_definition`, `multi_hop`, fact-lookup).

**Gold set:** `data/eval/bhxh_eval_set.json`, `data/eval/bhxh_graph_set.json` (term-definition + multi-hop) — mỗi câu `{question, gold_article_ids, loai}`. Gold `article_id` **phải verify tồn tại trong Neo4j** (khớp scheme ingest), nếu không phép đo vô nghĩa.

**Lệnh:** `scripts/eval_bhxh_retrieval.py` (ablation graph ON/OFF). Luôn `PYTHONUTF8=1`; `CUDA_VISIBLE_DEVICES=""` nếu muốn để GPU rảnh.

**Cạm bẫy đã gặp:** metric "≥1 gold trong top-k" **bão hòa** khi dense đã mạnh (recall ~97%). Để thấy giá trị graph/rerank, cần (a) gold set multi-hop nơi dense dễ miss, (b) thêm metric phân giải cao hơn (MRR, recall@1, all-gold-found).

---

## 3. Tầng Generation — các bias của LLM-as-judge

Các bias đã được paper hóa; **tên tiếng Anh để tra cứu**:

| Bias | Biểu hiện | Ghi chú |
|---|---|---|
| **Position bias** | Đảo thứ tự 2 câu → đổi người thắng; thường ưu tiên câu đầu | Chống bằng swap 2 chiều |
| **Self-preference / self-enhancement** | Ưu tiên câu do *chính model đó* sinh | **Chí mạng** nếu generator = judge |
| **Verbosity / length bias** | Câu dài hơn được điểm cao hơn | Rubric trần không chữa hết |
| **Style / authority bias** | Văn học thuật, nhiều thuật ngữ > câu ngắn dễ hiểu | Cùng họ verbosity |
| **Leniency / score compression** | Điểm dồn về 7–9, mất phân giải, phóng đại | Dùng thang ngắn 1–5 có neo |

---

## 4. Luật sắt (bắt buộc)

1. **Generator ≠ Judge.** `qwen2.5:7b` đang sinh câu trả lời → **tuyệt đối không** để nó tự chấm (self-preference tối đa + judge yếu). Judge phải là model khác họ, hoặc API mạnh hơn.
2. **Luôn swap 2 chiều** khi so sánh cặp; chỉ giữ verdict nhất quán cả hai chiều, cái nào lật khi đảo → đánh dấu `tie/unreliable`, loại khỏi thống kê thắng–thua.
3. **Rubric 1–5 có mô tả neo**, không dùng thang 1–10 trần (leniency sẽ quay lại).
4. **Mọi điểm judge phải calibrate với anchor người** trước khi tin. Không có anchor → chỉ được coi là "tín hiệu thô".
5. **Kiểm tra độ dài** — log token-count mỗi câu; nếu điểm tương quan mạnh với độ dài (Spearman cao) ⇒ nghi length bias, chuẩn hóa hoặc thêm tiêu chí Conciseness.

---

## 5. Protocol 3 tier

Chạy từ rẻ → đắt. **Không nhảy cóc lên jury khi chưa có Tier 1 + anchor.**

### Tier 1 — Rẻ, deterministic, 0 judge *(luôn chạy)*
- `recall@k`, `MRR` (retrieval).
- **Faithfulness / grounding**: mọi câu khẳng định trong answer có truy về Điều đã retrieve không? (check nhị phân từng claim — ít bias hơn preference).
- **Citation correctness**: số hiệu Điều/Khoản trích có đúng không.
- → Đủ ~80% giá trị đánh giá, không tốn judge.

### Tier 2 — Judge làm proxy *(khi cần so model/so config)*
- Rubric 1–5 có neo (xem §6).
- **Swap 2 chiều** bắt buộc.
- **Panel of LLM judges (PoLL)**: 2–3 model *khác họ* (vd `qwen` + `llama3` + `mistral`), lấy trung vị/đa số — *rẻ hơn VÀ ít bias hơn* 1 model to. Loại generator ra khỏi panel.

### Tier 3 — Anchor người *(bắt buộc để chốt)*
- Gán nhãn tay **20–50 câu** (người hiểu luật).
- Đo **agreement judge↔human**: Cohen's κ (hạng mục rời rạc) / Spearman ρ (điểm).
- Chỉ tin judge ở vùng agreement cao (κ ≥ 0.6). Vùng κ thấp → chấm tay.

> **Khuyến nghị khởi động:** Tier 1 + Tier 3 nhỏ. Lên Tier 2 (jury) chỉ khi cần so sánh model hoặc agreement kém.

---

## 6. Rubric chuẩn (1–5, có neo)

Chấm **từng tiêu chí riêng biệt**, không gộp thành 1 điểm tổng mờ.

| Tiêu chí | 1 | 3 | 5 |
|---|---|---|---|
| **Legal accuracy** | Sai luật / bịa Điều | Đúng ý chính, lệch chi tiết | Chính xác, đúng Điều/Khoản hiện hành |
| **Grounding / citation** | Không dẫn, hoặc dẫn sai | Dẫn đúng một phần | Mọi khẳng định truy được về Điều đã retrieve |
| **Relevance** | Lạc đề | Trả lời một phần câu hỏi | Trúng trọng tâm câu hỏi |
| **Completeness** | Thiếu ý cốt lõi | Đủ ý chính, thiếu ngoại lệ | Đủ cả điều kiện/ngoại lệ liên quan |
| **Clarity & Conciseness** | Rối / lan man | Hiểu được nhưng dài | Rõ, gọn, không độn chữ |

> Tiêu chí **Conciseness** cố ý nằm chung với Clarity để "dài hơn" **không** tự được điểm cao — phản đòn length/verbosity bias.

**Prompt judge (khung):** đưa *rubric + câu hỏi + Điều luật ground-truth + answer*; yêu cầu (a) giải thích ngắn từng tiêu chí trước (CoT kiểu G-Eval), (b) rồi mới cho điểm 1–5, (c) **bỏ qua độ dài và văn phong học thuật** khi chấm.

---

## 7. Quy trình judge chi tiết

- **Swap 2 chiều:** chạy cặp (A,B) và (B,A); verdict hợp lệ chỉ khi nhất quán. Tỷ lệ lật = *position-bias rate* (báo cáo kèm).
- **Panel:** mỗi judge chấm độc lập cùng rubric; tổng hợp bằng **trung vị** (điểm) hoặc **đa số** (thắng–thua). Ghi cả độ phân tán giữa judge (bất đồng cao = câu khó, cần người).
- **Anchor người:** lấy mẫu phủ đủ `loai`; 1 người chấm mù (không biết câu nào của model nào). Agreement thấp ⇒ không công bố điểm judge như sự thật.

---

## 8. Ngưỡng & công thức

| Đại lượng | Ý nghĩa | Ngưỡng tham khảo |
|---|---|---|
| Position-bias rate | % cặp lật khi swap | > 20% ⇒ judge không tin được cho preference |
| Cohen's κ (judge↔human) | Đồng thuận hạng mục | ≥ 0.6 khá; < 0.4 bỏ |
| Spearman ρ (điểm↔length) | Nghi length bias | > 0.5 ⇒ điều tra/chuẩn hóa |
| Inter-judge agreement | Panel có đồng thuận | thấp ⇒ câu khó → người chấm |

---

## 9. Checklist chạy eval (Definition of Done)

- [ ] Gold `article_id` verify tồn tại trong Neo4j.
- [ ] Tier 1 chạy thật: recall@k + faithfulness, tách theo `loai`.
- [ ] Nếu dùng judge: generator **không** nằm trong judge/panel.
- [ ] Nếu dùng judge: đã swap 2 chiều + báo position-bias rate.
- [ ] Có ≥ 20 câu anchor người và số κ/ρ kèm theo.
- [ ] Báo cáo **trung thực** kể cả khi kết quả = +0 / không cải thiện.

---

## 10. Ràng buộc phần cứng

| Máy | Jury (panel 2–3 judge) |
|---|---|
| **Laptop 16GB** | ❌ Đừng chạy panel cùng lúc — từng judge một, hoặc 1 local + 1 API |
| **Thiết bị 32GB RAM + RTX 3050** | ✅ Panel tuần tự được; embed GPU được (coi chừng VRAM 6GB tranh với Ollama) |

---

## 11. Tham khảo (để tra sâu)

- RAGAS (faithfulness, answer relevancy, context precision/recall)
- G-Eval (CoT + form-filling scoring)
- "LLMs are not Fair Evaluators" (position bias)
- PoLL — "Replacing Judges with Juries" (panel of small diverse LLM judges)
- Survey: "LLM-as-a-Judge"
