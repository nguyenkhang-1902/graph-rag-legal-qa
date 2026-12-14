# Tasks: Bộ eval multi-hop + chứng minh graph cross-doc
**Branch**: `002-multihop-eval-cross-doc` | **Spec**: [spec.md](./spec.md) | **Plan**: [plan.md](./plan.md)

> Trạng thái: 🔜 chưa làm · 🚧 đang làm · ✅ xong · `[P]` chạy song song được.
> Mỗi phase code xong: `nk-test` xanh → `/code-review` (medium) → mới sang phase sau.

## Phase 0 — Xác nhận môi trường (Setup)
| ID | Trạng thái | Việc |
|---|---|---|
| T001 | 🔜 | Kiểm máy này (`server-lỏ`): Neo4j chạy? Chroma populated? embedder nạp được? → quyết soạn+lọc tại chỗ hay chuyển sang thiết bị có GPU |
| T002 | 🔜 | Đọc hiện trạng: `data/eval/*.json` (schema 3 bộ), `scripts/eval_bhxh_ablation.py`, `scripts/validate_graph_eval.py` |

🎯 **Checkpoint 0**: biết rõ chạy được bước nặng ở đâu + cách đo hiện tại.

## Phase 1 — Bộ eval multi-hop làm khó dense (keystone) 🥇
| ID | Trạng thái | Việc |
|---|---|---|
| T010 | 🔜 | `scripts/build_multihop_eval.py`: truy Neo4j lấy cặp **A →REFERENCES→ B cross-doc** (B còn hiệu lực), ưu tiên B nhiều in-degree |
| T011 | 🔜 | Từ mỗi cặp, soạn câu hỏi mà **đáp án ở B nhưng từ ngữ khớp A** (bán tự động: gợi ý khung câu, Khang/LLM tinh chỉnh) |
| T012 | 🔜 | **Lọc dense-fail**: chạy dense-only (tái dùng `validate_graph_eval.py`), chỉ giữ câu `miss`/`graph_rescued`, loại `dense_hit` (FR-002, sửa lỗi bộ cũ) |
| T013 | 🔜 | Verify mọi gold tồn tại Neo4j; ghi `data/eval/bhxh_multihop_set.json` đúng schema bộ cũ |
| T014 | 🔜 [P] | Mở rộng tổng eval hướng ~200 câu (bổ sung QA vào `bhxh_qa_set.json` theo chuẩn ALQAC) |
| T015 | 🔜 [P] | `tests/eval/`: test schema bộ mới + hàm thuần của build script |

🎯 **Checkpoint 1 (SC-001)**: dense-only recall@10 trên bộ mới **thấp** → bộ thật sự làm khó dense.

## Phase 2 — Đo lại & cải thiện cross-doc multi-hop 🥈
| ID | Trạng thái | Việc |
|---|---|---|
| T020 | 🔜 | `scripts/eval_bhxh_ablation.py` ✎: thêm bộ `bhxh_multihop_set.json` + ghi **dấu cấu hình** (configHash: model/tham số/ngưỡng) |
| T021 | 🔜 | Chạy ablation dense vs dense+graph vs +rerank trên bộ mới → bảng số |
| T022 | 🔜 | Đọc `app/extraction/reference_extractor.py` + `doc_aliases`: đánh giá cross-doc resolve còn sót (đếm cạnh đúng hiện tại) |
| T023 | 🔜 | Nếu graph chưa nâng đủ: cải thiện nối cạnh theo tên luật không-kèm-năm; **đo lại số cạnh đúng trước/sau** (FR-006, không giảm) |
| T024 | 🔜 | Viết `quickstart.md`: kịch bản nghiệm thu đo graph; cập nhật `ROADMAP.md` Giai đoạn 3 |

🎯 **Checkpoint 2 (SC-002)**: bảng số thật — graph nâng recall@10 trên câu multi-hop, hoặc kết luận trung thực kèm lý do.

## Nhánh phụ (độc lập — làm sau)
| ID | Trạng thái | Việc |
|---|---|---|
| T030 | 🔜 | Sửa bug parser NĐ 145/2020 (`app/extraction/structure_parser.py`): `dieu-1..11` lẫn phụ lục "Mẫu HĐLĐ" — lọc phụ lục "Mẫu số…" |
| T031 | 🔜 | Query rewrite: `app/retrieval/rewrite.py` (Ollama viết lại câu hỏi), cờ bật/tắt trong config; đo trên bộ eval mới |

---
## 📌 Phụ thuộc
- Phase 0 → 1 → 2 tuần tự (Phase 1 chặn Phase 2).
- T014 song song T010–T013. Nhánh phụ T030/T031 độc lập, sau Phase 2.
