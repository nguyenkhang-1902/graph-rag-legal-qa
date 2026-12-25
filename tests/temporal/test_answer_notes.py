from app.temporal.answer_notes import date_header, estimate_notes, transition_notes, upcoming_notes, version_suffix
from app.temporal.applicable_date import ApplicableDate
from app.temporal.dates import OPEN_END

OLD = {"version_id": "x_dieu-3@20090701", "tu": 20090701, "den": 20250701, "nguon": "goc", "so_hieu": "25/2008/QH12",
       "sua_doi_boi": "", "thay_cho": "", "doc_id": "x", "text": "Điều 3. A\n1. Một.\n2. Hai cũ."}
NEW = {**OLD, "version_id": "x_dieu-3@20250701", "tu": 20250701, "den": OPEN_END, "nguon": "sua_doi",
       "sua_doi_boi": "51-2024-qh15", "text": "Điều 3. A\n1. Một.\n2. Hai mới."}
TODAY = ApplicableDate(20261214, "mac_dinh")


def test_headers():
    assert date_header(TODAY) == "📅 Áp dụng quy định hiện hành (tại 14/12/2026)."
    assert date_header(ApplicableDate(20250315, "cau_hoi")) == "📅 Áp dụng quy định tại thời điểm 15/03/2025 (theo câu hỏi)."
    assert date_header(ApplicableDate(20251231, "uoc_luong", year=2025)) == \
        "📅 Áp dụng quy định năm 2025 (ước lượng theo mốc cuối năm vì câu hỏi chỉ nêu năm)."


def test_transition_amended_quotes_old_clause():
    notes = transition_notes({"x_dieu-3": [OLD, NEW]}, TODAY, 24)
    assert len(notes) == 1 and "01/07/2025" in notes[0] and "2. Hai cũ." in notes[0]


def test_transition_replaced_law_names_previous_law_and_window():
    first = {**NEW, "nguon": "goc", "sua_doi_boi": "", "thay_cho": "58-2014-qh13", "so_hieu": "41/2024/QH15"}
    notes = transition_notes({"y_dieu-64": [first]}, TODAY, 24)
    assert "41/2024/QH15" in notes[0] and "58-2014-qh13" in notes[0] and "thời điểm" in notes[0]
    assert transition_notes({"x_dieu-3": [OLD, NEW]}, ApplicableDate(20280101, "mac_dinh"), 24) == []
    assert transition_notes({"x_dieu-3": [OLD, NEW]}, ApplicableDate(20261214, "cau_hoi"), 24) == []


def test_estimate_and_suffix():
    ad = ApplicableDate(20251231, "uoc_luong", year=2025)
    assert estimate_notes({"x_dieu-3": [OLD, NEW]}, ad) and not estimate_notes({"x_dieu-3": [NEW]}, ad)
    assert version_suffix(NEW, TODAY) == " — sửa đổi bởi 51-2024-qh15"
    assert version_suffix(OLD, ApplicableDate(20200101, "cau_hoi")) == " — bản hiệu lực đến 30/06/2025"


def test_window_edge_and_first_version_without_replacement():
    first = {**NEW, "sua_doi_boi": "", "thay_cho": ""}
    assert transition_notes({"y_dieu-1": [first]}, TODAY, 24) == []
    edge = ApplicableDate(20270701, "mac_dinh")
    assert transition_notes({"x_dieu-3": [OLD, NEW]}, edge, 24) == []


def test_estimate_counts_midyear_replacement():
    ad = ApplicableDate(20251231, "uoc_luong", year=2025)
    assert estimate_notes({"y_dieu-1": [{**NEW, "thay_cho": "58-2014-qh13"}]}, ad)


FUT = {**NEW, "version_id": "x_dieu-3@20270301", "tu": 20270301, "den": OPEN_END, "sua_doi_boi": "53-2026-qh16",
       "so_hieu_sua_doi": "53/2026/QH16", "text": "Điều 3. A\n1. Một.\n2. Hai sắp áp dụng."}
CUR = {**NEW, "den": 20270301}


def test_future_header():
    ad = ApplicableDate(20261214, "tuong_lai", requested=20270515)
    assert date_header(ad) == ("📅 Áp dụng quy định hiện hành (tại 14/12/2026). Câu hỏi nêu thời điểm 15/05/2027 — "
                               "quy định chưa có hiệu lực (nếu có) chỉ nêu trong phần lưu ý.")


def test_upcoming_amendment_note_names_law_and_date():
    notes = upcoming_notes({"x_dieu-3": [OLD, CUR, FUT]}, 20261214, set())
    assert len(notes) == 1 and notes[0].startswith("⚠️ Lưu ý:") and "53/2026/QH16" in notes[0]
    assert "01/03/2027" in notes[0] and "Hai sắp áp dụng" in notes[0]


def test_upcoming_so_hieu_derived_from_doc_id():
    fut = {k: v for k, v in FUT.items() if k != "so_hieu_sua_doi"}
    assert "53/2026/QH16" in upcoming_notes({"x_dieu-3": [CUR, fut]}, 20261214, set())[0]
    fut["sua_doi_boi"] = "115-2015-nd-cp"
    assert "115/2015/NĐ-CP" in upcoming_notes({"x_dieu-3": [CUR, fut]}, 20261214, set())[0]


def test_upcoming_repeal_delegated_to_government():
    rep = {**CUR, "dong_boi": "53-2026-qh16"}
    note = upcoming_notes({"x_dieu-3": [OLD, rep]}, 20261214, {"53-2026-qh16"})[0]
    assert "bãi bỏ" in note and "01/03/2027" in note and "53/2026/QH16" in note and note.endswith("Chính phủ quy định.")
    assert upcoming_notes({"x_dieu-3": [OLD, rep]}, 20261214, set())[0].endswith("53/2026/QH16.")


def test_no_upcoming_note_when_no_future_change():
    assert upcoming_notes({"x_dieu-3": [OLD, NEW]}, 20261214, set()) == []


def test_upcoming_repeal_with_legacy_version_without_dong_boi():
    note = upcoming_notes({"x_dieu-3": [OLD, CUR]}, 20261214, {"53-2026-qh16"})[0]
    assert "bãi bỏ" in note and "01/03/2027" in note and "Chính phủ" not in note


def test_upcoming_document_replacement_says_replaced_not_repealed():  # I4: ND 293/2025 -> ND 399/2026 tu 01/01/2027
    cur = {**OLD, "tu": 20260101, "den": 20270101, "so_hieu": "293/2025/NĐ-CP", "dong_boi": "", "thay_boi": "399/2026/NĐ-CP"}
    note = upcoming_notes({"x_dieu-3": [cur]}, 20261214, set())[0]
    assert "thay thế bởi 399/2026/NĐ-CP" in note and "01/01/2027" in note and "293/2025/NĐ-CP" in note
    assert "bãi bỏ" not in note and "Luật" not in note


def test_upcoming_real_repeal_still_bai_bo_even_if_document_replaced_later():  # I4
    rep = {**OLD, "tu": 20260101, "den": 20270101, "dong_boi": "53-2026-qh16", "thay_boi": "399/2026/NĐ-CP"}
    assert "bãi bỏ" in upcoming_notes({"x_dieu-3": [rep]}, 20261214, set())[0]
