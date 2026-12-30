"""Che thông tin cá nhân trước khi câu hỏi tới model. Mọi số ở đây đều là số bịa."""
import json
import logging
import re
import time
import unicodedata
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.retrieval.entry_point import EntryPointResult
from app.retrieval.traversal import TraversalResult
from app.serving import api, grounding
from app.serving.pii import mask_pii

MASKED = [
    ("bhxh tháng 9 7912345678 chưa chốt", "bhxh tháng 9 [BHXH] chưa chốt"),
    ("Mail em là an.nguyen+1@example.com.vn nhé", "Mail em là [EMAIL] nhé"),
    # SĐT: không cần từ ngữ cảnh, chỉ nhận đầu số Việt Nam
    ("Gọi em số 0912345678 nhé", "Gọi em số [SĐT] nhé"),
    ("Gọi 0912 345 678 hoặc 0987.654.321", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi 0912345678,0987654321", "Gọi [SĐT],[SĐT]"),
    ("Gọi 0912-345-678 hoặc +84 912 345 678", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi (+84) 912345678 hoặc 84912345678", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi 09 12 34 56 78 hoặc 024 3812 3456", "Gọi [SĐT] hoặc [SĐT]"),
    ("Gọi 0912345678 2025 có đổi không", "Gọi [SĐT] 2025 có đổi không"),
    ("sđt 912345678", "sđt [SĐT]"),
    # Số giấy tờ: cần từ ngữ cảnh
    ("CCCD 001099012345 của tôi", "CCCD [CCCD] của tôi"),
    ("căn cước công dân số: 079 099 012 345", "căn cước công dân số: [CCCD]"),
    ("CCCD cấp ngày 12/05/2021 số 001099012345", "CCCD cấp ngày 12/05/2021 số [CCCD]"),
    ("CCCD cấp 12.05.2021 001099012345", "CCCD cấp 12.05.2021 [CCCD]"),
    ("001099012345 là số căn cước của em", "[CCCD] là số căn cước của em"),
    ("CMND 123456789 hết hạn", "CMND [CMND] hết hạn"),
    ("chứng minh nhân dân 123.456.789", "chứng minh nhân dân [CMND]"),
    ("CMND 123 456 789\n45 tuổi", "CMND [CMND]\n45 tuổi"),
    ("MST 0312345678-001 của em", "MST [MST] của em"),
    ("mã số thuế cá nhân của em là 8312345678", "mã số thuế cá nhân của em là [MST]"),
    ("mã số BHXH 7912345678 đóng được 5 năm", "mã số BHXH [BHXH] đóng được 5 năm"),
    ("số sổ bảo hiểm xã hội: 0123456789", "số sổ bảo hiểm xã hội: [BHXH]"),
    ("số sổ của tôi 7912345678", "số sổ của tôi [BHXH]"),
    ("thẻ BHYT DN4010123456789 hết hạn", "thẻ BHYT [BHYT] hết hạn"),
    ("số thẻ bảo hiểm y tế DN 4 01 0123456789", "số thẻ bảo hiểm y tế [BHYT]"),
    ("em có thẻ gd4790123456789", "em có thẻ [BHYT]"),
    ("stk0123456789 Vietcombank", "stk[STK] Vietcombank"),
    ("Vietcombank chi nhánh Tân Bình 0071001234567", "Vietcombank chi nhánh Tân Bình [STK]"),
    ("số tài khoản 19031234567890 hoặc 0123456789", "số tài khoản [STK] hoặc [STK]"),
    ("stk 012345 678901", "stk [STK]"),
    # Gõ không dấu
    ("so tai khoan cua em 0123456789", "so tai khoan cua em [STK]"),
    ("ma so bhxh 7912345678 dong duoc 5 nam", "ma so bhxh [BHXH] dong duoc 5 nam"),
    ("can cuoc cong dan 001099012345", "can cuoc cong dan [CCCD]"),
    ("ma so thue 8312345678", "ma so thue [MST]"),
    ("the bao hiem y te 7912345678", "the bao hiem y te [BHYT]"),
    # Từ ngữ cảnh và lương nằm cùng câu
    ("chuyển lương 15000000 vào stk 0123456789", "chuyển lương 15000000 vào stk [STK]"),
    ("stk 0123456789 nhận lương 15500500", "stk [STK] nhận lương [SỐ]"),
    ("stk nhận lương 15000000 là 0123456789", "stk nhận lương 15000000 là [STK]"),
    ("lương 15.500.000 đ, CCCD 001099012345, sđt 0912345678", "lương 15.500.000 đ, CCCD [CCCD], sđt [SĐT]"),
    ("stk 0912345678", "stk [STK]"),
    # Dấu câu, xuống dòng, nhiều loại số trong một câu
    ("(CCCD:001099012345).", "(CCCD:[CCCD])."),
    ("CCCD:\n001099012345", "CCCD:\n[CCCD]"),
    ("sdt 0912345678 cccd 001099012345 mst 8312345678 stk 19031234567", "sdt [SĐT] cccd [CCCD] mst [MST] stk [STK]"),
    ("chung minh thu 123456789", "chung minh thu [CMND]"),
    # Số tròn nghìn hoặc tách nhóm 3 vẫn che khi đứng sát từ chỉ giấy tờ, tài khoản
    ("Số CMND của tôi là 123456000", "Số CMND của tôi là [CMND]"),
    ("MST 1234567000 của công ty", "MST [MST] của công ty"),
    ("stk 1234567000 vietcombank", "stk [STK] vietcombank"),
    ("stk Vietcombank: 1234567000", "stk Vietcombank: [STK]"),
    ("tài khoản của tôi là 1234567000", "tài khoản của tôi là [STK]"),
    ("sđt 912345000", "sđt [SĐT]"),
    ("1234567000 là stk của em", "[STK] là stk của em"),
    ("CMND của nhân viên 123456789", "CMND của nhân viên [CMND]"),
    # Bắt đầu bằng 0, không có từ ngữ cảnh
    ("001099012345 muốn rút bhxh thì làm sao", "[CCCD] muốn rút bhxh thì làm sao"),
    ("001099012345 - cccd của em", "[CCCD] - cccd của em"),
    ("079.099.012.345 rút một lần", "[CCCD] rút một lần"),
    ("0123456789 rút một lần", "[ID] rút một lần"),
    # Danh sách
    ("tôi có 2 sổ bhxh 7912345678 7912345679", "tôi có 2 sổ bhxh [BHXH] [BHXH]"),
    ("sổ bhxh 7912345678\n7912345679", "sổ bhxh [BHXH]\n[BHXH]"),
    ("sổ bhxh 7912345678 7912345000", "sổ bhxh [BHXH] [BHXH]"),
    ("CMND 823 083 162\n0913/460/379", "CMND [CMND]\n[SĐT]"),
    ("CMND 123.456.789 145/2020/NĐ-CP", "CMND [CMND] 145/2020/NĐ-CP"),
    ("sổ bhxh 7912 345 678 7912 345 679", "sổ bhxh [BHXH] [BHXH]"),
    # Giới hạn độ dài theo loại
    ("CMND 123 456 789 45 tuổi nghỉ hưu được chưa", "CMND [CMND] 45 tuổi nghỉ hưu được chưa"),
    ("CCCD 001 099 012 345 45 tuổi", "CCCD [CCCD] 45 tuổi"),
    ("CMND 001 099 012 345", "CMND [CMND]"),
    ("mã số bhxh 7912 345 678 15 năm", "mã số bhxh [BHXH] 15 năm"),
    # Dấu ngăn khác trong SĐT
    ("gọi 0912–345–678 nhé", "gọi [SĐT] nhé"),
    ("gọi 0912_345_678 nhé", "gọi [SĐT] nhé"),
    ("gọi 0912/345/678 nhé", "gọi [SĐT] nhé"),
    ("gọi 84 912 345 678 nhé", "gọi [SĐT] nhé"),
    # Lương đứng trước, từ ngữ cảnh của số sau nằm trong ngoặc
    ("lương 15500500 (stk 0123456789)", "lương [SỐ] (stk [STK])"),
    # Tên ngân hàng cạnh dãy từ 9 chữ số, kể cả số tròn nghìn
    ("Vietcombank 1234567000", "Vietcombank [STK]"),
    ("1234567000 vietcombank", "[STK] vietcombank"),
    ("1234567000 - ngân hàng BIDV", "[STK] - ngân hàng BIDV"),
    ("ck vào MB 0123456789", "ck vào MB [STK]"),
    ("chuyen qua mb bank 123456000", "chuyen qua mb bank [STK]"),
    ("vietcom bank 1234567000", "vietcom bank [STK]"),
    ("stk vietcom bank 1234567000", "stk vietcom bank [STK]"),
    ("SeABank: 1234 5670 00", "SeABank: [STK]"),
    ("SCB của em 19031234567000", "SCB của em [STK]"),
    ("lương 15000000 chuyển vào Vietcombank 1234567000", "lương 15000000 chuyển vào Vietcombank [STK]"),
    ("nhận lương qua Vietcombank 1234567890", "nhận lương qua Vietcombank [STK]"),
    # Dãy từ 9 chữ số, không có từ ngữ cảnh
    ("123456789 của em tra giúp", "[ID] của em tra giúp"),
    ("79123456789012 là gì", "[ID] là gì"),
    ("12345678901234567890123 là gì", "[ID] là gì"),
    ("em đóng được 5 năm, 7912345678 tra giúp", "em đóng được 5 năm, [ID] tra giúp"),
    ("giấy chứng nhận 123456789", "giấy chứng nhận [ID]"),
    ("anh trả lời giúp 123456789", "anh trả lời giúp [ID]"),
    # Số kế bên không được mượn từ ngữ cảnh, từ tiền hay chữ số của nhau
    ("1234567000 ACB\n08/12/2025", "[STK] ACB\n08/12/2025"),
    ("MB: 403357360851 lương 158730646", "MB: [STK] lương [SỐ]"),
    ("vay 196000000. 731178037 là gì", "vay 196000000. [ID] là gì"),
    ("đóng 10,5%, vcb 683532176", "đóng 10,5%, vcb [STK]"),
    ("phạt 71.000đ - vcb 847346609", "phạt 71.000đ - vcb [STK]"),
    ("thu nhập 227.242.027. 094080895695, 644896907", "thu nhập [SỐ]. [CCCD], [ID]"),
    ("từ 08/12/2025, 09.11666.197", "từ 08/12/2025, [SĐT]"),
    ("cmnd 123 456 789 đóng bhxh", "cmnd [CMND] đóng bhxh"),
    ("cmnd 1-6-7-4-4-7-2-7-8", "cmnd [CMND]"),
    ("cmnd 123 456 789 k biết", "cmnd [CMND] k biết"),
    ("cmnd 123 456 789 ngân hàng ACB", "cmnd [CMND] ngân hàng ACB"),
    ("tk 2100 2053 1122 7 năm nay", "tk [STK] 7 năm nay"),
    ("mst 8312 345 678 - 278k", "mst [MST] - 278k"),
    ("lương 196000000\n731178037 là gì", "lương 196000000\n[ID] là gì"),
    ("MB 64820351667 41/2024/QH15", "MB [STK] 41/2024/QH15"),
    ("145/2020/NĐ-CP 1319560041685 MB", "145/2020/NĐ-CP [STK] MB"),
    ("sđt 0860/025/051 - 464542000 vcb", "sđt [SĐT] - [STK] vcb"),
    ("lương 38707582, 97942967000 BIDV", "lương [SỐ], [STK] BIDV"),
    ("792786555000 ACB 0700729418", "[STK] ACB [STK]"),
    ("Vietcombank từ 08.12.2025 0706 378 278", "Vietcombank từ 08.12.2025 [STK]"),
    ("Vietcombank năm 2025. 0865 742 116", "Vietcombank năm 2025. [STK]"),
]

# Không chắc thì che: số không có dấu hiệu an toàn nào (đơn vị, tiền tròn nghìn sát từ tiền, ngày, số hiệu luật).
UNSURE = [
    ("lương 12345678 một tháng", "12345678"),
    ("CMND của chị Lương 123456789", "123456789"),
    ("nhận lương qua Vietcombank 1234567000", "1234567000"),
    ("lương 15000000, 123456789 là của em", "123456789"),
    ("Vietcombank 834.543.674", "834.543.674"),
    ("gọi 09 1919 1966", "09 1919 1966"),
    ("ngân hàng 1234567000", "1234567000"),
    ("212 345 678 của em", "212 345 678"),
    ("vay 123456789 la so gi", "123456789"),
    ("vay ngân hàng 500000000 mua nhà", "500000000"),
    ("mã nhân viên 48213", "48213"),
    ("mã nhân viên 482 nghỉ việc", "482"),
    ("mã nhân viên 2015 nghỉ việc", "2015"),
    ("hồ sơ số 123456 bị trả", "123456"),
    ("hợp đồng số 08/2024/HĐLĐ của em", "08/2024"),
    ("xe biển 51F-123.45 bị tai nạn", "51F-123.45"),
    ("OTP 4821 là gì", "4821"),
    ("thẻ đuôi 0071 bị khóa", "0071"),
    ("cccd khong bay chin hai khong ba khong khong mot hai ba bon", "bay chin hai"),
    ("số em là không chín một hai ba bốn năm sáu bảy tám", "chín một hai"),
    ("cccd 079\u200b203\u200b001234", "203"),
    ("tra giúp 079*203*001*234", "203"),
    ("mã số O79203001234", "79203001234"),
    ("số em 0912 ba bốn năm 678", "0912 ba bốn"),
    ("CVV 123 bị lộ", "123"),
    ("mail minhthu(a)congty.vn nhé", "minhthu"),
    ("biển số sáu mốt ích hai, chín không mười bốn, xe này", "chín không"),
    ("nua chu nua so: 08 hai bay 415 nam sau ba, em hoi", "415"),
    ("số 271-453-889 nha em", "271"),
    ("câu 27 14 53 88 99 của em", "27"),
    ("mã em là A1B2C3D4", "A1B2"),
    ("em ở Lê Lợi, số 12/2015", "12/2015"),
    ("Lê Lợi Phú Nhuận, số 12/2015", "12/2015"),
    ("tài khoản 27 14 53 88 99", "27"),
    ("stk điểm 27 14 53 88 99", "27"),
    ("em nhập otp 4821 lần nữa", "1"),
    ("số hồ sơ 48213 tháng trước nộp", "3"),
    ("cmnd 2714-5388 lần trước gửi", "8"),
    ("hợp đồng 1234-5678 người ký là em", "1234"),
    ("mã 4821 ngày mai nộp", "4821"),
    ("số 4821 năm ngoái cấp", "4821"),
    ("em có dãy 1234-5678-9012 cho anh xem", "1234"),
    ("nó hiện 123.456 nha anh", "123.456"),
    ("1234/5678 công ty báo", "5678"),
    ("nhập 4821 cho nó mà lỗi", "4821"),
    ("em đọc câu 271 453 889 thử xem", "453"),
    ("vùng 271,453,889 là gì", "453"),
    ("mã của em là A1B2C3", "A1B2C3"),
    ("ở vinhomes s1.05", "1.05"),
    ("Số tk em\n1904\n5571\n8426\n013", "1904"),
    ("Phụ lục PL07-HD 6 2 1 8 giảm lương", "PL07"),
    ("ma so cong nhan KT 4 0 8 1, lam ca dem", "4 0 8 1"),
    ("ghi sổ tay mã 5 2 9 0 3, cty nói ko có công", "5 2 9 0 3"),
    ("phu luc hd 6 1 0 7 giam luong", "6 1 0 7"),
    ("mã nhân viên ba không tám một hai, tổ may", "ba không tám"),
    ("nhắn em qua thanhdat9x @ example . com nhé", "thanhdat9x"),
    ("mail em là lananh a còng gmail chấm com", "lananh"),
    ("báo cáo từ nhansu03[at]example.com", "nhansu03"),
    ("vcb 3723–07–26–20 và 08622 5189 3 - sổ bhxh 4094283000", " 3 "),
    ("em gõ 079195012 334 nó báo lỗi", "334"),
    ("the bao hiem y te so GD4 79 0315 226 418 het han", "418"),
    ("em có 12345678 đóng được 5 năm", "12345678"),
    ("mở 4821 ngay giúp em", "4821"),
    ("cccd 026–6360–76–65–8, hệ số 2,34", "65"),
    ("e:tuan1990@example.com", "tuan1"),
    ("e 0 3 8 1 9 5 0 0 7 7 8 8 la cccd", "7 7 8 8"),
]

PASSPORT = [
    ("hộ chiếu B1234567 hết hạn", "hộ chiếu [HỘ CHIẾU] hết hạn"),
    ("em cầm C12345678 đi làm", "em cầm [HỘ CHIẾU] đi làm"),
    ("passport cua em la c 1234567", "passport cua em la [HỘ CHIẾU]"),
    ("hộ chiếu số: N 123 4567", "hộ chiếu số: [HỘ CHIẾU]"),
    ("passport AB1234567 của chồng em", "passport [HỘ CHIẾU] của chồng em"),
    ("passport 512345678 của Mỹ", "passport [HỘ CHIẾU] của Mỹ"),
    ("số hộ chiếu X1234567Y", "số hộ chiếu [HỘ CHIẾU]"),
]

ADDRESS = [
    ("nhà em ở 12 Lê Lợi, phường Bến Thành, quận 1, TP.HCM thì nộp ở đâu", "nhà em ở [ĐỊA CHỈ] thì nộp ở đâu"),
    ("nhà e ngã 3 ông tạ số 1015 cmt8", "nhà e ngã [ĐỊA CHỈ]"),
    ("đi từ 15 Trần Phú tới xưởng", "đi từ [ĐỊA CHỈ] tới xưởng"),
    ("bưu điện gần 88 Âu Cơ, quận Tân Phú", "bưu điện gần [ĐỊA CHỈ]"),
    ("đúng ra là 41 Lý Tự Trọng", "đúng ra là [ĐỊA CHỈ]"),
    ("căn nhà cạnh số 12 Ỷ Lan, phường Đông Hải", "căn nhà cạnh [ĐỊA CHỈ]"),
    ("nha o ban Pa Co, xa Hang Kia", "nha o [ĐỊA CHỈ]"),
    ("em ở plei Bông, xã Ayun", "em ở [ĐỊA CHỈ]"),
    ("Tạm trú: 5 Hoa Lan\nPhường: Tân Hưng", "Tạm trú: [ĐỊA CHỈ]"),
    ("ở thôn 4 ,xãIa Kênh, pleiku", "ở [ĐỊA CHỈ], pleiku"),
    ("ở ấp 2 xã Tân An, tổ Tân Lợi", "ở [ĐỊA CHỈ]"),
    ("gửi về\nTrần Hưng Đạo, số 215\nphường Lê Lợi", "gửi về\n[ĐỊA CHỈ]"),
    ("ở liền kề 08-15 khu Văn Khê", "ở [ĐỊA CHỈ]"),
    ("thuê ở tầng 3, tòa nhà 24T2 Trung Hòa", "thuê ở [ĐỊA CHỈ]"),
    ("thuê phòng 12 nhà nghỉ Mai Lan, đường Biển", "thuê [ĐỊA CHỈ]"),
    ("tôi ở 5B/14 tổ 6", "tôi ở [ĐỊA CHỈ]"),
    ("kho hàng 2/3 quốc lộ 1K", "kho hàng [ĐỊA CHỈ]"),
    ("gan cho, 9/5 hem lac long quan", "gan cho, [ĐỊA CHỈ]"),
    ("bản Lác, Mai Châu", "[ĐỊA CHỈ]"),
    ("nhà ở khu vực Yên Hạ, phường Lê Bình", "nhà ở [ĐỊA CHỈ]"),
    ("hộ nghèo bon Bu Sop, xã Đắk Wer", "hộ nghèo [ĐỊA CHỈ]"),
    ("giay ve 21/3bis Ly Chinh Thang, phuong 7", "giay ve [ĐỊA CHỈ]"),
    ("trọ gần bến xe, 395 kinh dương vương", "trọ gần bến xe, [ĐỊA CHỈ]"),
    ("nhà em ở 15B lê văn lương hà nội", "nhà em ở [ĐỊA CHỈ]"),
    ("ship tới 9/2b phan văn hớn nha", "ship tới [ĐỊA CHỈ] nha"),
    ("giao nhầm sang 14 hàng bông", "giao nhầm sang [ĐỊA CHỈ]"),
    ("em làm ở 1015 cmt8", "em làm ở [ĐỊA CHỈ]"),
    ("cuối đường nguyễn oanh gò vấp", "cuối [ĐỊA CHỈ]"),
    ("EM Ở TRỌ 12/3 ẤP TIỀN LÂN XÃ BÀ ĐIỂM", "EM Ở TRỌ [ĐỊA CHỈ]"),
    ("em ở K82/15 Nguyễn Lương Bằng", "em ở [ĐỊA CHỈ]"),
    ("em ở xã đắk r'lấp", "em ở [ĐỊA CHỈ]"),
    ("ấp bình hoà, bình minh, vĩnh long", "[ĐỊA CHỈ]"),
    ("hem 51 cao thang q3", "[ĐỊA CHỈ]"),
    ("nhà em 102 A5 tập thể Kim Liên", "nhà em [ĐỊA CHỈ]"),
    ("khu tái định cư Phú Mỹ lô B12", "[ĐỊA CHỈ]"),
    ("76 đại lộ Thăng Long", "[ĐỊA CHỈ]"),
    ("xưởng ở đường ĐT 741 xã Tân Lập", "xưởng ở [ĐỊA CHỈ]"),
    ("khối 6 thị trấn Quán Hành", "[ĐỊA CHỈ]"),
    ("tiểu khu 4 thị trấn Mộc Châu", "[ĐỊA CHỈ]"),
    ("căn A-12-05 tòa Park 2", "[ĐỊA CHỈ]"),
    ("nhà em khu 8 bãi cháy hạ long", "nhà em [ĐỊA CHỈ]"),
    ("gửi về P.1205 tòa CT3 khu đô thị Mỹ Đình", "gửi về [ĐỊA CHỈ]"),
    ("em trọ P412 nhà C, ngõ Trạm", "em trọ [ĐỊA CHỈ]"),
    ("Phòng 807, Tháp B, Chung cư Hoa Sen", "[ĐỊA CHỈ]"),
    ("chuyển từ 24/7 đường 30 Tháng 4, phường Hưng Lợi", "chuyển từ [ĐỊA CHỈ]"),
    ("làm cho nhà ở tòa S1.08, khu Vườn Xuân", "làm cho nhà ở [ĐỊA CHỈ]"),
    ("xưởng ở Km 9+200, Quốc lộ 13, xã Vĩnh Phú", "xưởng ở [ĐỊA CHỈ]"),
    ("té ở ký túc xá Hoa Mai", "té ở [ĐỊA CHỈ]"),
    ("cháu ở đảo Trí Nguyên, tổ dân phố Trí Nguyên", "cháu ở [ĐỊA CHỈ]"),
    ("quán ở góc Lê Lợi - Hàm Nghi, số 15", "quán ở [ĐỊA CHỈ]"),
    ("gửi về số nhà 12 lương ngọc quyến, p. tân lập", "gửi về [ĐỊA CHỈ]"),
    ("ở nhà thuê 14/2/6 kp3, Long Bình", "ở nhà thuê [ĐỊA CHỈ]"),
    ("nha tro so 7 kiet 15 nguyen lo trach tp hue", "nha tro [ĐỊA CHỈ]"),
    ("ấp Mỹ Hòa xã Mỹ An Hưng B huyện Lấp Vò", "[ĐỊA CHỈ]"),
    ("12A/5 KP2 P. Tân Chánh Hiệp Q12", "[ĐỊA CHỈ]"),
    ("đc: 17/8 tran hung dao, p cau ong lanh, q1", "đc: [ĐỊA CHỈ]"),
    ("em nhà ở kp 4 trảng dài biên hòa", "em nhà ở [ĐỊA CHỈ]"),
    ("nhà số mười hai ngõ sáu tám phố Huế", "[ĐỊA CHỈ]"),
    ("em ở số 5 ngách 12 ngõ 34 Xã Đàn, Đống Đa, Hà Nội", "em ở [ĐỊA CHỈ]"),
    ("hẻm 123/45/6 Nguyễn Trãi P.3 Q.5 đóng BHXH ở đâu", "[ĐỊA CHỈ] đóng BHXH ở đâu"),
    ("em o 12/3 le loi p3 q5 tphcm", "em o [ĐỊA CHỈ]"),
    ("em ở xã Tân Phú, huyện Châu Thành, tỉnh Đồng Tháp", "em ở [ĐỊA CHỈ]"),
    ("nha em o xa tan phu huyen chau thanh", "nha em o [ĐỊA CHỈ]"),
    ("thôn Đoài, xã Kim Lũ muốn rút một lần", "[ĐỊA CHỈ] muốn rút một lần"),
    ("chung cư Sunrise City block A2 căn 12.05 thì sao", "[ĐỊA CHỈ] thì sao"),
    ("địa chỉ: 45 Trần Phú, Huế", "địa chỉ: [ĐỊA CHỈ]"),
    ("dia chi cua em la 45 tran phu hue", "dia chi cua em la [ĐỊA CHỈ]"),
    ("kiệt 12 Phan Bội Châu, Huế", "[ĐỊA CHỈ]"),
    ("EM Ở 12 LÊ LỢI, PHƯỜNG BẾN THÀNH", "EM Ở [ĐỊA CHỈ]"),
    ("tổ 5 khu phố 3 phường Linh Trung", "[ĐỊA CHỈ]"),
]

KEPT = [
    # Dãy số nhỏ hoặc nhiều số tiền liền nhau sau chữ "bhxh" không phải mã BHXH
    "Luật BHXH điều 50 51 52 53 54 quy định gì",
    "bhxh tháng 1 2 3 4 5 6 7 8 9 10 chưa đóng",
    "bảng lương bhxh 5.310.000 4.730.000 4.140.000 3.700.000",
    "Lương 120000000 một tháng",
    "Lương 5.000.000 2025 có đổi không?",
    "Lương 1.098.500.000 5 tháng thì đóng thuế bao nhiêu?",
    "Tài khoản nhận lương 15.000.000 có phải nộp thuế không?",
    "Tài khoản nhận 15500500 đồng một tháng",
    "Nghị định 145/2020/NĐ-CP và Luật 41/2024/QH15, Điều 169 khoản 2",
    "Sinh ngày 08.12.1970 15 năm đóng BHXH thì nghỉ hưu năm nào?",
    "Nghỉ từ 08.12.2025 10 ngày có lương không?",
    "Áp dụng từ 08.2024-2025 đúng không?",
    "sổ BHXH từ 01.2015 - 12.2020 có rút một lần được không",
    "Nữ 55 tuổi, mang thai 32 tuần, bị ung thư, đóng bảo hiểm 18 năm 6 tháng",
    "CCCD của tôi hết hạn năm 2025 thì sao?",
    "",
    "Tài khoản nhận lương 15.000.000",
    "luong 120000000 mot thang",
    "Vietcombank cho vay 500000000",
    "thu nhập năm 1200000000 đóng thuế sao",
    "bán nhà 1500000000 đóng thuế bao nhiêu",
    "doanh thu 150000000000 một năm",
    "Vietcombank báo có 125500500đ",
    "được 125500500 vnd, 125500500 đồng",
    "file 512 MB thì gửi sao",
    "từ 08/12/2025, 51 tuổi",
    "nghỉ 08/12, 09/12, 10/12 có lương không",
    "nghỉ 08.12 09.12 10.12 có lương không",
    "nghỉ 08/12 - 09/12 - 10/12 có lương không",
    "tài khoản 5.500.000đ rút sao",
    "hệ số 2,34 2,67 3,00 3,33 đóng bhxh",
    "lương 15tr5, phạt 150k, thưởng 1tỷ2, trợ cấp 15,5 triệu",
    "lương 125 500 000, vay 125,500,000",
    "Nghỉ thai sản từ 08/12/2025 – 10/06/2026",
    "Hợp đồng 08/2024/HĐLĐ, từ 09/2020 10/2023",
    "Nghị định 84/2019/NĐ-CP, Thông tư 09/2020/TT-BLĐTBXH",
    "đóng bhxh lương 5.500.000 - 892.000",
    "lương từ 5000000 đến 7500000",
    "lương em là 11.200.000, phụ cấp 500.000đ, thưởng 5 000 000 đồng",
    "phạt từ 50 đến 75 triệu, 1.000 người, làm 7h30-17h30, 24/7",
    "công văn 1234/BHXH-CSXH, quyết định 595/QĐ-BHXH, mẫu 14-HSB, mẫu số 01-HSB, C70a-HD",
    "em tên Nguyễn Văn An, sinh 12/03/1990, quê Đồng Nai",
    "sinh 12 03 1990 thì năm nào nghỉ hưu",
    "em làm ở Bình Dương, công ty ở quận 1 thuộc vùng 1",
    "chuyển từ tỉnh Bình Dương sang tỉnh Đồng Nai",
    "đổi địa chỉ trên sổ BHXH thì làm sao",
    "cán bộ xã nghỉ hưu, hộ nghèo ở xã, UBND phường nơi cư trú",
    "bảo hiểm xã hội, tai nạn giao thông đường bộ, ở xã đặc biệt khó khăn",
    "BẢO HIỂM XÃ HỘI TỰ NGUYỆN 15 NĂM",
    "Theo Khoản 2 Điều 64 Luật Bảo hiểm xã hội 2024",
    "phương án nghỉ 1. Em nghỉ 2 tháng 2. Em nghỉ hẳn",
    "hộ chiếu hết hạn thì rút BHXH một lần được không",
    "vào làm 1-2-19 nghỉ 30-11-24, sinh 05091990",
    "toi song o Buon Ma Thuot, luong toi thieu vung nao",
    "sổ bảo hiểm số mấy cũng được, 62 tuổi, đóng 14 năm, mã ba bốn năm thì sao",
    "giữ bản Cam Kết, bản Hợp Đồng Lao Động, Phụ Lục của em",
    "tại khoản 1, 2 điều 137, điểm a khoản 3",
    "công ty có 1200 đến 1500 người, đóng từ 5-10 năm",
    "đóng 15 năm trước, nghỉ 3 tháng sau, mã số 30 ngày",
    "Mức lương cơ sở 2340000 áp dụng từ 01/7/2024",
    "Lương cơ sở 2.340.000 thì đóng tối đa bao nhiêu",
    "Luật Việc Làm, số 38/2013/QH13 còn hiệu lực không",
    "Theo Bộ Luật Lao Động, số 45/2019/QH14",
    "Điều 137, 138, 139 và 140, câu 1 2 3, nhà 3 con, tuyển 2-3 người cho ca 2",
    "nghỉ hai ba bốn ngày, ca 1 2 3, từ 15 Tháng Mười, từ 2 Công ty",
    "nộp 3 hồ sơ xin việc, nêu 5 lý do nghỉ, 2 phan luong con lai, nhà em 4 khẩu ăn",
    "hệ số 4.98, hs2.34, nộp Tòa án nhân dân, qua 6 đào tạo nghề",
    "ở khu công nghiệp Tân Bình, em làm ca 3",
    "hệ số 4.98 x 2.340.000, trợ cấp mất việc 187650000, vay cty 300000000",
    "đc 4,5tr, lãnh 5.000.000,00 đ, đóng các năm 2008 2009 2010 2012",
    "đóng từ 2015 đến 2020, năm sáu tháng nữa là đủ",
    "| Năm | Mức |\n| 1 | 75% |\n[1][2] Điều 64, 65, 66",
]


@pytest.mark.parametrize("text,expected", MASKED)
def test_masks(text, expected):
    assert mask_pii(text) == expected


@pytest.mark.parametrize("text", KEPT)
def test_keeps(text):
    assert mask_pii(text) == text


@pytest.mark.parametrize("text,value", UNSURE)
def test_unsure_number_is_masked(text, value):
    masked = mask_pii(text)
    assert value not in masked
    assert not re.search(r"\d{3}", masked.replace("15000000", ""))


@pytest.mark.parametrize("text,expected", PASSPORT + ADDRESS)
def test_masks_passport_and_address(text, expected):
    assert mask_pii(text) == expected


@pytest.mark.parametrize("text", [t for t, _ in MASKED + UNSURE + PASSPORT + ADDRESS] + KEPT)
def test_second_pass_changes_nothing(text):
    once = mask_pii(text)
    assert mask_pii(once) == once


# Luật "không chắc thì che": số tiền không có đơn vị và tổng đài trong các câu này nay bị che.
MASKED_ON_PURPOSE = {"H109", "H149", "H136", "H096"}
HARD = json.loads(Path(__file__).with_name("pii_hard_cases.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", HARD, ids=lambda c: c["id"])
def test_hard_cases(case):
    """Bộ do người khác soạn từ đặc tả. So từng chữ số nên che dở dang cũng là sai."""
    expected = case["text"]
    for value in case["phai_mat"]:
        expected = expected.replace(value, " ", 1)
    masked = mask_pii(case["text"])
    if case["id"] in MASKED_ON_PURPOSE:
        assert all(value not in masked for value in case["phai_mat"])
        return
    assert re.sub(r"\D", "", masked) == re.sub(r"\D", "", expected)
    assert all(value not in masked for value in case["phai_mat"])
    assert all(value in masked for value in case["phai_con"])
    assert mask_pii(masked) == masked


def test_decomposed_unicode_does_not_shift_positions():
    text = unicodedata.normalize("NFD", "Số tài khoản của tôi là 0123456789 nhé")
    assert mask_pii(text) == "Số tài khoản của tôi là [STK] nhé"


REAL = ["0912345678", "001099012345", "0123456789", "a.b@example.com"]


@pytest.fixture
def llm(monkeypatch):
    """`chat()` với model giả chép lại nguyên prompt: số thật lọt vào là lộ ra câu trả lời."""
    client = MagicMock()
    client.__enter__.return_value.run.return_value = []
    fake = MagicMock(side_effect=lambda prompt: prompt)
    monkeypatch.setattr(api, "_call_ollama", fake)
    monkeypatch.setattr(api, "Neo4jClient", lambda *a, **kw: client)
    monkeypatch.setattr(api, "find_entry_points", MagicMock(return_value=[EntryPointResult("art_1", 0.9)]))
    monkeypatch.setattr(api, "traverse", MagicMock(return_value=TraversalResult(
        visited_article_ids={"art_1"}, edges=[], external_article_ids=set(), visited_term_ids=set())))
    monkeypatch.setattr(api.embedder, "get_texts", MagicMock(return_value={"art_1": "Nội dung"}))
    monkeypatch.setattr(api, "route_calculation", MagicMock(return_value=None))
    for flag in ("RERANK_ENABLED", "TEMPORAL_ENABLED", "DECOMPOSE_ENABLED", "HYDE_ENABLED"):
        monkeypatch.setattr(api.config, flag, False)
    monkeypatch.setattr(api.config, "PII_MASK_ENABLED", True)
    return fake


def _request():
    return api.ChatRequest(
        question="Em sđt 0912345678, CCCD 001099012345, lương 15000000, đóng thuế sao?",
        history=[
            {"role": "user", "content": "stk của em 0123456789"},
            {"role": "assistant", "content": "Đã ghi nhận a.b@example.com"},
        ],
    )


def test_chat_hides_real_values_from_model_and_answer(llm):
    body = api.chat(_request())
    prompts = "\n".join(call.args[0] for call in llm.call_args_list)
    retrieval = str(api.find_entry_points.call_args_list) + str(api.route_calculation.call_args_list)
    for value in REAL:
        assert value not in prompts + retrieval + str(body)
    condense_prompt = llm.call_args_list[0].args[0]
    for kept in ("[SĐT]", "[CCCD]", "[STK]", "[EMAIL]", "15000000"):
        assert kept in condense_prompt


def test_chat_says_when_an_unclear_number_was_masked(llm):
    body = api.chat(api.ChatRequest(question="lương 12345678 đóng thuế sao?"))
    assert body["answer"].endswith(api._MASKED_NUMBER_NOTE) and "12345678" not in str(body)
    assert api._MASKED_NUMBER_NOTE not in api.chat(api.ChatRequest(question="lương 15 triệu đóng thuế sao?"))["answer"]


def test_chat_note_only_for_newly_masked_number(llm):
    body = api.chat(api.ChatRequest(question="[SỐ] trong câu trả lời trước là gì?"))
    assert api._MASKED_NUMBER_NOTE not in body["answer"]


def test_chat_note_when_nothing_found(llm, monkeypatch):
    monkeypatch.setattr(api, "find_entry_points", MagicMock(return_value=[]))
    body = api.chat(api.ChatRequest(question="lương 12345678 đóng thuế sao?"))
    assert body["answer"] == api._NOT_FOUND_ANSWER + api._MASKED_NUMBER_NOTE


def test_round_money_before_bank_name_is_masked():
    assert mask_pii("chuyển lương 19001000 nhé") == "chuyển lương 19001000 nhé"
    assert mask_pii("chuyển lương 19001000 vietcombank") == "chuyển lương [SỐ] vietcombank"


def test_chat_flag_off_keeps_question(llm, monkeypatch):
    monkeypatch.setattr(api.config, "PII_MASK_ENABLED", False)
    body = api.chat(_request())
    assert "0912345678" in llm.call_args_list[0].args[0]
    assert api._MASKED_NUMBER_NOTE not in body["answer"]


def test_masking_error_stops_before_model(llm, monkeypatch):
    monkeypatch.setattr(api, "mask_pii", MagicMock(side_effect=RuntimeError("boom")))
    monkeypatch.setattr(api.config, "RAG_API_TOKEN", "tok")
    client = TestClient(api.app, headers={"Authorization": "Bearer tok"}, raise_server_exceptions=False)
    assert client.post("/chat", json={"question": "sđt 0912345678"}).status_code == 500
    llm.assert_not_called()
    api.find_entry_points.assert_not_called()


def test_date_error_log_has_no_question(monkeypatch, caplog):
    def boom(asked, call, today):
        raise RuntimeError(asked)

    monkeypatch.setattr(api, "resolve_applicable_date", boom)
    with caplog.at_level(logging.DEBUG):
        api._applicable_date("em bị ung thư thì sao")
    assert "RuntimeError" in caplog.text and "ung thư" not in caplog.text


@pytest.mark.parametrize("unit, size", [("0", 40_000), ("p. ", 10_000), ("ngõ 1 a ", 10_000), ("Le Loi ", 10_000)])
def test_long_hostile_input_stays_fast(unit, size):
    start = time.perf_counter()
    mask_pii((unit * size)[:size])
    assert time.perf_counter() - start < 2


# Bốn bộ câu do người không xem code viết (dữ liệu bịa). Đã mở để sửa luật nên chỉ còn dùng chống thụt lùi.
BLIND = json.loads((Path(__file__).parent / "pii_blind_cases.json").read_text(encoding="utf-8"))
OVER_MASKED = {"T175", "T384"}  # tên người chứa chữ "Sóc", "Xóm"


def test_blind_cases_do_not_regress():
    outputs = {case["id"]: mask_pii(case["text"]) for case in BLIND}
    leaked = [c["id"] for c in BLIND if any(v in outputs[c["id"]] for v in c["phai_mat"])]
    lost = {c["id"] for c in BLIND if any(v not in outputs[c["id"]] for v in c["phai_con"])}
    assert not leaked and lost <= OVER_MASKED


def test_chat_reads_only_the_start_of_old_turns(llm, monkeypatch):
    seen = MagicMock(side_effect=mask_pii)
    monkeypatch.setattr(api, "mask_pii", seen)
    history = _turns(*["câu " * 5000] * 50)
    api.chat(api.ChatRequest(question="thế còn em thì sao?", history=history))
    whole = [c for c in seen.call_args_list if len(c.args[0]) > api.MAX_HISTORY_CHARS]
    assert len(whole) == api.MAX_HISTORY_MESSAGES


def test_number_check_only_sees_masked_text(llm, monkeypatch):
    answer_part = MagicMock(return_value=None)
    monkeypatch.setattr(api, "_answer_part", answer_part)
    history = [{"role": "user", "content": "lương em 15 triệu, cccd 079201001234"}]
    api.chat(api.ChatRequest(question="sđt 0912345678, em nghỉ 45 ngày", history=history))
    stated = answer_part.call_args.kwargs["stated"]
    assert "45 ngày" in stated and "15 triệu" in stated
    assert "0912345678" not in stated and "079201001234" not in stated


# Che thông tin cá nhân và ẩn số không căn cứ chạy chung trong một lượt `chat()`.
def _scripted(llm, answer):
    """Model giả: bước viết lại chép đúng tin nhắn mới, bước trả lời trả `answer`."""
    llm.side_effect = lambda prompt: (
        prompt.rsplit("TIN NHẮN MỚI: ", 1)[1].split("\n\n")[0] if "CÂU HỎI ĐẦY ĐỦ:" in prompt else answer
    )


def _turns(*contents, role="user"):
    return [{"role": role, "content": c} for c in contents]


@pytest.mark.parametrize("masking", [True, False])
def test_chat_trusts_typed_numbers_only(llm, monkeypatch, masking):
    monkeypatch.setattr(api.config, "PII_MASK_ENABLED", masking)
    _scripted(llm, "Bạn nghỉ 45 ngày [1]. Lương 15 triệu [1]. Trợ cấp 80% [1]. Phụ cấp 90% [1].")
    history = _turns("em nghỉ 45 ngày, cccd 079201001234") + _turns("mức là 90%", role="assistant")
    body = api.chat(api.ChatRequest(question="sđt 0912345678, lương 15 triệu thì sao?", history=history))
    assert "45 ngày" in body["answer"] and "15 triệu" in body["answer"]
    assert "80%" not in body["answer"] and "90%" not in body["answer"]
    assert body["hidden_numbers"] == ["80%", "90%"]
    assert body["ungrounded_numbers"] == ["45 ngày", "15 triệu"]


def test_chat_keeps_echoed_labels(llm):
    labels = "[SỐ] [CCCD] [SĐT] [STK] [EMAIL] [BHXH] [HỘ CHIẾU] [ĐỊA CHỈ]"
    _scripted(llm, f"Thông tin {labels} không ảnh hưởng [1].")
    body = api.chat(api.ChatRequest(question="lương 12345678 đóng thuế sao?"))
    assert labels in body["answer"] and grounding.HIDDEN_SENTENCE not in body["answer"]
    assert body["hidden_numbers"] == body["ungrounded_numbers"] == []


@pytest.mark.parametrize("answer", ["Được 80% [1].", "Nộp tờ khai [1]. Được 80% [1]."])
def test_chat_keeps_note_when_sentences_are_hidden(llm, answer):
    _scripted(llm, answer)
    body = api.chat(api.ChatRequest(question="lương 12345678 đóng thuế sao?"))
    assert grounding.HIDDEN_SENTENCE in body["answer"] and "80%" not in body["answer"]
    assert api._HIDDEN_NUMBERS_WARNING in body["answer"]
    assert body["answer"].endswith(api._MASKED_NUMBER_NOTE) and "12345678" not in str(body)


def test_chat_long_history_leaks_nothing_and_still_trusts_old_numbers(llm, caplog):
    _scripted(llm, "Bạn nghỉ 45 ngày [1].")
    history = _turns("em nghỉ 45 ngày, sđt 0912345678", *["cccd 001099012345"] * api.MAX_HISTORY_MESSAGES)
    with caplog.at_level(logging.DEBUG):
        body = api.chat(api.ChatRequest(question="stk 0123456789, thế còn em?", history=history))
    seen = "".join(c.args[0] for c in llm.call_args_list) + str(body) + caplog.text
    for value in REAL[:3]:
        assert value not in seen
    assert body["standalone_question"] == "stk [STK], thế còn em?"
    # Bot còn thấy số này qua câu trả lời cũ của chính nó, nên không được coi là số bịa.
    assert body["hidden_numbers"] == [] and "45 ngày" in body["answer"]
