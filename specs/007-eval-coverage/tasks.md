# Tasks: 007 — Bộ đề đánh giá sản phẩm & đo độ phủ kho

> Đọc kèm [spec.md](spec.md). Spec này nhỏ nên **không có plan.md riêng**: bối cảnh kỹ thuật và ràng buộc chung nằm ngay dưới đây.
> Lệnh test chuẩn: `python -m pytest <đường dẫn> -q` (tại gốc repo). Mỗi ticket kết thúc bằng 1 commit.
> Ký hiệu: `[P]` làm song song được · `👤` cần Khang · `🖥️32` cần máy 32GB · `🧪` có logic cần TDD.

> 🧪 **Hai luồng song song:** luồng **dữ liệu** (T001 → T008, cần người + nguồn bên ngoài) và luồng **code** (T002, T003, T009, T010, T012, T013) chạy độc lập. Hai luồng gặp nhau ở T011 (chia bộ đề) và T014 (baseline).

---

## 🧱 Bối cảnh kỹ thuật & Global Constraints

**Tái dùng (không viết lại):**
| Cần | Có sẵn ở |
|---|---|
| Chuẩn hóa số hiệu văn bản | `scripts/check_change_catalog.py::norm_so_hieu`, `in_force`, `load_catalog` |
| Chia dev/test theo hash(seed, id), lọc trùng, lọc rò chữ n-gram | `scripts/split_temporal_eval.py` (`split`, `dedupe`, `_ngrams`) |
| Khóa test sha256, cache `{key, res}` JSONL, `--resume`, gọi `/chat` | `scripts/eval_temporal.py` (`load_items`, `_load_cache`, `call_chat`) |
| Xuất file soát tay | `scripts/export_soat_tay.py` |
| Prompt giám khảo đã thiết kế | `scripts/judge_refusals.py::_PROMPT` |
| Crawler trình duyệt | Playwright (đã dùng cho vbpl.vn ở `scripts/fetch_bhxh_corpus.py`) |

**Thư mục mới:** `data/eval/product/` (dữ liệu) · `scripts/product_eval/` (code, mỗi file một việc) · `tests/product_eval/`.

**Global Constraints (mọi ticket):**
1. 🔒 Repo **public**: không lưu thông tin định danh người hỏi, không tên máy/hostname nội bộ. Commit email = GitHub noreply.
2. Chỉ lưu **câu hỏi đã viết lại** + URL + ngày + tóm tắt ý chính câu trả lời chính thức; **không** chép nguyên văn câu trả lời dài.
3. Cửa sổ câu thật: ngày đăng **≥ 2025-07-01**, ngoại lệ phải có cờ `quy_dinh_khong_doi` + lý do.
4. **11 chủ đề** (enum cố định, tên mã): `huu_tri_tu_tuat`, `om_dau_thai_san`, `bhxh_mot_lan_bao_luu`, `that_nghiep`, `tnld_bnn`, `bhyt`, `bhxh_tu_nguyen`, `hop_dong_lao_dong`, `tien_luong_lam_them_nghi_phep`, `thue_tncn`, `thu_nop_so_the` (thủ tục thu–nộp, sổ BHXH, thẻ BHYT). Sàn **20 câu/chủ đề**.
5. Ngưỡng ứng viên thêm văn bản: **≥3% câu trong phạm vi** HOẶC **≥20% câu một chủ đề**, VÀ đang còn hiệu lực. Lô **≤5 văn bản**. Ghi thành hằng số, không rải số trong code.
6. Bộ test **chỉ chạy ở mốc** (baseline, sau mỗi lô, trước release). Mọi chỉ số kèm **n + khoảng tin cậy Wilson 95%**.
7. Crawler (nếu được phép): **1 yêu cầu / 3–5 giây**, chỉ trang danh sách + câu "Đã trả lời", User-Agent trung tính.
8. Không thêm thư viện nặng; `scipy` chỉ dùng nếu đã có trong môi trường, nếu không thì tự viết Wilson (vài dòng).
9. Nhãn chưa qua người luôn `trang_thai = "nhap"`; chỉ Khang đổi sang `"da_duyet"`.

