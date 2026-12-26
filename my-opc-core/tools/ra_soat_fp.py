"""Kiểm tra phiếu rà soát kỹ thuật PCCC của vai fp (chỉ đọc).

python ra_soat_fp.py ra-soat-ky-thuat-pccc.xlsx [--xuat ton-tai.csv]

Kiểm: kết luận có đủ căn cứ, trị số có mâu thuẫn với kết luận, cùng một thông số có
lệch giữa các tài liệu, và văn bản dùng làm căn cứ có đang DÙNG ĐƯỢC không.
Công cụ KHÔNG thay việc tra điều khoản: người rà soát nhập yêu cầu lấy từ bản gốc.
Mã thoát 1 nếu chưa đạt hoặc chưa đủ cơ sở kết luận.
"""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path

import openpyxl

import chung as c
from kiem_tra_hieu_luc import vien_dan, xet_van_ban

DAT, KHONG_DAT = "ĐẠT", "KHÔNG ĐẠT"
THIEU_SL, KHONG_AD = "CHƯA ĐỦ SỐ LIỆU", "KHÔNG ÁP DỤNG"
KET_LUAN = [DAT, KHONG_DAT, THIEU_SL, KHONG_AD]

# Kết quả kiểm phiếu, dùng chung với công thức trong mẫu Excel.
HOP_LE, NGOAI_PV = "HỢP LỆ", "NGOÀI PHẠM VI"
CHUA_RA, SAI_KL = "CHƯA RÀ", "KẾT LUẬN LẠ"
THIEU_LD, THIEU_RFI = "THIẾU LÝ DO", "THIẾU RFI"
THIEU_CC, MAU_THUAN = "THIẾU CĂN CỨ", "MÂU THUẪN TRỊ SỐ"
THIEU_XL = "THIẾU HƯỚNG XỬ LÝ"
KIEM_PHIEU = [HOP_LE, NGOAI_PV, CHUA_RA, SAI_KL, THIEU_LD, THIEU_RFI, THIEU_CC, MAU_THUAN, THIEU_XL]

# Dòng chỉ kiểm tính nhất quán của hồ sơ, không dựa vào điều khoản nào.
NOI_BO = "Nội bộ"

TS_KHOP, TS_LECH = "KHỚP", "LỆCH GIỮA TÀI LIỆU"
TS_MOT, TS_TRONG = "MỚI CÓ 1 NGUỒN", "CHƯA NHẬP"
THONG_SO = [TS_KHOP, TS_LECH, TS_MOT, TS_TRONG, NGOAI_PV]

KL_CHUA_DAT = "CHƯA ĐẠT"
KL_CHUA_DU = "CHƯA ĐỦ CƠ SỞ KẾT LUẬN"
KL_DAT = "ĐẠT THEO CÁC NỘI DUNG ĐÃ RÀ SOÁT"

COT_RS = {"Mã": "ma", "Nhóm": "nhom", "Mức": "muc", "Nội dung rà soát": "noi_dung",
          "Văn bản áp dụng": "van_ban", "Điều/bảng": "dieu", "So sánh": "so_sanh", "Trị số yêu cầu": "yeu_cau",
          "Trị số thực tế": "thuc_te", "Kết luận": "ket_luan", "Vị trí / bằng chứng": "bang_chung",
          "Hướng xử lý / lý do": "xu_ly", "Số RFI": "rfi"}
NGUON = ["Thuyết minh", "Bảng tính", "Mặt bằng", "Nguyên lý", "BOQ"]
COT_TS = {"Mã": "ma", "Nhóm": "nhom", "Thông số": "ten", "Đơn vị": "don_vi", **{n: n for n in NGUON}}


def chuan(v):
    """Chuỗi so không phân biệt hoa thường như Excel; số giữ nguyên là số."""
    if isinstance(v, str):
        return v.strip().casefold() or None
    return v


