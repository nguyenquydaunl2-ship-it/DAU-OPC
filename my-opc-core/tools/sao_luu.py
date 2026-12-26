"""Sao lưu file chính trước khi ghi: {TenDuAn}_{YYYYMMDD}_{HHMM}_BAK.

python sao_luu.py DA001 duong/dan/BOQ.xlsx [--den thu-muc/_BAK]
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import shutil
from pathlib import Path

import chung as c


def bam(f: Path) -> str:
    with open(f, "rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ten_du_an")
    p.add_argument("file", type=Path)
    p.add_argument("--den", type=Path)
    a = p.parse_args()
    if not a.file.is_file():
        raise SystemExit(f"LỖI: không thấy file {a.file}")
    den = a.den or a.file.parent / "_BAK"
    den.mkdir(parents=True, exist_ok=True)
    # Mỗi file một thư mục con để hai file cùng đuôi sao lưu trong một phút không đè nhau.
    dich = den / a.file.stem / f"{a.ten_du_an}_{dt.datetime.now():%Y%m%d_%H%M}_BAK{a.file.suffix}"
    dich.parent.mkdir(exist_ok=True)
    if dich.exists():
        raise SystemExit(f"LỖI: {dich} đã có. Chờ sang phút sau rồi chạy lại.")
    shutil.copy2(a.file, dich)
    if bam(a.file) != bam(dich):
        raise SystemExit("LỖI: bản sao lưu không khớp file gốc. KHÔNG được ghi vào file chính.")
    print(f"Đã sao lưu và kiểm tra khớp: {dich}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
