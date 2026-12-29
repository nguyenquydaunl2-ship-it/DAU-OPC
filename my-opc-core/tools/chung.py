"""Hàm dùng chung cho các công cụ kiểm tra tất định."""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

CORE = Path(__file__).resolve().parent.parent
DANH_MUC = CORE / "registry" / "danh-muc-boq.csv"
TIEU_CHUAN = CORE / "registry" / "tieu-chuan.csv"
DA_THAY = CORE / "registry" / "da-bi-thay-the.csv"

# Nhãn kết quả dùng chung cho script và Excel, theo thứ tự ưu tiên khi xét một dòng.
MA_LA = "MÃ LẠ"
SAI_DV = "SAI ĐƠN VỊ"
TRUNG = "TRÙNG DÒNG"
THIEU = "THIẾU TRONG BOQ"
THUA = "KHÔNG CÓ TRÊN BẢN VẼ"
CHUA_CO_SO = "CHƯA CÓ CƠ SỞ ĐẾM"
LECH = "LỆCH KHỐI LƯỢNG"
KHOP = "KHỚP"
NHAN = [MA_LA, SAI_DV, TRUNG, THIEU, THUA, CHUA_CO_SO, LECH, KHOP]

# Đơn vị đo liên tục: có dung sai, không làm tròn lên. Các đơn vị khác là đơn vị đếm.
DON_VI_DO = ("m", "m²", "m³", "kg")
DUNG_SAI = 0.02


def utf8() -> None:
    """Cho phép in tiếng Việt trên cửa sổ lệnh Windows."""
    for luong in (sys.stdout, sys.stderr):
        if hasattr(luong, "reconfigure"):
            luong.reconfigure(encoding="utf-8")


def doc_csv(duong_dan: Path) -> list[dict[str, str]]:
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in d.items() if k} for d in csv.DictReader(f)]


def ghi_csv(duong_dan: Path, dong: list[dict], cot: list[str]) -> None:
    with open(duong_dan, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, cot, extrasaction="ignore")
        w.writeheader()
        w.writerows(dong)


def doc_danh_muc() -> dict[str, dict[str, str]]:
    return {d["ma"]: d for d in doc_csv(DANH_MUC)}


def doc_so(gia_tri, noi: str) -> float | None:
    """Đọc số. Ô trống trả None; chuỗi không rõ ràng thì báo lỗi thay vì đoán."""
    if gia_tri is None or str(gia_tri).strip() == "":
        return None
    try:
        so = float(gia_tri)
    except ValueError:
        so = math.nan
    if not math.isfinite(so):
        raise ValueError(
            f"{noi}: '{gia_tri}' không phải số. Dùng dấu chấm thập phân, không dấu ngăn cách nghìn."
        )
    if so < 0:
        raise ValueError(f"{noi}: khối lượng âm ({gia_tri}).")
    return so


def gom_du_phong(kl_rong: float, du_phong: float, don_vi: str) -> float:
    kl = round(kl_rong * (1 + du_phong), 6)
    return kl if don_vi in DON_VI_DO else math.ceil(kl)