**Thứ tự phụ thuộc:**

```
T001 ─► T004 ─► T005 ─► T006 ─► T007 ─┐
T002 ─┤                  └─► T008 ────┼─► T011 ─┐
T003 ─┴──────────► T009 ◄─────────────┘         ├─► T014 ─► T010 ─► T015 ─► T016
T012 ──────────────────────────────────────► T013 ┘
```

---

## Phase 0 — Spike & nền

### T001 👤 Spike: truy cập & điều khoản nguồn câu thật
**Vì sao:** từ mạng phát triển, `baohiemxahoi.gov.vn` bị reset kết nối với mọi cách truy cập (curl, fetch, Chrome) nên chưa đọc được điều khoản sử dụng và robots.txt.
- [ ] Từ **mạng khác** (4G phát wifi hoặc máy khác), mở chuyên mục Hỏi–Đáp; đọc robots.txt, chân trang và điều khoản sử dụng (có yêu cầu "ghi rõ nguồn" hay cấm thu tự động không).
- [ ] Mở 10 câu "Đã trả lời" rải đều chuyên mục: câu trả lời có dẫn văn bản căn cứ (số hiệu, Điều/Khoản) không? Có ngày đăng không?
- [ ] Ước lượng số câu "Đã trả lời" từ 01/7/2025 theo từng chuyên mục.
- [ ] Kiểm nguồn dự phòng: tài liệu hỏi đáp trên `pbgdpl.gov.vn`; nguồn cho 3 chủ đề không có trên trang BHXH (hợp đồng lao động, tiền lương, thuế TNCN).
- [ ] Ghi `specs/007-eval-coverage/research.md` mục "Spike nguồn": kết quả + **quyết định crawler hay bán thủ công**.

**Nghiệm thu:** research.md có quyết định thu thập kèm bằng chứng (trích ngắn điều khoản, URL mẫu), danh sách nguồn cho đủ 11 chủ đề.

### T002 [P] 🧪 Schema câu hỏi + validator
**Files:** Create `scripts/product_eval/schema.py`, `scripts/product_eval/validate.py`, `tests/product_eval/test_validate.py`
- [ ] Định nghĩa trường theo **FR-001**, enum chủ đề (Global Constraint 4), `pham_vi ∈ {trong, ngoai}`, `nguon ∈ {that, soan}`, `trang_thai ∈ {nhap, da_duyet}`.
- [ ] Kiểm: thiếu trường bắt buộc; chủ đề ngoài enum; câu thật thiếu URL/ngày; ngày < 2025-07-01 mà không có `quy_dinh_khong_doi` (**FR-003**); số hiệu văn bản không chuẩn hóa được.
- [ ] Bộ lọc định danh (**FR-002**): số điện thoại VN, email, dãy 9–12 chữ số (CCCD/BHXH), mẫu "tôi tên … ở …". Test có ca dương và ca âm (vd "Nghị định 158/2025" không bị bắt nhầm).
- [ ] CLI: `python -m scripts.product_eval.validate data/eval/product/<file>.json` → in lỗi theo id, exit ≠ 0 nếu có lỗi.

**Nghiệm thu:** test xanh; chạy validator trên một file mẫu 5 câu (có 2 câu lỗi cố ý) báo đúng 2 lỗi.

### T003 [P] 🧪 Ảnh chụp danh sách văn bản trong kho
**Files:** Create `scripts/product_eval/kho_snapshot.py`, `data/eval/product/kho_van_ban.json`, `tests/product_eval/test_kho_snapshot.py`
- [ ] Xuất danh sách văn bản kho v2 (số hiệu chuẩn hóa bằng `norm_so_hieu`, tên, hiệu lực từ–đến, danh sách Điều) từ nguồn dựng kho / danh mục hiệu lực.
- [ ] Hàm `co_trong_kho(so_hieu, dieu=None) -> bool` dùng chung cho T009.
- [ ] Test: số hiệu viết nhiều kiểu (`158/2025/NĐ-CP`, `nđ 158/2025`, `158-2025-nd-cp`) cùng khớp một văn bản.

**Nghiệm thu:** file snapshot tạo lại được bằng một lệnh; test xanh.

