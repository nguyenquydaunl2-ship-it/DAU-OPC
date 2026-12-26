"""Chạy 3 bài kiểm thử chuẩn: python my-opc-core/evals/chay_eval.py

Dữ liệu hoàn toàn giả định (C0). Đáp án nằm trong dap-an.csv của từng bài.
Nếu máy có LibreOffice, bài 1 và 2 còn kiểm tra công thức trong mẫu Excel cho cùng kết quả.
"""
from __future__ import annotations

import datetime as dt
import io
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import ezdxf
import openpyxl

DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY.parent / "tools"))
import chung as c  # noqa: E402
from dem_dxf import ap_anh_xa, dem  # noqa: E402
from doi_chieu import doc_boq, doi_chieu, tim_sot  # noqa: E402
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


def excel_tinh(ban_ve: list[dict], boq: list[dict], tam: Path):
    """Điền dữ liệu vào mẫu, cho LibreOffice tính, trả về workbook kết quả."""
    soffice = shutil.which("soffice")
    if not soffice:
        print("  [BỎ QUA] Không có LibreOffice để kiểm tra công thức Excel")
        return None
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
    vao, ra = tam / "vao.xlsx", tam / "ra"
    wb.save(vao)
    subprocess.run([soffice, f"-env:UserInstallation={(tam / 'lo').as_uri()}", "--headless", "--convert-to", "xlsx",
                    "--outdir", str(ra), str(vao)], check=True, capture_output=True, timeout=180)
    return ra / "vao.xlsx"


def gt01(tam: Path) -> None:
    print("GT-01 Đếm bản vẽ và đối chiếu BOQ")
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
    wb["BOQ"]["P7"] = 1
    b = io.BytesIO()
    wb.save(b)
    so("chặn mẫu đã nhập giá", bool(quet(ten, b.getvalue())), True)


if __name__ == "__main__":
    c.utf8()
    with tempfile.TemporaryDirectory() as t:
        for i, bai in enumerate((gt01, gt02)):
            (Path(t) / str(i)).mkdir()
            bai(Path(t) / str(i))
    gt03()
    khoa_c3()
    print(f"KẾT QUẢ: {'TẤT CẢ ĐẠT' if not loi else f'{loi} MỤC TRƯỢT'}")
    raise SystemExit(1 if loi else 0)