def kiem_dong(d: dict, trong_pham_vi: bool) -> str:
    if not trong_pham_vi:
        return NGOAI_PV
    kl = d["ket_luan"]
    if not kl:
        return CHUA_RA
    if kl not in KET_LUAN:
        return SAI_KL
    if kl == KHONG_AD:
        return HOP_LE if d["xu_ly"] else THIEU_LD
    if kl == THIEU_SL:
        return HOP_LE if d["rfi"] else THIEU_RFI
    if not (d["van_ban"] and (d["dieu"] or d["van_ban"] == NOI_BO) and d["bang_chung"]):
        return THIEU_CC
    ss, yc, tt = d["so_sanh"], d["yeu_cau"], d["thuc_te"]
    if ss or yc is not None or tt is not None:
        if ss not in ("≥", "≤", "=") or not all(isinstance(x, (int, float)) for x in (yc, tt)):
            return THIEU_CC
        dat = {"≥": tt >= yc, "≤": tt <= yc, "=": tt == yc}[ss]
        if dat != (kl == DAT):
            return MAU_THUAN
    if kl == KHONG_DAT and not (d["xu_ly"] or d["rfi"]):
        return THIEU_XL
    return HOP_LE


def kiem_thong_so(d: dict, trong_pham_vi: bool) -> str:
    if not trong_pham_vi:
        return NGOAI_PV
    v = [chuan(d[n]) for n in NGUON if chuan(d[n]) is not None]
    if len(v) < 2:
        return TS_MOT if v else TS_TRONG
    return TS_KHOP if all(x == v[0] for x in v) else TS_LECH


def doc_sheet(ws, cot: dict[str, str]) -> list[dict]:
    dau = {o.value: o.column for o in ws[4] if o.value}
    thieu = [t for t in cot if t not in dau]
    if thieu:
        raise ValueError(f"Sheet {ws.title} thiếu cột ở dòng 4: {', '.join(thieu)}")
    ds = []
    for r in range(5, ws.max_row + 1):
        d = {}
        for ten, k in cot.items():
            o = ws.cell(r, dau[ten])
            if o.data_type == "f":
                raise ValueError(f"{ws.title}!{o.coordinate}: ô nhập chứa công thức; dán giá trị rồi chạy lại.")
            d[k] = o.value.strip() if isinstance(o.value, str) else o.value
            if d[k] == "":
                d[k] = None
        if d["ma"]:
            ds.append(d)
    return ds


def doc_pham_vi(ws) -> dict[str, tuple[bool, str]]:
    """Bảng phạm vi: từ dòng 'Nhóm' tới dòng trống. Trả về nhóm -> (có rà, lý do bỏ)."""
    r = next((r for r in range(1, 40) if ws.cell(r, 1).value == "Nhóm"), None)
    if r is None:
        raise ValueError("Sheet HUONG_DAN không có bảng phạm vi.")
    pv = {}
    while ws.cell(r + 1, 1).value:
        r += 1
        co = ws.cell(r, 2).value
        if co not in ("Có", "Không"):
            raise ValueError(f"HUONG_DAN!B{r}: phạm vi phải là Có hoặc Không.")
        pv[ws.cell(r, 1).value] = (co == "Có", ws.cell(r, 3).value or "")
    return pv


def ket_luan_chung(ds_rs: list[dict], ds_ts: list[dict], loi_van_ban: int, bo_khong_ly_do: int = 0) -> str:
    trong = [d for d in ds_rs if d["kiem"] != NGOAI_PV]
    ts = [d for d in ds_ts if d["kiem"] != NGOAI_PV]
    if any(d["ket_luan"] == KHONG_DAT for d in trong) or any(d["kiem"] == TS_LECH for d in ts):
        return KL_CHUA_DAT
    if (not trong or loi_van_ban or bo_khong_ly_do or any(d["kiem"] != HOP_LE or d["ket_luan"] == THIEU_SL for d in trong)
            or any(d["kiem"] == TS_MOT for d in ts)):
        return KL_CHUA_DU
    return KL_DAT