---

## Phase 1 — Thu câu thật (luồng dữ liệu)

### T004 Công cụ thu thập (theo quyết định T001)
**Files:** Create `scripts/product_eval/collect.py` (+ test cho phần chuẩn hóa)
- [ ] **Nhánh crawler** (nếu T001 cho phép): Playwright, Global Constraint 7, chỉ lấy câu "Đã trả lời" trong cửa sổ ngày; lưu thô vào `data/eval/product/raw/` (**đã gitignore**, vì còn nguyên văn).
- [ ] **Nhánh bán thủ công** (nếu không): nhận văn bản dán vào (mỗi câu: URL, ngày, chuyên mục, câu hỏi, câu trả lời) → JSON thô.
- [ ] Phần chung: chuẩn hóa khoảng trắng, gắn id `TQ###`, map chuyên mục nguồn → chủ đề.

**Nghiệm thu:** thu thử 10 câu ra JSON thô đúng định dạng; thư mục `raw/` không bị commit.

### T005 👤 Thu & lấy mẫu kho câu thật
- [ ] Thu đủ để lấy mẫu **~250–300 câu thật** (dư so với nhu cầu ~200 câu sau lọc).
- [ ] Lấy mẫu **ngẫu nhiên theo chuyên mục** với seed cố định; không lọc ưu tiên câu có mốc thời gian.
- [ ] Ghi phân bố chủ đề thực tế (để chia 130 câu còn lại theo tỉ lệ ở T008).

**Nghiệm thu:** `data/eval/product/raw/pool.json` + bảng phân bố chủ đề trong research.md.

### T006 Gán nhãn nháp + viết lại câu hỏi
**Files:** Create `data/eval/product/cau_that.json`, `scripts/product_eval/draft_labels.py` (nếu dùng script hỗ trợ)
- [ ] Viết lại mỗi câu hỏi: giữ tình huống và mốc thời gian, **bỏ mọi thông tin định danh**.
- [ ] Từ câu trả lời chính thức, rút: văn bản căn cứ, Điều gold, **2–4 ý bắt buộc**, dấu hiệu sai (nếu có); gán chủ đề + phạm vi. Câu trả lời không dẫn căn cứ → Claude tự xác định căn cứ, ghi chú "căn cứ do Claude xác định".
- [ ] Mọi nhãn `trang_thai = "nhap"`. Chạy validator T002 xanh.

**Nghiệm thu:** `cau_that.json` qua validator; mỗi câu có đủ trường FR-001.

### T007 👤 Lượt duyệt lõi vàng (~4–5 giờ)
**Files:** Create `scripts/product_eval/export_review.py`, `scripts/product_eval/import_review.py`
- [ ] Chọn **60–80 câu** phân tầng theo chủ đề (mỗi chủ đề ≥6 câu), seed cố định.
- [ ] Xuất file soát tay markdown (theo mẫu `export_soat_tay.py`): mỗi câu kèm **nguyên văn các Điều gold** lấy từ kho để Khang chỉ cần xác nhận/sửa.
- [ ] Khang duyệt: đúng/sửa từng trường (chủ đề, phạm vi, văn bản căn cứ, ý bắt buộc, Điều gold).
- [ ] Nhập lại kết quả: câu đã duyệt → `trang_thai = "da_duyet"`, ghi tỉ lệ nhãn nháp bị sửa vào research.md (đo chất lượng nhãn Claude).

**Nghiệm thu:** ≥60 câu `da_duyet`, đủ 11 chủ đề (**SC-002**); research.md có tỉ lệ nhãn nháp bị sửa theo từng trường.

---

## Phase 2 — Câu soạn lấp chủ đề thiếu

### T008 Soạn mù cho chủ đề dưới sàn
**Files:** Create `specs/007-eval-coverage/prompt_soan_cau_hoi.md`, `data/eval/product/cau_soan.json`
- [ ] Đếm câu thật trong phạm vi theo chủ đề; chủ đề nào < sàn 20 thì soạn bù; phần dư đến tổng ~330 chia theo tỉ lệ thật (T005).
- [ ] Prompt soạn **mù**: người soạn (model khác hoặc phiên khác) chỉ nhận tên chủ đề + văn phong người lao động, **không** thấy kho và cấu trúc hệ thống.
- [ ] Lọc rò chữ n-gram + lọc trùng (tái dùng `split_temporal_eval`), nhãn nháp, validator xanh.
- [ ] Giữ câu soạn **≤40%** tổng bộ đề.

