# Implementation Plan: Tách câu hỏi nhiều ý
**Branch**: `feat/generation-answer-quality` | **Date**: 2026-12-13 | **Spec**: [spec.md](spec.md)

## Summary
Sau bước condense, câu hỏi qua **bộ lọc rẻ** (regex). Nếu nghi có nhiều ý, hệ thống gọi **1 lần qwen2.5:7b ở chế độ JSON** để phân loại `don` / `doc_lap` / `noi_tiep`, tách ra tối đa 4 ý và rút hồ sơ tình huống.
- **`don`** hoặc lỗi → chạy pipeline cũ, giữ nguyên.
- **Nhiều ý** → mỗi ý chạy lại đủ pipeline cũ: entry point → graph → rerank → calc → sinh → hậu xử lý từ chối. Ngữ cảnh mỗi ý giới hạn còn `DECOMPOSE_PART_ARTICLES` (mặc định 5) Điều. Kết quả ghép thành các phần "**1. <ý>**".
- **`noi_tiep`** → giải lần lượt, mang tóm tắt câu trả lời ý trước sang prompt ý sau. Nếu ý trước bị từ chối thì các ý sau ghi "không xác định được" thay vì đoán.

## Technical Context
**Language**: Python 3.11 · **Deps**: có sẵn (httpx, FastAPI, Ollama `/api/generate` với `format`=JSON schema) — **không thêm package/model**
**Testing**: pytest, mock `_call_ollama` / `find_entry_points` / `Neo4jClient` như `tests/serving/test_api.py`
**Constraints**: RTX 3050 6GB chỉ chứa 1 model → các ý chạy **tuần tự**; HyDE đang OFF mặc định nên per-ý không tốn thêm
**Performance**: câu 1 ý +≤5% (bình quân); câu nhiều ý ≤1,8×

## 💡 Quyết định thiết kế (kèm số đo)
| Quyết định | Vì sao |
|---|---|
| Bộ lọc = có ≥2 dấu "?" **hoặc** có liên từ `và/hay/còn/với lại/đồng thời/ngoài ra` trên câu đã condense | Đo trên 498 lượt longconv: bắt **36/36** lượt nhiều ý; 114/462 lượt 1 ý lọt qua → tốn thêm ~3s × 25% ≈ **+2% bình quân**. Luật chặt hơn (liên từ sau từ để hỏi) chỉ bắt 19/36 → bỏ. |
| LLM phân tích phải **bảo thủ**: chỉ tách khi các ý cần căn cứ pháp lý KHÁC nhau | "Điều kiện và quyền lợi BHYT 5 năm" là 1 chủ đề → `don`. SC-005 cấm đẩy nhầm >5% câu 1 ý. |
| Mỗi ý gọi lại **đúng pipeline cũ** (refactor `chat()` thành `_answer_part` + `_finalize`) | Không viết lại retrieval; luồng 1 ý = `_finalize([_answer_part(...)])` → hành vi cũ giữ nguyên, test cũ phải xanh. |
| Cảnh báo (bịa trích dẫn / số liệu / hiệu lực) gắn **1 lần** ở cuối câu trả lời ghép | Tránh lặp cảnh báo ở từng phần. |
| Tất cả ý đều từ chối → trả đúng `_REFUSAL` | Giữ hành vi ngoài phạm vi 8/8 (SC-006). |
| `DECOMPOSE_ENABLED` mặc định **false** | Bật sau khi eval A/B đạt SC-001/002 (FR-009). |

## 🏛️ Constitution Check
- Điều 4 (hằng số) ✅ cờ + số Điều/ý trong `config.py`.
- Điều 5 (≤700 dòng) ⚠️ `api.py` **đã 839 dòng** trước tính năng này → logic mới đặt ở file riêng `app/serving/decompose.py`; refactor `chat()` gần như không tăng dòng. Tách `api.py` là việc riêng (ghi nợ).
- Điều 7 (suy giảm duyên dáng) ✅ mọi lỗi phân tích → luồng 1 ý (FR-008).

## Project Structure
```
app/config.py                     ✎ DECOMPOSE_ENABLED, DECOMPOSE_PART_ARTICLES, DECOMPOSE_MAX_PARTS
app/serving/decompose.py          ✚ looks_multi_part(), analyze(), Analysis
app/serving/api.py                ✎ chat() → _answer_part() + _finalize() + _answer_decomposed()
tests/serving/test_decompose.py   ✚
tests/serving/test_api.py         ✎ test luồng tách (doc_lap, noi_tiep, fallback, all-refused)
scripts/eval_router.py            ✚ đo SC-005 (chỉ gọi analyze, ~3s/lượt)
specs/003-.../research.md         ✚ số đo A/B
```

## 🧪 Kế hoạch đo
1. `scripts/eval_router.py` trên 498 lượt longconv, lấy nhãn `loai == nhieu_y` làm "nhiều ý" → đo SC-005 (~25 phút).
2. A/B `--sets longconv --ids <36 lượt nhiều ý>` với `DECOMPOSE_ENABLED=false` rồi `true` → SC-001, SC-003, SC-004 (~2h).
3. `--sets multipart` (15 câu) với cờ bật → "Ý ĐƯỢC TRẢ LỜI" không giảm.
4. Ngoài phạm vi 8/8 có sẵn trong lần chạy longconv → SC-006.

## ⚠️ Ngoài phạm vi lần này
- US3 phần **soạn ~20 câu nối tiếp mới có gold**: cần người duyệt gold → làm sau. Lần này đo nối tiếp trên các lượt nhiều ý có sẵn (vd HT "sinh 1968… tuổi hưu và tỷ lệ lương hưu").
- Streaming từng ý.
