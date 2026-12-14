# Implementation Plan: Bộ eval multi-hop + chứng minh graph cross-doc
**Branch**: `002-multihop-eval-cross-doc` | **Date**: 2026-12-07 | **Spec**: [spec.md](./spec.md)

## Summary
Dựng bộ eval multi-hop mà **dense-only thất bại** (keystone), đo lại đóng góp graph trên đó, cải thiện nối cạnh cross-doc nếu còn sót. Bám `ROADMAP.md` Giai đoạn 3. KHÔNG đổi kho, KHÔNG gỡ graph.

## Technical Context
- **Language/Version**: Python 3.11
- **Primary Dependencies**: Neo4j driver, Chroma + bge-m3 (entry point), reranker bge-reranker-v2-m3, Ollama qwen2.5 (chỉ cho QA)
- **Storage**: Neo4j (quan hệ) + Chroma (vector) — **giữ nguyên**
- **Testing**: pytest (`nk-test`), script ablation Recall@k/MRR
- **Target Platform**: chạy nặng ở thiết bị 32GB RAM; laptop code + test nhẹ
- **Performance Goals**: SC-001 (dense trượt nhiều), SC-002 (graph nâng recall@10)
- **Constraints**: cần stack chạy được để lọc dense + đo
- **Scale/Scope**: corpus 18 văn bản · 984 Điều; eval hướng ~200 câu

## 🏛️ Constitution Check
| Điều / quy tắc | Trạng thái | Ghi chú |
|---|---|---|
| Điều 1 (đơn giản, dùng sẵn có) | ✅ | tái dùng `validate_graph_eval.py`, `eval_bhxh_ablation.py` đã có |
| Điều 2 (nghiệm thu, TDD logic quan trọng) | ✅ | logic lọc dense-fail + resolver có test |
| Điều 4 (hằng số thay magic value) | ✅ | ngưỡng/top-k đã ở `app/config.py` |
| Điều 6 (tài liệu "tại sao") | ✅ | ghi ADR trong [research.md](./research.md) |
| Điều 11 (bản địa hóa — regex điều luật VN) | ✅ | Phase 2 đụng resolver trích dẫn tiếng Việt |
| Quy tắc riêng #3 (benchmark bắt buộc) | ✅ | FR-004/005: đo Recall@k/MRR + dấu cấu hình |
| **Nền tảng đã chốt (Chroma/Neo4j)** | ✅ | **giữ nguyên** — KHÔNG như draft pgvector đã bỏ; không cần amend hiến pháp |

> [!NOTE]
> Feature này KHÔNG xung đột hiến pháp (khác hẳn draft pgvector đã xóa). Không cần bump version.

## Project Structure
### Documentation (this feature)
```
specs/002-multihop-eval-cross-doc/
├── spec.md · plan.md · tasks.md · research.md
└── quickstart.md   (viết ở Phase 2 — kịch bản nghiệm thu đo graph)
```
### Source Code (đụng tới)
```
scripts/build_multihop_eval.py     ✚ sinh câu từ cặp REFERENCES cross-doc + lọc dense-fail
scripts/validate_graph_eval.py     ✎ tái dùng (gán nhãn dense_hit/graph_rescued/miss)
scripts/eval_bhxh_ablation.py      ✎ thêm dấu cấu hình (configHash) nếu chưa có
data/eval/bhxh_multihop_set.json   ✚ bộ eval mới (dense-fail)
app/extraction/reference_extractor.py  ⚠ Phase 2: xem/cải thiện cross-doc alias
tests/eval/ , tests/extraction/    ✎ test cho script mới + resolver
```

## 🚦 Thứ tự & điểm dừng
- Phase 1 (bộ eval) **chặn** Phase 2 (đo) — không có bộ làm-khó-dense thì đo vô nghĩa.
- Phase 2 có **điểm dừng SC-002**: báo số thật graph nâng hay không.
- Nhánh phụ (NĐ145 bug, query rewrite) độc lập — làm sau.
- Mỗi phase code xong: `nk-test` xanh → `/code-review` (medium) → mới qua phase sau.

## ⚠️ Rủi ro
- Nếu trên bộ làm-khó-dense graph VẪN không nâng → kết luận trung thực (có thể cross-doc resolver còn yếu → sang Phase 2.2), không ép số.
- Môi trường máy này (`server-lỏ`) có thể chưa chạy sẵn Neo4j/Chroma populated → phải xác nhận trước khi chạy bước nặng; nếu không, soạn câu offline rồi lọc/đo ở trên thiết bị có GPU.
