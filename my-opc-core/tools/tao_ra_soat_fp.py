"""Sinh phiếu Excel rà soát kỹ thuật PCCC từ registry/ra-soat-fp.csv và thong-so-fp.csv.

python tao_ra_soat_fp.py   (chạy lại sau khi sửa danh sách)
"""
from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter as cot_chu
from openpyxl.worksheet.datavalidation import DataValidation

import chung as c
import ra_soat_fp as f
from tao_checklist import dau_trang, dong_dau, kho_in, o_bang, to_mau

RA = c.CORE / "templates" / "ra-soat-ky-thuat-pccc.xlsx"
MAU = {"FFC7CE": [f.KHONG_DAT, f.MAU_THUAN, f.TS_LECH, f.SAI_KL],
       "FFEB9C": [f.THIEU_SL, f.THIEU_LD, f.THIEU_RFI, f.THIEU_CC, f.THIEU_XL, f.TS_MOT],
       "C6EFCE": [f.DAT, f.HOP_LE, f.TS_KHOP]}


def chon(ws, vung: str, ds: list[str]) -> None:
    v = DataValidation(type="list", formula1=f'"{",".join(ds)}"', allow_blank=True, showErrorMessage=True,
                       error="Chọn trong danh sách")
    ws.add_data_validation(v)
    v.add(vung)


