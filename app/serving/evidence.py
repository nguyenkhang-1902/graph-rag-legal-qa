"""evidence.py — nhãn căn cứ cho câu trả lời (mượn pattern evidence-label của
NK support: nhãn = MỨC YẾU NHẤT trong các nguồn mà câu trả lời dựa vào).

Áp cho hỏi-đáp luật: suy ra mức tin cậy từ các tín hiệu đã tính ở chat()
(trích dẫn bịa, số liệu chưa căn cứ, cảnh báo hiệu lực, nội dung preview/
external). Thuần, không import nặng -> test được mọi nơi."""
from __future__ import annotations

# 3 mức, từ chắc -> yếu. Trả về MỨC YẾU NHẤT bị kích hoạt.
CO_CAN_CU = "co_can_cu"            # mọi Điều được trích đều có full-text, không cờ
CAN_KIEM_CHUNG = "can_kiem_chung"  # cờ vàng: preview-only / hiệu lực / số chưa căn cứ
CHUA_DU_CAN_CU = "chua_du_can_cu"  # cờ đỏ: viện văn bản ngoài corpus / không có nguồn thật

LABEL_TEXT = {
    CO_CAN_CU: "Có căn cứ (trích dẫn Điều luật đầy đủ)",
    CAN_KIEM_CHUNG: "Cần kiểm chứng (có lưu ý về nguồn/hiệu lực/số liệu)",
    CHUA_DU_CAN_CU: "Chưa đủ căn cứ (nên hỏi người có thẩm quyền)",
}


def evidence_label(
    *,
    hallucinated: list,
    ungrounded: list,
    temporal_warnings: list,
    citation_path: list[dict],
    cited_has_full_text: list[bool],
) -> str:
    """Suy nhãn căn cứ từ tín hiệu của một câu trả lời.

    `citation_path`: danh sách {article_id, is_external, is_preview, ...} theo
    thứ tự xếp hạng (nguồn ngữ cảnh). Logic lấy mức yếu nhất:
    - ĐỎ nếu viện văn bản ngoài corpus (`hallucinated`) HOẶC không có nguồn
      nội bộ nào có nội dung thật (toàn external / rỗng).
    - VÀNG nếu có số liệu chưa căn cứ, cảnh báo hiệu lực, không trích Điều nào,
      hoặc có Điều được trích mà ta không có nội dung đầy đủ.
    - XANH nếu còn lại.

    `cited_has_full_text`: mỗi Điều câu trả lời THẬT SỰ trích một phần tử. Không
    suy từ `citation_path`: đó là mọi Điều tìm được, kể cả Điều không được trích."""
    internal = [c for c in citation_path if not c.get("is_external")]
    if hallucinated or not internal:
        return CHUA_DU_CAN_CU
    if ungrounded or temporal_warnings or not cited_has_full_text or not all(cited_has_full_text):
        return CAN_KIEM_CHUNG
    return CO_CAN_CU
