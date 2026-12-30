# -*- coding: utf-8 -*-
"""Phần "không chắc thì che" của `mask_pii`: hộ chiếu, địa chỉ, số đọc thành chữ và mọi dãy số còn lại
không nằm trong danh sách an toàn. Luật, số đo và giới hạn: docs/che-thong-tin-ca-nhan.md.

Các hàm `find_*` trả về (đầu, cuối, nhãn). `folded` là câu đã bỏ dấu, chữ thường, dài đúng bằng câu gốc.
"""
from __future__ import annotations

import re

PASSPORT, ADDRESS, UNSURE = "HỘ CHIẾU", "ĐỊA CHỈ", "SỐ"

# --- Hộ chiếu ---
_PASSPORT_WORD = r"(?<![a-z])(?:ho chieu|passport|pasport|pp)(?![a-z])"
_PASSPORT_RE = re.compile(
    rf"{_PASSPORT_WORD}(?:[^a-z\d\]]|(?<![a-z])(?:so|cua|em|toi|minh|anh|chi|vo|chong|con|la|moi|cu|no|number)(?![a-z])){{0,30}}"
    r"(?P<a>(?:[a-z][ .-]?){0,3}\d(?:[ .-]?\d){4,11}[a-z]{0,2})(?![a-z\d])"
    r"|(?<![a-z\d])(?P<b>(?!x )[a-z][ .-]?(?=\d(?:[ .-]?\d){6,7}(?![ .-]?\d))\d{1,8}(?:[ .-]\d{2,4}){0,3})(?!\d)"
)


_PLATE_RE = re.compile(r"(?<![a-z\d])\d\d ?-?[a-z][a-z\d]?[ .-]{0,3}(?:\d{3}[. ]?\d\d|\d{4})(?!\d)")


def find_plates(text: str, folded: str):
    for m in _PLATE_RE.finditer(folded):
        yield *m.span(), UNSURE


def find_passports(text: str, folded: str):
    for m in _PASSPORT_RE.finditer(folded):
        yield *m.span(m.lastgroup), PASSPORT


