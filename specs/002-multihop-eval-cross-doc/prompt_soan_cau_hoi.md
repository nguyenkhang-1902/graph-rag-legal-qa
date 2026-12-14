Bạn là chuyên gia soạn bộ câu hỏi kiểm thử cho một hệ thống hỏi–đáp pháp luật lao động & bảo hiểm xã hội Việt Nam.

NHIỆM VỤ: Soạn 20 câu hỏi mà một người dân / người lao động Việt Nam thực sự có thể hỏi. Mỗi câu phải là tình huống đời thực, và để trả lời ĐẦY ĐỦ cần tổng hợp thông tin từ 2–3 điều luật khác nhau (lý tưởng là nằm ở 2 văn bản khác nhau — ví dụ điều kiện ở một văn bản, mức/thủ tục ở văn bản khác).

NGUYÊN LIỆU: Chỉ dùng file đính kèm "_corpus_index.json" — danh mục các điều luật có thật (mỗi điều có số điều, mã định danh "article_id", và dòng chủ đề). Mọi điều bạn dẫn làm đáp án PHẢI nằm trong file này. Nếu một điều cần thiết không có trong file → bỏ câu đó, không bịa.

RÀNG BUỘC BẮT BUỘC:
1. Viết đúng giọng người dùng thật hỏi: kể tình huống cụ thể (tuổi, số năm đóng, hoàn cảnh…), tự nhiên, không mang văn phong luật.
2. TUYỆT ĐỐI KHÔNG nhắc số điều / số khoản trong câu hỏi (người hỏi không biết luật nằm ở điều nào).
3. KHÔNG chép nguyên văn hay cụm từ đặc trưng của điều luật vào câu hỏi — hãy diễn đạt lại bằng lời đời thường.
4. Câu phải thực sự cần nhiều điều mới trả lời trọn vẹn (ví dụ vừa cần điều kiện được hưởng, vừa cần mức hưởng hoặc thủ tục nằm ở điều khác). Tránh câu chỉ cần 1 điều là xong.
5. Đa dạng chủ đề: thai sản, hưu trí, tử tuất/mai táng, rút BHXH một lần, kỷ luật/sa thải, hợp đồng lao động, lao động chưa thành niên, an toàn vệ sinh lao động, làm thêm giờ, trợ cấp thất nghiệp, tiền lương… Không dồn nhiều câu vào cùng một chủ đề.
6. Chỉ dựa trên nội dung các điều trong file đính kèm, không dùng kiến thức pháp luật bên ngoài.

ĐỊNH DẠNG TRẢ VỀ: một mảng JSON đúng cấu trúc sau, không kèm giải thích ngoài JSON:
[
  {
    "q": "Câu hỏi tự nhiên của người dùng (không nhắc số điều).",
    "gold": ["<article_id lấy đúng từ file>", "<article_id thứ hai>"],
    "ghi_chu": "Giải thích ngắn: điều thứ nhất cung cấp gì, điều thứ hai cung cấp gì, vì sao cần cả hai."
  }
]

VÍ DỤ MỘT CÂU ĐẠT:
{
  "q": "Bố tôi vừa mất, lúc còn sống ông đóng bảo hiểm xã hội bắt buộc được 20 năm. Gia đình tôi được hưởng những khoản gì và điều kiện ra sao?",
  "gold": ["41-2024-qh15_dieu-85", "41-2024-qh15_dieu-86"],
  "ghi_chu": "Một điều quy định trợ cấp mai táng, điều kia quy định điều kiện và mức trợ cấp tuất hằng tháng — cần cả hai mới trả lời đủ."
}

Hãy trả về đúng 20 câu theo định dạng trên.
