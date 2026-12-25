# Tasks: Contextual Embedding (tiền tố tất định)

> Mỗi task kết thúc bằng một đơn vị test được. `[P]` = chạy song song được. TDD cho logic.
> **Chưa bắt đầu trước khi T020 (spec 004) có số đo** (xem spec §0).

## Phase 1 — Bản NGẮN (số hiệu + tên văn bản + tên Điều)

### T001 [P] `context_prefix.build_prefix` (thuần)
**Files**: Create `app/retrieval/context_prefix.py` · Test `tests/retrieval/test_context_prefix.py`
**Interfaces — Produces**: `build_prefix(so_hieu: str, ten: str, dieu_title: str, chuong: str | None, mode: str) -> str`
- mode `"ngan"` → `f"{ten} {so_hieu} — {dieu_title}"`; mode `"du"` → thêm `f" › Chương {chuong}"` khi `chuong`.
- mode `"off"` → `""`. `dieu_title` = dòng đầu `v.text` đã strip.
- [ ] Step 1: test — ngắn ghép đúng; `off`→rỗng; `du` không có Chương = như ngắn; tên Điều lấy dòng đầu.
- [ ] Step 2–4: FAIL → implement → PASS.
- [ ] Step 5: Commit `feat(retrieval): deterministic context prefix builder`.

### T002 [P] Tên văn bản ngắn vào `doc_meta`
**Files**: Modify `scripts/build_versions.py` (điền `doc_meta[doc_id]["ten"]`) · Test `tests/scripts/test_build_versions.py`
- Nguồn: slug vbpl.vn (`_slug_from_url` / `corpus_manifest.json`) → tên người-đọc ("Luật Bảo hiểm xã hội").
  Không có slug → `ten = so_hieu` (không bịa).
- [ ] Step 1: test — một doc có slug → `ten` đúng; doc không slug → `ten == so_hieu`.
- [ ] Step 2–4: FAIL → implement → PASS.
- [ ] Step 5: Commit `feat(corpus): carry short document name into doc_meta`.

### T003 Tách "text-để-embed" khỏi "text-để-lưu" trong `upsert_embeddings`
**Files**: Modify `app/retrieval/embedder.py` · Test `tests/retrieval/test_embedder_upsert.py`
- Chữ ký mới: `upsert_embeddings(ids, texts, metadatas, embed_texts_override=None)`. Khi có override:
  embedding tính từ `embed_texts_override`, nhưng `collection.upsert(documents=texts)` vẫn lưu `texts` **sạch**.
- [ ] Step 1: test (monkeypatch `embed_texts` + fake collection) — document lưu = text sạch; vector tính từ
  text có tiền tố (bắt được qua đối số truyền vào `embed_texts`). Không override → hành vi cũ.
- [ ] Step 2–4: FAIL → implement → PASS.
- [ ] Step 5: Commit `feat(retrieval): embed a prefixed text while storing the clean document`.

### T004 Áp tiền tố khi dựng kho + cờ cấu hình
**Files**: Modify `scripts/embed_versions.py`, `app/config.py` · Test `tests/scripts/test_embed_versions.py`
- `EMBED_CONTEXT_PREFIX = os.getenv("EMBED_CONTEXT_PREFIX","off")`. Khi `!= off`: với mỗi version dựng
  `prefix = build_prefix(so_hieu, ten, dieu_title=first_line(v.text), chuong=None, mode)` và gọi
  `upsert_embeddings(ids, texts=clean, metas, embed_texts_override=[prefix+"\n\n"+clean, …])`.
- [ ] Step 1: test — `off` gọi upsert không override (document==embed text); `ngan` truyền override có tiền tố,
  document vẫn sạch.
- [ ] Step 2–4: FAIL → implement → PASS.
- [ ] Step 5: Commit `feat(corpus): apply context prefix when embedding into a side store`.

### T005 Dựng kho v3 + đo A/B (⏸️ xin duyệt trước khi dựng)
**Files**: Create `scripts/eval_retrieval_coverage.py` · Modify `specs/006-contextual-embedding/research.md`
- Quy trình dựng **từ chối** nếu `CHROMA_PERSIST_DIR` trỏ kho v2 (tránh đè). Dựng vào `./chroma_db_v3`.
- `eval_retrieval_coverage.py`: cùng bộ câu, chạy `find_entry_points`(+traversal) trên v2 và v3, báo độ phủ gold
  / Recall@k / MRR, **tách bộ** (dev thời điểm, 20 đa-điều, QA BHXH) và **tách soạn/thật**.
- [ ] Step 1: ⏸️ **Hỏi người dùng** duyệt dựng kho nặng (GPU). Chưa duyệt thì dừng ở đây.
- [ ] Step 2: `EMBED_CONTEXT_PREFIX=ngan CHROMA_PERSIST_DIR=./chroma_db_v3` dựng kho v3.
- [ ] Step 3: chạy `eval_retrieval_coverage` v2 vs v3 → ghi số vào `research.md`.
- [ ] Step 4: đối chiếu SC-001/002/003/004. Commit `docs: record short-prefix contextual embedding A/B`.

## Phase 2 — Bản ĐỦ (thêm Chương) — CHỈ khi Phase 1 hứa hẹn

### T006 Carry Chương theo Điều qua `build_versions`
**Files**: Modify `scripts/build_versions.py`, `app/extraction/structure_parser.py` (nếu cần) · Test tương ứng
- Mang `(so_chuong, tieu_de_chuong)` của Điều vào Version (hoặc `doc_meta`/map phụ). Điều không thuộc Chương → None.
- [ ] Step 1: test — Điều trong Chương → có số/tiêu đề Chương; Nghị định phẳng → None.
- [ ] Step 2–4: FAIL → implement → PASS. Step 5: Commit `feat(corpus): carry chapter context per article`.

### T007 A/B bản đủ + quyết định adopt
- [ ] Dựng v3 `du` (xin duyệt), đo `du` vs `ngan` vs v2; chọn bản thắng theo SC-001..003; ghi research.
- [ ] Nếu không bản nào vượt v2 → kết luận âm tính, đóng nhánh. Commit `docs: close out contextual embedding A/B`.

## 🎯 Checkpoints
- Sau T004: dựng được kho có tiền tố mà **không** đổi prompt/metadata (chứng minh bằng test, chưa cần GPU).
- Sau T005: có số A/B bản ngắn — cổng quyết định làm tiếp Phase 2 hay dừng.