# --- Địa chỉ ---
# Xét trên câu còn dấu: bỏ dấu thì "phường"/"Phương", "tổ"/"to" lẫn nhau.
_UPPER = "A-Z" + "".join(c for c in map(chr, range(0xC0, 0x1EFA)) if c.isupper())
# Từ chắc chắn không mở đầu hay nối tiếp một tên riêng. Dạng không dấu chỉ ghi từ không trùng tên đường, tên xã
# ("van", "nam", "dong", "co" bị bỏ ra vì có "le van khuong", "co giang").
_STOP = (
    r"hội|bộ|sắt|thủy|nơi|noi|này|đó|khác|khac|nghỉ|nghi(?! (?:lộc|loc|tàm|tam|xuân|xuan|sơn|son)(?!\w))|vùng|đặc|có|không|khong|ko|k|hok|thì|thi|là|la(?! (?:thành|thanh|khê|khe|phù|xuyên|ngà)(?!\w))|và|hoặc|hoac|hay|được|duoc|dc"
    r"|đã|đang|dang|sẽ|se|của|mình|(?<!bình )(?<!binh )minh(?! (?:khai|phụng|phung|châu|chau|mạng|mang)(?!\w))|em|e|tôi|toi|anh|chị|đi|di|đến|den|tới|từ(?! (?:liêm|sơn|dũ)(?!\w))|tu(?! (?:liem|son)(?!\w))|để|de|làm|lam|nào|nao|gì|gi|đâu|dau|ở|o|tại|tai"
    r"|trên|tren|trong|nghèo|ngheo|khó|đóng|muốn|muon|hỏi|bị|bi|cho|với|voi|theo|thuộc|thuoc|nếu|neu|khi|mà|nhưng|nhung|vì|cần|can"
    r"|dây|đảo|cũ|mới|xác|cấp|nhà|nha|số|so|vào|vao|về|ve|phải|phai|nộp|nop|rút|rut|(?<!văn )lương(?! (?:thế|định|ngọc|văn|khánh|đắc|nhữ|hữu|bằng)(?!\w))|bhxh|bhyt|bhtn|sđt|sdt|cccd|cmnd|stk|mst|sinh"
    r"|năm|tháng|(?<!cao )thang|ngày|ngay|tuổi|tuoi|điều|dieu|khoản|khoan|luật|luat|một|mot|người|nguoi|các|cac|những|nhung|nên|nen|vẫn|còn|con"
    r"|xin|nhờ|nho|giúp|giup|ạ|a|nhé|nhe|ơi|oi|rồi|roi|cùng|cung|việc|viec|bảo hiểm|bao hiem|lao động|lao dong|trưởng|viên|bạn|hộ|giờ|gio"
    r"|lần|lan|triệu|trieu|tr|nghìn|nghin|ngàn|ai|mấy|may|ra|công ty|cong ty|cty|sếp|sep|hiện|hien|đăng ký|dang ky|tiền|tien|trợ cấp|tro cap|trả|lối|huyết|hợp pháp|việt nam|nước ngoài"
)
_PLACE = "phường|phuong|phg|xã|xa|huyện|huyen|quận|(?<!long )quan|tỉnh|tinh|thôn|thon|ngõ|ngo|ngách|ngach|hẻm|hẽm|hem|kiệt|kiet|đường|duong|phố|pho|ấp|xóm|xom|tp|tphcm|hcm|block|lầu|lau|tổ|căn|quốc lộ|quoc lo|ql"
_NOT_NAME = r"việt nam|hội|bộ|sắt|thủy|em|tôi|mình|anh|chị|nếu|khi|theo|luật|điều|khoản|nghị|thông|bảo hiểm|công ty|tháng|năm|ngày|cho|nhờ|xin|hỏi|vậy|lương(?! (?:thế|định|ngọc|văn|khánh|đắc|nhữ|hữu|bằng)(?!\w))|trợ|hiện|giờ|còn|và"
_CAP = rf"(?!(?i:{_NOT_NAME}|{_PLACE})(?!\w))[{_UPPER}](?:(?:\w*['’])?\w+|(?<=[ỶÝÔ]))"
_CAPS = rf"{_CAP}(?:[ ]+(?:(?!(?i:em|tôi)(?!\w)|(?i:{_PLACE})(?!\w)[ .]*[\d{_UPPER}])[{_UPPER}](?:(?:\w*['’])?\w+|(?<=[ỶÝÔ]))|\d{{1,2}}(?![\w./])))*"
_LOW = rf"(?!(?i:{_STOP}|{_PLACE})(?!\w))(?:[^\W\d]+['’])?[^\W\d]+(?!\w)"
_LOWS = rf"{_LOW}(?:[ ]+{_LOW}){{0,3}}"
# Sau "huyện", "xã" trong một cụm địa chỉ: chữ đầu gần như chắc là tên ("nhà bè", "cần giờ").
_LOOSE = (
    r"(?!(?i:này|nay|mình|minh|em|tôi|toi|khác|khac|nào|nao|gì|thì|thi|có|nơi|được|duoc|không|khong|ko|muốn|muon|hỏi|bị|đang|đã|là|la|và|va|ở|o)"
    rf"(?!\w))(?:[^\W\d]+['’])?[^\W\d]+(?!\w)(?:[ ]+{_LOW}){{0,3}}"
)
_COUNTED = r"(?i:%|k|đ|tr|triệu|trieu|nghìn|nghin|tỷ|ty|năm|nam(?! ky)|tháng|thang|tuần|tuan|ngày|ngay|giờ|gio|tuổi|tuoi|lần|lan|người|nguoi|khẩu|đứa|thành viên)"
_NUM = rf"(?!\d\d?/\d\d?/(?:19|20)\d\d)(?!\d+(?:[.,]\d+)?[ ]*{_COUNTED}(?!\w))" r"(?:[A-Za-z]-)?[A-Za-z]{0,2}\d{1,4}(?:[A-Za-z]\d{1,2}|[A-Za-z]{0,3})(?:[/.-][A-Za-z]{0,2}\d{1,4}(?:bis|[A-Za-z]{0,2})){0,4}(?![\w]|[./-]\d)"
_WORDS = r"(?i:(?:một|hai|ba|bốn|tư|năm|lăm|sáu|bảy|tám|chín|mười|mươi|trăm|linh|lẻ|mot|bon|sau|bay|tam|chin|muoi|tram)(?:[ ]+|(?!\w))){1,6}"
_LANE = r"(?i:ngõ|ngo|ngách|ngach|hẻm|hẽm|hem|kiệt|kiet|số nhà|so nha|nhà số|nha so|sn(?! ?(?:19|20)\d\d(?!\w)))"
_FINE = (
    r"(?i:đại lộ|dai lo|đường|duong(?! (?:bo|sat|thuy|day|hang|nhien|su)(?!\w))|đg|(?<!thành )(?<!thanh )(?:phố|pho)|thôn|thon|xóm|xom|ấp|ap|(?:buôn|buon)(?! (?:ma|hồ|ho)(?!\w))|sóc|làng(?! nghề)|cụm(?! từ)"
    r"|khối phố|khối|tiểu khu|tieu khu|phum|khu phố|khu pho|kp|khóm|khom|tổ dân phố|to dan pho|tdp|phường|phuong|phg|(?<!thị )(?<!thi )(?:xã|xa(?! hoi))|thị trấn|thi tran|cư xá|cu xa"
    r"|(?:khu )?tập thể|(?:khu )?tap the|ktt|khu dân cư|khu dan cu|kdc)"
)
_COMPLEX = r"(?i:chung cư|chung cu|khu tái định cư|khu tai dinh cu|khu đô thị|khu do thi|kđt|kdt)"
_WEAK = (
    r"(?i:tổ|to|đội|doi|phòng|phong|tầng|tang|lầu|lau|lô|lo|block|căn hộ|can ho|căn|can|toà nhà|tòa nhà|toa nha|tòa|toà|toa|tháp|dãy|liền kề|lien ke|biệt thự|biet thu|shophouse|nhà|nha|khu"
    r"|quốc lộ|quoc lo|ql|tỉnh lộ|tinh lo|tl|(?<!hệ )số|(?<!he )so)"
)
# Tên khu nhà không kèm số: "ký túc xá Hoa Mai", "khu Vườn Xuân", "góc Lê Lợi - Hàm Nghi".
_SITE = r"(?i:ký túc xá|ky tuc xa|ktx|khu|tháp|tòa nhà|toà nhà|toa nha|tòa|toà|toa|nhà nghỉ|nha nghi|khách sạn|khach san|nhà trọ|nha tro|góc|ngã ba|ngã tư|nga ba|nga tu)"
_TOWER = r"(?i:ký túc xá|ky tuc xa|ktx|tòa nhà|toà nhà|toa nha|tòa|toà|toa)[ ]+(?!(?i:án|an|lao|nhân|dân|phúc|sơ|công|cong)(?!\w))"
# Chữ đầu tên đường hay gặp: đủ để hiểu "395 kinh dương vương", "14 hàng bông" là địa chỉ dù viết thường.
_STREET = (
    r"(?i:(?:nguyễn|nguyen|trần|tran|phạm|pham(?! vi)|phan(?=[ ](?:văn|đình|đăng|chu|bội|huy|xích|kế|bá|van|dinh|dang|boi|xich|ke))|huỳnh|huynh|hoàng|hoang|bùi|bui"
    r"|trịnh|trinh|trương|đinh|đặng|lê|võ|vũ|đỗ|hồ(?! sơ)|ngô|dương|lý(?! (?:do|lịch))|tô|tôn(?! (?:giáo|trọng|vinh))|đào(?! tạo)|kinh dương|âu|lạc long|hùng|quang trung"
    r"|điện biên|xô viết|hai bà|bà triệu|hàng(?! (?:hoá|hóa|tháng|năm|ngày|hải|không|loạt|tuần|quý|tồn|xóm|giả|rong|lậu))"
    r"|(?:le|vo|vu|do|ho|ngo|ly|dang|dinh|dao|truong|luong|cao|mai|to|ton|duong|lương|cao|mai)(?=[ ](?:văn|thị|đức|quang|hữu|đình|thế|chí|bá|thắng|van|thi|duc|quang|huu|dinh|the|chi|ba|trong|thanh|thang|hong|dai|loi|duan|lai|thai)(?!\w)))"
    r"[ ]+[^\W\d]+(?!\w)|(?:cách mạng tháng|cach mang thang|cmt)[ ]?(?:8|tám|tam)(?!\w))"
)
_WIDE = r"(?i:quận|quan|huyện|huyen|thị xã|thi xa|thành phố|thanh pho|tp\.?|tỉnh|tinh)"
_J, _GAP = r"[ ]*:?[ ]*", r"(?<!\w)"
# Hết từ, kể cả khi gõ dính tên riêng: "xãIa Kênh".
_LOWER = "a-z" + "".join(c for c in map(chr, range(0xDF, 0x1EFA)) if c.islower())
_EOW = rf"(?:(?![^\W\d])|(?<=[{_LOWER}])(?=[{_UPPER}]))"
_ANY_NAME = rf"(?:{_CAPS}|{_LOWS})"
_STRONG_ITEM = (
    rf"(?:{_LANE}{_J}(?:{_NUM}(?:[ ]+{_ANY_NAME})?|{_CAPS}|{_WORDS})"
    rf"|{_SITE}[ ]+(?!(?i:công|cong|chế|che|kinh)(?!\w))(?={_CAP}[ ]+[{_UPPER}]){_CAPS}|{_TOWER}(?=[^\W\d]+(?!\w)){_CAPS}"
    rf"|(?i:đường|duong)[ ]+(?i:tỉnh|tinh|[a-zđ]{{1,2}})[ ]?\d{{1,4}}(?!\w)|{_FINE}(?!\w)[ ]+{_STREET}(?:[ ]+{_LOW}){{0,3}}"
    rf"|{_FINE}{_EOW}{_J}(?:số[ ]+|so[ ]+)?(?:\d{{1,2}} (?i:tháng|thang) \d{{1,2}}|{_NUM}(?:[ ]+{_CAPS})?|{_CAPS})"
    rf"|{_COMPLEX}(?!\w)[ ]+(?:{_CAPS}|(?!(?i:{_STOP})(?!\w))\w+(?:[ ]+(?!(?i:{_STOP}|block|lầu|lau|tòa|toa|căn)(?!\w))[^\W\d]+(?!\w)){{0,2}})"
    rf"|(?i:phg|p|f|x|tt)\.[ ]?{_ANY_NAME}|(?i:p|f)\.?[ ]?\d{{1,2}}(?!\w))"
)
_CODE = rf"(?:{_NUM}|[{_UPPER}]\d*(?!\w))"
_WEAK_ITEM = rf"(?:{_WEAK}(?!\w)[ ]*{_CODE}|(?i:p|ph)\.?[ ]?\d{{3,4}}[A-Za-z]?(?!\w)|(?i:km)[ ]?\d{{1,4}}(?:[ ]?\+[ ]?\d{{1,3}})?(?!\w))"
_HOUSE = rf"(?<![\d][ .,/–—-])(?:(?i:số|so)[ ]+)?(?<![\w./-]){_NUM}[ ,]+"
_ANY_ITEM = (
    rf"(?:(?i:tp\.? ?hcm|hcm|sg|hn|sài gòn|sai gon|hà nội|ha noi)(?!\w)|{_STRONG_ITEM}|(?:{_FINE}|{_WIDE}){_EOW}{_J}(?:{_NUM}|{_CAPS}|{_LOOSE})|(?i:p|q|h|x)[ ]+{_LOOSE}|(?i:tổ|đội|xứ|làng|bản|plei)[ ]+{_CAPS}|{_WEAK_ITEM}"
    rf"|(?i:(?:q|h|tx)(?:\.[ ]?|[ ]?(?=\d)))(?:\d{{1,2}}(?!\w)|{_ANY_NAME}))"
)
_NOT_COUNT = (
    r"(?i:điều|dieu|khoản|khoan|điểm|diem|tháng|thang|năm|nam|ngày|ngay|thứ|thu|mục|muc|bậc|bac|chương|quý|quy|lần|lan"
    r"|quận|quan|q|phường|phuong|p|huyện|vùng|vung|khu|đủ|du|được|duoc|đóng|dong|hơn|hon|gần|gan|khoảng|có|co|nghỉ|nghi|là|từ|đến)"
)
# Số đi liền "đường", "ngõ", "phường"... thì các từ này không còn báo số đếm: "chuyển từ 12/5 đường...".
_SOFT_COUNT_RE = re.compile(r"(?i:đủ|du|được|duoc|đóng|dong|hơn|hon|gần|gan|khoảng|có|co|nghỉ|nghi|là|từ|đến|ngay)[ ]*$")
_HOUSE_THEN_RE = re.compile(rf"{_NUM}[ ,]+(?:(?:{_LANE}|{_FINE})(?!\w)|(?i:quốc lộ|quoc lo|ql|tỉnh lộ|tinh lo|tl)[ ]*\d|{_STREET}|{_CAP}[ ]+[{_UPPER}])")
_VILLAGE = r"(?i:bản|làng|buôn|plei|phum|sóc)(?!(?i: (?:án|hợp|cam|thân|sao|chính|gốc|kê|tường|quyền))(?!\w))"
_AT = r"(?i:(?<!\w)(?:ở|o|tại|tai|nhà|nha|trọ|tro|sống|song|trú|tru|quê|que|về|ve)(?:[ ]+(?:em|e|mình|minh|tôi|toi|tui|cháu|chau|mẹ|me|bố mẹ|bo me)(?!\w))?)"
_SEED_RE = re.compile(
    "|".join((
        # số nhà + (ngõ, đường, quốc lộ...) hoặc + tên đường viết hoa, hoặc tên viết thường mà ngay sau có quận/phường
        rf"{_HOUSE}(?:{_WEAK_ITEM}[ ,-]+)*(?:{_STRONG_ITEM}|{_FINE}(?!\w){_J}{_LOWS})",
        rf"{_HOUSE}(?i:quốc lộ|quoc lo|ql|tỉnh lộ|tinh lo|tl)[ ]*\d{{1,3}}[A-Za-z]?(?!\w)",
        rf"(?<!\w)(?i:số|so)[ ]+{_NUM}[ ]+{_CAPS}",
        rf"{_HOUSE}(?={_CAP}[ ]+[{_UPPER}]){_CAPS}",
        rf"{_GAP}(?<![Ll]uật ){_CAP}(?:[ ]+{_CAP}){{1,4}},[ ]*(?i:số|so)[ ]+(?!\d+/(?:19|20)\d\d/){_NUM}",
        rf"{_HOUSE}{_STREET}(?:[ ]+{_LOW}){{0,3}}",
        rf"(?<![\w./-])(?=[\w-]{{1,12}}/){_NUM}[ ,]+(?:(?:{_FINE}|{_LANE})(?!\w){_J}{_LOOSE}|{_WEAK_ITEM})",
        rf"(?:{_AT}[ ]+(?P<v>{_VILLAGE}[ ]+{_CAPS})|{_GAP}(?P<u>{_VILLAGE}[ ]+{_CAPS},[ ]*{_CAPS}))",
        rf"(?<!\w)(?i:nhà|nha|quê|que)[ ]+(?i:em|e|mình|minh|tôi|toi)[ ]+(?P<w>{_WEAK_ITEM}[ ]+{_LOW}[ ]+{_LOWS})",
        rf"{_HOUSE}{_LOWS}[ ,-]+{_ANY_ITEM}",
        rf"{_AT}[ ]+(?P<x>(?:(?i:số|so)[ ]+)?{_NUM}[ ]+{_LOWS})",
        rf"{_GAP}{_STRONG_ITEM}",
        rf"{_GAP}(?i:căn hộ|can ho|căn|can|phòng)[ ]+[{_UPPER}\d][\w.-]*\d[ ]+{_CAP}[ ]+{_CAPS}",
        rf"{_AT}[ ]+(?P<y>{_FINE}(?!\w){_J}{_LOWS})",
        rf"{_GAP}{_FINE}(?!\w){_J}{_LOWS}[ ,-]+{_ANY_ITEM}",
        rf"{_GAP}(?i:ấp|thôn|xóm|khóm|phường|buôn|thon|xom|khom|phuong)[ ]+{_LOWS},[ ]*{_LOW}[ ]+{_LOW}(?=[ ]*(?:[,.;?!\n]|$))",
        rf"{_GAP}{_WEAK_ITEM}[ ,-]+(?:{_STRONG_ITEM}|{_WEAK_ITEM})",
    ))
)
_MORE_RE = re.compile(rf"\s*[,;/–-]?\s*{_ANY_ITEM}|[ ]*[,–-]?[ ]*(?:{_NUM}[ ]+)?{_CAPS}"
    rf"|[ ,-]+{_STREET}(?:[ ]+{_LOW}){{0,3}}"
    rf"|[ ]+{_NUM}(?=[ ]*(?:[,.;?!\n]|$|{_ANY_ITEM}))"
    rf"|(?:[ ]+{_LOW}){{1,4}}(?=\s*(?:[,.;?!\n]|$|[,–-]?\s*{_ANY_ITEM}))"
    rf"|,[ ]*{_LOW}(?:[ ]+{_LOW}){{1,2}}(?=[ ]*(?:[,.;?!\n]|$))"
)
# Phần đứng ngay trước: "12A/5 KP2 | P. Tân Chánh Hiệp", "ở Lê Lợi | số 12".
_LEFT_RE = re.compile(
    rf"(?:{_AT}[ ]+(?P<a>{_CAPS}[ ,-]+)|(?<![\w./-])(?P<b>(?:(?i:bản|ban(?! giam)|bon|plei|plây|phum|làng|lang|khu vực|khu vuc|khu|chợ|đảo)[ ]+{_CAPS}|[A-Za-z]{{0,3}}\d[\w./-]{{0,9}})[ ,-]+))$"
)
_STATED_RE = re.compile(
    rf"(?i:địa chỉ|dia chi|(?<!\w)(?:đ/?c|d/?c)|thường trú|thuong tru|tạm trú|tam tru|hộ khẩu|ho khau)"
    rf"(?:[ ]+(?!(?i:là|la|ở|o|tại|tai)(?!\w))\w+){{0,5}}[ ]*(?::|(?i:(?:là|la)?[ ]*(?:ở|o|tại|tai)|là|la)(?!\w)|(?<=c)[ ]*(?=\d))[ :]*"
    rf"(?P<z>(?:{_ANY_ITEM}|{_NUM}|{_ANY_NAME})(?:[ ]*[,–-]?[ ]*(?:{_ANY_ITEM}|{_NUM}|{_CAPS}|{_LOW}))*)"
)


