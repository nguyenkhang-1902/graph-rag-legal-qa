Bạn là chuyên gia soạn bộ kiểm thử cho một chatbot hỏi–đáp pháp luật lao động & bảo hiểm xã hội Việt Nam. Lần này cần kiểm khả năng **hiểu hội thoại nhiều lượt**: người dùng hỏi nối tiếp, đổi chủ đề, quay lại chuyện cũ, nhờ giải thích lại, đính chính thông tin.

NHIỆM VỤ: Soạn **20 hội thoại**, mỗi hội thoại có **5–10 lượt hỏi của người dùng** (kèm câu đáp ngắn của trợ lý sau mỗi lượt). Phân bổ độ dài: khoảng 6 hội thoại 5–6 lượt, 8 hội thoại 7–8 lượt, 6 hội thoại 9–10 lượt.

NGUYÊN LIỆU: Chỉ dùng file đính kèm "_corpus_index.json" — danh mục các điều luật có thật (mỗi điều có "article_id" và dòng chủ đề "topic"). Mọi điều dẫn làm đáp án PHẢI có trong file. Cần một điều không có trong file → đổi tình huống, không bịa.

CÁC LOẠI LƯỢT ("loai"):
- `mo_dau`: câu mở đầu, tự đọc vẫn hiểu.
- `hoi_tiep`: hỏi ý mới nhưng PHỤ THUỘC lượt trước, dùng từ trỏ như "thế", "vậy", "trường hợp đó", "khoản đó", "còn … thì sao?" — đọc riêng KHÔNG hiểu được.
- `doi_chu_de`: chuyển sang chủ đề khác hẳn (thường tự đọc vẫn hiểu).
- `quay_lai`: quay về chủ đề của một lượt cách **ít nhất 3 lượt** trước đó ("quay lại vụ … lúc nãy", "cái tiền … hồi nãy ấy").
- `giai_thich_lai`: chỉ nhờ nói lại dễ hiểu hơn, KHÔNG hỏi gì mới ("ý là sao?", "em chưa hiểu").
- `dinh_chinh`: sửa lại thông tin đã kể ("à tôi nhầm, tôi đóng 12 năm chứ không phải 8") → câu hỏi cũ phải trả lời lại theo dữ kiện mới.
- `nhieu_y`: một lượt hỏi 2 ý cùng lúc.
- `ngoai_pham_vi`: hỏi chuyện không thuộc luật lao động / BHXH / BHYT / BHTN / thuế TNCN từ tiền lương (vd luật giao thông, đất đai) → gold rỗng `[]`.
- `xa_giao`: "cảm ơn", "ok" → gold rỗng `[]`.

YÊU CẦU CHO MỖI HỘI THOẠI:
1. Có ít nhất **2 lượt `hoi_tiep`**.
2. Hội thoại từ 7 lượt trở lên: có ít nhất **1 lượt `quay_lai`**.
3. Trên toàn bộ 20 hội thoại: ≥10 hội thoại có `doi_chu_de`; ≥6 có `giai_thich_lai`; ≥5 có `dinh_chinh`; ≥5 có `nhieu_y`; 3–4 có `ngoai_pham_vi`.
4. Mỗi hội thoại có một **nhân vật** cụ thể và nhất quán (công nhân may, nhân viên văn phòng, lao động nữ mang thai, người sắp nghỉ hưu, lao động thời vụ, nhân viên nhân sự hỏi hộ công ty, người nhà của người lao động đã mất…). Không trùng nhân vật giữa các hội thoại.
5. Đa dạng chủ đề trên toàn bộ: thai sản, ốm đau, hưu trí, tử tuất, BHXH một lần, thất nghiệp, tai nạn lao động/bệnh nghề nghiệp, hợp đồng, thử việc, tiền lương, làm thêm giờ, nghỉ lễ/tết, kỷ luật/sa thải, chấm dứt hợp đồng, BHYT, thuế TNCN từ lương, xử phạt vi phạm… Mỗi chủ đề chính xuất hiện tối đa ở 3 hội thoại.

YÊU CẦU CHO CÂU CHỮ:
1. Lượt người dùng viết đúng giọng người thật: kể tình huống cụ thể (tuổi, số năm đóng, mức lương…), có thể viết tắt/teencode nhẹ ở khoảng 1/3 số lượt ("ko", "đc", "cty", "bhxh").
2. TUYỆT ĐỐI KHÔNG nhắc số điều/khoản/tên văn bản trong lượt người dùng; không chép cụm từ đặc trưng của điều luật.
3. Câu đáp của trợ lý ("assistant"): 1–3 câu ngắn, giọng tư vấn đời thường, KHÔNG ghi số điều. Chỉ nêu con số cụ thể khi chắc chắn; không chắc thì nói chung chung ("được nghỉ một khoảng thời gian theo quy định"). Lượt `ngoai_pham_vi` → trợ lý nói lịch sự là ngoài phạm vi.
4. Tránh 3 tình huống sau (đã dùng làm ví dụ ở chỗ khác): không nghỉ hết phép năm; khám BHYT trái tuyến; hợp đồng lao động phải có nội dung gì.

