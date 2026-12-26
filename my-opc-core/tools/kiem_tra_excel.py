"""Dò lỗi công thức trong file Excel bất kỳ (chỉ đọc, chỉ in vị trí ô, không in giá trị).

python kiem_tra_excel.py BOQ.xlsx [--xuat loi.csv]
Mã thoát 1 nếu có điểm cần xem lại. File có đơn giá (C3): chủ OPC tự chạy trên máy mình.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import openpyxl
from openpyxl.formula.translate import Translator
from openpyxl.utils import column_index_from_string, get_column_letter

import chung as c

LOI_CT, CHUA_TINH = "CÔNG THỨC BÁO LỖI", "CÔNG THỨC CHƯA TÍNH"
SO_CHET, LECH_MAU = "SỐ CHẾT GIỮA CÔNG THỨC", "CÔNG THỨC LỆCH MẪU"
SO_CHU, SUM_THIEU = "SỐ DẠNG CHỮ", "SUM THIẾU DÒNG"
BI_AN, LK_NGOAI = "DỮ LIỆU BỊ ẨN", "LIÊN KẾT NGOÀI"
SO_DANG_CHU = re.compile(r"^\s*-?\d[\d.,]*\s*$")
CHUOI = re.compile(r'"[^"]*"')
SUM_COT = re.compile(r"\bSUM\(\$?([A-Z]{1,3})\$?(\d+):\$?([A-Z]{1,3})\$?(\d+)\)", re.I)


def la_so(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def cung_mau(a, b) -> bool:
    """Hai công thức trong cùng cột có cùng cấu trúc tương đối không."""
    dich = Translator(a.value, origin=a.coordinate).translate_formula(b.coordinate)
    # Bỏ qua khác biệt nằm trong chuỗi chữ (nhãn hiển thị), chỉ so cấu trúc và tham chiếu.
    return CHUOI.sub('""', dich) == CHUOI.sub('""', b.value)


def quet(duong_dan: Path) -> list[dict[str, str]]:
    wf = openpyxl.load_workbook(duong_dan)
    wv = openpyxl.load_workbook(duong_dan, data_only=True)
    kq: list[dict[str, str]] = []

    def them(ws, o: str, loai: str, ghi_chu: str) -> None:
        kq.append(dict(sheet=ws.title, o=o, loai=loai, ghi_chu=ghi_chu))

    for ws in wf.worksheets:
        chua_tinh: list[str] = []
        co_du_lieu = any(o.value is not None for dong in ws.iter_rows() for o in dong)
        if ws.sheet_state != "visible" and co_du_lieu:
            them(ws, "-", BI_AN, "Cả sheet bị ẩn")
        for r, d in ws.row_dimensions.items():
            if d.hidden and any(o.value is not None for o in ws[r]):
                them(ws, f"{r}:{r}", BI_AN, "Dòng ẩn hoặc đang bị lọc")
        for k, d in ws.column_dimensions.items():
            if d.hidden:
                # openpyxl gộp các cột liền nhau cùng thuộc tính vào một mục
                for i in range(d.min or column_index_from_string(k), min(d.max or 0, ws.max_column) + 1):
                    if any(ws.cell(r, i).value is not None for r in range(1, ws.max_row + 1)):
                        them(ws, f"{get_column_letter(i)}:{get_column_letter(i)}", BI_AN, "Cột ẩn có dữ liệu")

        for cot in ws.iter_cols():
            o_co = [o for o in cot if o.value is not None]
            so_o_so = sum(la_so(o.value) or o.data_type == "f" for o in o_co)
            for i, o in enumerate(o_co):
                tren = o_co[i - 1] if i else None
                duoi = o_co[i + 1] if i + 1 < len(o_co) else None
                kep = (tren is not None and duoi is not None and tren.data_type == duoi.data_type == "f"
                       and isinstance(tren.value, str) and isinstance(duoi.value, str) and cung_mau(tren, duoi))
                if o.data_type == "f":
                    if not isinstance(o.value, str):
                        continue  # công thức mảng: ngoài phạm vi dò
                    tinh = wv[ws.title][o.coordinate]
                    if tinh.data_type == "e":
                        them(ws, o.coordinate, LOI_CT, str(tinh.value))
                    elif tinh.value is None:
                        chua_tinh.append(o.coordinate)
                    if re.search(r"\[[^\]]+\][^!]*!", o.value):
                        them(ws, o.coordinate, LK_NGOAI, "Lấy số từ file khác")
                    if kep and not cung_mau(tren, o):
                        them(ws, o.coordinate, LECH_MAU, "Khác cấu trúc với ô trên và ô dưới")
                    for m in SUM_COT.finditer(o.value):
                        if m[1].upper() == m[3].upper() == o.column_letter:
                            sot = [x.coordinate for x in o_co if int(m[4]) < x.row < o.row
                                   and (la_so(x.value) or x.data_type == "f")]
                            if sot:
                                them(ws, o.coordinate, SUM_THIEU, f"Chưa cộng {', '.join(sot[:5])}")
                elif la_so(o.value) and kep:
                    them(ws, o.coordinate, SO_CHET, "Ô trên và ô dưới là công thức")
                elif isinstance(o.value, str) and SO_DANG_CHU.match(o.value) and so_o_so > len(o_co) / 2:
                    them(ws, o.coordinate, SO_CHU, "Không được cộng trong công thức")
        if chua_tinh:
            them(ws, chua_tinh[0], CHUA_TINH, f"{len(chua_tinh)} ô trong sheet. Mở bằng Excel, lưu rồi chạy lại")
    return kq


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", type=Path)
    p.add_argument("--xuat", type=Path)
    a = p.parse_args()
    if a.file.suffix.lower() not in (".xlsx", ".xlsm"):
        raise ValueError("chỉ đọc được .xlsx/.xlsm. File .xls cũ: mở bằng Excel rồi lưu thành .xlsx.")
    kq = quet(a.file)
    for d in kq:
        print(f"  {d['sheet']}!{d['o']} | {d['loai']} | {d['ghi_chu']}")
    if a.xuat:
        c.ghi_csv(a.xuat, kq, ["sheet", "o", "loai", "ghi_chu"])
    print(f"Điểm cần xem lại: {len(kq)}")
    return 1 if kq else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as loi:
        raise SystemExit(f"LỖI: {loi}")