def find_addresses(text: str, folded: str):
    letters = [c for c in text if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) > 0.6 * len(letters) and len(text.lower()) == len(text):
        text = text.lower()  # viết hoa cả câu thì chữ hoa không còn báo tên riêng
    pos, found = 0, {_STATED_RE: None, _SEED_RE: None}
    while True:
        for regex, m in list(found.items()):
            if m is None or m.start() < pos:
                if m := regex.search(text, pos):
                    found[regex] = m
                else:
                    del found[regex]
        seeds = list(found.values())
        if not seeds:
            return
        m = min(seeds, key=lambda s: s.start(s.lastgroup or 0))
        start, end = m.span(m.lastgroup or 0)
        while left := _LEFT_RE.search(text, max(pos, start - 60), start):
            if re.search(rf"(?<!\w){_NOT_COUNT}[ ]*$", text[:left.start(left.lastgroup)][-12:]):
                break
            start = left.start(left.lastgroup)
        before = text[max(0, start - 12):start]
        if (
            text[start].isdigit()
            and re.search(rf"(?<!\w){_NOT_COUNT}[ ]*$", before)
            and not (_SOFT_COUNT_RE.search(before) and _HOUSE_THEN_RE.match(text, start))
        ):
            pos = start + 1
            continue
        while more := _MORE_RE.match(text, end):
            end = more.end()
        pos = end
        yield start, end, ADDRESS


