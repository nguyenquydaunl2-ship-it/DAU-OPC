"""Sinh mẫu Excel checklist BOQ PCCC từ registry/danh-muc-boq.csv.

python tao_checklist.py   (chạy lại sau khi sửa danh mục)
"""
from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as cot_chu
from openpyxl.worksheet.datavalidation import DataValidation

import chung as c

RA = c.CORE / "templates" / "checklist-boq-pccc.xlsx"
R0, SO_DONG = 5, 300
R1 = R0 + SO_DONG - 1

XANH = PatternFill("solid", fgColor="1F3864")
NHAP = PatternFill("solid", fgColor="FFF9E5")
KHOA = PatternFill("solid", fgColor="F2F2F2")
VIEN = Border(*[Side(style="thin", color="BFBFBF")] * 4)
MAU_KQ = {"FFC7CE": [c.MA_LA, c.SAI_DV, c.TRUNG, c.THIEU, c.LECH, "SÓT"],
          "FFEB9C": [c.THUA, c.CHUA_CO_SO, "HỎI LẠI"],
          "C6EFCE": [c.KHOP, "CÓ"]}


def dau_trang(ws, tieu_de: str, phu: str) -> None:
    ws["A1"], ws["A2"] = tieu_de, phu
    ws["A1"].font = Font(bold=True, size=14, color="1F3864")
    ws["A2"].font = Font(italic=True, color="C00000")
    ws.sheet_view.showGridLines = False


def dong_dau(ws, r: int, cot: list[tuple[str, int]]) -> None:
    for i, (ten, rong) in enumerate(cot, 1):
        o = ws.cell(r, i, ten)
        o.font, o.fill, o.border = Font(bold=True, color="FFFFFF"), XANH, VIEN
        o.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[cot_chu(i)].width = rong
    ws.row_dimensions[r].height = 50


def o_bang(o, nhap: bool, so: bool = False) -> None:
    o.border, o.fill = VIEN, NHAP if nhap else KHOA
    o.alignment = Alignment(vertical="top", wrap_text=not so)
    if so:
        o.number_format = "#,##0.00"


def to_mau(ws, vung: str, o_dau: str, bang_mau: dict = MAU_KQ) -> None:
    for mau, nhan in bang_mau.items():
        dk = ",".join(f'{o_dau}="{n}"' for n in nhan)
        ws.conditional_formatting.add(vung, FormulaRule(formula=[f"OR({dk})"], fill=PatternFill(bgColor=mau)))


def kho_in(ws, dong_lap: int | None = None) -> None:
    ws.page_setup.orientation, ws.page_setup.paperSize = "landscape", 8  # A3
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    if dong_lap:
        ws.print_title_rows = f"{dong_lap}:{dong_lap}"


