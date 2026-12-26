"""Quét các tệp sắp đưa vào Git để chặn dữ liệu C2/C3. Dùng làm pre-commit hook.

Đây là lớp chặn phụ, không thay cho việc tự đọc lại trước khi commit.
"""
from __future__ import annotations

import io
import re
import subprocess

import openpyxl

import chung as c

DUOI_CAM = (".dwg", ".dxf", ".rvt", ".rfa", ".ifc", ".pdf", ".doc", ".docx", ".xls", ".xlsm", ".xlsb", ".ppt", ".pptx",
            ".zip", ".rar", ".7z")
SO_TIEN = re.compile(r"\d[\d.,]*\s*(?:VNĐ|VND|đồng|₫|(?:triệu|tỷ)\s*(?:đồng|VNĐ|VND))", re.I)
GIA = re.compile(r"(?:đơn giá|thành tiền|giá dự thầu|giá trị hợp đồng|lợi nhuận)[^\n\d]{0,20}(?:\d{1,3}(?:[.,]\d{3})+|\d{4,})", re.I)


def git(*lenh: str) -> bytes:
    return subprocess.run(["git", *lenh], check=True, capture_output=True, cwd=c.CORE.parent).stdout


def quet(ten: str, du_lieu: bytes) -> list[str]:
    thuong = ten.lower()
    if thuong.endswith(DUOI_CAM):
        return ["loại tệp không được vào Core"]
    if thuong.endswith(".xlsx"):
        if not thuong.startswith("my-opc-core/templates/"):
            return ["bảng tính chỉ được nằm trong templates/"]
        loi = []
        for ws in openpyxl.load_workbook(io.BytesIO(du_lieu)):
            cot_gia = None
            for dong in ws.iter_rows():
                for o in dong:
                    if isinstance(o.value, str) and o.value.startswith("Đơn giá"):
                        cot_gia = o.column
                    elif o.column == cot_gia and o.value is not None:
                        loi.append(f"có giá trị ở cột đơn giá: {ws.title}!{o.coordinate}")
        return loi
    try:
        van_ban = du_lieu.decode("utf-8")
    except UnicodeDecodeError:
        return ["tệp nhị phân lạ"]
    return [f"nghi số tiền/đơn giá: '{m.group().strip()}'" for mau in (SO_TIEN, GIA) for m in mau.finditer(van_ban)]


def main() -> int:
    c.utf8()
    loi = 0
    for ten in git("ls-files", "-z").decode("utf-8").split("\0"):
        if ten:
            for l in quet(ten, git("show", f":{ten}")):
                print(f"CHẶN {ten}: {l}")
                loi += 1
    print("Kho sạch." if not loi else f"Có {loi} điểm cần xử lý trước khi commit.")
    return 1 if loi else 0


if __name__ == "__main__":
    raise SystemExit(main())