# --- Số đọc thành chữ: "không chín một hai ba bốn" ---
_SPOKEN = r"(?:(?:khong|mot|hai|ba|bon|tu|nam|lam|sau|bay|bẩy|tam|chin|linh|le)(?! (?:tuoi|thang|trieu|nghin|ngan|ngay|dong|nguoi|lan|gio)(?![a-z]))|\d{1,4}(?! ?(?:tuoi|nam(?! (?:khong|mot|hai|ba|bon|tu|nam|lam|sau|bay|tam|chin)(?![a-z]))|thang|trieu|tr|k|ngay|nguoi)(?![a-z])))"
_SPOKEN_CODE_RE = re.compile(
    rf"(?<![a-z])(?:ma|(?<!he )so|cccd|cmnd|the|stk|sdt|otp|pin)(?: (?:nhan vien|nv|the|ho so|hop dong|em|toi|la|cua|xac nhan|cham cong)){{0,4}}:? (?P<v>{_SPOKEN}(?:[ ,.-]+(?:{_SPOKEN}|muoi|moc|mot|ich|[a-z](?![a-z]))){{3,}})(?![a-z\d])"
)
_SPOKEN_RE = re.compile(rf"(?<![a-z\d]){_SPOKEN}(?:[\s.,-]+{_SPOKEN}){{3,}}(?![a-z\d])")