def main(ra: Path = RA) -> None:
    dm = list(c.doc_danh_muc().values())
    he = list(dict.fromkeys(d["he"] for d in dm))
    wb = Workbook()

    # --- Hướng dẫn và tham số
    hd = wb.active
    hd.title = "HUONG_DAN"
    dau_trang(hd, "CHECKLIST RÀ SOÁT BOQ PCCC CHỐNG SÓT KHỐI LƯỢNG", "TRẠNG THÁI: DRAFT - chủ OPC duyệt trước khi phát hành")
    for r, (a, b) in enumerate([
        ("Dự án", None), ("Phiên bản bản vẽ", None), ("Phiên bản BOQ", None), ("Ngày rà soát", None),
        ("Dung sai m, m², m³, kg", c.DUNG_SAI)], 4):
        hd.cell(r, 1, a).font = Font(bold=True)
        o_bang(hd.cell(r, 2, b), True)
    hd["B8"].number_format = "0.0%"
    hd["C8"] = "Đơn vị đếm (cái, bộ, tủ...) luôn phải khớp tuyệt đối. Đổi mức này theo từng dự án."
    for r, t in enumerate([
        "CÁCH DÙNG",
        "1. Ô vàng: nhập tay. Ô xám: công thức, không gõ đè.",
        "2. Sheet BOQ: mỗi dòng là một mã + quy cách + khu vực. Nhập KL bản vẽ (từ dem_dxf.py) và KL BOQ (từ dự toán).",
        "3. % dự phòng để trống nghĩa là 0%. Chủ OPC chọn mức; đơn vị đếm được làm tròn lên.",
        "4. Sheet VAT_TU_PHU: xử lý hết dòng SÓT và HỎI LẠI bằng cách bổ sung vào BOQ hoặc ghi lý do loại trừ.",
        "5. Điểm chưa rõ: ghi vào sheet RFI rồi điền số RFI vào cột ghi chú của sheet BOQ.",
        "6. Đơn giá là dữ liệu C3: chỉ nhập trên bản riêng của bạn, không gửi bản đó cho AI, không đưa vào Git.",
        "", "Ý NGHĨA KẾT QUẢ",
        f"{c.MA_LA}: mã không có trong danh mục.",
        f"{c.SAI_DV}: đơn vị khác danh mục, chưa so được khối lượng.",
        f"{c.TRUNG}: có từ 2 dòng cùng mã, quy cách và khu vực.",
        f"{c.THIEU}: bản vẽ có, BOQ chưa có khối lượng.",
        f"{c.THUA}: BOQ có, bản vẽ chưa đếm thấy.",
        f"{c.CHUA_CO_SO}: vật tư phụ/nhân công chưa có số để so; nhập KL tính được vào cột KL bản vẽ và ghi cơ sở tính ở cột nguồn.",
        f"{c.LECH}: chênh quá dung sai."], 11):
        hd.cell(r, 1, t).font = Font(bold=t.isupper())
    hd.column_dimensions["A"].width, hd.column_dimensions["B"].width = 28, 30

    # --- Danh mục
    ws_dm = wb.create_sheet("DANH_MUC")
    dau_trang(ws_dm, "DANH MỤC MÃ - ĐƠN VỊ", "Sinh từ registry/danh-muc-boq.csv; sửa ở CSV rồi tạo lại mẫu")
    dong_dau(ws_dm, 4, [("Mã", 12), ("Tên", 48), ("Hệ", 24), ("Đơn vị", 10), ("Loại", 12), ("Cơ sở tính", 70)])
    for r, d in enumerate(dm, 5):
        for i, k in enumerate(["ma", "ten", "he", "don_vi", "loai", "co_so_tinh"], 1):
            o_bang(ws_dm.cell(r, i, d[k]), False)
    ws_dm.freeze_panes = "A5"
    dv = list(dict.fromkeys(d["don_vi"] for d in dm))
    ws_dm["H4"] = "Đơn vị chuẩn"
    for r, x in enumerate(dv, 5):
        ws_dm.cell(r, 8, x)
    cuoi = 4 + len(dm)

    def tra(cot: str, r: int) -> str:
        return f"INDEX(DANH_MUC!${cot}$5:${cot}${cuoi},MATCH($B{r},DANH_MUC!$A$5:$A${cuoi},0))"

    # --- BOQ
    ws = wb.create_sheet("BOQ", 1)
    dau_trang(ws, "ĐỐI CHIẾU KHỐI LƯỢNG: BẢN VẼ ↔ BOQ ↔ RFI", "TRẠNG THÁI: DRAFT")
    dong_dau(ws, R0 - 1, [
        ("STT", 6), ("Mã", 12), ("Hệ", 19), ("Tên hạng mục", 36), ("Quy cách", 20), ("Khu vực/Tầng", 15),
        ("Đơn vị", 9), ("KL bản vẽ", 12), ("% dự phòng", 10), ("KL gồm dự phòng", 13), ("KL BOQ", 12),
        ("Chênh lệch", 12), ("Đánh giá", 25), ("Ghi chú RFI", 24), ("Nguồn bản vẽ", 20),
        ("Đơn giá (C3: tự nhập, không gửi AI)", 17), ("Thành tiền", 16)])
    for r in range(R0, R1 + 1):
        do = "OR(" + ",".join(f'$G{r}="{x}"' for x in c.DON_VI_DO) + ")"
        trung = "*".join(f"(${k}${R0}:${k}${R1}=${k}{r})" for k in "BEF")
        gia_tri = {
            "A": f'=IF($B{r}="","",ROW()-{R0 - 1})',
            "C": f'=IF($B{r}="","",IFERROR({tra("C", r)},""))',
            "D": f'=IF($B{r}="","",IFERROR({tra("B", r)},""))',
            "J": f'=IF(OR($B{r}="",$H{r}=""),"",IF({do},ROUND($H{r}*(1+$I{r}),6),ROUNDUP(ROUND($H{r}*(1+$I{r}),6),0)))',
            "L": f'=IF(OR($B{r}="",AND($H{r}="",$K{r}="")),"",ROUND(N($K{r})-N($J{r}),3))',
            "M": (f'=IF($B{r}="","",IF(ISNA(MATCH($B{r},DANH_MUC!$A$5:$A${cuoi},0)),"{c.MA_LA}",'
                  f'IF($G{r}<>{tra("D", r)},"{c.SAI_DV}",IF(SUMPRODUCT({trung})>1,"{c.TRUNG}",'
                  f'IF(AND(N($H{r})>0,N($K{r})=0),"{c.THIEU}",IF(N($H{r})=0,'
                  f'IF({tra("E", r)}="chinh","{c.THUA}","{c.CHUA_CO_SO}"),'
                  f'IF(ABS($L{r})>IF({do},$J{r}*HUONG_DAN!$B$8,0)+0.000000001,"{c.LECH}","{c.KHOP}")))))))'),
            "Q": f'=IF(OR($B{r}="",$P{r}=""),"",$K{r}*$P{r})',
        }
        for i in range(1, 18):
            k = cot_chu(i)
            o = ws.cell(r, i, gia_tri.get(k))
            o_bang(o, k not in gia_tri, k in "HJKLPQ")
        ws[f"I{r}"].number_format = "0.0%"
    ws.freeze_panes = f"E{R0}"
    ws.auto_filter.ref = f"A{R0 - 1}:Q{R1}"
    to_mau(ws, f"M{R0}:M{R1}", f"$M{R0}")
    for vung, ct in [(f"B{R0}:B{R1}", f"=DANH_MUC!$A$5:$A${cuoi}"), (f"G{R0}:G{R1}", f"=DANH_MUC!$H$5:$H${4 + len(dv)}")]:
        v = DataValidation(type="list", formula1=ct, allow_blank=True, errorStyle="warning",
                           error="Giá trị ngoài danh mục", showErrorMessage=True)
        ws.add_data_validation(v)
        v.add(vung)
    v = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                       error="Phải là số không âm", showErrorMessage=True)
    ws.add_data_validation(v)
    v.add(f"H{R0}:I{R1}")
    v.add(f"K{R0}:K{R1}")

    # --- Vật tư phụ
    vt = wb.create_sheet("VAT_TU_PHU", 2)
    dau_trang(vt, "RÀ SÓT VẬT TƯ PHỤ VÀ NHÂN CÔNG", "Tự đối chiếu với sheet BOQ. SÓT = bắt buộc phải xử lý; HỎI LẠI = tùy thiết kế")
    dong_dau(vt, 4, [("Mã", 12), ("Hệ", 21), ("Vật tư phụ / nhân công", 42), ("Đơn vị", 9), ("Đi kèm mã", 24),
                     ("Cơ sở tính", 46), ("Hạng mục chính có mặt", 12), ("KL trong BOQ", 12), ("Kết quả", 17),
                     ("Lý do loại trừ", 28), ("Số RFI", 10)])
    phu = [d for d in dm if d["loai"] != "chinh"]
    for r, d in enumerate(phu, 5):
        ma_boq = f"BOQ!$B${R0}:$B${R1}"
        co = f'SUMPRODUCT(({ma_boq}<>"")*ISNUMBER(SEARCH(", "&{ma_boq}&",",", "&$E{r}&",")))'
        thieu = "SÓT" if d["muc"] == "bat_buoc" else "HỎI LẠI"
        for i, x in enumerate([
            d["ma"], d["he"], d["ten"], d["don_vi"], d["kem_theo"].replace("|", ", "), d["co_so_tinh"],
            f'=IF({co}>0,"Có","Không")', f"=SUMIFS(BOQ!$K${R0}:$K${R1},BOQ!$B${R0}:$B${R1},$A{r})",
            f'=IF($H{r}>0,"CÓ",IF($G{r}="Không","Không áp dụng",IF($J{r}<>"","ĐÃ LOẠI TRỪ","{thieu}")))',
            None, None], 1):
            o_bang(vt.cell(r, i, x), i > 9, i == 8)
    pc = 4 + len(phu)
    vt.freeze_panes = "D5"
    vt.auto_filter.ref = f"A4:K{pc}"
    to_mau(vt, f"I5:I{pc}", "$I5")

    # --- Khu vực
    kv = wb.create_sheet("KHU_VUC", 3)
    dau_trang(kv, "KHỐI LƯỢNG BOQ THEO TẦNG / KHU VỰC", "Gõ tên khu vực vào ô vàng ở dòng 4, đúng như cột Khu vực/Tầng của sheet BOQ")
    dong_dau(kv, 4, [("Mã", 12), ("Tên", 42), ("Đơn vị", 9), *[(None, 13)] * 8, ("Chưa phân khu", 13), ("Tổng", 13)])
    for i in range(4, 12):
        kv.cell(4, i).fill, kv.cell(4, i).font = NHAP, Font(bold=True)
    for r, d in enumerate(dm, 5):
        for i, k in enumerate(["ma", "ten", "don_vi"], 1):
            o_bang(kv.cell(r, i, d[k]), False)
        goc = f"SUMIFS(BOQ!$K${R0}:$K${R1},BOQ!$B${R0}:$B${R1},$A{r}"
        for i in range(4, 12):
            k = cot_chu(i)
            o_bang(kv.cell(r, i, f'=IF({k}$4="","",{goc},BOQ!$F${R0}:$F${R1},{k}$4))'), False, True)
        o_bang(kv.cell(r, 12, f"=ROUND(M{r}-SUM(D{r}:K{r}),6)"), False, True)
        o_bang(kv.cell(r, 13, f"={goc})"), False, True)
    kv.freeze_panes = "D5"

    # --- RFI
    rf = wb.create_sheet("RFI", 4)
    dau_trang(rf, "BẢNG YÊU CẦU LÀM RÕ (RFI)", "TRẠNG THÁI: DRAFT - chủ OPC duyệt trước khi gửi")
    dong_dau(rf, 4, [("Số RFI", 10), ("Ngày", 12), ("Mã", 12), ("Hệ", 21), ("Vị trí / bản vẽ số", 24), ("Nội dung chưa rõ", 46),
                     ("Ảnh hưởng khối lượng", 24), ("Gửi cho", 16), ("Phản hồi", 36), ("Trạng thái", 13)])
    for r in range(5, 65):
        for i in range(1, 11):
            o_bang(rf.cell(r, i), True)
        rf.cell(r, 2).number_format = "dd/mm/yyyy"
    for vung, ds in [("D5:D64", ",".join(he)), ("J5:J64", "Mở,Đã gửi,Đã trả lời,Đóng")]:
        v = DataValidation(type="list", formula1=f'"{ds}"', allow_blank=True)
        rf.add_data_validation(v)
        v.add(vung)
    rf.freeze_panes = "A5"

    # --- Tổng hợp
    th = wb.create_sheet("TONG_HOP", 5)
    dau_trang(th, "TỔNG HỢP KẾT QUẢ RÀ SOÁT", "TRẠNG THÁI: DRAFT")
    dong_dau(th, 4, [("Kết quả", 30), *[(h, 18) for h in he], ("Không rõ hệ", 14), ("Tổng", 12)])
    k_kr, k_t = cot_chu(len(he) + 2), cot_chu(len(he) + 3)
    dong = [(n, "BOQ", "M", "C", R0, R1) for n in c.NHAN] + [(n, "VAT_TU_PHU", "I", "B", 5, pc) for n in ("SÓT", "HỎI LẠI")]
    for r, (n, s, kq, kh, a, b) in enumerate(dong, 5):
        o_bang(th.cell(r, 1, n if s == "BOQ" else f"Vật tư phụ: {n}"), False)
        dem = f'COUNTIFS({s}!${kq}${a}:${kq}${b},"{n}"'
        for i in range(2, len(he) + 2):
            o_bang(th.cell(r, i, f"={dem},{s}!${kh}${a}:${kh}${b},{cot_chu(i)}$4)"), False)
        o_bang(th[f"{k_kr}{r}"], False)
        o_bang(th[f"{k_t}{r}"], False)
        th[f"{k_t}{r}"] = f"={dem})"
        th[f"{k_kr}{r}"] = f"={k_t}{r}-SUM(B{r}:{cot_chu(len(he) + 1)}{r})"
    r_khop = 5 + c.NHAN.index(c.KHOP)
    r = 6 + len(dong)
    for i, (t, ct) in enumerate([
        ("Điểm cần xử lý", f"=SUM({k_t}5:{k_t}{4 + len(dong)})-{k_t}{r_khop}"),
        ("RFI chưa đóng", '=COUNTA(RFI!$A$5:$A$64)-COUNTIF(RFI!$J$5:$J$64,"Đóng")'),
        ("Kết luận", f'=IF(COUNTA(BOQ!$B${R0}:$B${R1})=0,"CHƯA CÓ DỮ LIỆU",IF(B{r}+B{r + 1}=0,"SẴN SÀNG TRÌNH DUYỆT (vẫn là Draft)","CHƯA ĐẠT - còn điểm phải xử lý"))')]):
        th.cell(r + i, 1, t).font = th.cell(r + i, 2, ct).font = Font(bold=True)

    for s in wb:
        kho_in(s, None if s.title == "HUONG_DAN" else 4)
    wb.save(ra)
    print(f"Đã tạo {ra}")


if __name__ == "__main__":
    c.utf8()
    main()
