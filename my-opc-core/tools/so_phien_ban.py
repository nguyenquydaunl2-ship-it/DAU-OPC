"""So khối lượng hai phiên bản bản vẽ để lập danh sách phát sinh (VO). Không tính giá.

python so_phien_ban.py --cu v1-t1.csv v1-t2.csv --moi v2-t1.csv v2-t2.csv --xuat vo.csv
Đầu vào là kết quả dem_dxf.py; hai phiên bản phải dùng cùng bảng ánh xạ.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import chung as c
from doi_chieu import khoa

COT = ["thay_doi", "ma", "ten", "quy_cach", "khu_vuc", "don_vi", "kl_cu", "kl_moi", "chenh_lech", "can_cu"]
THEM, BO, TANG, GIAM = "THÊM MỚI", "BỎ", "TĂNG", "GIẢM"


def gom(dong: list[dict], ten: str) -> dict[tuple, tuple[dict, float]]:
    kq: dict[tuple, tuple[dict, float]] = {}
    for i, d in enumerate(dong, 2):
        k, kl = khoa(d), c.doc_so(d["khoi_luong"], f"{ten} dòng {i}") or 0
        cu = kq.get(k)
        if cu and cu[0]["don_vi"].casefold() != d["don_vi"].casefold():
            raise ValueError(f"{ten}: {d['ma']} dùng hai đơn vị khác nhau.")
        kq[k] = (d, (cu[1] if cu else 0) + kl)
    return kq


def so_sanh(cu: list[dict], moi: list[dict]) -> list[dict]:
    a, b = gom(cu, "Bản cũ"), gom(moi, "Bản mới")
    kq = []
    for k in dict.fromkeys([*a, *b]):
        da, x = a.get(k, (None, 0.0))
        db, y = b.get(k, (None, 0.0))
        d = db or da
        if da and db and da["don_vi"].casefold() != db["don_vi"].casefold():
            raise ValueError(f"{d['ma']}: đơn vị hai phiên bản khác nhau ({da['don_vi']} và {db['don_vi']}).")
        chenh = round(y - x, 3)
        if chenh == 0:
            continue
        loai = THEM if x == 0 else BO if y == 0 else TANG if chenh > 0 else GIAM
        kq.append(dict(thay_doi=loai, ma=d["ma"], ten=d.get("ten", ""), quy_cach=d.get("quy_cach", ""),
                       khu_vuc=d.get("khu_vuc", ""), don_vi=d["don_vi"], kl_cu=round(x, 3), kl_moi=round(y, 3),
                       chenh_lech=chenh, can_cu=""))
    return kq


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cu", type=Path, nargs="+", required=True)
    p.add_argument("--moi", type=Path, nargs="+", required=True)
    p.add_argument("--xuat", type=Path, default=Path("vo.csv"))
    a = p.parse_args()
    kq = so_sanh([d for f in a.cu for d in c.doc_csv(f)], [d for f in a.moi for d in c.doc_csv(f)])
    c.ghi_csv(a.xuat, kq, COT)
    print("TRẠNG THÁI: DRAFT")
    for d in kq:
        print(f"  {d['thay_doi']}: {d['ma']} {d['quy_cach']} {d['khu_vuc']}: {d['kl_cu']} -> {d['kl_moi']} {d['don_vi']}")
    print(f"{len(kq)} thay đổi, ghi vào {a.xuat}. Điền cột can_cu (số bản vẽ, RFI, chỉ thị) trước khi trình.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError) as loi:
        raise SystemExit(f"LỖI: {loi}")