def find_spoken(text: str, folded: str):
    code_ends = []
    for m in _SPOKEN_CODE_RE.finditer(folded):
        if len(re.findall(r"[a-z]+", m.group("v"))) >= 3:
            code_ends.append(m.end())
            yield *m.span("v"), UNSURE
    for m in _SPOKEN_RE.finditer(folded):
        if any(m.start() < end <= m.end() for end in code_ends):
            continue
        said = re.sub(r"(?:tu )?nam (?:19|20)\d\d(?!\d)", " ", m.group())
        words, digits = len(re.findall(r"[a-z]+", said)), len(re.findall(r"\d", said))
        if words >= 3 and words + digits >= (8 if digits else 6):
            yield *m.span(), UNSURE


# --- Quét cuối: số nào không chắc an toàn thì che ---
_N = r"(?:\d{1,3}\.\d{3}|\d{1,4}(?:[.,]\d{1,2})?)"
_MONEY_N = r"(?:[1-9]\d{0,2}(?:(?:\.\d{3}){1,5}|(?:,\d{3}){1,5})(?:[.,]\d{1,2})?(?![.,]?\d)|[1-9]\d{0,2}(?: \d{3}){1,4}|\d{1,12}(?:[.,]\d{1,3})?)"
# Hai nhóm 4 chữ số nối bằng gạch ("1234-5678 người") là mã; khoảng số thật thì có chữ "đến".
_TO_WORD = r"\s*(?:den|toi|len|xuong|va|hoac|hay)\s*"
_TO = r"\s*(?:[-–/]|den|toi|len|xuong|va|hoac|hay)\s*"
_DONG = r"(?:vnd|dong|d|vnđ|usd|do la|₫|\$)(?![a-z])(?! ?(?:nai|thap|hoi|y|nghiep|thoi|phuc)(?![a-z]))"
_BIG = r"(?:(?:k|tr|trieu|ty|ti|nghin|ngan(?! hang)|cu|chai)(?![a-z])|(?:tr|ty|trieu)\d{1,3}(?![a-z\d]))"
_UNIT = (
    r"(?:nam(?!(?<=\d{4} nam) (?:ngoai|nay|truoc|sau))|thang(?!(?<=\d{4} thang) (?:nay|truoc|sau))|tuan(?!(?<=\d{4} tuan) (?:nay|truoc|sau))|ngay(?!(?<=\d{4} ngay) (?:mai|nay|hom))|gio|phut|tieng|buoi|lan|nguoi(?! ta)|tuoi|nhan vien|lao dong|cong nhan|chau|bac"
    r"|suat|ho gia dinh|doanh nghiep|m2|km|kg)(?![a-z])"
)
# Trùng với từ thường gặp ("cho anh", "nha em", "con số") nên chỉ là đơn vị của số tới 3 chữ số.
_LOOSE_UNIT = r"(?:cong|ca|con|cai|nha|cho|dieu|khoan|ho|h|p)(?![a-z])"
_D, _M, _Y = r"(?:0?[1-9]|[12]\d|3[01])", r"(?:0?[1-9]|1[0-2])", r"(?:19|20)\d\d"
_LEGAL_TYPE = r"(?:nd|qh|tt|qd|nq|ct|cv|vbhn|l-ctn|ubtvqh|pl|bhxh|bldtbxh|btc|byt|bnv|cp|ttlt|kh|tb|hd-bhxh)"
_MONEY_WORD = (
    r"(?:luong|thu nhap|doanh thu|muc|tro cap|phu cap|so tien|tiet kiem|thuong|phat|vay|no|coc|thue|tong|dong|tra|mua|ban|nhan|tien|duoc|lai)"
)
_MONEY_FILLER = r"(?:[ \n:=]|(?<![a-z])(?:la|em|cua|toi|minh|muc|co ban|thang|moi|hang|khoang|tam|tu|duoc|dong|bhxh|chi|con|len|hien tai|hien|nay|gross|net|thuc nhan|nha|dat|xe|anh|cu)(?![a-z]))"
_ROUND = r"(?:[1-9]\d{0,2}(?:\.\d{3}){1,2}(?<=000)|[1-9]\d{0,2}(?:,\d{3}){1,2}(?<=000)|[1-9]\d{0,2}(?: \d{3}){1,2}(?<=000)|[1-9]\d{3,7}(?<=000)|[1-9][\d.,]{4,14}(?<=00[.,]000|.00000))"
# Tròn chục nghìn: dấu hiệu đủ mạnh để từ tiền chỉ cần ở cùng vế câu, hoặc số đã tách nhóm bằng chấm/phẩy.
_VERY_ROUND = r"(?:[1-9]\d{0,2}(?:\.\d{3}){1,3}(?<=0\.000)|[1-9]\d{0,2}(?:,\d{3}){1,3}(?<=0,000)|[1-9]\d{0,2}(?: \d{3}){1,3}(?<=0 000)|[1-9]\d{4,11}(?<=0000))"
_GROUPED_ROUND_RE = re.compile(
    r"(?<!\d)(?<!\d[ .,/-])(?:[1-9]\d{0,2}(?:\.\d{3}){1,3}(?<=0\.000)|[1-9]\d{0,2}(?:,\d{3}){1,3}(?<=0,000))(?!\d|[ .,-]{1,2}\d)"
)
_END = r"(?![\d]|[.,/-]\d)"
_SAFE = [re.compile(p) for p in (
    # số hiệu văn bản, mẫu biểu
    rf"(?<![\d./-])\d{{1,5}}[/-](?:{_Y}[/-])?{_LEGAL_TYPE}[a-z\d]*(?:-[a-z]+\d*)*",
    r"(?<![a-z])(?:nghi dinh|nd|thong tu|tt|quyet dinh|qd|nghi quyet|nq|cong van|cv|luat|van ban|qh)(?: so)? ?\d{1,4}(?:/(?:19|20)\d\d)?(?![\d]|[./-]\d)",
    r"(?<![a-z])mau(?: so)? ?[a-z]{0,2}\d{1,3}[a-z]?(?:-[a-z]+)*(?![\d])",
    r"(?<![a-z])(?:dieu|(?<!tai )khoan|chuong|thang|quy) ?\d{1,3}(?: ?[–-] ?\d{1,3}(?! ?[ –-]\d))?(?:(?: ?[,–-] ?| va | )\d{1,2}(?![\d./]))*(?![\d]| ?[ ,.–-] ?\d{3})",
    # Từ hay gặp ngoài văn bản luật: danh sách cách nhau bằng dấu cách chỉ nhận vài số.
    r"(?<![a-z])(?:diem|muc|phan|phu luc|cau|bac|vung|trang|buoc) ?\d{1,3}(?: ?[–-] ?\d{1,3}(?! ?[ –-]\d))?(?:(?: ?[,–-] ?| va )\d{1,2}(?![\d./])| \d{1,2}(?![\d./])(?!(?: \d\d?){3}))*(?![\d]| ?[ ,.–-] ?\d{3}| \d\d? \d)",
    r"(?<![a-z])dieu ?\d{1,3}(?:(?: ?, ?| va )\d{1,3}(?![\d./]))*(?![\d]|[ .–-]\d{3})",
    # ngày, tháng, năm, giờ
    rf"(?<!\d)(?<!\d[./-]){_Y}-{_M}-{_D}{_END}",
    rf"(?<!\d)(?<!\d[./-]){_D}([./-]){_M}\1{_Y}{_END}",
    rf"(?<!\d)(?<!\d[ ./-]){_D} {_M} {_Y}(?![ ./-]?\d)",
    rf"(?<!\d)(?<!\d[./-]){_M}[./-]{_Y}(?: ?[–-] ?(?:{_M}[./-])?{_Y})?{_END}",
    rf"(?<!\d)(?<!\d[ ./-])(?:{_D} ?[,-] ?){{0,6}}{_D}/{_M}{_END}",
    rf"(?<![a-z])(?:ngay|tu|nghi|den|hom)(?: {_D}\.{_M}(?![\d]|\.\d),?)+",
    r"(?<!\d)(?<!\d[ .-])\d{1,2} ?(?:h|g|gio|:) ?[0-5]\d(?!\d)",
    r"(?<!\d)24/7(?!\d)",
    rf"(?<![a-z])(?:sinh|sn|ngay|tu|den|lam|nghi|cap|het han|vao)(?: ngay| lam)? {_D}(?:([./-]){_M}\1\d\d|[01]\d{_Y})(?!\d|[./-]\d)",
    rf"(?<![a-z])nam {_Y}(?:(?:[ ,-]| va ){{1,3}}{_Y})*(?!\d|[./-]\d)",
    rf"(?<!\d)(?<!\d[ .,/-]){_Y}(?:{_TO}{_Y})?(?![ .,/-]{{0,2}}\d|\n\d{{3}})",
    # tiền có đơn vị
    rf"(?<![\d])(?<!\d[ .,-]){_MONEY_N}(?:{_TO}{_MONEY_N})? ?{_DONG}",
    rf"(?<![\d])(?<!\d[.,-])(?:\d{{1,3}}|(?<!\d )\d{{1,5}})(?:[.,]\d{{1,3}})?(?:{_TO}\d{{1,5}}(?:[.,]\d{{1,3}})?)? ?{_BIG}",
    # đại lượng: "2-3 ngày", "15 năm", "75%"
    rf"(?<!\d)(?<!\d[ .,/-])(?:(?:\d{{1,3}}{_TO}){{0,3}}|(?:{_N}{_TO_WORD}|\d{{1,3}}(?:\.\d{{3}})?{_TO})?){_N} ?(?:%|phan tram(?![a-z])|{_UNIT})",
    rf"(?<!\d)(?<!\d[ .,/-])(?:\d{{1,2}}{_TO})?\d{{1,3}}(?:[.,]\d{{1,2}})? ?{_LOOSE_UNIT}",
    rf"(?<=\d[ .,/-])\d{{1,2}}(?:[.,]\d{{1,2}})? ?(?:%|{_UNIT})",
    r"(?<![a-z])(?:he so|ty le|gap)[ a-z:]{0,12}(?: ?\d{1,2}[.,]\d{1,2}(?![\d]|[.,]\d))+",
    r"(?<![a-z\d])(?<!\d[ .,/-])(?:hs|x)?\d{1,2}[.,]\d{1,2}(?![\d]| ?[.,/-] ?\d| \d)",
)]
# Tiền tròn nghìn không ghi đơn vị, đứng sát từ tiền.
_ROUND_MONEY_RE = re.compile(rf"(?<![a-z]){_MONEY_WORD}(?![a-z]){_MONEY_FILLER}{{0,8}}(?P<v>{_ROUND}(?:{_TO}{_ROUND}|[ ,\n]{{1,2}}{_ROUND})*)(?:{_END}|(?=/\d{{1,2}} ?(?:thang|nguoi|ng|ngay)))")
_MONEY_CLAUSE_RE = re.compile(
    rf"(?<![a-z]){_MONEY_WORD}(?![a-z])[a-z :\n]{{0,25}}?(?<![a-z\d])(?P<v>{_VERY_ROUND}){_END}"
    rf"|(?<!\d)(?<!\d[ .,/-])(?P<w>{_VERY_ROUND})(?= (?:la )?(?:tien |muc )?(?:luong|thu nhap|tro cap|phu cap)(?![a-z]))"
)
_ID_NEAR_RE = re.compile(
    r"(?<![a-z])(?:[a-z]*bank|ngan hang|vietcom|techcom|bidv|vcb|tcb|mb|acb|vib|shb|ocb|msb|scb|stk|tk|tai khoan|(?<!he )(?<!luong co )so|ma|the|cccd|cmnd|can cuoc|chung minh|mst|sdt"
    r"|dien thoai|goi|zalo|ho chieu|passport)(?![a-z])"
)
_BANK_AFTER_RE = re.compile(r"[\s,.:()-]*(?:(?:o|cua|tai|nh|ngan hang) )?(?:[a-z]*bank|vietcom|techcom|bidv|vcb|tcb|mb|acb|vib|shb|ocb|msb|scb|stk|tk)(?![a-z])")
_CODE_WORD_RE = re.compile(
    r"(?<![a-z])(?:ma(?: so)?(?: (?:nhan vien|nv|ho so|tra cuu|khach hang|bao mat|pin|xac nhan|otp|don|hop dong|the|cham cong|bien nhan))+"
    r"|ma so|msnv|manv|mnv|ho so(?: so| ma)|so ho so|(?:hop dong|hd|hdld)(?: lao dong)? so|so hop dong|so(?: the| so| seri| hieu| may)|seri|bien so|bien xe"
    r"|otp|pin|cvv|cvc|mat khau|pass|passport|ho chieu|cccd|cmnd|cmt|can cuoc|stk|so tai khoan|mst|sdt|so cuoi|duoi)"
    r"(?:[ :.#-]|(?<![a-z])(?:cua|em|toi|minh|anh|chi|la|so|cu|moi|vo|chong)(?![a-z])){0,12}"
    r"(?P<v>[a-z]{0,5}\d[a-z\d]*(?:[^\w\s\]\[]{1,2}[a-z\d]+| \d+)*)"
)
_COUNT_AFTER_RE = re.compile(r" ?(?:nam|thang|ngay|lan|tuoi|trieu)(?![a-z])")
_GROUP_RE = re.compile(r"(?:[a-z]{1,4}[-./])?[a-z]*\d[a-z\d]*(?:[^\w\[\]]{1,3}[a-z]{0,2}\d[a-z\d]*)*")
_BLANK = "\x00"
# Bỏ dấu thì "đóng" giống "đồng", "ngay" giống "ngày": câu có dấu thì đơn vị phải viết đúng dấu.
_UNIT_SPELLING = {"dong": "đồng", "ngay": "ngày", "nam": "năm", "thang": "tháng", "lan": "lần", "cong": "công", "tuan": "tuần", "cu": "củ", "ty": "tỷ", "ti": "tỉ"}
_UNIT_WORD_RE = re.compile(rf"(?<![a-z])(?<!lao )(?:{'|'.join(_UNIT_SPELLING)})(?![a-z])")
_VERB_AFTER_NUMBER = {"ngay", "lan"}  # không dấu vẫn là từ khác trong câu có dấu


