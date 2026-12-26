"""Menu tiếng Việt cho các công cụ OPC, không cần nhớ lệnh.

python menu.py [--goc thu-muc-projects]
Menu chỉ hỏi thông tin rồi gọi công cụ tương ứng; không tự tính gì.
"""
from __future__ import annotations

import argparse
import datetime as dt
import subprocess
import sys
from pathlib import Path

import chung as c

DAY = Path(__file__).resolve().parent


class QuayLai(Exception):
    """Người dùng để trống một mục bắt buộc."""


def hoi(cau: str, mac_dinh: str | None = None) -> str:
    goi_y = f" [Enter = {mac_dinh}]" if mac_dinh else ""
    tl = input(f"{cau}{goi_y}: ").strip().strip('"')
    if tl or mac_dinh is not None:
        return tl or mac_dinh or ""
    raise QuayLai


def chon(tieu_de: str, ds: list[Path], nhieu: bool = False) -> list[Path]:
    """Chọn file theo số thứ tự, hoặc kéo thả/dán đường dẫn."""
    print(f"\n{tieu_de}")
    for i, f in enumerate(ds, 1):
        print(f"  {i}. {f.name}")
    if not ds:
        print("  (chưa có file nào trong dự án)")
    tl = hoi("Số thứ tự" + (", nhiều file cách nhau dấu phẩy" if nhieu else "") + ", hoặc kéo thả file vào đây")
    if Path(tl).is_file():
        return [Path(tl)]
    try:
        so = [int(x) for x in tl.split(",")]
    except ValueError:
        raise ValueError(f"không thấy file '{tl}'") from None
    if any(not 1 <= x <= len(ds) for x in so) or (len(so) > 1 and not nhieu):
        raise ValueError("số thứ tự không hợp lệ")
    return [ds[x - 1] for x in so]


def chay(ten: str, *tham_so) -> int:
    print("-" * 60, flush=True)
    ma = subprocess.run([sys.executable, str(DAY / ten), *map(str, tham_so)]).returncode
    print("-" * 60)
    return ma


def tep(thu_muc: Path, *mau: str) -> list[Path]:
    return sorted(f for m in mau for f in thu_muc.glob(m) if not f.name.startswith("~$"))


def moi(thu_muc: Path, ten: str, duoi: str) -> Path:
    """Tên file kết quả có ngày giờ, để không ghi đè kết quả cũ."""
    goc = f"{ten}-{dt.datetime.now():%Y%m%d_%H%M%S}"
    f, i = thu_muc / f"{goc}{duoi}", 2
    while f.exists():
        f, i = thu_muc / f"{goc}-{i}{duoi}", i + 1
    return f


def bao_file(f: Path) -> None:
    if f.exists():
        print(f"Kết quả: {f}")


def kl_ban_ve(da: Path) -> list[Path]:
    return tep(da / "02_doi_chieu", "kl-*.csv")


def xem_dxf(da: Path) -> None:
    chay("dem_dxf.py", chon("Bản vẽ DXF:", tep(da / "02_doi_chieu", "*.dxf"))[0])


def dem_dxf(da: Path) -> None:
    dc = da / "02_doi_chieu"
    f = chon("Bản vẽ DXF:", tep(dc, "*.dxf"))[0]
    ax = dc / "anh-xa.csv"
    if not ax.exists():
        c.ghi_csv(ax, [], ["loai", "ten", "ma", "quy_cach", "he_so"])
        print(f"\nĐã tạo bảng ánh xạ trống: {ax}\nĐiền tên block/layer (xem ở mục 2) và mã BOQ, lưu lại rồi chọn mục 3 lần nữa.")
        return
    kv = hoi("Tên khu vực/tầng, viết đúng như trong BOQ")
    khung = hoi("Khung cần đếm x1,y1,x2,y2 (Enter = toàn bộ Model)", "")
    ra = moi(dc, f"kl-{f.stem}", ".csv")
    chay("dem_dxf.py", f, "--anh-xa", ax, "--khu-vuc", kv, *([f"--khung={khung}"] if khung else []), "--xuat", ra)
    bao_file(ra)


