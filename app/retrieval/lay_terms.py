# -*- coding: utf-8 -*-
"""Tu dien "loi thuong -> thuat ngu luat" (query expansion).

Nguoi lao dong hoi "nghi khong phep", luat viet "tu y bo viec ... khong co ly
do chinh dang" -> dense retrieval truot (loi that, demo 2026-12-10). Ghep
thuat ngu luat vao cau hoi TRUOC khi embed/rerank/prompt de bac cau tu vung.
Khop khong dau + khong phan biet hoa thuong (nguoi dung hay go khong dau).

Moi thuat ngu ve phai CO THAT trong corpus (kiem bang cach grep data/raw) -
khong them thuat ngu tu nghi ra.
"""
from __future__ import annotations

import re
import unicodedata

# key: cach noi doi thuong (nhieu bien the) -> cac cum thuat ngu trong van ban luat
LAY_TERMS: dict[tuple[str, ...], tuple[str, ...]] = {
    ("nghỉ không phép", "nghỉ không xin phép", "nghỉ ngang không báo"): (
        "tự ý bỏ việc", "không có lý do chính đáng", "sa thải", "nghỉ không hưởng lương"),
    ("nghỉ phép", "phép năm", "ngày phép"): ("nghỉ hằng năm",),
    ("xin nghỉ việc riêng", "nghỉ việc riêng", "đám cưới", "đám tang"): ("nghỉ việc riêng",),
    ("đuổi việc", "bị đuổi", "cho thôi việc", "cho nghỉ việc"): (
        "sa thải", "đơn phương chấm dứt hợp đồng lao động"),
    ("xin nghỉ việc", "tự nghỉ việc", "nghỉ ngang", "muốn nghỉ việc"): (
        "đơn phương chấm dứt hợp đồng lao động", "báo trước"),
    ("lương tháng 13", "thưởng tết"): ("thưởng",),
    ("tăng ca", "làm thêm"): ("làm thêm giờ",),
    ("ca đêm", "làm đêm"): ("làm việc vào ban đêm",),
    ("giấy khám", "giấy nghỉ ốm", "giấy bệnh viện", "giấy ra viện"): (
        "giấy chứng nhận nghỉ việc hưởng bảo hiểm xã hội", "chế độ ốm đau"),
    ("nghỉ ốm", "bị ốm", "đau ốm"): ("chế độ ốm đau",),
    ("con ốm", "con bị ốm", "con bệnh", "chăm con ốm"): ("chăm sóc con", "ốm đau"),
    ("sinh con", "có bầu", "mang thai", "bầu bí", "nghỉ sinh"): ("chế độ thai sản", "thai sản"),
    ("khám thai",): ("khám thai",),
    ("sảy thai", "sẩy thai", "phá thai"): ("sẩy thai",),
    ("tiền thuốc", "viện phí", "tiền khám", "chi phí khám"): (
        "mức hưởng bảo hiểm y tế", "chi phí khám bệnh, chữa bệnh"),
    ("sổ bảo hiểm", "sổ bhxh"): ("sổ bảo hiểm xã hội",),
    ("chốt sổ",): ("xác nhận thời gian đóng bảo hiểm xã hội",),
    ("rút bảo hiểm", "rút bhxh", "rút sổ", "lấy bảo hiểm một lần"): ("bảo hiểm xã hội một lần",),
    ("về hưu", "nghỉ hưu", "lương hưu"): ("lương hưu", "tuổi nghỉ hưu"),
    ("hưu non", "nghỉ hưu sớm"): ("nghỉ hưu", "giảm tỷ lệ hưởng lương hưu"),
    ("thất nghiệp", "mất việc"): ("trợ cấp thất nghiệp", "bảo hiểm thất nghiệp"),
    ("tiền nghỉ việc", "trợ cấp nghỉ việc", "đền bù nghỉ việc"): (
        "trợ cấp thôi việc", "trợ cấp mất việc làm"),
    ("không đóng bảo hiểm", "trốn đóng", "nợ bảo hiểm", "không đóng bhxh"): (
        "trốn đóng", "chậm đóng", "bảo hiểm xã hội bắt buộc"),
    # KHONG co "phat tien": de nham voi cong ty bi NHA NUOC phat (ND 12/2022).
    ("trừ lương", "cắt lương", "phạt trừ lương"): ("khấu trừ tiền lương", "phạt tiền, cắt lương"),
    ("nợ lương", "chậm lương", "không trả lương", "giam lương"): ("trả lương", "trả lương chậm"),
    ("lương tối thiểu", "lương thấp nhất"): ("mức lương tối thiểu",),
    ("hợp đồng thời vụ", "làm thời vụ"): ("hợp đồng lao động xác định thời hạn",),
    ("không ký hợp đồng", "không có hợp đồng", "làm miệng"): (
        "giao kết hợp đồng lao động", "hình thức hợp đồng lao động"),
    ("tai nạn trên đường đi làm", "tai nạn khi đi làm", "tai nạn đi làm"): (
        "tai nạn lao động", "tuyến đường đi"),
    ("bệnh do nghề", "bệnh vì nghề"): ("bệnh nghề nghiệp",),
    ("đoàn phí", "phí công đoàn"): ("kinh phí công đoàn", "đoàn phí công đoàn"),
    ("thuế thu nhập", "thuế tncn", "đóng thuế", "nộp thuế", "thuế lương", "bị trừ thuế"): (
        "thuế thu nhập cá nhân", "thu nhập chịu thuế", "giảm trừ gia cảnh"),
    ("người phụ thuộc", "giảm trừ gia cảnh"): ("giảm trừ gia cảnh", "người phụ thuộc"),
    ("quyết toán thuế", "hoàn thuế"): ("quyết toán thuế", "hoàn thuế"),
    ("quấy rối", "sàm sỡ"): ("quấy rối tình dục",),
    ("giữ bằng", "giữ giấy tờ", "cầm bằng", "giữ căn cước"): (
        "giữ bản chính giấy tờ tùy thân, văn bằng, chứng chỉ",),
    ("tiền cọc", "đặt cọc", "ký quỹ"): ("biện pháp bảo đảm bằng tiền",),
    ("ngày lễ", "nghỉ tết", "nghỉ lễ"): ("nghỉ lễ, tết",),
    ("làm chủ nhật", "làm ngày lễ", "đi làm ngày nghỉ"): (
        "ngày nghỉ hằng tuần", "ngày nghỉ lễ, tết", "làm thêm giờ"),
}