**Nghiệm thu:** mọi chủ đề ≥20 câu; câu thật ≥60% (**SC-001** phần thành phần).

---

## Phase 3 — Độ phủ (B), không gọi model

### T009 🧪 Tính độ phủ + danh sách văn bản thiếu
**Files:** Create `scripts/product_eval/coverage.py`, `scripts/product_eval/stats.py` (Wilson), `tests/product_eval/test_coverage.py`, `tests/product_eval/test_stats.py`
- [ ] `stats.wilson(k, n, z=1.96) -> (lo, hi)`; test với ca biên `k=0`, `k=n`, `n=0`.
- [ ] Độ phủ theo **FR-006**: chỉ câu `pham_vi = trong`; câu được phủ khi **mọi** văn bản căn cứ `co_trong_kho`. Tổng + theo chủ đề + kèm Wilson.
- [ ] Danh sách văn bản thiếu theo **FR-007**: đếm số câu cần, % trên câu trong phạm vi và % trong chủ đề, gắn cờ ứng viên theo Global Constraint 5, loại văn bản hết hiệu lực (ghi lý do).
- [ ] Báo cáo: `data/eval/product/coverage_report.json` + bản markdown dễ đọc. Tùy chọn `--chi-da-duyet` để tính riêng trên lõi vàng.
- [ ] Test ngưỡng: văn bản cần đúng 3% → có cờ; 2.9% → không; 20% một chủ đề nhưng <3% tổng → có cờ; hết hiệu lực → không cờ dù vượt ngưỡng.

**Nghiệm thu:** test xanh; một lệnh tạo lại báo cáo, không gọi model (**SC-003**).

---

## Phase 4 — Bộ đề & chấm (A)

### T011 Chia dev/test + khóa test
**Files:** Create `scripts/product_eval/split.py`, `data/eval/product/product_dev.json`, `product_test.json`, `product_test.sha256`, `specs/007-eval-coverage/errata.md`
- [ ] Gộp `cau_that.json` + `cau_soan.json`; chia **dev 80 / test 250**, phân tầng chủ đề × nguồn, thứ tự hash(seed, id) (tái dùng `split_temporal_eval.split`).
- [ ] Lõi vàng chia cả hai phía theo tỉ lệ (để test có câu đã duyệt).
- [ ] Ghi sha256 của test; tạo `errata.md` rỗng kèm quy trình sửa (ghi lý do → sửa → khóa lại sha256).

**Nghiệm thu:** **SC-001** đạt; đổi 1 ký tự trong test → eval (T012) từ chối chạy.

### T012 [P] 🧪 Script chấm tự động
**Files:** Create `scripts/product_eval/run_eval.py`, `scripts/product_eval/score.py`, `tests/product_eval/test_score.py`
- [ ] `score(item, response) -> dict` theo **FR-012**: Điều gold được trích, trích đủ gold, đủ ý bắt buộc và không chứa dấu hiệu sai, từ chối đúng (câu `ngoai` hoặc không được phủ mà hệ thống từ chối).
- [ ] Tổng hợp theo **FR-013**: n + Wilson cho từng chỉ số, tách chủ đề × nguồn, cờ nghi điểm ảo (soạn − thật > 10 điểm).
- [ ] Runner: `python -m scripts.product_eval.run_eval --set dev|test [--resume]`, cache riêng `scripts/.product_eval.cache.jsonl`, khóa sha256 cho test (tái dùng logic `load_items`).
- [ ] Test `score` bằng phản hồi giả: trích đủ, trích thiếu, trả lời chứa dấu hiệu sai, từ chối đúng/sai.

**Nghiệm thu:** test xanh; chạy `--set dev` trên 5 câu với server thật ra báo cáo có khoảng tin cậy.

