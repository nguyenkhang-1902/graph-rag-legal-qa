"""Phân tích câu hỏi nhiều ý (specs/003): bộ lọc rẻ + 1 lời gọi LLM JSON.

`analyze` trả None khi LLM lỗi/ra rác -> caller rơi về luồng 1 ý (FR-008)."""
import json
import re
from dataclasses import dataclass
from typing import Callable

import httpx

from app import config

KINDS = ("don", "doc_lap", "noi_tiep")

# Đo trên 498 lượt longconv: bắt 36/36 lượt nhiều ý, ~25% lượt 1 ý lọt qua
# (chỉ tốn thêm lời gọi phân tích, LLM sẽ trả "don"). Xem plan.md.
_CONJ_RE = re.compile(r"\b(?:và|hay|còn|với lại|đồng thời|ngoài ra)\b", re.IGNORECASE)

SCHEMA = {
    "type": "object",
    "properties": {
        "loai": {"type": "string", "enum": list(KINDS)},
        "cac_y": {"type": "array", "items": {"type": "string"}},
        "ho_so": {"type": "string"},
    },
    "required": ["loai", "cac_y", "ho_so"],
}

_PROMPT = (
    "Phân tích CÂU HỎI pháp luật lao động/bảo hiểm của người lao động dưới đây. Trả JSON.\n"
    '- loai = "don" nếu chỉ hỏi MỘT thông tin (một con số, một thời hạn, một điều kiện, '
    'có/không...). Kể hoàn cảnh dài rồi hỏi một điều vẫn là "don".\n'
    '- loai = "doc_lap" nếu hỏi từ 2 thông tin KHÁC nhau trở lên, mỗi thông tin cần một câu '
    "trả lời riêng và có thể nằm ở quy định khác nhau (khác chế độ, khác loại bảo hiểm, hoặc "
    'khác loại thông tin như \"tối đa mấy giờ\" và \"nghỉ mấy ngày\", \"mức hưởng\" và '
    '\"hưởng bao lâu\"), trả lời được mà không cần kết quả của nhau.\n'
    '- loai = "noi_tiep" nếu ý sau CẦN kết quả của ý trước mới trả lời được.\n'
    '- cac_y: nếu không phải "don", viết mỗi ý thành MỘT câu hỏi đầy đủ, đọc riêng vẫn hiểu '
    '(kèm đối tượng/hoàn cảnh liên quan), đúng thứ tự trong câu hỏi, tối đa 4 ý. Nếu "don": [].\n'
    "- ho_so: tóm tắt ngắn thông tin về người hỏi có trong câu (đối tượng, giới tính, năm "
    "sinh, số năm đóng bảo hiểm, loại hợp đồng, nghề/điều kiện làm việc, mốc thời gian); "
    'không có thì "".\n\n'
    "VÍ DỤ:\n"
    '- "Em làm kế toán được 3 năm, giờ công ty bắt làm thêm vào chủ nhật thì được trả lương '
    'làm thêm thế nào?" -> {{"loai": "don", "cac_y": [], "ho_so": "kế toán, làm 3 năm"}}\n'
    '- "Em làm kế toán, thử việc tối đa bao lâu và lương thử việc ít nhất bao nhiêu?" -> '
    '{{"loai": "doc_lap", "cac_y": ["Thời gian thử việc tối đa đối với công việc kế toán là '
    'bao lâu?", "Tiền lương thử việc tối thiểu bằng bao nhiêu phần trăm lương chính thức?"], '
    '"ho_so": "làm kế toán, đang thử việc"}}\n'
    '- "Tôi bị tai nạn trên đường đi làm có tính là tai nạn lao động không, nếu có thì được '
    'trợ cấp gì?" -> {{"loai": "noi_tiep", "cac_y": ["Tai nạn trên đường đi làm có được coi '
    'là tai nạn lao động không?", "Người bị tai nạn lao động trên đường đi làm được hưởng '
    'những trợ cấp gì?"], "ho_so": "bị tai nạn trên đường đi làm"}}\n\n'
    "CÂU HỎI: {question}\n\nJSON:"
)


@dataclass(frozen=True)
class Analysis:
    kind: str
    parts: list[str]
    profile: str
    overflow: bool  # có hơn max_parts ý -> đã cắt, cần nhắc người dùng


def looks_multi_part(question: str) -> bool:
    return question.count("?") >= 2 or bool(_CONJ_RE.search(question))


def call_ollama_json(prompt: str, schema: dict, timeout: float | None = None) -> str:
    response = httpx.post(
        f"{config.OLLAMA_BASE_URL}/api/generate",
        json={
            "model": config.OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": schema,
            "options": {"num_ctx": config.OLLAMA_NUM_CTX, "temperature": 0},
        },
        timeout=timeout or config.OLLAMA_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["response"]


def analyze(
    question: str, call_json: Callable[[str, dict], str], max_parts: int
) -> Analysis | None:
    try:
        data = json.loads(call_json(_PROMPT.format(question=question), SCHEMA))
        kind = data["loai"]
        raw_parts = data["cac_y"]
        profile = str(data.get("ho_so") or "").strip()
    except Exception:
        return None
    if kind not in KINDS or not isinstance(raw_parts, list):
        return None
    parts = [p.strip() for p in raw_parts if isinstance(p, str) and p.strip()]
    if kind == "don" or len(parts) < 2:
        return Analysis("don", [question], profile, False)
    return Analysis(kind, parts[:max_parts], profile, len(parts) > max_parts)