def main(ra: Path = RA) -> None:
    muc = c.doc_csv(c.CORE / "registry" / "ra-soat-fp.csv")
    ts = c.doc_csv(c.CORE / "registry" / "thong-so-fp.csv")
    nhom = list(dict.fromkeys(d["nhom"] for d in muc))
    wb = Workbook()

    hd = wb.active
    hd.title = "HUONG_DAN"
    dau_trang(hd, "PHIẾU RÀ SOÁT KỸ THUẬT HỒ SƠ PCCC", "TRẠNG THÁI: DRAFT - chủ OPC duyệt và ký, AI không ký")
    for r, t in enumerate(["Mã dự án", "Phiên bản hồ sơ", "Thời điểm áp dụng quy định", "Ngày rà soát"], 4):
        hd.cell(r, 1, t).font = Font(bold=True)
        o_bang(hd.cell(r, 2), True)
    p0 = 10
    dong_dau(hd, p0 - 1, [("Nhóm", 30), ("Có rà soát?", 26), ("Lý do nếu Không", 60)])
    for r, n in enumerate(nhom, p0):
        for i, v in enumerate([n, "Có", None], 1):
            o_bang(hd.cell(r, i, v), i > 1)
    p1 = p0 + len(nhom) - 1
    chon(hd, f"B{p0}:B{p1}", ["Có", "Không"])
    for r, t in enumerate([
        "CÁCH DÙNG",
        "1. Ô vàng nhập tay, ô xám là công thức. Hệ không có trong dự án: chọn Không và ghi lý do.",
        "2. RA_SOAT: mở bản gốc của văn bản, ghi điều/bảng và trị số yêu cầu. Mẫu cố ý không điền sẵn trị số.",
        "3. Có trị số thì chọn phép so (≥, ≤, =) và nhập cả hai số cùng đơn vị; phiếu tự dò mâu thuẫn với kết luận.",
        "4. Thiếu dữ liệu: chọn CHƯA ĐỦ SỐ LIỆU và ghi số RFI. Không đoán.",
        "5. THONG_SO: chép trị số từ từng tài liệu, cùng đơn vị; ô không có thông tin thì để trống.",
        "6. Mức A: an toàn hoặc pháp lý, phải xử lý trước khi phát hành. Mức B: cần sửa cho đồng bộ hồ sơ.",
        "7. Cuối cùng chạy tools/ra_soat_fp.py: công cụ xét thêm hiệu lực văn bản, phần mà Excel không kiểm được.",
        "8. Mọi đề xuất đổi cỡ ống/cáp, tuyến trục hoặc giải pháp là L2: chờ chủ OPC duyệt."], p1 + 3):
        hd.cell(r, 1, t).font = Font(bold=t.isupper())

    def pham_vi(r: int) -> str:
        return f'IFERROR(INDEX(HUONG_DAN!$B${p0}:$B${p1},MATCH($B{r},HUONG_DAN!$A${p0}:$A${p1},0)),"")="Không"'

    ws = wb.create_sheet("RA_SOAT")
    dau_trang(ws, "RÀ SOÁT KỸ THUẬT", "TRẠNG THÁI: DRAFT")
    dong_dau(ws, 4, [("Mã", 8), ("Nhóm", 19), ("Mức", 6), ("Nội dung rà soát", 46), ("Xem ở đâu", 26),
                     ("Văn bản áp dụng", 22), ("Điều/bảng", 13), ("So sánh", 8), ("Trị số yêu cầu", 11),
                     ("Trị số thực tế", 11), ("Kết luận", 19), ("Vị trí / bằng chứng", 28),
                     ("Hướng xử lý / lý do", 30), ("Số RFI", 9), ("Kiểm phiếu", 22)])
    r1 = 4 + len(muc) + 20  # thêm 20 dòng trống cho mục riêng của dự án
    for r in range(5, r1 + 1):
        d = muc[r - 5] if r - 5 < len(muc) else {}
        co_so = f'OR($H{r}<>"",$I{r}<>"",$J{r}<>"")'
        du_so = f'AND(OR($H{r}="≥",$H{r}="≤",$H{r}="="),ISNUMBER($I{r}),ISNUMBER($J{r}))'
        dat = f'IF($H{r}="≥",$J{r}>=$I{r},IF($H{r}="≤",$J{r}<=$I{r},$J{r}=$I{r}))'
        cuoi = f'IF(AND($K{r}="{f.KHONG_DAT}",$M{r}="",$N{r}=""),"{f.THIEU_XL}","{f.HOP_LE}")'
        kiem = (
            f'=IF($A{r}="","",IF({pham_vi(r)},"{f.NGOAI_PV}",IF($K{r}="","{f.CHUA_RA}",'
            f'IF(AND({",".join(f"$K{r}<>{chr(34)}{k}{chr(34)}" for k in f.KET_LUAN)}),"{f.SAI_KL}",'
            f'IF($K{r}="{f.KHONG_AD}",IF($M{r}="","{f.THIEU_LD}","{f.HOP_LE}"),'
            f'IF($K{r}="{f.THIEU_SL}",IF($N{r}="","{f.THIEU_RFI}","{f.HOP_LE}"),'
            f'IF(OR($F{r}="",AND($G{r}="",$F{r}<>"{f.NOI_BO}"),$L{r}=""),"{f.THIEU_CC}",'
            f'IF({co_so},IF({du_so},IF({dat}<>($K{r}="{f.DAT}"),"{f.MAU_THUAN}",{cuoi}),"{f.THIEU_CC}"),{cuoi}))))))))')
        for i, v in enumerate([d.get("ma"), d.get("nhom"), d.get("muc"), d.get("noi_dung"), d.get("xem_o_dau"),
                               d.get("can_tra") or None, None, None, None, None, None, None, None, None, kiem], 1):
            o_bang(ws.cell(r, i, v), 5 < i < 15 or (not d and i < 15))
    chon(ws, f"B{5 + len(muc)}:B{r1}", nhom)
    chon(ws, f"C5:C{r1}", ["A", "B"])
    chon(ws, f"H5:H{r1}", ["≥", "≤", "="])
    chon(ws, f"K5:K{r1}", f.KET_LUAN)
    to_mau(ws, f"K5:K{r1}", "$K5", MAU)
    to_mau(ws, f"O5:O{r1}", "$O5", MAU)
    ws.freeze_panes, ws.auto_filter.ref = "E5", f"A4:O{r1}"

    wt = wb.create_sheet("THONG_SO")
    dau_trang(wt, "ĐỐI CHIẾU CHÉO THÔNG SỐ GIỮA CÁC TÀI LIỆU", "Cùng thông số phải giống nhau ở mọi tài liệu; nhập cùng đơn vị")
    dong_dau(wt, 4, [("Mã", 8), ("Nhóm", 21), ("Thông số", 38), ("Đơn vị", 10), *[(n, 15) for n in f.NGUON],
                     ("Kết quả", 24), ("Ghi chú / số RFI", 34)])
    t1 = 4 + len(ts) + 15
    for r in range(5, t1 + 1):
        d = ts[r - 5] if r - 5 < len(ts) else {}
        v = f"$E{r}:$I{r}"
        khac = "+".join(f'IF(${k}{r}="",0,SUMPRODUCT(({v}<>"")*({v}<>${k}{r})))' for k in "EFGHI")
        kq = (f'=IF($A{r}="","",IF({pham_vi(r)},"{f.NGOAI_PV}",IF(COUNTA({v})=0,"{f.TS_TRONG}",'
              f'IF(COUNTA({v})=1,"{f.TS_MOT}",IF({khac}>0,"{f.TS_LECH}","{f.TS_KHOP}")))))')
        for i, x in enumerate([d.get("ma"), d.get("nhom"), d.get("thong_so"), d.get("don_vi"), *[None] * 5, kq, None], 1):
            o_bang(wt.cell(r, i, x), i in (5, 6, 7, 8, 9, 11) or (not d and i < 5))
    chon(wt, f"B{5 + len(ts)}:B{t1}", nhom)
    to_mau(wt, f"J5:J{t1}", "$J5", MAU)
    wt.freeze_panes = "E5"

    th = wb.create_sheet("TONG_HOP")
    dau_trang(th, "TỔNG HỢP RÀ SOÁT KỸ THUẬT", "TRẠNG THÁI: DRAFT")
    dong_dau(th, 4, [("Nhóm", 26), *[(k, 14) for k in f.KET_LUAN], (f.CHUA_RA, 12), ("Phiếu chưa hợp lệ", 14), ("Không đạt mức A", 14)])
    rs = lambda k: f"RA_SOAT!${k}$5:${k}${r1}"  # noqa: E731
    for r, n in enumerate(nhom, 5):
        trong = f'{rs("B")},$A{r},{rs("O")},"<>{f.NGOAI_PV}"'
        o_bang(th.cell(r, 1, n), False)
        for i, k in enumerate(f.KET_LUAN, 2):
            o_bang(th.cell(r, i, f'=COUNTIFS({trong},{rs("K")},"{k}")'), False)
        o_bang(th.cell(r, 6, f'=COUNTIFS({rs("B")},$A{r},{rs("O")},"{f.CHUA_RA}")'), False)
        loi = [k for k in f.KIEM_PHIEU if k not in (f.HOP_LE, f.NGOAI_PV, f.CHUA_RA)]
        o_bang(th.cell(r, 7, "=" + "+".join(f'COUNTIFS({rs("B")},$A{r},{rs("O")},"{k}")' for k in loi)), False)
        o_bang(th.cell(r, 8, f'=COUNTIFS({trong},{rs("K")},"{f.KHONG_DAT}",{rs("C")},"A")'), False)
    n1 = 4 + len(nhom)
    tong = n1 + 1
    th.cell(tong, 1, "Tổng")
    for i in range(1, 9):
        if i > 1:
            th.cell(tong, i, f"=SUM({cot_chu(i)}5:{cot_chu(i)}{n1})")
        o_bang(th.cell(tong, i), False)
        th.cell(tong, i).font = Font(bold=True)
    d0 = tong + 2
    for i, (t, ct) in enumerate([
        ("Thông số lệch", f'=COUNTIF(THONG_SO!$J$5:$J${t1},"{f.TS_LECH}")'),
        ("Thông số mới có 1 nguồn", f'=COUNTIF(THONG_SO!$J$5:$J${t1},"{f.TS_MOT}")'),
        ("Nhóm bỏ rà thiếu lý do", f'=COUNTIFS(HUONG_DAN!$B${p0}:$B${p1},"Không",HUONG_DAN!$C${p0}:$C${p1},"")'),
        ("Kết luận", f'=IF(C{tong}+B{d0}>0,"{f.KL_CHUA_DAT}",IF(SUM(B{tong}:F{tong})=0,"{f.KL_CHUA_DU}",'
                     f'IF(D{tong}+F{tong}+G{tong}+B{d0 + 1}+B{d0 + 2}>0,"{f.KL_CHUA_DU}","{f.KL_DAT}")))'),
        ("Thông số chưa nhập", f'=COUNTIF(THONG_SO!$J$5:$J${t1},"{f.TS_TRONG}")'),
        ("Lưu ý", "Thông số chưa nhập không làm đổi kết luận: xác nhận từng mục là không áp dụng. Kết luận này chưa xét hiệu lực văn bản. Phải chạy tools/ra_soat_fp.py trước khi trình duyệt.")]):
        th.cell(d0 + i, 1, t).font = th.cell(d0 + i, 2, ct).font = Font(bold=True)

    for s in wb:
        kho_in(s, None if s.title == "HUONG_DAN" else 4)
    wb.save(ra)
    print(f"Đã tạo {ra}")


if __name__ == "__main__":
    c.utf8()
    main()