def find_unsure(text: str, folded: str):
    chars = list(folded)

    def blank(start: int, end: int) -> None:
        chars[start:end] = _BLANK * (end - start)

    for m in re.finditer(r"(?<![a-z\d])(?:[a-z]\d+){3,}(?![a-z\d])", folded):  # "a1b2c3d4"
        blank(*m.span())
        yield *m.span(), UNSURE
    for m in _CODE_WORD_RE.finditer("".join(chars)):
        value = m.group("v")
        if re.fullmatch(rf"{_D}[./-]{_M}[./-]{_Y}|\d\d?", value):
            continue
        start, end = m.span("v")
        if _COUNT_AFTER_RE.match(folded, end):  # "mã số 30 ngày"; "otp 4821 lần nữa" thì vẫn là mã
            end = start + len(re.sub(r" \d{1,3}$", "", value))
            if len(re.findall(r"\d", folded[start:end])) < 4:
                continue
        blank(start, end)
        yield start, end, UNSURE
    for m in _ROUND_MONEY_RE.finditer("".join(chars)):
        if not _BANK_AFTER_RE.match(folded, m.end()):
            blank(*m.span("v"))
    for regex in (_MONEY_CLAUSE_RE, _GROUPED_ROUND_RE):
        for m in regex.finditer("".join(chars)):
            start, end = m.span(m.lastgroup or 0)
            if not _BANK_AFTER_RE.match(folded, end) and not _ID_NEAR_RE.search(folded, max(m.start(), start - 25) if m.lastgroup else max(0, start - 15), start):
                blank(start, end)
    if re.search(r"[^\x00-\x7f]", text):
        for m in _UNIT_WORD_RE.finditer(folded):
            written = text[m.start():m.end()].lower()
            if written != _UNIT_SPELLING[m.group()] and (written != m.group() or written in _VERB_AFTER_NUMBER):
                chars[m.start():m.end()] = "#" * len(written)
    for safe in _SAFE:
        for m in safe.finditer("".join(chars)):
            blank(*m.span())
    for m in _GROUP_RE.finditer("".join(chars)):
        group = m.group()
        parts = re.findall(r"\d+", group)
        total = sum(map(len, parts))
        small_list = total < 6 and all(len(p) <= 2 for p in parts)  # "2, 3 và 5"
        room = re.match(r"(?!hs|x)[a-z]{1,2}-?\d{1,2}[.-]\d\d(?!\d)", group)  # "s1.05", "a-12-05"
        spaced = re.search(r"(?<!\d)\d(?: \d){3,}(?!\d)", group)  # "5 2 9 0 3"
        if total >= 4 and not small_list or spaced or room or re.match(r"0\d\d", group):
            chars[m.start():m.end()] = "]" * len(group)
            yield *m.span(), UNSURE
    # Đuôi còn sót ngay sau chỗ đã che: "[ID] 334".
    for m in re.finditer(r"(?<=\])[ .–-]{1,2}(\d{1,4}(?:[ .–-]{1,2}\d{1,4})*)(?![a-z\d])", "".join(chars)):
        yield *m.span(1), UNSURE
    # Đầu mã đứng ngay trước chỗ đã che: "PL03-HD [SỐ]".
    for m in re.finditer(r"(?<![\w./-])[a-z]{1,4}\d{1,4}(?:[-/][a-z\d]{1,5})*(?=[ .–-]{1,2}\])", "".join(chars)):
        yield *m.span(), UNSURE
