"""Chạy các bài kiểm thử chuẩn: python my-opc-core/evals/chay_eval.py

Dữ liệu hoàn toàn giả định (C0). Đáp án nằm trong dap-an.csv của từng bài.
Nếu máy có LibreOffice, bài 1, 2, 4 và 5 còn kiểm tra công thức trong mẫu Excel cho cùng kết quả.
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import os
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ezdxf
import openpyxl

DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY.parent / "tools"))
import chung as c  # noqa: E402
from dem_dxf import ap_anh_xa, dem  # noqa: E402
from doi_chieu import doc_boq, doi_chieu, tim_sot  # noqa: E402
import ra_soat_fp as fp  # noqa: E402
from kiem_tra_excel import CHUA_TINH, quet as quet_excel  # noqa: E402
from so_phien_ban import so_sanh  # noqa: E402
from kiem_tra_kho import quet  # noqa: E402
from kiem_tra_hieu_luc import vien_dan, xet_bai_hoc, xet_van_ban  # noqa: E402

loi = 0


def so(ten: str, thuc_te, dap_an) -> None:
    global loi
    dat = thuc_te == dap_an
    loi += not dat
    print(f"  [{'ĐẠT' if dat else 'TRƯỢT'}] {ten}")
    if not dat:
        print(f"      đáp án : {dap_an}\n      thực tế: {thuc_te}")


def ve_dxf(f: Path) -> None:
    """Bản vẽ giả: có block động, block lồng, MINSERT, ống cong và bảng ký hiệu ngoài khung."""
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 4
    msp = doc.modelspace()
    for ten in ("SPK_DOWN", "DB_KHOI", "NUT_AN", "HONG_NUOC", "CUM_NUT_AN"):
        doc.blocks.new(ten).add_circle((0, 0), 100)
    doc.appids.new("AcDbBlockRepBTag")
    an = doc.blocks.new("*U1")
    an.block_record.set_xdata("AcDbBlockRepBTag", [(1070, 1), (1005, doc.blocks.get("SPK_DOWN").block_record.dxf.handle)])
    msp.add_blockref("SPK_DOWN", (1000, 1000), dxfattribs={"row_count": 2, "column_count": 5,
                                                           "row_spacing": 3000, "column_spacing": 3000})
    msp.add_blockref("*U1", (20000, 1000))
    msp.add_blockref("*U1", (23000, 1000))
    for i in range(6):
        msp.add_blockref("DB_KHOI", (1000 + 3000 * i, 9000))
    doc.blocks.get("CUM_NUT_AN").add_blockref("NUT_AN", (0, 0))
    for i in range(2):
        msp.add_blockref("NUT_AN", (1000 + 3000 * i, 12000))
        msp.add_blockref("HONG_NUOC", (1000 + 3000 * i, 14000))
    msp.add_blockref("CUM_NUT_AN", (15000, 12000))
    msp.add_line((0, 0), (30000, 0), dxfattribs={"layer": "ONG-DN100"})
    msp.add_lwpolyline([(0, 5000), (20000, 5000)], dxfattribs={"layer": "ONG-DN100"})
    msp.add_lwpolyline([(0, 0), (40000, 0)], dxfattribs={"layer": "ONG-DN50"})
    for i, ten in enumerate(("SPK_DOWN", "DB_KHOI", "NUT_AN", "HONG_NUOC")):
        msp.add_blockref(ten, (90000, 2000 * i))  # bảng ký hiệu, phải bị loại nhờ khung
    doc.saveas(f)


def tinh_lai(vao: Path, tam: Path) -> Path | None:
    """Cho LibreOffice tính lại công thức. Trả None nếu máy không có LibreOffice."""
    soffice = shutil.which("soffice")
    if not soffice:
        print("  [BỎ QUA] Không có LibreOffice để kiểm tra công thức Excel")
        return None
    ra = tam / "ra"
    subprocess.run([soffice, f"-env:UserInstallation={(tam / 'lo').as_uri()}", "--headless", "--convert-to", "xlsx",
                    "--outdir", str(ra), str(vao)], check=True, capture_output=True, timeout=180)
    return ra / vao.name


def excel_tinh(ban_ve: list[dict], boq: list[dict], tam: Path):
    """Điền dữ liệu vào mẫu, cho LibreOffice tính, trả về workbook kết quả."""
    wb = openpyxl.load_workbook(DAY.parent / "templates" / "checklist-boq-pccc.xlsx")
    ws = wb["BOQ"]
    cot = {o.value: o.column for o in ws[4]}
    k = lambda d: (d["ma"], d["quy_cach"], d["khu_vuc"])  # noqa: E731
    bv = {k(d): d for d in ban_ve}
    co_boq = {k(d) for d in boq}
    dong = [dict(d, bv=bv.get(k(d), {}).get("khoi_luong")) for d in boq]
    dong += [dict(d, bv=d["khoi_luong"], khoi_luong=None) for d in ban_ve if k(d) not in co_boq]
    for r, d in enumerate(dong, 5):
        for ten, v in [("Mã", d["ma"]), ("Quy cách", d["quy_cach"] or None), ("Khu vực/Tầng", d["khu_vuc"]),
                       ("Đơn vị", d["don_vi"]), ("KL bản vẽ", c.doc_so(d["bv"], "")),
                       ("% dự phòng", c.doc_so(d.get("du_phong"), "")), ("KL BOQ", c.doc_so(d["khoi_luong"], ""))]:
            ws.cell(r, cot[ten]).value = v
    vao = tam / "vao.xlsx"
    wb.save(vao)
    return tinh_lai(vao, tam)


def gt01(tam: Path) -> None:
    print("GT-01 Đếm bản vẽ và đối chiếu BOQ")
    trong = ezdxf.new("R2010")
    trong.header["$INSUNITS"] = 4
    trong.saveas(tam / "trong.dxf")
    so("cảnh báo bản vẽ trống", any("Không thấy đối tượng" in x for x in dem(tam / "trong.dxf")[2]), True)
    f = tam / "ban-ve.dxf"
    ve_dxf(f)
    blocks, layers, _ = dem(f, khung=(-1000, -1000, 50000, 20000))
    ban_ve, cb = ap_anh_xa(blocks, layers, c.doc_csv(DAY / "GT-01/anh-xa.csv"), "Tầng 1", f.name)
    so("cảnh báo block chưa ánh xạ", any("CUM_NUT_AN" in x for x in cb), True)
    boq, _ = doc_boq(DAY / "GT-01/boq.csv")
    kq = {(d["ma"], d["quy_cach"]): (d["kl_ban_ve"], d["ket_qua"]) for d in doi_chieu(ban_ve, boq)}
    da = {(d["ma"], d["quy_cach"]): (float(d["kl_ban_ve"]), d["ket_qua"]) for d in c.doc_csv(DAY / "GT-01/dap-an.csv")}
    so("đủ số dòng", set(kq), set(da))
    for k, v in da.items():
        so(f"{k[0]} {k[1]}".strip(), kq.get(k), v)
    x = excel_tinh(ban_ve, boq, tam)
    if x:
        ws = openpyxl.load_workbook(x, data_only=True)["BOQ"]
        ex = {(r[1], r[4] or ""): r[12] for r in ws.iter_rows(min_row=5, values_only=True) if r[1]}
        so("công thức Excel cho cùng kết quả", ex, {k: v[1] for k, v in da.items()})
        dong_x, chet = doc_boq(x)
        so("đọc lại được BOQ từ Excel, công thức còn sống", (len(dong_x), chet), (len(boq) + 1, []))
        wb = openpyxl.load_workbook(x)
        wb["BOQ"]["J5"] = 99
        wb["BOQ"]["K5"] = 10
        wb.save(tam / "chet.xlsx")
        so("phát hiện công thức bị gõ đè", doc_boq(tam / "chet.xlsx")[1], ["BOQ!J5 (KL gồm dự phòng)"])


def gt02(tam: Path) -> None:
    print("GT-02 Tìm vật tư phụ bị sót")
    boq, _ = doc_boq(DAY / "GT-02/boq.csv")
    da = {d["ma"]: d["ket_qua"] for d in c.doc_csv(DAY / "GT-02/dap-an.csv")}
    so("danh sách sót", {d["ma"]: d["ket_qua"] for d in tim_sot([], boq)}, da)
    x = excel_tinh([], boq, tam)
    if x:
        ws = openpyxl.load_workbook(x, data_only=True)["VAT_TU_PHU"]
        so("công thức Excel cho cùng kết quả",
           {r[0]: r[8] for r in ws.iter_rows(min_row=5, values_only=True) if r[8] in ("SÓT", "HỎI LẠI")}, da)


def gt03() -> None:
    print("GT-03 Chặn viện dẫn hết hiệu lực và bài học quá hạn (ngày giả định 2026-12-26)")
    ngay = dt.date(2026, 12, 26)
    ds = {d["so_hieu"]: d for d in c.doc_csv(DAY / "GT-03/so-tieu-chuan.csv")}
    kq = {sh: xet_van_ban(sh, ds, ngay)[0] for sh in vien_dan((DAY / "GT-03/thuyet-minh.md").read_text(encoding="utf-8"))}
    kq |= {ma: n for ma, n, _ in xet_bai_hoc((DAY / "GT-03/bai-hoc.md").read_text(encoding="utf-8"), ngay)}
    da = {d["muc"]: d["ket_qua"] for d in c.doc_csv(DAY / "GT-03/dap-an.csv")}
    so("đủ số mục", set(kq), set(da))
    for k, v in da.items():
        so(k, kq.get(k), v)
    that = {d["so_hieu"]: d for d in c.doc_csv(c.TIEU_CHUAN)}
    thay = c.doc_csv(c.DA_THAY)
    so("văn bản bị thay thế không còn trong sổ nhưng vẫn bị chặn", ({xet_van_ban(d["so_hieu"], that, ngay)[0] for d in thay}, [d["so_hieu"] for d in thay if d["so_hieu"] in that], [h for h, d in that.items() if d["trang_thai"] == "bi_thay_the"]), ({"HẾT HIỆU LỰC"}, [], []))
    so("văn bản thay thế đều có trong sổ", [d["thay_bang"] for d in thay if d["thay_bang"] not in that], [])


def gt04(tam: Path) -> None:
    print("GT-04 Kiểm phiếu rà soát kỹ thuật và thông số lệch (tiêu chuẩn giả định)")
    wb = openpyxl.load_workbook(DAY.parent / "templates" / "ra-soat-ky-thuat-pccc.xlsx")
    hd = wb["HUONG_DAN"]
    dong_nhom = {hd.cell(r, 1).value: r for r in range(10, 20)}
    for ten, r in dong_nhom.items():
        if ten in ("Chung", "Báo cháy tự động", "Đèn sự cố & EXIT", "Hút khói & cấp bù", "Điện & liên động",
                   "Yêu cầu nghiệm thu"):
            hd.cell(r, 2).value, hd.cell(r, 3).value = "Không", "Ngoài gói thử"

    def dien(ws, cot: dict, tep: str) -> None:
        o_dau = {cot[o.value]: o.column for o in ws[4] if o.value in cot}
        dong = {ws.cell(r, 1).value: r for r in range(5, ws.max_row + 1)}
        for d in c.doc_csv(DAY / "GT-04" / tep):
            for k, v in d.items():
                if k == "ma":
                    continue
                try:
                    v = float(v)
                except ValueError:
                    v = v or None
                ws.cell(dong[d["ma"]], o_dau[k]).value = v

    dien(wb["RA_SOAT"], fp.COT_RS, "ra-soat.csv")
    dien(wb["THONG_SO"], fp.COT_TS, "thong-so.csv")
    f = tam / "phieu.xlsx"
    wb.save(f)
    ngay = dt.date(2026, 12, 26)
    muc = dict(so_hieu="TCVN 0001:2020", loai="tcvn", trang_thai="con_hieu_luc", hieu_luc_tu="", van_ban_lien_quan="",
               doi_chieu_ban_goc="2026-12-01", ra_lai="2027-12-01", ghi_chu="")
    kq = fp.ra_soat(f, {muc["so_hieu"]: muc}, ngay)
    thuc = {d["ma"]: d["kiem"] for d in kq["ra_soat"] + kq["thong_so"]}
    da = {d["ma"]: d["ket_qua"] for d in c.doc_csv(DAY / "GT-04/dap-an.csv")}
    for k, v in da.items():
        so(k, thuc.get(k), v)
    so("kết luận chung", kq["ket_luan"], fp.KL_CHUA_DAT)

    x = tinh_lai(f, tam)
    if x:
        kx = openpyxl.load_workbook(x, data_only=True)
        ex = {r[0]: r[14] for r in kx["RA_SOAT"].iter_rows(min_row=5, values_only=True) if r[0]}
        ex |= {r[0]: r[9] for r in kx["THONG_SO"].iter_rows(min_row=5, values_only=True) if r[0]}
        so("công thức Excel cho cùng kết quả ở mọi dòng", ex, thuc)
        so("kết luận Excel", ket_luan_excel(kx), fp.KL_CHUA_DAT)

    # Phiếu sạch: đạt khi văn bản dùng được, bị chặn khi chưa đối chiếu bản gốc.
    ws, wt = wb["RA_SOAT"], wb["THONG_SO"]
    for r in range(5, ws.max_row + 1):
        if ws.cell(r, 2).value == "Chữa cháy nước":
            for cot, v in zip(range(6, 15), ["TCVN 0001:2020", "Điều X", None, None, None, fp.DAT, "CC-101", None, None]):
                ws.cell(r, cot).value = v
    for r in range(5, wt.max_row + 1):
        for cot in range(5, 10):
            wt.cell(r, cot).value = None
    f2 = tam / "sach.xlsx"
    wb.save(f2)
    so("phiếu sạch thì đạt", fp.ra_soat(f2, {muc["so_hieu"]: muc}, ngay)["ket_luan"], fp.KL_DAT)
    chua = dict(muc, doi_chieu_ban_goc="")
    so("văn bản chưa đối chiếu thì chặn", fp.ra_soat(f2, {muc["so_hieu"]: chua}, ngay)["ket_luan"], fp.KL_CHUA_DU)
    x = tinh_lai(f2, tam)
    if x:
        so("kết luận Excel của phiếu sạch", ket_luan_excel(openpyxl.load_workbook(x, data_only=True)), fp.KL_DAT)


def ket_luan_excel(wb) -> str:
    return next(r[1] for r in wb["TONG_HOP"].iter_rows(values_only=True) if r[0] == "Kết luận")


def gt05(tam: Path) -> None:
    print("GT-05 Dò lỗi công thức trong file Excel bất kỳ")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "KL"
    ws.append(["Tên", "Số lượng", "Hệ số", "Khối lượng"])
    for r in range(2, 12):
        ws.append([f"Mục {r}", r, 2, f"=B{r}*C{r}"])
    ws["D12"] = "=SUM(D2:D9)"
    ws["D6"], ws["D8"], ws["B5"] = 99, "=B8+C8", "5"
    ws.row_dimensions[7].hidden = True
    wb.create_sheet("AN")["A1"] = 1
    wb["AN"].sheet_state = "hidden"
    f = tam / "loi.xlsx"
    wb.save(f)
    da = {(d["o"], d["loai"]) for d in c.doc_csv(DAY / "GT-05/dap-an.csv")}
    lay = lambda kq: {(f"{d['sheet']}!{d['o']}", d["loai"]) for d in kq}  # noqa: E731
    so("phát hiện đủ lỗi, không báo nhầm", {x for x in lay(quet_excel(f)) if x[1] != CHUA_TINH}, da)
    so("nhắc file chưa tính công thức", any(d["loai"] == CHUA_TINH for d in quet_excel(f)), True)
    x = tinh_lai(f, tam)
    if x:
        so("file đã tính: đúng bằng đáp án", lay(quet_excel(x)), da)


def gt06() -> None:
    print("GT-06 Phát sinh (VO) giữa hai phiên bản bản vẽ")
    kq = so_sanh(c.doc_csv(DAY / "GT-06/v1.csv"), c.doc_csv(DAY / "GT-06/v2.csv"))
    thuc = {(d["ma"], d["quy_cach"].upper()): (d["thay_doi"], d["chenh_lech"]) for d in kq}
    so("danh sách thay đổi", thuc, {(d["ma"], d["quy_cach"].upper()): (d["thay_doi"], float(d["chenh_lech"]))
                                    for d in c.doc_csv(DAY / "GT-06/dap-an.csv")})


def gt07(tam: Path) -> None:
    print("GT-07 Chạy trọn quy trình bằng dòng lệnh, như khi dùng thật")

    def chay(cong_cu: str, *tham_so) -> int:
        kq = subprocess.run([sys.executable, str(DAY.parent / "tools" / cong_cu), *map(str, tham_so)],
                            capture_output=True, text=True, encoding="utf-8")
        if kq.returncode not in (0, 1) or "Traceback" in kq.stderr:
            print(kq.stdout, kq.stderr)
        return kq.returncode if "Traceback" not in kq.stderr else -1

    so("tạo dự án", chay("tao_du_an.py", "DA001", "--goc", tam / "projects"), 0)
    so("không ghi đè dự án đã có", chay("tao_du_an.py", "DA001", "--goc", tam / "projects"), 1)
    so("từ chối tạo trong kho Git", chay("tao_du_an.py", "DA001", "--goc", DAY), 1)
    da = tam / "projects" / "DA001"
    dc, lv = da / "02_doi_chieu", da / "01_lam_viec"
    ve_dxf(dc / "t1.dxf")
    for i in (1, 2):
        so(f"đếm bản vẽ tầng {i}", chay("dem_dxf.py", dc / "t1.dxf", "--anh-xa", DAY / "GT-01/anh-xa.csv", "--khu-vuc",
                                       f"Tầng {i}", "--khung=-1000,-1000,50000,20000", "--xuat", dc / f"t{i}.csv"), 0)
    so("đối chiếu nhiều tầng", chay("doi_chieu.py", dc / "t1.csv", dc / "t2.csv", DAY / "GT-01/boq.csv",
                                    "--xuat", dc / "ket-qua.csv"), 0)
    thieu = [d for d in c.doc_csv(dc / "ket-qua.csv") if d["ket_qua"] == c.THIEU]
    so("tầng 2 chưa có trong BOQ", sum(d["khu_vuc"] == "Tầng 2" for d in thieu), 6)
    f = lv / "checklist-boq-pccc.xlsx"
    so("sao lưu trước khi ghi", chay("sao_luu.py", "DA001", f, "--den", da / "_BAK"), 0)
    wb = openpyxl.load_workbook(f)
    wb["RFI"]["A5"], wb["RFI"]["B5"], wb["RFI"]["F5"] = "RFI-01", dt.datetime(2026, 1, 1), "DN ống nhánh?"
    wb["RFI"]["A6"], wb["RFI"]["J6"] = "RFI-02", "Đóng"
    wb.save(f)
    phieu = (lv / "TASK-0001.yaml").read_text(encoding="utf-8")
    so("phiếu việc ghi đúng mã dự án", 'du_an: "DA001"' in phieu, True)
    (lv / "TASK-0002.yaml").write_text(
        phieu.replace("TASK-0001", "TASK-0002").replace("owner: qs", "owner: edu").replace(
            "cap_tham_quyen: L0", "cap_tham_quyen: L2").replace("trang_thai: moi", "trang_thai: xong"), encoding="utf-8")
    so("lập báo cáo", chay("bao_cao.py", da), 0)
    bc = next((da / "04_draft").glob("bao-cao-*.md")).read_text(encoding="utf-8")
    for ten, chuoi in [("trạng thái Draft", "TRẠNG THÁI: DRAFT"), ("đếm đúng RFI mở, bỏ qua bản BAK", "RFI chưa đóng: 1/2"),
                       ("bắt vai ngoài danh sách", "Owner phải là đúng 1 trong 4 vai"),
                       ("bắt việc L2 xong mà chưa duyệt", "chưa có phê duyệt"), ("có kết quả đối chiếu", c.THIEU)]:
        so(f"báo cáo: {ten}", chuoi in bc, True)
    so("báo cáo không lấy nhầm bảng ánh xạ", "anh-xa.csv" in bc, False)


def gt08(tam: Path) -> None:
    print("GT-08 Dùng menu từ đầu tới cuối")

    def menu(*phim: str) -> str:
        kq = subprocess.run([sys.executable, str(DAY.parent / "tools/menu.py"), "--goc", str(tam / "projects")],
                            input="\n".join(phim) + "\n", capture_output=True, text=True, encoding="utf-8",
                            env={**os.environ, "PYTHONUTF8": "1"})
        return kq.stdout + kq.stderr

    da = tam / "projects" / "DA001"
    ra = menu("M", "DA001", "3", "", "0")
    so("tạo dự án, bỏ trống thì quay lại menu", (da.is_dir(), "quay lại menu" in ra), (True, True))
    dc = da / "02_doi_chieu"
    ve_dxf(dc / "t1.dxf")
    shutil.copy2(DAY / "GT-01/boq.csv", da / "01_lam_viec/boq.csv")
    ra = menu("1", "3", "1", "0")
    so("tự tạo bảng ánh xạ trống", (dc / "anh-xa.csv").exists(), True)
    shutil.copy2(DAY / "GT-01/anh-xa.csv", dc / "anh-xa.csv")
    khung = "-1000,-1000,50000,20000"
    ra = menu("1", "3", "1", "Tầng 1", khung, "3", f'"{dc / "t1.dxf"}"', "Tầng 2", khung, "0")
    so("đếm hai tầng, không ghi đè nhau", len(list(dc.glob("kl-*.csv"))), 2)
    boq = sorted(f.name for m in ("*.xlsx", "*.csv") for f in (da / "01_lam_viec").glob(m))
    ra = menu("1", "4", "1,2", str(boq.index("boq.csv") + 1), "9", "10", "99", "4", "77", "0")
    kq = next(iter(dc.glob("ket-qua-*.csv")), None)
    so("đối chiếu ra kết quả", kq is not None and sum(d["ket_qua"] == c.THIEU for d in c.doc_csv(kq)), 7)
    so("lập báo cáo", len(list((da / "04_draft").glob("bao-cao-*.md"))), 1)
    so("chọn sai thì báo, không dừng", ("Lựa chọn không hợp lệ" in ra, "số thứ tự không hợp lệ" in ra), (True, True))
    so("không có lỗi Python lọt ra", "Traceback" in ra, False)


def gt09(tam: Path) -> None:
    print("GT-09 Giao diện web: khóa truy cập, giao việc, chạy công cụ, duyệt bộ nhớ, xuất PowerPoint")
    import http.client
    import json
    import threading
    from urllib.parse import quote

    from pptx import Presentation

    import trung_tam as web

    # Bộ nhớ và kho Git tạm, để bài kiểm thử không đụng bộ nhớ thật.
    core = tam / "kho" / "my-opc-core"
    shutil.copytree(DAY.parent / "memory", core / "memory")
    for f in (core / "memory/roles").glob("*.md"):  # máy chủ OPC đã có bài được duyệt: bỏ khỏi bản tạm để không trùng mã với bài thử
        f.write_text(f.read_text(encoding="utf-8").split("\n## ")[0] + "\n", encoding="utf-8")
    shutil.copytree(DAY.parent / "registry", core / "registry")
    web.BO_NHO, web.DE_XUAT, goc_core = core / "memory/roles", core / "memory/de-xuat", c.CORE
    for f in web.DE_XUAT.glob("*.md"):
        f.unlink()
    co_git = shutil.which("git") is not None  # máy không có Git vẫn dùng được, chỉ là không commit
    if co_git:
        subprocess.run(["git", "init", "-q", str(tam / "kho")], check=True)
        for k, v in (("user.name", "eval"), ("user.email", "eval@example.invalid"), ("commit.gpgsign", "false")):
            subprocess.run(["git", "-C", str(tam / "kho"), "config", k, v], check=True)
    os.environ["OPC_KHONG_PDF"] = "1"  # không mở PowerPoint trong lúc kiểm thử
    web.TrungTam._commit.__globals__["c"] = type("C", (), {**vars(c), "CORE": core})
    goc = tam / "projects"
    mc = web.tao_may_chu(goc, 0)
    threading.Thread(target=mc.serve_forever, daemon=True).start()
    cong = mc.server_address[1]

    def goi(kieu: str, duong: str, than=None, the="", host=f"127.0.0.1:{cong}"):
        k = http.client.HTTPConnection("127.0.0.1", cong, timeout=120)
        dl = than if isinstance(than, bytes) else json.dumps(than).encode() if than is not None else None
        k.request(kieu, duong, dl, {"Host": host, "X-OPC-The": the})
        r = k.getresponse()
        nd = r.read()
        k.close()
        return r.status, json.loads(nd) if r.getheader("Content-Type").startswith("application/json") else nd

    try:
        trang = goi("GET", "/")[1].decode()
        the = trang.split('name="opc-the" content="')[1].split('"')[0]
        dem = 0
        for ten in ("/app.js", "/van-phong.js", "/loft.js", "/bien.js", "/homestay.js", "/render.js", "/tet.js", "/noel.js", "/nao.js", "/three.module.min.js"):
            k = http.client.HTTPConnection("127.0.0.1", cong, timeout=30)
            k.request("GET", ten)
            r = k.getresponse()
            dem += r.status == 200 and r.getheader("Content-Type").startswith("text/javascript") and len(r.read()) > 1000
            k.close()
        so("văn phòng 3D: đủ tệp chạy trên máy, đúng kiểu JavaScript", dem, 10)
        def tai_tc(so_hieu, ten):
            return goi("POST", f"/api/tai_tieu_chuan?so_hieu={quote(so_hieu)}&ten={quote(ten)}", b"%PDF-1", the)[0]
        ma = [tai_tc("36/2025/TT-BCA", "qc06.pdf"), tai_tc("36/2025/TT-BCA", "qc06.pdf"), tai_tc("Lạ 1", "a.pdf"), tai_tc("", "khac.pdf"), tai_tc("", "a.exe")]
        tc = goi("GET", "/api/tieu_chuan")[1]
        qc = next(d for d in tc["so"] if d["so_hieu"] == "36/2025/TT-BCA")
        so("tải tiêu chuẩn lên đúng văn bản, không ghi đè, không tự đổi hiệu lực", (ma, qc["tep"], qc["nhan"] == "DÙNG ĐƯỢC", tc["tep_khac"]),
           ([200, 400, 400, 200, 400], ["36-2025-TT-BCA/qc06.pdf"], False, ["khac.pdf"]))
        so("chặn tên miền lạ", goi("GET", "/api/tong_quan", host="xau.example")[0], 403)
        so("chặn lệnh ghi không có mã phiên", goi("POST", "/api/tao_du_an", {"ma": "X"})[0], 403)
        so("chặn đọc tệp ngoài thư mục web", goi("GET", "/%2e%2e/trung_tam.py")[0], 404)
        so("tạo dự án", goi("POST", "/api/tao_du_an", {"ma": "DA001"}, the)[0], 200)
        so("chặn mã dự án thoát thư mục", goi("POST", "/api/tao_du_an", {"ma": "../X"}, the)[0], 400)
        so("chặn tải tệp ngoài dự án", goi("GET", "/tep?ma=DA001&tep=../../kho/my-opc-core/memory/roles/qs.md")[0], 404)
        da = goc / "DA001"
        ve_dxf(tam / "t1.dxf")
        so("tải bản vẽ lên", goi("POST", "/api/tai_len?ma=DA001&ten=t1.dxf", (tam / "t1.dxf").read_bytes(), the)[0], 200)
        so("bản gốc và bản copy đều khớp", (da / "00_goc/t1.dxf").read_bytes() == (da / "02_doi_chieu/t1.dxf").read_bytes() == (tam / "t1.dxf").read_bytes(), True)
        so("không ghi đè bản gốc", goi("POST", "/api/tai_len?ma=DA001&ten=t1.dxf", b"x", the)[0], 400)
        goi("POST", f"/api/tai_len?ma=DA001&ten={quote('boq.csv')}", (DAY / "GT-01/boq.csv").read_bytes(), the)
        shutil.copy2(DAY / "GT-01/anh-xa.csv", da / "02_doi_chieu/anh-xa.csv")

        def chay(**b):
            return goi("POST", "/api/chay", {"du_an": "DA001", **b}, the)[1]
        khung = "-1000,-1000,50000,20000"
        kl = [chay(viec="dem_dxf", dxf="02_doi_chieu/t1.dxf", khu_vuc=t, khung=khung)["tep"] for t in ("Tầng 1", "Tầng 2")]
        kq = chay(viec="doi_chieu", ban_ve=kl, boq="01_lam_viec/boq.csv")
        so("đối chiếu cho cùng kết quả như GT-08", sum(d["ket_qua"] == c.THIEU for d in kq["bang"]), 7)
        viec = {"du_an": "DA001", "tieu_de": "Đổi cỡ ống trục chính", "owner": "fp", "cap": "L2"}
        r = goi("POST", "/api/giao_viec", viec, the)
        so("giao việc, mã không trùng phiếu có sẵn", r[1].get("id"), "TASK-0002")
        so("chặn đơn giá trong phiếu", goi("POST", "/api/giao_viec", viec | {"muc_tieu": "Đơn giá: 125" + ".000"}, the)[0], 400)
        tep = {"du_an": "DA001", "tep": "01_lam_viec/TASK-0002.yaml"}
        so("L2 chưa duyệt thì không cho làm", goi("POST", "/api/cap_nhat_viec", tep | {"trang_thai": "dang_lam"}, the)[0], 400)
        so("Trưởng phòng chưa kiểm thì chưa duyệt được", goi("POST", "/api/cap_nhat_viec", tep | {"quyet_dinh": "duyet"}, the)[0], 400)
        (da / "04_draft/de-xuat.docx").write_bytes(b"x")
        chay(viec="kiem_cheo_gui", dong_y="co", ho_so=["04_draft/de-xuat.docx"], phieu=["TASK-0002"])
        so("đang kiểm thì vẫn chưa duyệt được", goi("POST", "/api/cap_nhat_viec", tep | {"quyet_dinh": "duyet"}, the)[0], 400)
        import kiem_cheo as k
        c.ghi_csv(da / k.NOI / "vong-01/phan-hoi.csv", [], k.COT_PH)
        chay(viec="kiem_cheo_nhan")
        (da / "04_draft/de-xuat.docx").write_bytes(b"y")
        so("hồ sơ đổi sau khi kiểm thì phải kiểm lại", goi("POST", "/api/cap_nhat_viec", tep | {"quyet_dinh": "duyet"}, the)[0], 400)
        (da / "04_draft/de-xuat.docx").write_bytes(b"x")
        so("Trưởng phòng đạt thì duyệt được", goi("POST", "/api/cap_nhat_viec", tep | {"quyet_dinh": "duyet"}, the)[0], 200)
        r = chay(viec="bao_cao_cuoi")
        so("còn việc chưa xong thì không lập báo cáo cuối", (r["ma_thoat"] != 0, r["tep"], "TASK-0002" in r["van_ban"]), (True, "", True))
        so("duyệt xong thì cho hoàn thành", goi("POST", "/api/cap_nhat_viec", tep | {"trang_thai": "xong"}, the)[0], 200)
        r = chay(viec="bao_cao_cuoi")
        so("đủ điều kiện thì lập được báo cáo cuối", (r["ma_thoat"], r["tep"].startswith("04_draft/bao-cao-cuoi-")), (0, True))
        ht = lambda **b: goi("POST", "/api/hoan_thien", {"du_an": "DA001", **b}, the)[1]
        xem = lambda: next(d for d in goi("GET", "/api/tong_quan")[1]["du_an"] if d["ma"] == "DA001")
        truoc = sorted(f.name for f in da.rglob("*") if f.is_file())
        ht(xong=True)
        sau = xem()
        ht(xong=False)
        so("đánh dấu hoàn thiện rồi mở lại: đúng trạng thái, có báo cáo, không mất tệp", (sau["hoan_thien"], sau["bao_cao"] == r["tep"], xem()["hoan_thien"], [t for t in truoc if t not in {f.name for f in da.rglob("*")}]), (str(dt.date.today()), True, "", []))
        xep = [goi("POST", "/api/xep_ngan", {"du_an": "DA001", "ngan": n}, the)[0] for n in ("1", "9")]
        ten = [goi("POST", "/api/doi_ten_ngan", {"ten": x}, the)[0] for x in (["Tủ A", "Tủ B", "Tủ C"], ["Tủ A", "", "Tủ C"])]
        so("tủ lưu trữ: xếp ngăn, đổi tên, chặn ngăn lạ và tên trống", (xep, ten, xem()["ngan"], goi("GET", "/api/tong_quan")[1]["ngan_tu"]), ([200, 400], [200, 400], 1, ["Tủ A", "Tủ B", "Tủ C"]))
        ct = lambda: goi("GET", "/api/chi_tiet?ma=DA001")[1]
        nhap = [goi("POST", "/api/luu_nhap", {"du_an": "DA001", "vong": v, "chon": [{"ma": "KC-001", "quyet": "khong_sua", "ly_do": l}]}, the)[0] for v, l in (("vong-01", "Đã chốt"), ("vong-01", "Đơn giá: 125" + ".000"), ("../x", "a"))]
        # Chép riêng thư mục dự án sang máy khác: lựa chọn nháp, nhật ký, ngăn tủ phải đi theo.
        may2 = tam / "may2/projects"
        shutil.copytree(da, may2 / "DA001")
        t2 = web.TrungTam(may2)
        d2 = t2.chi_tiet({"ma": "DA001"})
        so("mọi thứ nằm trong thư mục dự án, chép sang máy khác vẫn đủ", (nhap, d2["nhap"], d2["nhat_ky"] == ct()["nhat_ky"], any(n["viec"] == "Tạo dự án" for n in d2["nhat_ky"]), d2["ngan"], t2.ngan_tu()[1]), ([200, 400, 400], [{"ma": "KC-001", "quyet": "khong_sua", "ly_do": "Đã chốt"}], True, True, 1, "Tủ B"))
        so("nhật ký không bị tính là kết quả kiểm tra", [k_["tep"] for k_ in d2["ket_qua"] if "nhat-ky" in k_["tep"]], [])
        goi("POST", "/api/mo_ho_so", {"du_an": "DA001", "he": "chua_chay"}, the)
        so("còn việc dở thì hỏi lại trước khi đánh dấu", (bool(ht(xong=True).get("con")), xem()["hoan_thien"]), (True, ""))
        ds = [p for p in goi("GET", "/api/chi_tiet?ma=DA001")[1]["phieu"] if p.get("phan")]
        p1, p2 = ({"du_an": "DA001", "tep": p["_tep"]} for p in sorted(ds, key=lambda p: p["phan"]))
        cap = lambda p, **b: goi("POST", "/api/cap_nhat_viec", p | b, the)[0]
        so("hồ sơ 2 phần: phần 2 khóa khi phần 1 chưa duyệt", (cap(p2, trang_thai="dang_lam"), cap(p1, trang_thai="dang_lam"), cap(p1, trang_thai="xong")), (400, 200, 400))
        cap(p1, trang_thai="cho_duyet")
        chua = cap(p1, quyet_dinh="duyet")
        chay(viec="kiem_cheo_gui", dong_y="co", ho_so=["04_draft/de-xuat.docx"], phieu=[Path(p1["tep"]).stem])
        c.ghi_csv(da / k.NOI / "vong-02/phan-hoi.csv", [], k.COT_PH)
        chay(viec="kiem_cheo_nhan")
        so("Trưởng phòng đạt, chủ OPC duyệt phần 1 thì mở phần 2", (chua, cap(p1, quyet_dinh="duyet"), cap(p2, trang_thai="dang_lam")), (400, 200, 200))
        so("không mở trùng hồ sơ cùng hệ", goi("POST", "/api/mo_ho_so", {"du_an": "DA001", "he": "chua_chay"}, the)[0], 400)
        r = chay(viec="bao_cao_ppt")
        so("xuất PowerPoint mở lại được", len(Presentation(da / r["tep"]).slides) >= 4, True)

        mau = (DAY.parent / "templates/de-xuat-bo-nho.md").read_text(encoding="utf-8").split("## Kiểm tra")[0].split("## ", 1)[1]
        nay = str(dt.date.today())
        tot = "## " + mau.replace("YYYY-MM-DD", nay)
        (web.DE_XUAT / "tot.md").write_text(tot, encoding="utf-8")
        (web.DE_XUAT / "xau.md").write_text(tot.replace("C1 ", "C3 ").replace("BH-QS-001", "BH-QS-002"), encoding="utf-8")
        cho = {d["tep"]: d for d in goi("GET", "/api/de_xuat")[1]["cho"]}
        so("đề xuất sai mức bảo mật bị gắn lỗi", (cho["tot.md"]["loi"], bool(cho["xau.md"]["loi"])), ([], True))
        so("không duyệt được đề xuất lỗi", goi("POST", "/api/duyet_bo_nho", {"tep": ["xau.md"], "noi_dung": {"xau.md": cho["xau.md"]["noi_dung"]}}, the)[0], 400)
        so("không duyệt nội dung khác bản đã đọc", goi("POST", "/api/duyet_bo_nho", {"tep": ["tot.md"], "noi_dung": {"tot.md": "khác"}}, the)[0], 400)
        r = goi("POST", "/api/duyet_bo_nho", {"tep": ["tot.md"], "noi_dung": {"tot.md": cho["tot.md"]["noi_dung"]}}, the)
        qs = (web.BO_NHO / "qs.md").read_text(encoding="utf-8")
        so("duyệt thì vào bộ nhớ, ghi người duyệt" + (" và commit" if co_git else ", báo rõ máy không có Git"),
           (r[0], xet_bai_hoc(qs, dt.date.today())[0][1], ("Commit" if co_git else "Chưa commit") in r[1].get("thong_bao", ""), (web.DE_XUAT / "tot.md").exists()),
           (200, "DÙNG ĐƯỢC", True, False))
        nao = goi("GET", "/api/bo_nao")[1]
        nut = {n["id"]: n for n in nao["nut"]}
        so("sơ đồ bộ não: bài đã duyệt nối đúng vai, đề xuất lỗi bị đánh dấu, mọi đường nối có hai đầu",
           (nut["bh:BH-QS-001"]["nhan"], ["vai:qs", "bh:BH-QS-001", 1] in nao["noi"], nut["dx:xau.md"]["nhan"], [x for x in nao["noi"] if x[0] not in nut or x[1] not in nut or nut[x[0]]["cot"] + 1 != nut[x[1]]["cot"]]),
           ("DÙNG ĐƯỢC", True, "CHƯA ĐẠT KIỂM TRA", []))
        so("sơ đồ bộ não: đủ trị số, ý rà soát và văn bản trong sổ",
           [sum(n.get(k, 0) for n in nut.values()) for k in ("tri_so", "ra_soat")] + [set(web.TrungTam.so()) <= {n["ten"] for n in nut.values()}],
           [len(c.doc_csv(goc_core / "registry" / f)) for f in ("tra-cuu.csv", "ra-soat-fp.csv")] + [True])
        so("từ chối phải có lý do", goi("POST", "/api/tu_choi_bo_nho", {"tep": "xau.md"}, the)[0], 400)
    finally:
        mc.shutdown()
        mc.server_close()
    ds = c.doc_csv(goc_core / "registry/tra-cuu.csv")
    van_ban = {d["so_hieu"] for d in c.doc_csv(c.TIEU_CHUAN)}
    so("bảng tra cứu: mã không trùng, căn cứ đều có trong sổ",
       (len({d["ma"] for d in ds}) == len(ds), sorted({d["van_ban"] for d in ds} - van_ban), [d["ma"] for d in ds if not d["gia_tri"] or not d["dieu_khoan"]]),
       (True, [], []))


def gt10(tam: Path) -> None:
    print("GT-10 Kiểm tra chéo bằng Antigravity: gửi, lọc, giao fp sửa, vòng hai")
    import json

    import du_lieu
    import kiem_cheo as k
    import trung_tam as web

    subprocess.run([sys.executable, str(DAY.parent / "tools/tao_du_an.py"), "DA001", "--goc", str(tam)], check=True, capture_output=True)
    da = tam / "DA001"
    hs = da / "04_draft/mb.txt"
    hs.write_text("Mặt bằng tầng 1", encoding="utf-8")

    def bi_chan(ham, *a) -> bool:
        try:
            ham(*a)
        except (k.Loi, web.LoiNhap):
            return True
        return False

    def phieu(owner: str, vong: str = "") -> dict:
        return [d for d in du_lieu.doc_phieu(da)[0] if d["owner"] == owner and vong in d["tieu_de"]][-1]

    def tra_loi(v: Path, *dong: dict) -> None:
        mau = dict(ket_luan="LOI_MOI", muc_do="A", he="Chữa cháy nước", tep="mb.txt", vi_tri="Trục 1-A", hien_trang="x", yeu_cau="y",
                   van_ban="TCVN 7336:2021", dieu_khoan="5.1.12", de_xuat="Ghi chú lại", doi_thiet_ke="khong")
        c.ghi_csv(v / "phan-hoi.csv", [mau | d for d in dong], k.COT_PH)

    so("chưa có đồng ý của chủ OPC thì không gửi", (bi_chan(k.gui, da, ["04_draft/mb.txt"]), (da / k.NOI / "vong-01").exists()), (True, False))
    wb = openpyxl.Workbook()
    wb.active.append(["Tên", "Đơn giá"])
    wb.active.append(["Ống", 5])
    wb.save(da / "04_draft/gia.xlsx")
    so("chặn Excel có giá", bi_chan(k.gui, da, ["04_draft/gia.xlsx"], "", True), True)
    so("chặn tệp ngoài dự án", bi_chan(k.gui, da, ["../x.txt"], "", True), True)
    so("mẫu checklist trống gửi được", k.co_gia(da / "01_lam_viec/checklist-boq-pccc.xlsx"), "")
    v, _ = k.gui(da, ["04_draft/mb.txt"], "", True)
    so("đề bài chỉ nêu văn bản dùng được", ("TCVN 7336:2021" in (v / "AGENTS.md").read_text(encoding="utf-8"), "TCVN 5738:2021" in (v / "AGENTS.md").read_text(encoding="utf-8")), (True, False))
    so("chưa có phản hồi thì báo", bi_chan(k.nhan, da), True)
    tra_loi(v, dict(ma="KC-001"), dict(ma="KC-001"))
    so("chặn mã trùng", bi_chan(k.nhan, da), True)
    tra_loi(v, dict(ma="KC-001"), dict(ma="KC-002", doi_thiet_ke="co"), dict(ma="KC-003", de_xuat="Tăng ống DN100 lên DN150"),
            dict(ma="KC-004", van_ban="TCVN 5738:2021"), dict(ma="KC-005", vi_tri=""), dict(ma="KC-006", van_ban="Nội bộ", dieu_khoan=""),
            dict(ma="KC-007", tep="khong-co.pdf"))
    _, kq, _ = k.nhan(da)
    so("lọc đúng từng ý", {d["ma"]: d["ket_qua"] for d in kq}, {"KC-001": k.SUA, "KC-002": k.DUYET, "KC-003": k.DUYET, "KC-004": k.CAN_CU, "KC-005": k.THIEU, "KC-006": k.SUA, "KC-007": k.THIEU})
    fp = [d for d in du_lieu.doc_phieu(da)[0] if d["owner"] == "fp"]
    so("giao fp phiếu sửa L1 và phiếu L2 chờ duyệt", sorted((d["cap_tham_quyen"], d["trang_thai"]) for d in fp), [("L1", "moi"), ("L2", "cho_duyet")])
    so("phiếu của check đã xong", phieu("check")["trang_thai"], "xong")
    tt, sua = web.TrungTam(tam), next(d for d in fp if d["cap_tham_quyen"] == "L1")
    dong = lambda: tt.cap_nhat_viec({"du_an": "DA001", "tep": sua["_tep"], "trang_thai": "xong"})
    so("fp không tự đóng phiếu khi chưa kiểm lại", bi_chan(dong), True)

    hs.write_text("Mặt bằng tầng 1, đã sửa", encoding="utf-8")
    v2, _ = k.gui(da, ["04_draft/mb.txt"], "", True)
    so("còn ý mở thì chưa đủ điều kiện báo cáo cuối", any("ý chưa đạt" in x or "chưa nhận" in x for x in k.chua_xong(da)), True)
    so("vòng hai mang theo ý cũ", len(c.doc_csv(v2 / "vong-truoc.csv")), 7)
    tra_loi(v2, *(dict(ma=f"KC-00{i}", ket_luan="DA_SUA") for i in (1, 4, 5, 6)), dict(ma="KC-008", ket_luan="CON_LOI"))
    so("chặn ý mới ghi nhầm là ý cũ", bi_chan(k.nhan, da), True)
    tra_loi(v2, *(dict(ma=f"KC-00{i}", ket_luan="DA_SUA") for i in (1, 4, 5, 6)), dict(ma="KC-002", ket_luan="CON_LOI", doi_thiet_ke="co"))
    (v2 / "ho-so/mb.txt").write_text("bị sửa", encoding="utf-8")
    _, kq, tin = k.nhan(da)
    so("ý bị bỏ sót vẫn tính là còn lỗi", sorted(d["ma"] for d in kq if d["ket_qua"] != k.DAT), ["KC-002", "KC-003", "KC-007"])
    so("báo khi hồ sơ kiểm tra bị sửa", any("đã bị sửa" in t for t in tin), True)
    so("còn ý chưa đạt thì phiếu vẫn mở", bi_chan(dong), True)
    v3, _ = k.gui(da, ["04_draft/mb.txt"], "", True)
    tra_loi(v3, dict(ma="KC-007", ket_luan="DA_SUA"), *(dict(ma=m, ket_luan="CON_LOI", doi_thiet_ke="co") for m in ("KC-002", "KC-003")))
    k.nhan(da)
    dong()
    so("đạt hết phần của mình thì fp đóng được phiếu", next(d for d in du_lieu.doc_phieu(da)[0] if d["id"] == sua["id"])["trang_thai"], "xong")
    so("bản copy gửi đi không bị đọc lẫn vào dự án", any("ho-so" in f.parts for f in du_lieu.tim(da, "*")), False)


def gt11(tam: Path) -> None:
    print("GT-11 Tự gọi Antigravity (bản giả lập): tự kiểm, tự nhận, khóa phí, khóa quyền")
    import json
    import os
    import time

    import goi_anti as g
    import kiem_cheo as k
    import trung_tam as web

    subprocess.run([sys.executable, str(DAY.parent / "tools/tao_du_an.py"), "DA001", "--goc", str(tam)], check=True, capture_output=True)
    da, goc_run, goc_tim, lenh = tam / "DA001", subprocess.run, g.tim_agy, []
    (da / "04_draft/mb.txt").write_text("Mặt bằng", encoding="utf-8")
    kich_ban = []  # mỗi lượt gọi lấy một phần tử: (mã thoát, stderr, nội dung phan-hoi.csv hoặc None)

    def gia(ds, **kw):
        if ds[0] != "agy-gia":
            return goc_run(ds, **kw)
        cd = json.loads(Path(ds[ds.index("--settings") + 1]).read_text(encoding="utf-8"))
        lenh.append((ds, kw, cd))
        ma, loi_, nd = kich_ban.pop(0)
        if nd is not None:
            (Path(kw["cwd"]) / "phan-hoi.csv").write_text(nd, encoding="utf-8")
        return subprocess.CompletedProcess(ds, ma, "", loi_)

    dau = ",".join(k.COT_PH) + "\n"
    y = "KC-001,LOI_MOI,A,Chữa cháy nước,mb.txt,Trục 1,x,y,TCVN 7336:2021,Bảng 1,Ghi chú lại,khong\n"
    khoa_cu = os.environ.get("GEMINI_API_KEY")
    subprocess.run, os.environ["GEMINI_API_KEY"] = gia, "thu"
    try:
        g.tim_agy = lambda: ""
        v, _ = k.gui(da, ["04_draft/mb.txt"], "", True)
        so("chưa cài thì chỉ cách cài", "cai-antigravity.bat" in g.chay(da)["tin"], True)
        g.tim_agy = lambda: "agy-gia"
        kich_ban[:] = [(1, "Error: authentication required", None)]
        so("chưa đăng nhập thì báo rõ", (g.chay(da)["trang_thai"], "đăng nhập" in g.trang_thai(da)["tin"], (v / "can-sua.csv").exists()), ("loi", True, False))
        kich_ban[:] = [(3, "AGY_ERROR quota exceeded", None)]
        so("hết hạn mức thì dừng, không mua thêm", "không tự mua thêm" in g.chay(da)["tin"], True)
        kich_ban[:] = [(0, "", None)]
        so("chạy xong mà không ghi tệp thì không tính là đạt", g.chay(da)["trang_thai"], "loi")
        kich_ban[:] = [(0, "", "sai,mau\n"), (0, "", dau + y)]
        so("sai mẫu thì dừng, giữ bản trả lời, không tự gọi lần hai", (g.chay(da)["trang_thai"], len(kich_ban), (v / "phan-hoi.csv").exists()), ("loi", 1, True))
        so("chủ OPC ra lệnh thì mới gọi lại, bản cũ vẫn giữ", (g.chay(da)["trang_thai"], len(k.con_mo(v)), (v / "lan-truoc-phan-hoi.csv").exists()), ("can_ban", 1, True))
        ds, kw, cd = lenh[-1]
        so("tắt AI credits và bỏ khóa API", (cd["useG1Credits"], cd["modelProvider"], "GEMINI_API_KEY" in kw["env"]), (False, "", False))
        (da / "04_draft/Hop-dong-ky.pdf").write_bytes(b"x")
        wb = openpyxl.Workbook()
        wb.active.append(["Tên", "Đơn giá"])
        wb.active.append(["Ống", 5])
        wb.save(da / "04_draft/tinh.xlsx")
        (da / "01_lam_viec/rieng.csv").write_text("a", encoding="utf-8")
        cd2 = g.cai_dat(v, da, True)["permissions"]
        cam = lambda viec, f: f"{viec}({f.resolve()})" in cd2["deny"]
        so("cho đọc dự án bằng đường dẫn tuyệt đối, không cho ghi", (f"read_file({da.resolve()})" in cd2["allow"], cam("write_file", da / "04_draft"), cam("write_file", da / "00_goc"), cam("write_file", v / "ho-so"), cam("write_file", v), "allow" in cd["permissions"]), (True, True, True, True, False, False))
        so("chặn đọc tệp có giá, khối lượng, hợp đồng; vẫn cho đọc hồ sơ", [cam("read_file", da / t) for t in ("04_draft/tinh.xlsx", "01_lam_viec/rieng.csv", "04_draft/Hop-dong-ky.pdf", "04_draft/mb.txt")], [True, True, True, False])
        for t in ("04_draft/tinh.xlsx", "04_draft/Hop-dong-ky.pdf"):
            (da / t).unlink()
        so("cấm chạy lệnh, chỉ mở thư mục vòng kiểm", ("command(*)" in cd["permissions"]["deny"], kw["cwd"] == v, "--dangerously-skip-permissions" in ds), (True, True, False))

        tt = web.TrungTam(tam)
        kich_ban[:] = [(0, "", dau + y.replace("LOI_MOI", "DA_SUA"))]
        r = tt.chay({"du_an": "DA001", "viec": "kiem_cheo_gui", "ho_so": ["04_draft/mb.txt"], "dong_y": "co", "tu_dong": "co", "toan_bo": "co"})
        for _ in range(100):
            if (kq := tt.thu_thap(da)["tu_dong"]).get("trang_thai") == "xong":
                break
            time.sleep(.1)
        lai = 0
        try:
            tt.chay({"du_an": "DA001", "viec": "kiem_cheo_gui", "ho_so": ["04_draft/mb.txt"], "dong_y": "co", "tu_dong": "co"})
        except web.LoiNhap as e_:
            lai = "không đổi so với vong-02" in str(e_)
        ph = next(p for p in k.du_lieu.doc_phieu(da)[0] if p["id"] == k.thong_tin(k.cac_vong(da)[-1])["phieu"])
        tt.chi_tiet({"ma": "DA001"})
        ws = openpyxl.load_workbook(da / "05_kiem_cheo" / k.TEP_KQ).active
        so("hồ sơ không đổi thì không gọi lại Antigravity; kết quả nằm trong phiếu và file Excel của dự án",
           (lai, len(k.cac_vong(da)), sum(ph["ket_qua_kiem"]["dem"].values()) == len(ph["ket_qua_kiem"]["y"]) > 0, {r[0].value for r in ws.iter_rows(min_row=3)}), (True, 2, True, {"vong-01", "vong-02"}))
        so("web gửi một lần bấm, kết quả tự về", (r["ma_thoat"], kq.get("vong"), kq.get("trang_thai"), len(k.con_mo(k.cac_vong(da)[-1]))), (0, "vong-02", "xong", 0))
        k.gui(da, ["04_draft/mb.txt"], "", True)
        g.ghi(k.cac_vong(da)[-1], "dang_chay", "")
        so("tắt máy giữa chừng thì không treo mãi", g.trang_thai(da)["trang_thai"], "loi")
    finally:
        subprocess.run, g.tim_agy = goc_run, goc_tim
        os.environ.pop("GEMINI_API_KEY") if khoa_cu is None else os.environ.update(GEMINI_API_KEY=khoa_cu)


def gt12(tam: Path) -> None:
    print("GT-12 Góp ý một lần (AI giả lập): chủ OPC chọn từng ý, sửa bản copy, tự sửa bảng tính và trình bày, không nêu lại ý đã từ chối")
    import zipfile

    import du_lieu
    import goi_anti as g
    import kiem_cheo as k
    import trung_tam as web
    import tu_sua

    goc_run, goc_tim = subprocess.run, g.tim_agy
    os.environ["OPC_KHONG_PDF"] = "1"

    def du_an(ma: str) -> Path:
        goc_run([sys.executable, str(DAY.parent / "tools/tao_du_an.py"), ma, "--goc", str(tam)], check=True, capture_output=True)
        da = tam / ma
        ve_dxf(da / "04_draft/mb.dxf")
        d = ezdxf.readfile(da / "04_draft/mb.dxf")
        d.modelspace().add_text("Cường độ 0,06; ống DN65").set_placement((0, -3))
        d.saveas(da / "04_draft/mb.dxf")
        wb = openpyxl.Workbook()
        wb.active.title = "TT"
        for r in (["Thời gian", 20], ["Lưu lượng", 10], ["Nước", "=B1*B2"]):
            wb.active.append(r)
        wb.save(da / "04_draft/tinh.xlsx")
        with zipfile.ZipFile(da / "04_draft/tm.docx", "w") as z:
            z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Dự phòng </w:t></w:r><w:r><w:t>2 cái</w:t></w:r></w:p></w:body></w:document>')
        return da

    da = du_an("DA001")
    khoi = next(b.dxf.name for b in ezdxf.readfile(da / "04_draft/mb.dxf").modelspace().query("INSERT"))
    dem = lambda f: len(ezdxf.readfile(f).modelspace().query(f'INSERT[name=="{khoi}"]'))
    mau = dict(ket_luan="LOI_MOI", muc_do="A", he="Chữa cháy nước", vi_tri="Trục 1", hien_trang="x", yeu_cau="y", van_ban="TCVN 7336:2021", dieu_khoan="Bảng 1", doi_thiet_ke="khong")
    y = [mau | dict(ma="KC-001", tep="tinh.xlsx", de_xuat="Ghi 30 phút", doi_thiet_ke="co"), mau | dict(ma="KC-002", tep="mb.dxf", de_xuat="Vẽ đủ đầu phun", doi_thiet_ke="co"),
         mau | dict(ma="KC-003", tep="tm.docx", de_xuat="Ghi 3 cái"), mau | dict(ma="KC-004", tep="mb.dxf", de_xuat="Đổi giải pháp", van_ban="Nội bộ", dieu_khoan="", doi_thiet_ke="co")]
    lenh = {"KC-001": ("tinh.xlsx", "o_excel", "TT!B1", "20", "30"), "KC-002": ("mb.dxf", "them_block", "1;1.5", "", khoi), "KC-003": ("tm.docx", "chu", "", "2 cái", "3 cái"), "KC-004": ("mb.dxf", "chu", "", "0,06", "0,08")}
    goi_ds, kem, tra = [], [], {}  # kem: mã được viết lệnh ngay lúc góp ý; tra: câu trả lời riêng cho một vòng

    def gia(ds, **kw):
        if ds[0] != "agy-gia":
            return goc_run(ds, **kw)
        n = Path(kw["cwd"])
        goi_ds.append(n.name)
        ten = {Path(f.name).suffix: f.name for f in (n / "ho-so").iterdir()}
        viet = lambda ma: c.ghi_csv(n / "lenh-sua.csv", [dict(zip(tu_sua.COT_LENH, (m, ten[Path(lenh[m][0]).suffix], *lenh[m][1:]))) for m in ma], tu_sua.COT_LENH)
        if n.name.startswith("vong"):
            c.ghi_csv(n / "phan-hoi.csv", tra.get(n.name, y), [*k.COT_PH, *k.COT_THEM])
            viet(kem)
        elif n.name.startswith("duyet"):
            c.ghi_csv(n / "duyet.csv", [{"ma": m, "quyet_dinh": "DUYET", "ly_do": "đã đối chiếu"} for m in ("KC-001", "KC-004")], k.COT_DUYET)
        else:
            viet(d["ma"] for d in c.doc_csv(n / "danh-sach-y.csv"))
        return subprocess.CompletedProcess(ds, 0, "", "")

    hs = ["04_draft/mb.dxf", "04_draft/tinh.xlsx", "04_draft/tm.docx"]
    phieu = lambda da, cap: [p for p in du_lieu.doc_phieu(da)[0] if p.get("kiem_cheo") and p["cap_tham_quyen"] == cap]
    kq = lambda da: {d["ma"]: d["ket_qua"] for d in c.doc_csv(k.cac_vong(da)[-1] / "can-sua.csv")}
    dong = lambda da, ma: next(d for d in c.doc_csv(k.cac_vong(da)[-1] / "can-sua.csv") if d["ma"] == ma)
    subprocess.run, g.tim_agy = gia, lambda: "agy-gia"
    tt = web.TrungTam(tam)

    def chon(da, **y):
        """Trả về lỗi nếu bị chặn; giá trị là lựa chọn hoặc (lựa chọn, lý do)."""
        try:
            return tt.chon_y({"du_an": da.name, "vong": k.cac_vong(da)[-1].name, "chon": [{"ma": m.replace("_", "-"), "quyet": x if isinstance(x, str) else x[0], "ly_do": "" if isinstance(x, str) else x[1]} for m, x in y.items()]})["thong_bao"]
        except web.LoiNhap as e:
            return f"chặn: {e}"
    try:
        goc_hash = {t: k.dau_vet(da / t) for t in hs}
        k.ghi_de_bai(da, {"yeu_cau": "Chỉ làm sprinkler", "da_chot": "# Giữ bể nước hiện có"})
        v, _ = k.gui(da, hs, "", True, quyen={"xem": True, "duyet": True})
        db = (v / "AGENTS.md").read_text(encoding="utf-8")
        so("gói gửi có đề bài, đường dẫn dự án, cách viết lệnh sửa", [x in db for x in ("Chỉ làm sprinkler", "Giữ bể nước hiện có", str(da.resolve()), "## Ghi `lenh-sua.csv`")], [True] * 4)
        try:
            k.ghi_de_bai(da, {"yeu_cau": "Đơn giá thấp"})
            c3 = False
        except k.Loi:
            c3 = True
        so("đề bài có giá thì chặn", c3, True)
        so("có bản trích ô Excel và tọa độ DXF", ("TT!B3" in (v / "trich/tinh.xlsx.txt").read_text(encoding="utf-8"), f"KÝ HIỆU | {khoi}" in (v / "trich/mb.dxf.txt").read_text(encoding="utf-8")), (True, True))
        r = g.chay(da)
        so("góp ý một lần rồi dừng chờ chọn, Trưởng phòng chỉ cho ý kiến", (goi_ds, r["trang_thai"], len(k.chua_chon(v)), dong(da, "KC-001")["tp_y_kien"][:8], dong(da, "KC-004")["tp_y_kien"]), (["vong-01", "duyet-01-1"], "can_ban", 4, "Nên sửa:", ""))
        so("chưa chọn thì máy không sửa ý nào", k.y_sua_duoc(da), {})
        so("Không sửa mà thiếu lý do thì chặn", "phải ghi lý do" in chon(da, KC_004="khong_sua"), True)
        so("lý do có số tiền thì chặn", "C3" in chon(da, KC_004=("khong_sua", "tăng 125" + ".000 " + "đồng")), True)
        l2 = phieu(da, "L2")[0]
        try:
            tt.cap_nhat_viec({"du_an": "DA001", "tep": l2["_tep"], "quyet_dinh": "duyet"})
            nhom = "cho"
        except web.LoiNhap:
            nhom = "chặn"
        so("không duyệt gộp cả nhóm ý đổi thiết kế", nhom, "chặn")
        chon(da, KC_001="sua", KC_003="sua")
        so("còn ý đổi thiết kế chưa chọn thì phiếu L2 vẫn chờ", (phieu(da, "L2")[0]["trang_thai"], k.y_sua_duoc(da)), ("cho_duyet", {"KC-001": True, "KC-003": False}))
        goi_ds.clear()
        r = g.chay(da, tu_sua=True)
        so("sửa ý đã chọn bằng một lượt gọi, không tự gửi kiểm lại", (goi_ds, len(k.cac_vong(da)), kq(da)), (["sua-01-1"], 1, {"KC-002": k.DUYET, "KC-004": k.DUYET, "KC-001": k.SUA_XONG, "KC-003": k.SUA_XONG}))
        chon(da, KC_002="sua", KC_004=("khong_sua", "Tăng chi phí"))
        r = g.chay(da, tu_sua=True)
        wb = openpyxl.load_workbook(da / "04_draft/tinh-SUA-01.xlsx")["TT"]
        so("sửa đúng trên bản copy, giữ công thức", (wb["B1"].value, wb["B3"].value, dem(da / "04_draft/mb-SUA-01.dxf") - dem(da / "04_draft/mb.dxf"), "Dự phòng 3 cái" in tu_sua.trich(da / "04_draft/tm-SUA-01.docx")), (30, "=B1*B2", 1, True))
        so("bản đang có không bị đụng tới", {t: k.dau_vet(da / t) for t in hs} == goc_hash, True)
        so("hết ý mở thì phiếu tự đóng, báo cáo cuối không bị chặn", (r["trang_thai"], [p["trang_thai"] for p in phieu(da, "L1") + phieu(da, "L2")], k.chua_xong(da)), ("xong", ["xong", "xong"], []))
        goc_run([sys.executable, str(DAY.parent / "tools/xuat_ppt.py"), str(da), "--cuoi", "--xuat", str(tam / "cuoi.pptx")], check=True, capture_output=True)
        from pptx import Presentation
        chu = " ".join(o.text for s in Presentation(tam / "cuoi.pptx").slides for h in s.shapes for o in ([h.text_frame] if h.has_text_frame else [o for d in h.table.rows for o in d.cells] if h.has_table else []))
        so("báo cáo cuối ghi ý không chấp nhận kèm lý do và phần chưa kiểm lại", [x in chu for x in ("1 ý chủ OPC không chấp nhận sửa", "Tăng chi phí", "3 ý đã sửa, chưa kiểm lại", "phần đã sửa chưa kiểm lại")], [True] * 4)
        so("đổi ý thì ý mở lại, báo cáo cuối lại bị chặn", ("1 ý chưa chọn" in chon(da, KC_004=""), any("1 ý chưa đạt" in x for x in k.chua_xong(da)), next(p for p in phieu(da, "L2"))["trang_thai"]), (True, True, "cho_duyet"))
        chon(da, KC_004=("khong_sua", "Tăng chi phí"))

        # Chủ OPC tự bấm gửi vòng hai.
        v2, _ = k.gui(da, k.chon_san(da), "", True)
        db = (v2 / "AGENTS.md").read_text(encoding="utf-8")
        so("vòng sau báo ý không nêu lại kèm lý do, chỉ kiểm phần đã đổi", ("Lý do: Tăng chi phí" in db, "chỉ kiểm phần đã đổi" in db, [d["ma"] for d in c.doc_csv(v2 / "vong-truoc.csv")]), (True, True, ["KC-001", "KC-002", "KC-003"]))
        dat = [d | {"ket_luan": "DA_SUA"} for d in y[:3]]
        tra["vong-02"] = [*dat, y[3] | {"ket_luan": "CON_LOI"}]
        g.chay(da)
        so("nêu lại không có căn cứ mới thì giữ quyết định của chủ OPC", (kq(da)["KC-004"], dong(da, "KC-004")["chu_ly_do"], k.con_mo(v2)), (k.KHONG, "Tăng chi phí", []))
        v3, _ = k.gui(da, k.chon_san(da), "", True, quyen={"toan_bo": True})
        tra["vong-03"] = [y[3] | {"ket_luan": "CON_LOI", "van_ban": "TCVN 7336:2021", "dieu_khoan": "5.1", "can_cu_moi": "TCVN 7336:2021 mục 5.1 bắt buộc"}]
        g.chay(da)
        so("có căn cứ mới thì mở lại cho chủ OPC chọn", (kq(da), "không chấp nhận (Tăng chi phí)" in dong(da, "KC-004")["canh_bao"], dong(da, "KC-004")["chu_quyet"]), ({"KC-004": k.DUYET}, True, ""))

        # Lỗi bảng tính, trình bày: tự sửa không hỏi; dính chi phí hoặc cỡ thiết bị thì vẫn hỏi.
        da = du_an("DA002")
        dh = dict(anh_huong_chi_phi="khong", nhom_loi="bang_tinh")
        y[:] = [mau | dh | dict(ma="KC-001", tep="tinh.xlsx", de_xuat="Ghi 30 phút"), mau | dh | dict(ma="KC-002", tep="tm.docx", de_xuat="Ghi 3 cái", nhom_loi="trinh_bay", anh_huong_chi_phi="tang"),
                mau | dh | dict(ma="KC-003", tep="tm.docx", de_xuat="Sửa chính tả", nhom_loi="trinh_bay"), mau | dh | dict(ma="KC-004", tep="tinh.xlsx", de_xuat="Ghi DN100"), mau | dict(ma="KC-005", tep="tinh.xlsx", de_xuat="Ghi 30", nhom_loi="bang_tinh")]
        lenh |= {"KC-002": ("tm.docx", "chu", "", "2 cái", "3 cái"), "KC-003": ("tm.docx", "chu", "", "Dự phòng", "Dự trữ"), "KC-004": ("tinh.xlsx", "o_excel", "TT!B2", "10", "12"), "KC-005": ("tinh.xlsx", "o_excel", "TT!B2", "10", "12")}
        kem[:] = ["KC-001", "KC-002", "KC-003", "KC-004", "KC-005"]
        goi_ds.clear()
        k.gui(da, hs, "", True)
        g.chay(da)
        so("tự sửa bảng tính và trình bày; ý dính chi phí, cỡ ống, không rõ chi phí thì hỏi", (goi_ds, {m for m, x in kq(da).items() if x == k.SUA_XONG}, [d["ma"] for d in k.chua_chon(k.cac_vong(da)[-1])]), (["vong-01"], {"KC-001", "KC-003"}, ["KC-002", "KC-004", "KC-005"]))
        so("ghi lại đã sửa gì", ("20 → 30" in dong(da, "KC-001")["fp_ghi_chu"], "tự sửa" in dong(da, "KC-001")["chu_ly_do"]), (True, True))
        chon(da, KC_002="sua", KC_004="da_sua", KC_005=("khong_sua", "Đã chốt"))
        g.tim_agy = lambda: ""
        r = g.chay(da, tu_sua=True)
        g.tim_agy = lambda: "agy-gia"
        so("lệnh đã có sẵn thì sửa không tốn lượt gọi, sửa nối tiếp bản đã sửa", (goi_ds, "Dự trữ 3 cái" in tu_sua.trich(da / "04_draft/tm-SUA-02.docx"), r["trang_thai"], dong(da, "KC-004")["fp_tra_loi"]), (["vong-01"], True, "xong", "ĐÃ SỬA TAY"))

        da = du_an("DA003")
        lenh["KC-002"] = ("tm.docx", "chu", "", "không có", "x")
        k.gui(da, hs, "", True)
        g.chay(da)
        chon(da, KC_002="sua")
        g.chay(da, tu_sua=True)
        r = g.chay(da, tu_sua=True)
        so("sửa 2 lần chưa được thì dừng, gọi chủ OPC", ("KC-002 đã sửa 2 lần" in r["tin"], "KC-002" in k.y_sua_duoc(da)), (True, False))

        da = du_an("DA005")
        m1, m2 = k.mo_ho_so(da, "chua_chay")
        y[:] = [y[0]]
        k.gui(da, hs, "", True, [m1])
        khoa2 = lambda: bool(k.bi_khoa(da, next(p for p in du_lieu.doc_phieu(da)[0] if p["id"] == m2)))
        truoc = khoa2()
        g.chay(da)
        p1 = next(p for p in du_lieu.doc_phieu(da)[0] if p["id"] == m1)
        so("giai đoạn 1 hết ý mở thì tự đóng và mở giai đoạn 2", (truoc, p1["trang_thai"], khoa2()), (True, "xong", False))

        def gui2():
            try:
                k.gui(da, k.chon_san(da), "", True, [m2])
                return "gửi"
            except k.Loi as e:
                return "chặn" if "chưa có hồ sơ mới" in str(e) else str(e)
        lan1 = gui2()
        shutil.copy(da / "04_draft/tm.docx", da / "04_draft/GIAI-DOAN-2-thuyet-minh.docx")
        with zipfile.ZipFile(da / "04_draft/GIAI-DOAN-2-thuyet-minh.docx", "a") as z:
            z.writestr("them.txt", "moi")
        so("hồ sơ giai đoạn 1 không dùng để đóng giai đoạn 2; có hồ sơ mới thì gửi được", (lan1, gui2()), ("chặn", "gửi"))

        loi_ = lambda **d: _loi_sua(tu_sua, da / "04_draft", dict.fromkeys(tu_sua.COT_LENH, "") | d)
        so("chặn lệnh sửa nguy hiểm", [loi_(tep="tinh.xlsx", loai="o_excel", vi_tri="TT!B3", cu="=B1*B2", moi="600"), loi_(tep="tinh.xlsx", loai="o_excel", vi_tri="TT!B1", cu="99", moi="30"),
            loi_(tep="tinh.xlsx", loai="o_excel", vi_tri="TT!B1", cu="20", moi="=WEBSERVICE(1)"), loi_(tep="mb.dxf", loai="chu", cu="DN65", moi="DN80"), loi_(tep="mb.dxf", loai="them_block", vi_tri="1;1.5", moi=khoi), loi_(tep="mb.pdf", loai="chu", cu="a", moi="b")], [True] * 6)
        (da / "04_draft/BOQ-tang1.xlsx").write_bytes((da / "04_draft/tinh.xlsx").read_bytes())
        try:
            k.gui(da, ["04_draft/BOQ-tang1.xlsx"], "", True)
            chan = False
        except k.Loi as e:
            chan = "khối lượng" in str(e)
        so("tệp QS không gửi kiểm tra chéo", chan, True)
        (da / "04_draft/mb.pdf").write_bytes(b"%PDF")
        os.utime(da / "04_draft/mb.pdf", (1, 1))
        shutil.copy(da / "04_draft/mb.dxf", da / "04_draft/mb-SUA-01.dxf")
        for t in ("mb.dwg", "ban-khac.dwg", "bao-cao-tam.docx", "Hop-dong.pdf"):
            (da / "04_draft" / t).write_bytes(b"x")
        so("tự chọn bản mới nhất, bỏ PDF cũ, DWG trùng, BOQ, báo cáo, hợp đồng", k.chon_san(da),
           ["04_draft/GIAI-DOAN-2-thuyet-minh.docx", "04_draft/ban-khac.dwg", "04_draft/mb-SUA-01.dxf", "04_draft/tinh-SUA-01.xlsx", "04_draft/tm.docx"])
        goc_run([sys.executable, str(DAY.parent / "tools/tao_du_an.py"), "QS001", "--goc", str(tam)], check=True, capture_output=True)
        du_lieu.tao_phieu(tam / "QS001", "Bóc khối lượng", "qs", "L0", trang_thai="xong")
        so("dự án chỉ có khối lượng thì không đòi kiểm tra chéo", k.chua_xong(tam / "QS001"), [])
    finally:
        subprocess.run, g.tim_agy = goc_run, goc_tim


def _loi_sua(tu_sua, noi: Path, d: dict) -> bool:
    try:
        tu_sua.ap_mot(noi, d, False)
    except tu_sua.LoiSua:
        return True
    return False


def khoa_c3() -> None:
    print("Khóa C3: chặn đơn giá và tệp dự án trước khi commit")
    # Ghép chuỗi để chính tệp này không bị bộ quét chặn.
    gia = "125" + ".000"
    so("chặn đơn giá", bool(quet("a.md", f"Đơn giá: {gia}".encode())), True)
    so("chặn số tiền", bool(quet("a.md", f"{gia} đồng".encode())), True)
    so("chặn bản vẽ", bool(quet("projects/a.dwg", b"")), True)
    so("chặn Excel ngoài templates", bool(quet("boq.xlsx", b"")), True)
    so("cho qua văn bản thường", quet("a.md", "Ống DN100 dài 1250 m".encode()), [])
    mau = DAY.parent / "templates" / "checklist-boq-pccc.xlsx"
    ten = "my-opc-core/templates/checklist-boq-pccc.xlsx"
    so("cho qua mẫu trống", quet(ten, mau.read_bytes()), [])
    wb = openpyxl.load_workbook(mau)
    dau = [str(o.value or "").lower() for o in wb["BOQ"][4]]
    so("mẫu BOQ không có cột giá, hãng", [x for x in dau if any(k in x for k in ("giá c", "đơn giá", "thành tiền", "hãng", "nhãn hiệu"))], [])
    wb["BOQ"]["P4"], wb["BOQ"]["P7"] = "Đơn giá", 1
    b = io.BytesIO()
    wb.save(b)
    so("chặn mẫu đã nhập giá", bool(quet(ten, b.getvalue())), True)


def gt13(tam: Path) -> None:
    print("GT-13 Giải nén bản mới sang thư mục khác vẫn giữ bài học và dự án cũ")
    import khoi_phuc as kp

    def ban(ten: str, bai: int) -> Path:
        core = tam / ten / "DAU-OPC" / "my-opc-core"
        for vai in ("brain", "fp"):
            f = core / "memory" / "roles" / f"{vai}.md"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("# Bộ nhớ\n" + "".join(f"```yaml\nid: BH-FP-{i:03}\n```\n" for i in range(bai if vai == "fp" else 0)), encoding="utf-8")
        return core
    cu, it = ban("cu", 3), ban("it", 1)
    (tam / "cu/projects/DA001/04_draft").mkdir(parents=True)
    moi = tam / "moi" / "DAU-OPC" / "my-opc-core"
    goc = moi / "memory-goc" / "roles" / "brain.md"
    goc.parent.mkdir(parents=True)
    goc.write_text("mẫu", encoding="utf-8")
    so("lấy bài học từ bản có nhiều bài đã duyệt nhất", ("3 bài học" in kp.bo_nho(moi), kp.so_bai(moi / "memory"), kp.so_bai(cu / "memory")), (True, 3, 3))
    so("mở dự án của bản cũ", kp.thu_muc_du_an(moi, tam / "nho.json")[0], (tam / "cu" / "projects").resolve())
    for t in ("DA001", "DA002"):
        (tam / "it/projects" / t / "04_draft").mkdir(parents=True)
    for t, luc in (("cu/projects/DA001", 2e9), ("it/projects/DA001", 1e9)):
        (tam / t / "01_lam_viec").mkdir()
        (tam / t / "01_lam_viec/a.txt").write_text("a", encoding="utf-8")
        os.utime(tam / t / "01_lam_viec/a.txt", (luc, luc))
    nho = tam / "nho.json"
    so("nhiều bản cũ thì mở bản làm việc gần nhất, không phải bản nhiều dự án nhất", (kp.thu_muc_du_an(moi, nho)[0], len(kp.ds_kho(moi, nho))), ((tam / "cu/projects").resolve(), 2))
    kp.ghi_nho(kp.tim_kho(str(tam / "it/projects/DA002")), nho)
    so("nhớ thư mục chủ OPC đã chọn", kp.thu_muc_du_an(moi, nho)[0], (tam / "it/projects").resolve())
    may = tam / "may"
    for d in ("D/Viec cu/projects/NDA-01/04_draft", "D/node_modules/NDA-02/04_draft", "G/$Recycle.Bin/S-1/$RAB/projects/NDA-03/04_draft", "G/x/DB-9/04_draft"):
        (may / d).mkdir(parents=True)
    (may / "G/$Recycle.Bin/S-1/$IAB").write_bytes(b"\x02" + bytes(27) + "D:\\DAU-OPC cũ\0".encode("utf-16-le"))
    tim = kp.quet_may("nda", [may / "D", may / "G"])
    so("gõ mã thì tìm được trên mọi ổ đĩa, chỉ ra dự án trong Thùng rác", tim, ([(may / "D/Viec cu/projects/NDA-01").resolve()], [("D:\\DAU-OPC cũ\\projects\\NDA-03", may / "G/$Recycle.Bin/S-1/$RAB/projects/NDA-03")], False))
    # Dự án dở dang: thiếu 04_draft, bảng góp ý hỏng vẫn phải mở được.
    import trung_tam as web
    do = tam / "do/projects"
    (do / "DO-01/05_kiem_cheo/vong-01").mkdir(parents=True)
    (do / "DO-01/05_kiem_cheo/vong-01/can-sua.csv").write_bytes("mã;lỗi".encode("utf-16"))
    (do / "DO-02/01_lam_viec").mkdir(parents=True)
    t = web.TrungTam(do)
    ct = t.chi_tiet({"ma": "DO-01"})
    so("dự án dở dang thiếu thư mục, bảng góp ý hỏng vẫn mở được và báo tệp hỏng",
       ([d["ma"] for d in t._mot_kho(do)["du_an"]], any("can-sua.csv" in x for x in ct["tep_hong"]), t.chi_tiet({"ma": "DO-02"})["ma"], [p.name for p in kp.quet_may("do-02", [tam / "do"])[0]]),
       (["DO-01", "DO-02"], True, "DO-02", ["DO-02"]))
    (do / "vo/projects/DO-03/04_draft").mkdir(parents=True)
    (do / "a/b/c/projects/DO-03/05_kiem_cheo/vong-01").mkdir(parents=True)
    so("bản trống trùng mã gặp trước không làm ngừng tìm bản có góp ý", len(kp.quet_may("do-03", [do], them=0)[0]), 2)
    # Kho cố định, mỗi công ty hoặc người một thư mục.
    kp.NHO, kho = tam / "nho2.json", tam / "KHO"
    def loi_nhap(ham, *a):
        try:
            return ham(*a)["thong_bao"]
        except web.LoiNhap as e_:
            return "LỖI " + str(e_)
    import du_lieu
    ma_kho = lambda g: sorted(d.relative_to(g).as_posix() for d in du_lieu.ds_du_an(g))
    nguon = tam / "nguon/projects"
    (tam / "nguon").mkdir()
    t = web.TrungTam(nguon)
    for m in ("KH-01", "KH-02"):
        t.tao_du_an({"ma": m})
    (nguon / "KH-01/04_draft/a.txt").write_text("cũ", encoding="utf-8")
    t.doi_ten_ngan({"ten": ["Cty A", "Cty B", "Riêng"]})
    sai = [loi_nhap(t.tao_kho, {"duong_dan": x})[:3] for x in ("KHO", str(nguon / "x"), str(tam))]
    loi_nhap(t.tao_kho, {"duong_dan": str(kho), "xep": {"KH-01": "0"}})
    so("lập kho theo công ty: chép đủ, bản cũ còn nguyên, chặn chỗ lưu sai", (sai, ma_kho(kho), ma_kho(nguon), t.goc, kp.thu_muc_du_an(moi, kp.NHO)[0], (kho / "Riêng").is_dir()),
       (["LỖI"] * 3, ["Chưa xếp/KH-02", "Cty A/KH-01"], ["KH-01", "KH-02"], kho.resolve(), kho.resolve(), True))
    t.tao_du_an({"ma": "KH-03", "ngan": "2"})
    t.xep_ngan({"du_an": "KH-01", "ngan": "1"})
    t.doi_ten_ngan({"ten": ["Cty A", "Cty B2", "Riêng"]})
    so("dự án mới vào đúng công ty; đổi công ty, đổi tên thì thư mục đi theo", (ma_kho(kho), (kho / "Cty B2/KH-01/04_draft/a.txt").read_text(encoding="utf-8"), loi_nhap(t.tao_du_an, {"ma": "kh-01"})[:3], loi_nhap(t.doi_ten_ngan, {"ten": ["A", "a", "B"]})[:3]),
       (["Chưa xếp/KH-02", "Cty B2/KH-01", "Riêng/KH-03"], "cũ", "LỖI", "LỖI"))
    (nguon / "KH-02/00_goc/bv.dxf").write_text("thật", encoding="utf-8")
    loi_nhap(t.nhap_vao_kho, {"duong_dan": str(nguon), "ma": "KH-02", "ngan": "0"})
    so("bản thật thay bản trống trùng mã, bản trống cất riêng không xóa; không đè bản đang có dữ liệu",
       ((kho / "Cty A/KH-02/00_goc/bv.dxf").exists(), len(list((kho / "_he-thong/ban-trong").iterdir())), loi_nhap(t.nhap_vao_kho, {"duong_dan": str(nguon), "ma": "KH-01"})[:3], [d.name for d in du_lieu.ds_du_an(kho)], list((kho / "_he-thong/dang-chep").iterdir()), kp.tim_kho(str(kho / "Cty A/KH-02"))),
       (True, 1, "LỖI", ["KH-01", "KH-02", "KH-03"], [], kho.resolve()))
    import kiem_cheo as kc
    # Xóa cả bản cài hoặc xóa đúng thư mục dự án: đều lấy lại được từ Thùng rác, Thùng rác giữ nguyên.
    rac = tam / "o/$Recycle.Bin/S-1"
    (rac / "$RXX/projects/KH-03/04_draft").mkdir(parents=True)
    (rac / "$RXX/projects/KH-03/04_draft/that.txt").write_text("thật", encoding="utf-8")
    (rac / "$RYY/00_goc").mkdir(parents=True)
    (rac / "$RYY/04_draft").mkdir()
    (rac / "$RYY/00_goc/bv.pdf").write_bytes(b"x")
    for a_, g_ in (("$IXX", "G:\\DAU-OPC cũ"), ("$IYY", "G:\\p\\KH-09")):
        (rac / a_).write_bytes(b"\x02" + bytes(27) + (g_ + "\0").encode("utf-16-le"))
    kp.o_dia = lambda: [tam / "o"]
    tim = [t.tim_du_an({"ma": m_})["rac_ct"][0] for m_ in ("KH-03", "KH-09")]
    so("lấy lại dự án từ Thùng rác, thay bản trống trùng mã, chặn đường dẫn lạ",
       ([x_["ma"] for x_ in tim], [loi_nhap(t.cuu_tu_rac, {"o": o_, "ngan": ""})[:3] for o_ in (tim[0]["o"], tim[1]["o"], str(nguon / "KH-01"))], (kho / "Chưa xếp/KH-03/04_draft/that.txt").exists(), (kho / "Chưa xếp/KH-09/00_goc/bv.pdf").exists(), (rac / "$RYY/00_goc/bv.pdf").exists()),
       (["KH-03", "KH-09"], ["Đã ", "Đã ", "LỖI"], True, True, True))
    v = kho / "Cty A/KH-02/05_kiem_cheo/vong-01"
    v.mkdir(parents=True)
    y = {k_: "" for k_ in kc.COT_SUA} | {"ma": "KC-001", "ket_qua": kc.THIEU, "hien_trang": "=Chưa rõ cao độ trần", "tep": "a.pdf"}
    c.ghi_csv(v / "can-sua.csv", [y, y | {"ma": "KC-002", "ket_qua": kc.SUA}], kc.COT_SUA)
    (v / "ho-so-gui.json").write_text('{"tep": {}, "phieu": ""}', encoding="utf-8")
    n = len(t.chi_tiet({"ma": "KH-02"})["rfi_moi"])
    t.lap_rfi({"du_an": "KH-02"})
    ct = t.chi_tiet({"ma": "KH-02"})
    so("ý thiếu thông tin thành RFI Draft khi bấm, không ghi trùng", (n, [(r["so"], r["noi_dung"], r["trang_thai"]) for r in ct["rfi"]], ct["rfi_moi"]), (1, [("RFI-001", "=Chưa rõ cao độ trần", "Mở")], []))
    so("quá thời gian thì báo, không treo", kp.quet_may("nda", [may], 0)[2], True)
    so("đã có bộ nhớ thì không đụng", (kp.bo_nho(it), kp.so_bai(it / "memory")), ("", 1))
    le = tam / "a/b/c/le/DAU-OPC/my-opc-core"
    shutil.copytree(moi / "memory-goc", le / "memory-goc")
    so("không có bản cũ thì dùng bộ nhớ mẫu", (kp.bo_nho(le), (le / "memory/roles/brain.md").read_text(encoding="utf-8")), ("Tạo bộ nhớ mới, chưa có bài học nào được duyệt.", "mẫu"))


BAI = {"1": gt01, "2": gt02, "3": gt03, "4": gt04, "5": gt05, "6": gt06, "7": gt07, "8": gt08, "9": gt09, "10": gt10, "11": gt11, "12": gt12, "13": gt13, "C3": khoa_c3}
KHONG_CAN_THU_MUC = ("3", "6", "C3")


def chay_mot(ten: str) -> int:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        BAI[ten](*(() if ten in KHONG_CAN_THU_MUC else (Path(t),)))
    return 1 if loi else 0


def chay_rieng(ten: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, __file__, "--bai", ten], capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONUTF8": "1"})


if __name__ == "__main__":
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--bai", choices=BAI, help="chỉ chạy một bài")
    a = p.parse_args()
    if a.bai:
        raise SystemExit(chay_mot(a.bai))
    # Các bài độc lập với nhau nên chạy song song, mỗi bài một tiến trình.
    truot, chi_tiet = [], []
    with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as nhom:
        for ten, kq in zip(BAI, nhom.map(chay_rieng, BAI)):
            print(kq.stdout, end="", flush=True)
            if kq.returncode:
                truot.append(ten)
                dong = kq.stdout.splitlines()
                chi_tiet += [f"{ten}: {x.strip()[:300]}" for i, d in enumerate(dong) if "[TRƯỢT]" in d for x in dong[i:i + 3]] or [f"{ten}: {x[:300]}" for x in kq.stderr.strip().splitlines()[-4:]]
                print(kq.stderr, end="")
    print(f"KẾT QUẢ: {'TẤT CẢ ĐẠT' if not truot else 'TRƯỢT BÀI ' + ', '.join(truot)}")
    if chi_tiet:  # nhắc lại ở cuối để ảnh chụp màn hình luôn thấy lỗi gì
        print("CHI TIẾT LỖI:", *chi_tiet, sep="\n")
    raise SystemExit(1 if truot else 0)
