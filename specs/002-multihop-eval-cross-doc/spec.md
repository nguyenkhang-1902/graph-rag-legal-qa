# Feature Specification: Bộ eval multi-hop "làm khó dense" + chứng minh giá trị graph cross-doc
**Feature Branch**: `002-multihop-eval-cross-doc` | **Created**: 2026-12-07 | **Status**: 🚧 Draft

> [!NOTE]
> Bối cảnh: `ROADMAP.md` Giai đoạn 0.5 đã đo graph nâng recall@10 multi-hop 57%→71%, nhưng bộ `bhxh_graph_set.json` (soạn sau) lại cho graph ≈ +0 — vì **câu hỏi trong đó dense tự tìm thẳng ra đáp án** (sổ bẫy I1). Feature này sửa đúng lỗi đó: dựng bộ eval multi-hop mà **dense-only thất bại**, để đo giá trị graph cho trung thực — đúng luận điểm cốt lõi của dự án (constitution §0). Giai đoạn 3 của roadmap ("Cross-doc multi-hop") đang mở.
>
> KHÔNG đổi kho (vẫn Chroma + Neo4j), KHÔNG gỡ graph. Đây là việc **đo & cải thiện**, không re-platform.

## 🎯 Mục tiêu & phi-mục-tiêu
- ✅ Dựng bộ câu hỏi multi-hop mà dense-only trượt (đáp án ở Điều B, câu hỏi chỉ khớp Điều A dẫn chiếu B).
- ✅ Mở rộng tổng eval để chỉ số đáng tin hơn (hướng ~200 câu).
- ✅ Đo lại đóng góp graph trên bộ mới; cải thiện nối cạnh cross-doc nếu còn sót.
- ❌ KHÔNG đổi vector store, KHÔNG gỡ graph, KHÔNG làm UI.

## User Scenarios & Testing (mandatory)

### User Story 1 — Bộ eval multi-hop làm khó dense (Priority: P1)
Một bộ câu hỏi mà muốn trả đúng phải đi qua ≥1 bước dẫn chiếu giữa các Điều — dense-only không tự tìm ra.
- **Why this priority**: không có bộ này thì KHÔNG đo được giá trị graph; đây là keystone.
- **Independent Test**: chạy dense-only trên bộ → recall thấp (phần lớn câu trượt) → chứng tỏ bộ thật sự làm khó dense.
- **Acceptance Scenarios**:
  1. **Given** một cặp Điều A dẫn chiếu Điều B (REFERENCES thật trong Neo4j), **When** soạn câu hỏi mà đáp án nằm ở B nhưng từ ngữ khớp A, **Then** dense-only xếp B ngoài top-k.
  2. **Given** bộ câu đã soạn, **When** lọc tự động bằng dense-only, **Then** chỉ giữ câu dense trượt (loại câu dense đã tìm thẳng được).

### User Story 2 — Đo lại đóng góp graph trên bộ mới (Priority: P1)
Chạy ablation dense vs dense+graph vs +rerank trên bộ multi-hop mới, có số thật.
- **Independent Test**: bảng recall@k/MRR cho 3 cấu hình, kèm dấu cấu hình (configHash) tái lập.
- **Acceptance Scenarios**:
  1. **Given** bộ eval làm khó dense, **When** bật graph, **Then** recall@10 tăng rõ so với dense-only (hoặc nếu không, kết luận trung thực kèm lý do).

### User Story 3 — Cải thiện nối cạnh cross-doc (Priority: P2)
Trích "Điều X của Luật BHXH" (không kèm năm) nối đúng node văn bản hiện hành.
- **Independent Test**: đếm số cạnh REFERENCES cross-doc resolve đúng trước/sau cải thiện.
- **Acceptance Scenarios**:
  1. **Given** một trích dẫn theo tên luật không kèm năm, **When** chạy resolver, **Then** nối đúng doc_id hiện hành, không gán nhầm.

### Edge Cases
- ⚠️ Câu "multi-hop" nhưng dense vẫn tìm thẳng được → phải bị loại khỏi bộ (US1.2).
- ⚠️ Cặp A→B mà B đã hết hiệu lực → không dùng làm câu (giữ temporal-first).
- ⚠️ Trích dẫn tự tham chiếu (A→A) → không tính multi-hop.

## Requirements (mandatory)
### Functional Requirements
- **FR-001**: Câu hỏi multi-hop PHẢI dựa trên cặp REFERENCES **có thật** trong Neo4j, không bịa.
- **FR-002**: Bộ eval PHẢI qua bước lọc tự động giữ lại chỉ câu dense-only trượt.
- **FR-003**: Mọi gold_article_id PHẢI tồn tại trong Neo4j (tái dùng `scripts/validate_graph_eval.py`).
- **FR-004**: Ablation PHẢI đo Recall@5/@10 + MRR cho dense / dense+graph / +rerank, tách theo loại.
- **FR-005**: Mỗi lần đo PHẢI ghi kèm dấu cấu hình (model, tham số, ngưỡng) để tái lập.
- **FR-006**: Cải thiện cross-doc resolver KHÔNG được làm giảm số cạnh đúng hiện có (đo trước/sau).

### Key Entities
- **Câu eval multi-hop**: question · gold_article_ids (Điều B) · loai=`multi_hop` · ghi_chu (cặp A→B) · nhãn dense/graph.
- **Cặp dẫn chiếu A→B**: quan hệ REFERENCES cross-doc trong Neo4j (nguồn để soạn câu).

## 🎯 Success Criteria (mandatory)
- **SC-001**: Bộ multi-hop mới có dense-only recall@10 **thấp** (phần lớn câu trượt) — chứng minh "làm khó dense".
- **SC-002**: Trên bộ mới, dense+graph recall@10 **cao hơn** dense-only (nếu không, kết luận trung thực kèm phân tích).
- **SC-003**: Tổng eval đạt quy mô lớn hơn hiện tại (hướng ~200 câu, gồm QA).
- **SC-004**: Mỗi lần đo tái lập được nhờ dấu cấu hình.

## 💡 Assumptions
- Chạy nặng (dense/graph/rerank) ở thiết bị 32GB RAM; laptop chỉ soạn câu + code + test nhẹ.
- Stack (Neo4j + Chroma + embedder) phải chạy được để lọc dense + đo — xác nhận môi trường trước khi chạy bước nặng.
- Cross-doc alias (doc_aliases) đã làm phần lớn ở Giai đoạn 0.5; Phase 2 chỉ bù phần sót.