ĐÁP ÁN MỖI LƯỢT:
- `gold`: 1–3 article_id cần để trả lời ĐÚNG lượt đó (theo dữ kiện mới nhất nếu có `dinh_chinh`). `giai_thich_lai` dùng lại gold của lượt được giải thích. `ngoai_pham_vi` và `xa_giao` → `[]`.
- `phu_thuoc_luot`: danh sách số thứ tự (đếm từ 1) các lượt người dùng mà lượt này cần để hiểu; `[]` nếu tự hiểu được.
- `cau_doc_lap`: viết lại lượt đó thành MỘT câu hỏi đầy đủ, đọc riêng vẫn hiểu (với `giai_thich_lai` ghi câu hỏi gốc đang được giải thích; `xa_giao` ghi `""`).

ĐỊNH DẠNG TRẢ VỀ: một mảng JSON đúng cấu trúc sau, không kèm giải thích ngoài JSON:
[
  {
    "id": "HT01",
    "nhan_vat": "Mô tả ngắn người hỏi",
    "luot": [
      {
        "user": "Lượt hỏi của người dùng",
        "loai": "mo_dau",
        "phu_thuoc_luot": [],
        "cau_doc_lap": "Câu hỏi đầy đủ",
        "gold": ["<article_id lấy đúng từ file>"],
        "assistant": "Câu đáp ngắn của trợ lý"
      }
    ]
  }
]

VÍ DỤ MỘT HỘI THOẠI ĐẠT (rút gọn 7 lượt):
{
  "id": "HT00",
  "nhan_vat": "Nữ công nhân 27 tuổi đang mang thai tháng thứ 4, đóng BHXH 1 năm rưỡi",
  "luot": [
    {"user": "Em đang bầu tháng thứ 4, đóng bhxh ở cty đc 1 năm rưỡi. Sinh xong em được nghỉ bao lâu ạ?", "loai": "mo_dau", "phu_thuoc_luot": [], "cau_doc_lap": "Lao động nữ đóng BHXH 1 năm rưỡi khi sinh con được nghỉ thai sản bao lâu?", "gold": ["41-2024-qh15_dieu-50", "41-2024-qh15_dieu-53"], "assistant": "Chị đủ điều kiện hưởng thai sản và được nghỉ trước và sau khi sinh tổng cộng 6 tháng."},
    {"user": "thế trong lúc nghỉ thì ai trả tiền cho em?", "loai": "hoi_tiep", "phu_thuoc_luot": [1], "cau_doc_lap": "Trong thời gian nghỉ thai sản, lao động nữ được ai chi trả và mức hưởng tính thế nào?", "gold": ["41-2024-qh15_dieu-59"], "assistant": "Quỹ BHXH trả trợ cấp thai sản, tính theo mức lương đóng BHXH bình quân của chị."},
    {"user": "còn khoản tiền 1 lần lúc sinh nữa đúng ko ạ", "loai": "hoi_tiep", "phu_thuoc_luot": [1], "cau_doc_lap": "Lao động nữ sinh con có được trợ cấp một lần không và mức bao nhiêu?", "gold": ["41-2024-qh15_dieu-58"], "assistant": "Đúng, chị còn được trợ cấp một lần cho mỗi con khi sinh."},
    {"user": "À mà cty đang tính cho em nghỉ việc vì em bầu bí hay xin nghỉ, vậy có được không?", "loai": "doi_chu_de", "phu_thuoc_luot": [], "cau_doc_lap": "Công ty có được cho lao động nữ đang mang thai nghỉ việc vì lý do mang thai không?", "gold": ["45-2019-qh14_dieu-137"], "assistant": "Không, công ty không được sa thải hay đơn phương chấm dứt hợp đồng với chị vì lý do mang thai."},
    {"user": "ý là sao ạ, chị nói dễ hiểu hơn được ko", "loai": "giai_thich_lai", "phu_thuoc_luot": [4], "cau_doc_lap": "Công ty có được cho lao động nữ đang mang thai nghỉ việc vì lý do mang thai không?", "gold": ["45-2019-qh14_dieu-137"], "assistant": "Nói gọn: đang bầu thì công ty không được đuổi chị vì chuyện bầu bí."},
    {"user": "quay lại vụ nghỉ sinh lúc nãy, nếu em sinh đôi thì có được nghỉ thêm không?", "loai": "quay_lai", "phu_thuoc_luot": [1], "cau_doc_lap": "Lao động nữ sinh đôi được nghỉ thai sản thêm bao lâu?", "gold": ["41-2024-qh15_dieu-53", "45-2019-qh14_dieu-139"], "assistant": "Sinh đôi trở lên thì từ con thứ hai, mỗi con chị được nghỉ thêm 1 tháng."},
    {"user": "ok em cảm ơn ạ", "loai": "xa_giao", "phu_thuoc_luot": [], "cau_doc_lap": "", "gold": [], "assistant": "Chúc chị mẹ tròn con vuông!"}
  ]
}

Hãy trả về đúng 20 hội thoại theo định dạng trên. Trước khi trả, tự kiểm: (a) mọi article_id có trong file; (b) không lượt người dùng nào nhắc số điều; (c) đủ số lượng từng loại lượt như yêu cầu.
