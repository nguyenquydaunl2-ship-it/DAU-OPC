"""Đối chiếu khối lượng bản vẽ <-> BOQ, tìm vật tư phụ bị sót (chỉ đọc file BOQ).

python doi_chieu.py tang1.csv tang2.csv BOQ.xlsx --xuat ket-qua.csv

- Một hoặc nhiều file bản vẽ (mỗi tầng một file): kết quả của dem_dxf.py hoặc nhập tay (cột ma, quy_cach, khu_vuc, don_vi, khoi_luong).
- BOQ: .csv cùng cột đó (thêm du_phong nếu có), hoặc .xlsx theo mẫu checklist (sheet BOQ).
- Công cụ không đọc cột đơn giá/thành tiền.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import openpyxl

import chung as c

COT_XLSX = {"Mã": "ma", "Quy cách": "quy_cach", "Khu vực/Tầng": "khu_vuc", "Đơn vị": "don_vi",
            "% dự phòng": "du_phong", "KL BOQ": "khoi_luong"}
COT_CONG_THUC = ["KL gồm dự phòng", "Chênh lệch", "Thành tiền", "Đánh giá"]
COT = ["muc", "ket_qua", "ma", "ten", "quy_cach", "khu_vuc", "don_vi", "kl_ban_ve",
       "kl_gom_du_phong", "kl_boq", "chenh_lech", "ghi_chu"]


def doc_boq_xlsx(duong_dan: Path) -> tuple[list[dict], list[str]]:
    """Trả về (các dòng BOQ, danh sách ô bị gõ số chết đè lên công thức)."""
    gia_tri = openpyxl.load_workbook(duong_dan, data_only=True)
    cong_thuc = openpyxl.load_workbook(duong_dan)
    if "BOQ" not in gia_tri.sheetnames:
        raise ValueError("Không có sheet 'BOQ'. Chép dữ liệu vào mẫu checklist hoặc xuất ra CSV.")
    ws, wf = gia_tri["BOQ"], cong_thuc["BOQ"]
    dau = next((r for r in range(1, 21) if {"Mã", "KL BOQ"} <= {o.value for o in ws[r]}), None)
    if dau is None:
        raise ValueError("Không thấy dòng tiêu đề có cột 'Mã' và 'KL BOQ' trong 20 dòng đầu.")
    vt = {o.value: o.column for o in ws[dau] if o.value}
    thieu = [t for t in COT_XLSX if t not in vt]
    if thieu:
        raise ValueError(f"Sheet BOQ thiếu cột: {', '.join(thieu)}")
    dong, chet = [], []
    for r in range(dau + 1, ws.max_row + 1):
        d = {}
        for ten, khoa in COT_XLSX.items():
            v = ws.cell(r, vt[ten]).value
            o = wf.cell(r, vt[ten])
            if v is None and o.data_type == "f":
                raise ValueError(f"Ô BOQ!{o.coordinate} là công thức chưa tính. Mở file bằng Excel, lưu rồi chạy lại.")
            d[khoa] = "" if v is None else str(v).strip()
        if not d["ma"]:
            if d["khoi_luong"]:
                raise ValueError(f"BOQ dòng {r}: có khối lượng nhưng thiếu mã.")
            continue
        d["dong"] = str(r)
        dong.append(d)
        for ten in COT_CONG_THUC:
            if ten in vt:
                o = wf.cell(r, vt[ten])
                if o.data_type != "f":
                    chet.append(f"BOQ!{o.coordinate} ({ten})")
    return dong, chet


def doc_boq(duong_dan: Path) -> tuple[list[dict], list[str]]:
    if duong_dan.suffix.lower() in (".xlsx", ".xlsm"):
        return doc_boq_xlsx(duong_dan)
    dong = c.doc_csv(duong_dan)
    for i, d in enumerate(dong, 2):
        d["dong"] = str(i)
    return dong, []


def khoa(d: dict) -> tuple[str, str, str]:
    return tuple(" ".join(d.get(k, "").split()).casefold() for k in ("ma", "quy_cach", "khu_vuc"))


def doi_chieu(ban_ve: list[dict], boq: list[dict], dung_sai: float = c.DUNG_SAI) -> list[dict]:
    dm = {k.casefold(): v for k, v in c.doc_danh_muc().items()}
    bv: dict[tuple, list] = defaultdict(list)
    bq: dict[tuple, list] = defaultdict(list)
    for d in ban_ve:
        bv[khoa(d)].append(d)
    for d in boq:
        bq[khoa(d)].append(d)

    kq = []
    for k in dict.fromkeys([*bv, *bq]):
        ds_bv, ds_bq = bv.get(k, []), bq.get(k, [])
        mau = (ds_bq or ds_bv)[0]
        muc = dm.get(k[0])
        sl_bv = [c.doc_so(d["khoi_luong"], f"Bản vẽ {d['ma']}") for d in ds_bv]
        sl_bq = [c.doc_so(d["khoi_luong"], f"BOQ dòng {d['dong']} {d['ma']}") for d in ds_bq]
        kl_bv, kl_bq = sum(x or 0 for x in sl_bv), sum(x or 0 for x in sl_bq)
        dv = muc["don_vi"] if muc else mau["don_vi"]
        dp = c.doc_so(ds_bq[0].get("du_phong"), f"BOQ {mau['ma']} % dự phòng") if ds_bq else None
        can = c.gom_du_phong(kl_bv, dp or 0, dv)
        chenh = round(kl_bq - can, 3)
        sai = [d["don_vi"] for d in ds_bv + ds_bq if d["don_vi"].casefold() != dv.casefold()]
        nguong = can * dung_sai if dv in c.DON_VI_DO else 0
        dong_boq = ", ".join(d["dong"] for d in ds_bq)
        ghi = f"BOQ dòng {dong_boq}" if ds_bq else ""
        if muc is None:
            nhan = c.MA_LA
            ghi += "; mã chưa có trong danh mục"
        elif sai:
            nhan = c.SAI_DV
            ghi += f"; đang ghi '{', '.join(dict.fromkeys(sai))}', danh mục dùng '{dv}'"
        elif len(ds_bq) > 1:
            nhan = c.TRUNG
        elif kl_bv > 0 and kl_bq == 0:
            nhan = c.THIEU
        elif kl_bv == 0:
            nhan = c.THUA if muc["loai"] == "chinh" else c.CHUA_CO_SO
        elif abs(chenh) > nguong + 1e-9:
            nhan = c.LECH
        else:
            nhan = c.KHOP
        kq.append(dict(muc="doi_chieu", ket_qua=nhan, ma=mau["ma"], ten=muc["ten"] if muc else "",
                       quy_cach=mau.get("quy_cach", ""), khu_vuc=mau.get("khu_vuc", ""), don_vi=dv,
                       kl_ban_ve=round(kl_bv, 3), kl_gom_du_phong=can, kl_boq=round(kl_bq, 3),
                       chenh_lech=chenh, ghi_chu=ghi.strip("; ")))
    return kq


def tim_sot(ban_ve: list[dict], boq: list[dict]) -> list[dict]:
    """Vật tư phụ/nhân công đi kèm hạng mục đang có nhưng BOQ chưa có khối lượng."""
    co_mat = {d["ma"].casefold() for d in [*ban_ve, *boq]}
    co_kl = {d["ma"].casefold() for d in boq if c.doc_so(d["khoi_luong"], f"BOQ {d['ma']}")}
    kq = []
    for ma, d in c.doc_danh_muc().items():
        cha = [x for x in d["kem_theo"].split("|") if x.casefold() in co_mat]
        if cha and ma.casefold() not in co_kl:
            kq.append(dict(muc="vat_tu_phu", ket_qua="SÓT" if d["muc"] == "bat_buoc" else "HỎI LẠI",
                           ma=ma, ten=d["ten"], don_vi=d["don_vi"],
                           ghi_chu=f"Đi kèm {', '.join(cha)}. {d['co_so_tinh']}"))
    return kq


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ban_ve", type=Path, nargs="+")
    p.add_argument("boq", type=Path)
    p.add_argument("--dung-sai", type=float, default=c.DUNG_SAI, help="cho m, m², m³, kg (mặc định 0.02 = 2%%)")
    p.add_argument("--xuat", type=Path, default=Path("ket-qua-doi-chieu.csv"))
    a = p.parse_args()
    ban_ve = [d for f in a.ban_ve for d in c.doc_csv(f)]
    boq, chet = doc_boq(a.boq)
    kq = doi_chieu(ban_ve, boq, a.dung_sai) + tim_sot(ban_ve, boq)
    c.ghi_csv(a.xuat, kq, COT)
    dem = defaultdict(int)
    for d in kq:
        dem[d["ket_qua"]] += 1
    print("TRẠNG THÁI: DRAFT")
    for nhan, n in dem.items():
        print(f"  {nhan}: {n}")
    for o in chet:
        print("CẢNH BÁO: mất công thức sống tại", o)
    print(f"Chi tiết: {a.xuat}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError) as loi:
        raise SystemExit(f"LỖI: {loi}")