def doi_chieu(da: Path) -> None:
    bv = chon("Khối lượng bản vẽ (chọn đủ các tầng, mỗi tầng một file mới nhất):", kl_ban_ve(da), nhieu=True)
    boq = chon("File BOQ (không có đơn giá):", tep(da / "01_lam_viec", "*.xlsx", "*.csv"))[0]
    ra = moi(da / "02_doi_chieu", "ket-qua", ".csv")
    chay("doi_chieu.py", *bv, boq, "--xuat", ra)
    bao_file(ra)


def ra_soat(da: Path) -> None:
    f = chon("Phiếu rà soát kỹ thuật:", tep(da / "01_lam_viec", "*.xlsx"))[0]
    ra = moi(da / "02_doi_chieu", "ton-tai", ".csv")
    chay("ra_soat_fp.py", f, "--xuat", ra)
    bao_file(ra)


def phat_sinh(da: Path) -> None:
    ds = kl_ban_ve(da)
    cu, moi_ = chon("Bản CŨ:", ds, nhieu=True), chon("Bản MỚI:", ds, nhieu=True)
    ra = moi(da / "02_doi_chieu", "vo", ".csv")
    chay("so_phien_ban.py", "--cu", *cu, "--moi", *moi_, "--xuat", ra)
    bao_file(ra)


def kiem_excel(da: Path) -> None:
    chay("kiem_tra_excel.py", chon("File Excel cần dò lỗi công thức:", tep(da / "01_lam_viec", "*.xlsx"))[0])


def sao_luu(da: Path) -> None:
    f = chon("File cần sao lưu:", tep(da / "01_lam_viec", "*.*"))[0]
    chay("sao_luu.py", da.name, f, "--den", da / "_BAK")


def bao_cao(da: Path) -> None:
    chay("bao_cao.py", da)


def hieu_luc(_: Path) -> None:
    chay("kiem_tra_hieu_luc.py")


MUC = [("Xem bản vẽ DXF có block, layer nào", xem_dxf), ("Đếm khối lượng từ DXF", dem_dxf),
       ("Đối chiếu bản vẽ với BOQ, tìm vật tư sót", doi_chieu), ("Kiểm phiếu rà soát kỹ thuật (fp)", ra_soat),
       ("So hai phiên bản, lập phát sinh (VO)", phat_sinh), ("Dò lỗi công thức file Excel", kiem_excel),
       ("Sao lưu file trước khi sửa", sao_luu), ("Lập báo cáo tổng hợp", bao_cao),
       ("Kiểm hiệu lực tiêu chuẩn", hieu_luc)]


def chon_du_an(goc: Path) -> Path | None:
    ds = sorted(d for d in goc.glob("*") if (d / "04_draft").is_dir())
    print("\nDỰ ÁN")
    for i, d in enumerate(ds, 1):
        print(f"  {i}. {d.name}")
    print("  M. Tạo dự án mới\n  0. Thoát")
    tl = hoi("Chọn", "0").upper()
    if tl == "0":
        return None
    if tl == "M":
        ma = hoi("Mã dự án (không dấu, không ghi tên khách hàng, ví dụ DA001)")
        chay("tao_du_an.py", ma, "--goc", goc)
        if not (goc / ma / "04_draft").is_dir():
            raise ValueError("chưa tạo được dự án")
        return goc / ma
    if not tl.isdigit() or not 1 <= int(tl) <= len(ds):
        raise ValueError("lựa chọn không hợp lệ")
    return ds[int(tl) - 1]


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--goc", type=Path, default=c.CORE.parent.parent / "projects")
    goc = p.parse_args().goc.resolve()
    print("PCCC-QS-OPC · mọi kết quả là DRAFT")
    print(f"Thư mục dự án: {goc}")
    da = None
    while True:
        try:
            if da is None:
                da = chon_du_an(goc)
                if da is None:
                    return 0
            print(f"\nDỰ ÁN {da.name}")
            for i, (ten, _) in enumerate(MUC, 2):
                print(f"  {i}. {ten}")
            print("  1. Đổi dự án\n  0. Thoát")
            tl = hoi("Chọn", "0")
            if tl == "0":
                return 0
            if tl == "1":
                da = None
            elif tl.isdigit() and 2 <= int(tl) <= len(MUC) + 1:
                MUC[int(tl) - 2][1](da)
            else:
                print("Lựa chọn không hợp lệ.")
        except QuayLai:
            print("Đã bỏ qua, quay lại menu.")
        except (ValueError, OSError) as loi:
            print(f"LỖI: {loi}")
        except EOFError:
            return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(0) from None