def fold_accents(s: str) -> str:
    s = s.lower().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def _patterns(norm):
    return [
        (re.compile("|".join(rf"(?<!\w){re.escape(norm(k))}(?!\w)" for k in keys)), terms)
        for keys, terms in LAY_TERMS.items()
    ]


# Go CO dau -> khop nguyen dau (bo dau se nham "để"/"đẻ"); go KHONG dau -> khop bo dau.
_ACCENTED = _patterns(str.lower)
_FOLDED = _patterns(fold_accents)


def lay_legal_terms(question: str) -> list[str]:
    """Cac thuat ngu luat ung voi cach noi doi thuong trong cau hoi (khong trung)."""
    lowered = question.lower()
    # Phan go KHONG dau (giu nguyen tu khong dau, chan tu co dau bang "|")
    # khop bo dau; phan co dau khop nguyen dau -> cau go lan van khop, va
    # "để" (co dau) khong bao gio bi bo dau thanh "đẻ".
    unaccented = " ".join(w if fold_accents(w) == w else "|" for w in lowered.split())
    terms: list[str] = []
    for (accented, ts), (folded, _) in zip(_ACCENTED, _FOLDED):
        if accented.search(lowered) or folded.search(unaccented):
            terms += [t for t in ts if t not in terms]
    return terms


def expand_lay_terms(question: str) -> str:
    """Ghep thuat ngu luat tuong ung vao cuoi cau hoi; khong khop gi -> tra nguyen."""
    terms = lay_legal_terms(question)
    return f"{question} (thuật ngữ luật: {'; '.join(terms)})" if terms else question