def ra_soat(f: Path, so: dict[str, dict], ngay: dt.date) -> dict:
    wb = openpyxl.load_workbook(f)
    pv = doc_pham_vi(wb["HUONG_DAN"])
    rs, ts = doc_sheet(wb["RA_SOAT"], COT_RS), doc_sheet(wb["THONG_SO"], COT_TS)
    for ds, kiem in ((rs, kiem_dong), (ts, kiem_thong_so)):
        for d in ds:
            if d["nhom"] not in pv:
                raise ValueError(f"{d['ma']}: nhóm '{d['nhom']}' không có trong bảng phạm vi.")
            d["kiem"] = kiem(d, pv[d["nhom"]][0])
    # Chỉ xét văn bản của các dòng đã kết luận dựa trên nó.
    vb: dict[str, tuple[str, str]] = {}
    for d in rs:
        if d["kiem"] != NGOAI_PV and d["ket_luan"] in (DAT, KHONG_DAT) and d["van_ban"] not in (None, NOI_BO):
            for sh in vien_dan(d["van_ban"]) or [d["van_ban"]]:
                vb[sh] = xet_van_ban(sh, so, ngay)
    vb_loi = {k: v for k, v in vb.items() if v[0] != "DÙNG ĐƯỢC"}
    bo = [n for n, (co, ly_do) in pv.items() if not co and not ly_do]
    return dict(ra_soat=rs, thong_so=ts, van_ban=vb, bo_khong_ly_do=bo,
                ket_luan=ket_luan_chung(rs, ts, len(vb_loi), len(bo)))


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("phieu", type=Path)
    p.add_argument("--xuat", type=Path, help="ghi danh sách tồn tại ra CSV")
    p.add_argument("--ngay", type=dt.date.fromisoformat, default=dt.date.today())
    a = p.parse_args()
    kq = ra_soat(a.phieu, {d["so_hieu"]: d for d in c.doc_csv(c.TIEU_CHUAN)}, a.ngay)
    ton = []
    for d in sorted(kq["ra_soat"], key=lambda x: x["muc"] or "B"):
        if d["kiem"] not in (HOP_LE, NGOAI_PV) or d["ket_luan"] in (KHONG_DAT, THIEU_SL) and d["kiem"] != NGOAI_PV:
            ton.append(dict(muc=d["muc"], ma=d["ma"], noi_dung=d["noi_dung"], ket_luan=d["ket_luan"] or "",
                            kiem_phieu=d["kiem"], ghi_chu=d["xu_ly"] or d["rfi"] or ""))
    for d in kq["thong_so"]:
        if d["kiem"] in (TS_LECH, TS_MOT):
            ton.append(dict(muc="A", ma=d["ma"], noi_dung=d["ten"], ket_luan="", kiem_phieu=d["kiem"],
                            ghi_chu="; ".join(f"{n}: {d[n]}" for n in NGUON if d[n] is not None)))
    for sh, (nhan, ly_do) in kq["van_ban"].items():
        if nhan != "DÙNG ĐƯỢC":
            ton.append(dict(muc="A", ma=sh, noi_dung="Văn bản làm căn cứ", ket_luan="", kiem_phieu=nhan, ghi_chu=ly_do))
    for n in kq["bo_khong_ly_do"]:
        ton.append(dict(muc="A", ma=n, noi_dung="Nhóm bị bỏ khỏi phạm vi", ket_luan="", kiem_phieu=THIEU_LD, ghi_chu=""))
    print("TRẠNG THÁI: DRAFT")
    for t in ton:
        print(f"  [{t['muc']}] {t['ma']} | {t['ket_luan'] or '-'} | {t['kiem_phieu']} | {t['noi_dung']}"
              + (f" ({t['ghi_chu']})" if t["ghi_chu"] else ""))
    if a.xuat:
        c.ghi_csv(a.xuat, ton, ["muc", "ma", "noi_dung", "ket_luan", "kiem_phieu", "ghi_chu"])
    trong = [d["ma"] for d in kq["thong_so"] if d["kiem"] == TS_TRONG]
    if trong:
        print(f"CẢNH BÁO: {len(trong)} thông số chưa nhập, chưa được đối chiếu chéo: {', '.join(trong)}")
    print(f"Tồn tại: {len(ton)}\nKẾT LUẬN: {kq['ket_luan']}")
    return 0 if kq["ket_luan"] == KL_DAT else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError) as loi:
        raise SystemExit(f"LỖI: {loi}")
