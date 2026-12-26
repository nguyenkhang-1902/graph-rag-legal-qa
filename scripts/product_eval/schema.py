"""Schema cau hoi danh gia san pham (spec 007 FR-001) - hang so dung chung."""
from datetime import date

CHU_DE = (
    "huu_tri_tu_tuat",
    "om_dau_thai_san",
    "bhxh_mot_lan_bao_luu",
    "that_nghiep",
    "tnld_bnn",
    "bhyt",
    "bhxh_tu_nguyen",
    "hop_dong_lao_dong",
    "tien_luong_lam_them_nghi_phep",
    "thue_tncn",
    "thu_nop_so_the",
)
NGUON = ("that", "soan")
PHAM_VI = ("trong", "ngoai")
TRANG_THAI = ("nhap", "da_duyet")

CUA_SO_TU = date(2025, 7, 1)
SO_Y_BAT_BUOC = (2, 4)
TOM_TAT_TOI_DA = 600

BAT_BUOC = ("id", "nguon", "chu_de", "pham_vi", "cau_hoi", "van_ban_can_cu", "y_bat_buoc", "dieu_gold", "trang_thai")
BAT_BUOC_CAU_THAT = ("url", "ngay_dang")
TUY_CHON = ("chu_de_phu", "dau_hieu_sai", "quy_dinh_khong_doi", "tom_tat_tra_loi", "ghi_chu")
TRUONG_VAN_BAN = ("so_hieu", "dieu", "ten", "con_hieu_luc")