### T013 Giám khảo LLM phụ + đo độ khớp với người
**Files:** Create `scripts/product_eval/judge.py`, `tests/product_eval/test_judge_agreement.py`
- [ ] Prompt giám khảo cho câu tự do (dựa trên `judge_refusals._PROMPT`: không gợi đáp án, bắt trích bằng chứng trước khi kết luận), so câu trả lời với ý bắt buộc.
- [ ] Đo độ khớp với nhãn đúng/sai do người xác định trên lõi vàng: % đồng thuận + Cohen's kappa.
- [ ] Chỉ bật làm chỉ số phụ trong báo cáo khi đồng thuận **≥80%** (**SC-006**); luôn in độ khớp kèm.

**Nghiệm thu:** research.md có bảng độ khớp giám khảo ↔ người; báo cáo eval chỉ hiện điểm giám khảo khi qua ngưỡng.

### T014 🖥️32 Baseline
- [ ] Tính độ phủ baseline (T009) trên toàn bộ kho câu và riêng lõi vàng.
- [ ] Chạy dev (~1h15) rồi test (~3h45) qua đêm trên máy 32GB, `--resume`.
- [ ] Ghi research.md: bảng baseline mọi chỉ số + khoảng tin cậy, theo chủ đề × nguồn; từ đây bộ test **đóng băng**.

**Nghiệm thu:** **SC-004** đạt.

### T010 🧪 Phân loại nguyên nhân thất bại
**Files:** Modify `app/serving/api.py` (thêm trường `context_article_ids` vào phản hồi `/chat`, chỉ thêm, không đổi trường cũ) · Create `scripts/product_eval/failure_reasons.py`, `tests/product_eval/test_failure_reasons.py`
- [ ] API trả thêm danh sách Điều đã đưa vào ngữ cảnh (`ranked_ids` hiện có sẵn trong pipeline). Test API cũ vẫn xanh.
- [ ] Với câu được phủ mà thất bại: Điều gold không có trong ngữ cảnh → `truy_hoi_truot`; có trong ngữ cảnh nhưng không được trích → `model`; câu không được phủ → `thieu_van_ban` (**FR-009**).
- [ ] Chạy trên dev (dùng cache nếu phản hồi đã có trường mới, nếu chưa thì chạy lại dev).

**Nghiệm thu:** ≥90% câu thất bại trên dev được phân loại (**SC-005**); bảng phân bố nguyên nhân theo chủ đề trong research.md.

---

## Phase 5 — Thêm văn bản theo lỗ hổng

### T015 🖥️32 Lô văn bản 1
- [ ] Lấy ≤5 văn bản ứng viên có cờ cao nhất từ báo cáo T009.
- [ ] Mỗi văn bản: crawl từ vbpl.vn → dựng kho (`build_corpus`) → thêm vào danh mục hiệu lực → validator danh mục xanh. ⚠️ Thêm vào danh mục hiệu lực cần **Khang duyệt** (quy tắc dự án: không tự sửa danh mục đã duyệt).
- [ ] Tạo lại snapshot (T003) → tính lại độ phủ → chạy test.
- [ ] Ghi research.md: độ phủ và các chỉ số trước/sau trên **cùng bộ câu**; văn bản nào giúp, văn bản nào không.

**Nghiệm thu:** **SC-007** đạt. Lô tiếp theo (nếu cần) mở ticket mới theo cùng mẫu.

---

## Phase 6 — Hoàn thiện

### T016 Tài liệu
- [ ] Cập nhật `docs/eval-protocol.md`: bộ đề sản phẩm, cách chạy, lịch chạy test, quy trình errata.
- [ ] Mục "Đánh giá" trong README: con số baseline kèm khoảng tin cậy.
- [ ] Đề xuất sửa quy tắc riêng số 1 của `constitution.md` (phạm vi: bỏ "Zalo corpus", thêm BHYT/TNLĐ–BNN/thất nghiệp) và đưa Khang duyệt; tăng version theo Governance nếu được duyệt.

**Nghiệm thu:** docs khớp số liệu research.md; đề xuất hiến pháp đã được duyệt hoặc ghi lý do hoãn.
