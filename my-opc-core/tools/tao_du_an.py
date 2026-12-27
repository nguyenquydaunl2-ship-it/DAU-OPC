"""Tạo thư mục dự án (C2) nằm NGOÀI kho Git.

python tao_du_an.py DA001                 tạo cạnh kho: ../projects/DA001
python tao_du_an.py DA001 --goc D:/projects
"""
from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

import chung as c

THU_MUC = {
    "00_goc": "Bản vẽ và BOQ gốc nhận từ bên ngoài. Không sửa.",
    "01_lam_viec": "Bản copy để làm việc (L1).",
    "02_doi_chieu": "DXF, bảng ánh xạ, CSV và kết quả đối chiếu.",
    "03_rfi": "Bảng RFI và phản hồi.",
    "04_draft": "Báo cáo Draft chờ chủ OPC duyệt.",
    "05_kiem_cheo": "Các vòng kiểm tra chéo bằng Antigravity.",
    "_BAK": "Bản sao lưu do sao_luu.py tạo.",
}


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ma_du_an")
    p.add_argument("--goc", type=Path, default=c.CORE.parent.parent / "projects")
    a = p.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", a.ma_du_an):
        raise SystemExit("LỖI: mã dự án chỉ gồm chữ không dấu, số, gạch nối, gạch dưới.")
    dich = a.goc.resolve() / a.ma_du_an
    # Bản tải ZIP không có .git nên phải so cả với thư mục chứa Core.
    if dich.resolve().is_relative_to(c.CORE.parent.resolve()) or any((cha / ".git").exists() for cha in [dich, *dich.parents]):
        raise SystemExit(f"LỖI: {dich} nằm trong một kho Git. Chọn nơi khác bằng --goc.")
    if dich.exists():
        raise SystemExit(f"LỖI: {dich} đã tồn tại, không ghi đè.")
    for ten in THU_MUC:
        (dich / ten).mkdir(parents=True)
    mo_ta = "\n".join(f"- `{k}/`: {v}" for k, v in THU_MUC.items())
    (dich / "README.md").write_text(
        f"# {a.ma_du_an} (C2 - DRAFT)\n\n{mo_ta}\n\n"
        "Đơn giá, biên lợi nhuận, hợp đồng (C3) KHÔNG để ở đây. "
        "Lưu ở thư mục riêng mà AI không được cấp quyền đọc.\n", encoding="utf-8")
    mau = c.CORE / "templates"
    for ten in ("checklist-boq-pccc.xlsx", "ra-soat-ky-thuat-pccc.xlsx"):
        shutil.copy2(mau / ten, dich / "01_lam_viec" / ten)
    phieu = (mau / "task-card.yaml").read_text(encoding="utf-8")
    (dich / "01_lam_viec" / "TASK-0001.yaml").write_text(
        phieu.replace('du_an: ""  ', f'du_an: "{a.ma_du_an}"  '), encoding="utf-8")
    print(f"Đã tạo {dich}, kèm 2 mẫu Excel và phiếu việc TASK-0001")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
