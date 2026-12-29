"""Kiểm tra hiệu lực tiêu chuẩn được viện dẫn và hạn ra_lai của bài học.

python kiem_tra_hieu_luc.py                 kiểm tra sổ tiêu chuẩn và memory/roles
python kiem_tra_hieu_luc.py thuyet-minh.md  kiểm tra thêm các viện dẫn trong hồ sơ (.md, .txt)
Mã thoát 1 nếu có mục không được dùng làm căn cứ chính thức.
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import re
from pathlib import Path

import yaml

import chung as c

HAN_THANG = {"phap_luat": 6, "tcvn": 12}
MAU_VIEN_DAN = re.compile(
    r"(?:QCVN|TCVN)\s*\d+(?:-\d+)?(?::\d{4})?(?:/[A-ZĐ]+)?"
    r"|\b\d+(?:\.\d+)?/\d{4}/(?:QH\d+|NĐ-CP|NQ-CP|TT-[A-ZĐ]+)"
)


def cong_thang(ngay: dt.date, so_thang: int) -> dt.date:
    nam, thang = divmod(ngay.month - 1 + so_thang, 12)
    nam, thang = ngay.year + nam, thang + 1
    return dt.date(nam, thang, min(ngay.day, calendar.monthrange(nam, thang)[1]))


def xet_van_ban(so_hieu: str, so: dict[str, dict], hom_nay: dt.date) -> tuple[str, str]:
    d = so.get(so_hieu)
    if d is None:
        # Văn bản cũ đã bỏ khỏi sổ nhưng hồ sơ cũ có thể còn viện dẫn: vẫn chặn và chỉ bản thay.
        if thay := next((x["thay_bang"] for x in c.doc_csv(c.DA_THAY) if x["so_hieu"] == so_hieu), ""):
            return "HẾT HIỆU LỰC", f"Xem {thay}"
        if so_hieu.startswith(("QCVN", "TCVN")) and ":" not in so_hieu:
            return "THIẾU NĂM", "Phải ghi đủ năm ban hành"
        return "CHƯA CÓ TRONG SỔ", "Bổ sung vào registry/tieu-chuan.csv"
    if d["trang_thai"] == "bi_thay_the":
        return "HẾT HIỆU LỰC", f"Xem {d['van_ban_lien_quan']}"
    if d["hieu_luc_tu"] and dt.date.fromisoformat(d["hieu_luc_tu"]) > hom_nay:
        return "CHƯA HIỆU LỰC", f"Từ {d['hieu_luc_tu']}"
    if hom_nay > dt.date.fromisoformat(d["ra_lai"]):
        return "QUÁ HẠN RÀ LẠI", f"Hạn {d['ra_lai']}"
    if d["trang_thai"] != "con_hieu_luc" or not d["doi_chieu_ban_goc"]:
        return "CHƯA ĐỐI CHIẾU BẢN GỐC", d["ghi_chu"]
    # Hạn thực tế không được dài hơn 6/12 tháng tính từ ngày đối chiếu bản gốc.
    han = cong_thang(dt.date.fromisoformat(d["doi_chieu_ban_goc"]), HAN_THANG[d["loai"]])
    if hom_nay > han:
        return "QUÁ HẠN RÀ LẠI", f"Đối chiếu ngày {d['doi_chieu_ban_goc']}, hạn {han}"
    return "DÙNG ĐƯỢC", f"Rà lại trước {min(d['ra_lai'], han.isoformat())}"


def vien_dan(van_ban: str) -> list[str]:
    ds = []
    for m in MAU_VIEN_DAN.finditer(van_ban):
        ds.append(re.sub(r"^(QCVN|TCVN)\s*", r"\1 ", m.group()))
    return list(dict.fromkeys(ds))


def xet_bai_hoc(van_ban: str, hom_nay: dt.date) -> list[tuple[str, str, str]]:
    kq = []
    for khoi in re.findall(r"```yaml\n(.*?)```", van_ban, re.S):
        d = yaml.safe_load(khoi) or {}
        ma = str(d.get("id", "(thiếu id)"))
        loi = [k for k in ("muc_bao_mat", "loai_can_cu", "ngay_kiem_chung", "nguoi_duyet") if not d.get(k)]
        if loi:
            kq.append((ma, "THIẾU THÔNG TIN", ", ".join(loi)))
            continue
        if d["muc_bao_mat"] not in ("C0", "C1"):
            kq.append((ma, "SAI MỨC BẢO MẬT", f"{d['muc_bao_mat']} không được vào Core"))
            continue
        thang = HAN_THANG.get(d["loai_can_cu"])
        if thang is None:
            if d["loai_can_cu"] == "khong":
                kq.append((ma, "DÙNG ĐƯỢC", "Không viện dẫn tiêu chuẩn"))
            else:
                kq.append((ma, "THIẾU THÔNG TIN", "loai_can_cu phải là phap_luat, tcvn hoặc khong"))
            continue
        ra_lai, kiem = d.get("ra_lai"), d["ngay_kiem_chung"]
        if not isinstance(ra_lai, dt.date) or not isinstance(kiem, dt.date):
            kq.append((ma, "THIẾU THÔNG TIN", "ra_lai/ngay_kiem_chung phải dạng YYYY-MM-DD"))
        elif ra_lai > cong_thang(kiem, thang):
            kq.append((ma, "HẠN QUÁ DÀI", f"{d['loai_can_cu']} tối đa {thang} tháng"))
        elif hom_nay > ra_lai:
            kq.append((ma, "QUÁ HẠN RÀ LẠI", f"Hạn {ra_lai}"))
        else:
            kq.append((ma, "DÙNG ĐƯỢC", f"Rà lại trước {ra_lai}"))
    return kq


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ho_so", nargs="*", type=Path)
    p.add_argument("--ngay", type=dt.date.fromisoformat, default=dt.date.today())
    a = p.parse_args()
    so = {d["so_hieu"]: d for d in c.doc_csv(c.TIEU_CHUAN)}
    chan = 0

    def in_ra(ten, nhan, ly_do):
        nonlocal chan
        chan += nhan != "DÙNG ĐƯỢC"
        print(f"  [{nhan}] {ten}: {ly_do}")

    if a.ho_so:
        for f in a.ho_so:
            print(f"VIỆN DẪN TRONG {f.name}")
            for sh in vien_dan(f.read_text(encoding="utf-8")):
                in_ra(sh, *xet_van_ban(sh, so, a.ngay))
    else:
        print("SỔ TIÊU CHUẨN")
        for sh in so:
            in_ra(sh, *xet_van_ban(sh, so, a.ngay))
    print("BÀI HỌC TRONG BỘ NHỚ")
    for f in sorted((c.CORE / "memory" / "roles").glob("*.md")):
        for ma, nhan, ly_do in xet_bai_hoc(f.read_text(encoding="utf-8"), a.ngay):
            in_ra(ma, nhan, ly_do)
    print(f"Không được dùng làm căn cứ chính thức: {chan} mục")
    return 1 if chan else 0


if __name__ == "__main__":
    raise SystemExit(main())
