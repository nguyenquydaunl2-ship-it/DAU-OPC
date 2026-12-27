"""Tự sửa hồ sơ theo kết quả kiểm tra chéo. AI chỉ viết lệnh sửa; script này kiểm tra rồi áp lên BẢN COPY MỚI.

Sửa được: ô Excel, chữ trong Word/DXF/CSV/văn bản, thêm ký hiệu đã có sẵn trong bản vẽ DXF.
Không sửa được: PDF, DWG, ảnh, công thức Excel bị thay bằng số, file Excel có hình hoặc biểu đồ.
Bản gốc và bản đang có không bao giờ bị ghi đè.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import ezdxf
import openpyxl
from lxml import etree

COT_LENH = ["ma", "tep", "loai", "vi_tri", "cu", "moi"]
SUA_DUOC = (".xlsx", ".docx", ".dxf", ".csv", ".md", ".txt")
DUOI_SUA = re.compile(r"-SUA-(\d+)$")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DN = re.compile(r"\bDN\s?\d+", re.I)
TOI_DA_DONG = 5000


class LoiSua(ValueError):
    """Một lệnh sửa không áp được; ý đó trả lại cho người."""


def goc_ten(ten: str) -> str:
    return DUOI_SUA.sub("", Path(ten).stem)


# ---- bản đọc nhanh, để AI không phải đoán ô Excel hay tọa độ ----
def _chu_dxf(d):
    for bo in d.layouts:
        for t in bo:
            if t.dxftype() == "TEXT":
                yield t.dxf, "text", t.dxf.insert
            elif t.dxftype() == "MTEXT":
                yield t, "text", t.dxf.insert
            elif t.dxftype() == "INSERT":
                yield from ((a.dxf, "text", a.dxf.insert) for a in t.attribs)


def trich(f: Path) -> str:
    """Nội dung dạng chữ của tệp; rỗng nếu loại tệp không trích được."""
    duoi, ds = f.suffix.lower(), []
    try:
        if duoi == ".xlsx":
            ct, gt = openpyxl.load_workbook(f), openpyxl.load_workbook(f, data_only=True)
            ds.append("ô | giá trị | công thức")
            for ws in ct:
                for dong in ws.iter_rows():
                    for o in dong:
                        if o.value is not None:
                            la_ct = isinstance(o.value, str) and o.value.startswith("=")
                            tri = gt[ws.title][o.coordinate].value if la_ct else o.value
                            ds.append(f"{ws.title}!{o.coordinate} | {'(chưa tính, Excel sẽ tính khi mở)' if tri is None else tri} | {o.value if la_ct else ''}")
        elif duoi == ".docx":
            with zipfile.ZipFile(f) as z:
                goc = etree.fromstring(z.read("word/document.xml"))
            ds += [x for p in goc.iter(W + "p") if (x := "".join(t.text or "" for t in p.iter(W + "t")))]
        elif duoi == ".dxf" and f.stat().st_size < 60 * 1024 * 1024:
            d = ezdxf.readfile(f)
            ds.append("loại | tên hoặc nội dung | x | y | layer")
            for bo in d.layouts:
                ds += [f"KÝ HIỆU | {t.dxf.name} | {t.dxf.insert.x:g} | {t.dxf.insert.y:g} | {t.dxf.layer}" for t in bo.query("INSERT")]
            ds += [f"CHỮ | {getattr(o, k)} | {p.x:g} | {p.y:g} |" for o, k, p in _chu_dxf(d)]
    except Exception as e:  # tệp lạ vẫn gửi được, chỉ thiếu bản đọc nhanh
        return f"Không trích được: {type(e).__name__}"
    if len(ds) > TOI_DA_DONG:
        ds = ds[:TOI_DA_DONG] + [f"... đã cắt bớt, tệp có {len(ds)} dòng"]
    return "\n".join(ds)


def ghi_trich(tep: list[Path], noi: Path) -> None:
    for f in tep:
        if vb := trich(f):
            noi.mkdir(exist_ok=True)
            (noi / f"{f.name}.txt").write_text(vb, encoding="utf-8")


# ---- áp lệnh ----
def _thay_mot(dem: int, cu: str) -> None:
    if dem != 1:
        raise LoiSua(f"chữ cần sửa '{cu[:40]}' có {dem} chỗ, phải đúng 1 chỗ")


def _so(v):
    """'0,08' và '0.08' là một số; chữ thì giữ nguyên."""
    s = str(v).strip()
    if not re.fullmatch(r"-?\d+([.,]\d+)?", s):
        return s
    x = float(s.replace(",", "."))
    return int(x) if x.is_integer() else x


def _o_excel(f: Path, vi_tri: str, cu: str, moi: str) -> None:
    with zipfile.ZipFile(f) as z:
        if any(n.startswith(("xl/drawings/", "xl/charts/", "xl/media/")) for n in z.namelist()):
            raise LoiSua("Excel có hình hoặc biểu đồ, sửa tự động sẽ làm mất; cần sửa tay")
    wb = openpyxl.load_workbook(f)
    ten, _, o = vi_tri.rpartition("!")
    if ten.strip("'") not in wb.sheetnames or not re.fullmatch(r"[A-Z]{1,3}\d+", o):
        raise LoiSua(f"không có ô {vi_tri}")
    oo = wb[ten.strip("'")][o]
    la_ct = isinstance(oo.value, str) and oo.value.startswith("=")
    if _so("" if oo.value is None else oo.value) != _so(cu):
        raise LoiSua(f"ô {vi_tri} đang là '{oo.value}', không phải '{cu}'")
    if la_ct and not moi.startswith("="):
        raise LoiSua(f"ô {vi_tri} là công thức, không được thay bằng số")
    if moi.startswith("=") and re.search(r"[\[\]|]|https?:|\b(WEBSERVICE|HYPERLINK|CALL|EXEC|DDE)\b", moi, re.I):
        raise LoiSua("công thức có liên kết ngoài")
    if isinstance(oo.value, (int, float)):
        if isinstance(_so(moi), str):
            raise LoiSua(f"ô {vi_tri} là số, không được thay bằng chữ '{moi[:30]}'")
        if re.fullmatch(r"-?[1-9]\d{0,2}[.,]\d{3}", moi.strip()):
            raise LoiSua(f"'{moi}' không rõ là hàng nghìn hay số lẻ")
    oo.value = moi if moi.startswith("=") else _so(moi)
    wb.save(f)


def _chu(f: Path, cu: str, moi: str) -> None:
    duoi = f.suffix.lower()
    if duoi == ".docx":
        with zipfile.ZipFile(f) as z:
            muc = [(i, z.read(i.filename)) for i in z.infolist()]
        goc = etree.fromstring(next(nd for i, nd in muc if i.filename == "word/document.xml"))
        doan = [(p, list(p.iter(W + "t"))) for p in goc.iter(W + "p")]
        _thay_mot(sum("".join(t.text or "" for t in ts).count(cu) for _, ts in doan), cu)
        for _, ts in doan:
            vb = "".join(t.text or "" for t in ts)
            if cu in vb:
                # Dồn chữ vào đoạn chạy đầu tiên: giữ kiểu chữ của đầu đoạn.
                ts[0].text = vb.replace(cu, moi)
                ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                for t in ts[1:]:
                    t.text = ""
        with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
            for i, nd in muc:
                z.writestr(i, etree.tostring(goc, xml_declaration=True, encoding="UTF-8", standalone=True) if i.filename == "word/document.xml" else nd)
    elif duoi == ".dxf":
        d = ezdxf.readfile(f)
        co = [(o, k) for o, k, _ in _chu_dxf(d) if cu in getattr(o, k)]
        _thay_mot(sum(getattr(o, k).count(cu) for o, k in co), cu)
        setattr(co[0][0], co[0][1], getattr(*co[0]).replace(cu, moi))
        d.saveas(f)
    elif duoi in (".csv", ".md", ".txt"):
        tho = f.read_bytes().decode("utf-8")
        _thay_mot(tho.count(cu), cu)
        f.write_bytes(tho.replace(cu, moi).encode("utf-8"))
    else:
        raise LoiSua(f"không sửa chữ trong {duoi}")


def _them_block(f: Path, vi_tri: str, ten: str) -> None:
    if f.suffix.lower() != ".dxf":
        raise LoiSua("chỉ thêm ký hiệu được vào DXF")
    d = ezdxf.readfile(f)
    m = d.modelspace()
    mau = next((b for b in m.query("INSERT") if b.dxf.name == ten), None)
    if mau is None:
        raise LoiSua(f"bản vẽ chưa có ký hiệu {ten}")
    try:
        x, y = (float(v.strip().replace(",", ".")) for v in vi_tri.split(";"))
    except ValueError:
        raise LoiSua(f"tọa độ '{vi_tri}' phải dạng x;y") from None
    cac = [b.dxf.insert for b in m.query("INSERT") if b.dxf.name == ten]
    rong = max(max(p.x for p in cac) - min(p.x for p in cac), max(p.y for p in cac) - min(p.y for p in cac), 1)
    if not (min(p.x for p in cac) - rong <= x <= max(p.x for p in cac) + rong and min(p.y for p in cac) - rong <= y <= max(p.y for p in cac) + rong):
        raise LoiSua(f"tọa độ {vi_tri} nằm ngoài vùng bản vẽ")
    if any(abs(p.x - x) + abs(p.y - y) < rong * 1e-4 for p in cac):
        raise LoiSua(f"đã có {ten} tại {vi_tri}")
    m.add_blockref(ten, (x, y), dxfattribs={"layer": mau.dxf.layer, "xscale": mau.dxf.xscale, "yscale": mau.dxf.yscale, "zscale": mau.dxf.zscale, "rotation": mau.dxf.rotation})
    d.saveas(f)


def ap_mot(noi: Path, lenh: dict, da_duyet: bool) -> None:
    f = noi / Path(lenh["tep"].replace("\\", "/")).name
    if not lenh["tep"] or not f.is_file():
        raise LoiSua(f"không có tệp {lenh['tep']}")
    if f.suffix.lower() not in SUA_DUOC:
        raise LoiSua(f"{f.name}: loại tệp này phải sửa tay")
    loai, cu, moi = lenh["loai"], lenh["cu"], lenh["moi"]
    if not da_duyet and (loai == "them_block" or DN.findall(cu) != DN.findall(moi)):
        raise LoiSua("thay đổi này là đổi thiết kế, chưa được duyệt")
    if loai == "o_excel" and f.suffix.lower() == ".xlsx":
        _o_excel(f, lenh["vi_tri"], cu, moi)
    elif loai == "chu" and cu and cu != moi:
        _chu(f, cu, moi)
    elif loai == "them_block":
        _them_block(f, lenh["vi_tri"], moi)
    else:
        raise LoiSua(f"lệnh '{loai}' không hợp lệ cho {f.name}")


def ap(nguon: dict[str, Path], lenh: list[dict], y: dict[str, bool], dich: Path) -> tuple[dict[str, Path], dict[str, str]]:
    """Áp theo từng ý: một lệnh hỏng thì bỏ cả ý đó. y: mã -> đã được duyệt đổi thiết kế hay chưa.

    Trả về (tên tệp cũ -> bản sửa mới, mã -> lý do; rỗng là đã sửa).
    """
    kq = {}
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        nay = Path(t) / "0"
        nay.mkdir()
        for ten, f in nguon.items():
            shutil.copyfile(f, nay / ten)
        for i, (ma, da_duyet) in enumerate(y.items(), 1):
            cua = [d for d in lenh if d["ma"] == ma]
            if not cua or any(d["loai"] == "khong_sua_duoc" for d in cua):
                kq[ma] = next((d["moi"] for d in cua if d["loai"] == "khong_sua_duoc" and d["moi"]), "AI không đưa ra cách sửa")
                continue
            thu = Path(t) / str(i)
            shutil.copytree(nay, thu)
            try:
                for d in cua:
                    ap_mot(thu, d, da_duyet)
            except LoiSua as e:
                kq[ma] = str(e)
            except Exception as e:  # tệp hỏng hoặc lạ: trả ý này lại cho người, không làm hỏng ý khác
                kq[ma] = f"không sửa được tệp ({type(e).__name__})"
            else:
                kq[ma], nay = "", thu
        moi = {}
        for ten, f in nguon.items():
            if (nay / ten).read_bytes() == f.read_bytes():
                continue
            n = 1
            while (ra := dich / f"{goc_ten(ten)}-SUA-{n:02}{f.suffix}").exists():
                n += 1
            shutil.copyfile(nay / ten, ra)
            if ra.suffix.lower() == ".xlsx":
                tinh_lai(ra)
            moi[ten] = ra
    return moi, kq


def tinh_lai(f: Path) -> bool:
    """openpyxl không tính công thức. Nhờ Excel hoặc LibreOffice đã có trên máy tính lại để vòng sau đọc được số."""
    if os.environ.get("OPC_KHONG_PDF"):
        return False
    if os.name == "nt":
        ps = ("$ErrorActionPreference='Stop';$a=New-Object -ComObject Excel.Application;$a.DisplayAlerts=$false;"
              "try{$b=$a.Workbooks.Open($env:OPC_VAO);$a.CalculateFull();$b.Save();$b.Close($false)}finally{$a.Quit()}")
        try:
            if subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=120, env=os.environ | {"OPC_VAO": str(f.resolve())}).returncode == 0:
                return True
        except (OSError, subprocess.TimeoutExpired):
            pass
    lo = shutil.which("soffice") or next((str(x) for x in Path("C:/Program Files").glob("LibreOffice*/program/soffice.exe")), None)
    if lo:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            try:
                subprocess.run([lo, "--headless", "--convert-to", "xlsx", "--outdir", t, str(f)], capture_output=True, timeout=120)
            except (OSError, subprocess.TimeoutExpired):
                return False
            if (Path(t) / f.name).exists():
                shutil.copyfile(Path(t) / f.name, f)
                return True
    return False
