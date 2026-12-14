from app.temporal.answer_notes import date_header, estimate_notes, transition_notes, version_suffix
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
