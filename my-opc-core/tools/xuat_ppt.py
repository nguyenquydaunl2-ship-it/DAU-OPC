"""Xuất báo cáo dự án thành PowerPoint để chủ OPC xem lại, và PDF nếu máy có sẵn phần mềm.

python xuat_ppt.py ../projects/DA001          báo cáo tạm, lập lúc nào cũng được
python xuat_ppt.py ../projects/DA001 --cuoi   báo cáo cuối, chỉ lập khi Trưởng phòng đã kiểm tra xong
Không đọc cột đơn giá. Mọi trang đều ghi DRAFT.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import subprocess
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.util import Inches, Pt

import chung as c
import du_lieu
import kiem_cheo

DAM, XANH, LUA, NHAT, MO = (RGBColor.from_string(x) for x in ("06233F", "0B57A4", "C8421B", "EDF1F5", "5A6876"))
TT = {"moi": "Mới", "dang_lam": "Đang làm", "cho_rfi": "Chờ RFI", "cho_duyet": "Chờ duyệt", "xong": "Xong"}
MOI_TRANG = 8


def cat(v, n: int) -> str:
    s = " ".join(str("" if v is None else v).split())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


class Bo:
    def __init__(self, ma: str, luc: dt.datetime):
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = Inches(13.333), Inches(7.5)
        self.chan = f"{ma} · DRAFT · {luc:%d/%m/%Y %H:%M}"

    def chu(self, s, x, y, w, h, noi, co=16, dam=False, mau=DAM):
        tf = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        tf.word_wrap = True
        for i, d in enumerate(noi if isinstance(noi, list) else [noi]):
            r = (tf.paragraphs[0] if i == 0 else tf.add_paragraph()).add_run()
            r.text, r.font.size, r.font.bold, r.font.color.rgb, r.font.name = d, Pt(co), dam, mau, "Calibri"

    def trang(self, tieu_de: str, toi=False):
        s = self.p.slides.add_slide(self.p.slide_layouts[5])
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(.6), Inches(2.4 if toi else .4), Inches(12.1), Inches(1)
        t.text = tieu_de
        r = t.text_frame.paragraphs[0]
        r.alignment = 1
        r.runs[0].font.size, r.runs[0].font.bold, r.runs[0].font.name = Pt(40 if toi else 32), True, "Calibri"
        r.runs[0].font.color.rgb = RGBColor(255, 255, 255) if toi else DAM
        if toi:
            s.background.fill.solid()
            s.background.fill.fore_color.rgb = DAM
        self.chu(s, .6, 6.95, 12, .35, self.chan, 11, mau=RGBColor(0xC9, 0xD6, 0xE4) if toi else MO)
        return s

    def bang(self, tieu_de: str, cot: list[tuple[str, float]], dong: list[list[str]], moi: int = MOI_TRANG):
        for i in range(0, len(dong), moi):
            phan = dong[i:i + moi]
            s = self.trang(tieu_de + (f" ({i // moi + 1}/{-(-len(dong) // moi)})" if len(dong) > moi else ""))
            t = s.shapes.add_table(len(phan) + 1, len(cot), Inches(.6), Inches(1.6), Inches(12.1), Inches(.5 * (len(phan) + 1))).table
            for j, (ten, rong) in enumerate(cot):
                t.columns[j].width = Inches(rong)
                for k, d in enumerate([[x for x, _ in cot], *phan]):
                    o = t.cell(k, j)
                    o.text = d[j]
                    o.fill.solid()
                    o.fill.fore_color.rgb = XANH if k == 0 else (NHAT if k % 2 == 0 else RGBColor(255, 255, 255))
                    f = o.text_frame.paragraphs[0].font
                    f.size, f.bold, f.name = Pt(14), k == 0, "Calibri"
                    f.color.rgb = RGBColor(255, 255, 255) if k == 0 else DAM


def lap(da: Path, luc: dt.datetime, cuoi: bool = False) -> Presentation:
    d = du_lieu.thu_thap(da)
    # Phiếu trống sinh sẵn khi tạo dự án thì bỏ qua.
    phieu, rfi = [p for p in d["phieu"] if p.get("tieu_de")], [r for r in d["rfi"] if r["trang_thai"] != "Đóng"]
    cho = [p for p in phieu if p.get("trang_thai") == "cho_duyet"]
    b = Bo(da.name, luc)
    s = b.trang(f"Báo cáo {'cuối cùng' if cuoi else 'tạm'} dự án {da.name}", toi=True)
    b.chu(s, .6, 3.5, 11, 1, (("DRAFT: Trưởng phòng đã góp ý, phần đã sửa chưa kiểm lại" if kiem_cheo.sua_xong(kiem_cheo.vong_co_kq(da)) else "DRAFT: Trưởng phòng đã kiểm tra xong, trình chủ OPC quyết định") if cuoi else "DRAFT: Trưởng phòng chưa xác nhận hoàn thiện"), 22, mau=RGBColor(255, 255, 255))

    s = b.trang(f"{len(cho)} việc và {len(rfi)} RFI đang chờ xử lý")
    so = [(len([p for p in phieu if p.get("trang_thai") != "xong"]), "việc chưa xong"), (len(cho), "chờ bạn duyệt"),
          (len(rfi), "RFI chưa đóng"), (len(d["ket_qua"]), "lượt kiểm tra")]
    for i, (n, ten) in enumerate(so):
        b.chu(s, .6 + 3.05 * i, 1.8, 2.8, 1.2, str(n), 60, True, LUA if i in (1, 2) and n else XANH)
        b.chu(s, .6 + 3.05 * i, 3.0, 2.8, .5, ten, 18, mau=MO)
    can = [f"{p.get('id')}: {x}" for p in phieu for x in p["_can_chu_y"]] + [f"Không đọc được tệp {t}" for t in d["tep_hong"]]
    b.chu(s, .6, 4.1, 12, .5, "Cần chú ý", 20, True)
    b.chu(s, .6, 4.6, 12, 2.2, [cat(x, 120) for x in can[:6]] or ["Không có cảnh báo từ phiếu việc."], 16)

    if vong := kiem_cheo.cac_vong(da):
        dong, tep, vc = [], {}, kiem_cheo.vong_co_kq(da)
        for v in vong:
            t, f = kiem_cheo.thong_tin(v), v / "can-sua.csv"
            tep |= {x["nguon"]: v.name for x in t["tep"].values()}
            dong.append([v.name, t["luc"][:10], str(len(t["tep"])), str(len(kiem_cheo.doc_bang(f))) if f.exists() else "Chưa nhận", str(len(kiem_cheo.con_mo(v))) if f.exists() else ""])
        b.bang("Các vòng kiểm tra của Trưởng phòng", [("Vòng", 2.4), ("Ngày gửi", 2.5), ("Số tệp", 2.2), ("Số ý xét", 2.5), ("Còn mở", 2.5)], dong)
        for t in kiem_cheo.chua_kiem_lai(da):
            tep.setdefault(t, "Chưa kiểm")
        b.bang("Hồ sơ và lần Trưởng phòng kiểm", [("Tệp", 9.6), ("Kiểm lần cuối", 2.5)], [[cat(t, 90), v] for t, v in tep.items()])
        if xong := kiem_cheo.sua_xong(vc):
            b.bang(f"{len(xong)} ý đã sửa, chưa kiểm lại", [("Mã", 1.2), ("Mức", .8), ("Tệp, vị trí", 2.8), ("Đề xuất của người kiểm", 3.8), ("Đã sửa", 3.5)],
                   [[d["ma"], d["muc_do"], cat(f"{d['tep']}, {d['vi_tri']}", 60), cat(d["de_xuat"], 95), cat(d["fp_ghi_chu"], 90)] for d in xong], 5)
        if khong := kiem_cheo.khong_nhan(vc):
            b.bang(f"{len(khong)} ý chủ OPC không chấp nhận sửa", [("Mã", 1.2), ("Mức", .8), ("Tệp, vị trí", 2.8), ("Đề xuất của người kiểm", 3.8), ("Lý do không sửa", 3.5)],
                   [[d["ma"], d["muc_do"], cat(f"{d['tep']}, {d['vi_tri']}", 60), cat(d["de_xuat"], 95), cat(d["chu_ly_do"], 90)] for d in khong], 5)

    if phieu:
        b.bang("Việc của dự án", [("Mã", 1.5), ("Việc", 5.6), ("Owner", 1.3), ("Cấp", .9), ("Trạng thái", 1.5), ("Hạn", 1.3)],
               [[cat(p.get("id"), 14), cat(p.get("tieu_de") or "(chưa đặt tên)", 60), cat(p.get("owner"), 10), cat(p.get("cap_tham_quyen"), 4),
                 TT.get(p.get("trang_thai"), "?"), cat(p.get("han"), 10) if str(p.get("han"))[:1].isdigit() else ""] for p in phieu])
    if rfi:
        b.bang("RFI chưa đóng", [("Số", 1.6), ("Ngày", 1.5), ("Nội dung", 7.4), ("Trạng thái", 1.6)],
               [[cat(r["so"], 14), cat(str(r["ngay"] or "")[:10], 10), cat(r["noi_dung"], 80), cat(r["trang_thai"], 14)] for r in rfi])
    for k in d["ket_qua"][:6]:
        s = b.trang(cat(f"Kết quả: {Path(k['tep']).stem}", 56))
        dl = CategoryChartData()
        nhom = k["dem"][:10][::-1]
        dl.categories = [cat(x, 30) for x, _ in nhom]
        dl.add_series("Số dòng", [n for _, n in nhom])
        ch = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(.6), Inches(1.5), Inches(12.1), Inches(4.9), dl).chart
        ch.has_legend, ch.has_title = False, True
        ch.chart_title.text_frame.text = "Số dòng theo kết quả"
        ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
        ch.value_axis.visible = ch.value_axis.has_major_gridlines = False
        ch.value_axis.minimum_scale = 0
        ch.category_axis.tick_labels.font.size = Pt(14)
        v = ch.plots[0]
        v.gap_width, v.has_data_labels = 60, True
        v.data_labels.font.size, v.data_labels.position = Pt(14), XL_LABEL_POSITION.OUTSIDE_END
        v.series[0].format.fill.solid()
        v.series[0].format.fill.fore_color.rgb = XANH
        b.chu(s, .6, 6.45, 12, .4, f"Tệp: {k['tep']}, tạo {k['luc']:%d/%m/%Y %H:%M}", 12, mau=MO)
    s = b.trang("Quyết định của chủ OPC")
    b.chu(s, .6, 1.6, 12, 3.4, [f"{p.get('id')} ({p.get('cap_tham_quyen')}): {cat(p.get('tieu_de'), 90)}" for p in cho[:8]] or ["Không có việc nào chờ duyệt."], 18)
    b.chu(s, .6, 5.4, 12, 1.2, ["Duyệt / Sửa lại / Từ chối: ....................................", "Chủ OPC: ....................      Ngày: ...................."], 18)
    return b.p


def ra_pdf(f: Path) -> str:
    """Chỉ dùng phần mềm đã có trên máy. Thử PowerPoint (Windows) rồi LibreOffice."""
    pdf = f.with_suffix(".pdf")
    if os.environ.get("OPC_KHONG_PDF"):
        return "Bỏ qua bước xuất PDF."
    if os.name == "nt":
        ps = ("$ErrorActionPreference='Stop';$a=New-Object -ComObject PowerPoint.Application;"
              "try{$d=$a.Presentations.Open($env:OPC_VAO,-1,0,0);$d.SaveAs($env:OPC_RA,32);$d.Close()}"
              "finally{if($a.Presentations.Count -eq 0){$a.Quit()}}")
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=180,
                           env=os.environ | {"OPC_VAO": str(f.resolve()), "OPC_RA": str(pdf.resolve())})
        except (OSError, subprocess.TimeoutExpired):
            pass
    lo = shutil.which("soffice") or next((str(x) for x in Path("C:/Program Files").glob("LibreOffice*/program/soffice.exe")), None)
    if not pdf.exists() and lo:
        try:
            subprocess.run([lo, "--headless", "--convert-to", "pdf", "--outdir", str(f.parent), str(f)], capture_output=True, timeout=180)
        except (OSError, subprocess.TimeoutExpired):
            pass
    return f"Đã xuất {pdf.name}" if pdf.exists() else "Chưa có PDF: mở file PowerPoint, chọn File, Save As, PDF."


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("du_an", type=Path)
    p.add_argument("--xuat", type=Path)
    p.add_argument("--cuoi", action="store_true")
    a = p.parse_args()
    if not (a.du_an / "04_draft").is_dir():
        raise SystemExit(f"LỖI: {a.du_an} không phải thư mục dự án.")
    if a.cuoi and (thieu := kiem_cheo.chua_xong(a.du_an.resolve())):
        raise SystemExit("CHƯA LẬP báo cáo cuối cùng. Còn thiếu:\n" + "\n".join(f"- {t}" for t in thieu))
    luc = dt.datetime.now()
    ra = a.xuat or a.du_an / "04_draft" / f"bao-cao-{'cuoi-' if a.cuoi else ''}{luc:%Y%m%d_%H%M%S}.pptx"
    if ra.exists():
        raise SystemExit(f"LỖI: {ra.name} đã có, không ghi đè.")
    lap(a.du_an.resolve(), luc, a.cuoi).save(ra)
    print(f"Đã ghi {ra.name} (Draft)\n{ra_pdf(ra)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
