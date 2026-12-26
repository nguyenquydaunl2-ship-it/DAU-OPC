"""Đếm block và đo chiều dài theo layer từ bản vẽ DXF (chỉ đọc, không sửa bản vẽ).

Bước 1, xem bản vẽ có gì:   python dem_dxf.py ban-ve.dxf
Bước 2, xuất khối lượng:    python dem_dxf.py ban-ve.dxf --anh-xa anh-xa.csv --khu-vuc "Tầng 1" --xuat ban-ve.csv

anh-xa.csv gồm các cột: loai (block|layer), ten, ma, quy_cach, he_so
he_so để trống = 1 (ví dụ: 1 block tổ hợp gồm 2 thiết bị thì ghi 2).
"""
from __future__ import annotations

import argparse
import math
from collections import defaultdict
from pathlib import Path

import ezdxf
from ezdxf.entities import DXFTagStorage

from chung import doc_csv, doc_danh_muc, doc_so, ghi_csv, utf8

HE_SO_M = {1: 0.0254, 2: 0.3048, 4: 0.001, 5: 0.01, 6: 1.0}
COT = ["ma", "ten", "quy_cach", "khu_vuc", "don_vi", "khoi_luong", "nguon"]


def ten_goc(doc, insert) -> str:
    """Tên gốc của block động (AutoCAD lưu biến thể dưới tên ẩn *U...)."""
    ten = insert.dxf.name
    if not ten.startswith("*"):
        return ten
    khoi = doc.blocks.get(ten)
    if khoi is not None and khoi.block_record.has_xdata("AcDbBlockRepBTag"):
        for ma, gia_tri in khoi.block_record.get_xdata("AcDbBlockRepBTag"):
            if ma == 1005:
                goc = doc.entitydb.get(gia_tri)
                if goc is not None:
                    return goc.dxf.name
    return ten


def chieu_dai(e) -> float | None:
    loai = e.dxftype()
    if loai == "LINE":
        return e.dxf.start.distance(e.dxf.end)
    if loai == "ARC":
        return e.dxf.radius * math.radians((e.dxf.end_angle - e.dxf.start_angle) % 360)
    if loai == "LWPOLYLINE":
        diem = list(e.get_points("xyb"))
        cap = list(zip(diem, diem[1:] + diem[:1] if e.closed else diem[1:]))
        tong = 0.0
        for (x1, y1, b), (x2, y2, _) in cap:
            day = math.hypot(x2 - x1, y2 - y1)
            goc = 4 * math.atan(abs(b))
            tong += day * goc / (2 * math.sin(goc / 2)) if goc > 1e-9 else day
        return tong
    if loai == "SPLINE":
        p = list(e.flattening(0.01))
        return sum(a.distance(b) for a, b in zip(p, p[1:]))
    if loai == "POLYLINE" and (e.is_2d_polyline or e.is_3d_polyline):
        # virtual_entities tách thành LINE/ARC nên tính đúng cả đoạn cong
        return sum(chieu_dai(v) or 0 for v in e.virtual_entities())
    return None


def diem_dai_dien(e):
    loai = e.dxftype()
    if loai == "INSERT":
        return e.dxf.insert
    if loai == "LINE":
        return e.dxf.start.lerp(e.dxf.end)
    if loai == "ARC":
        return e.start_point
    if loai == "LWPOLYLINE":
        return next(iter(e.vertices_in_wcs()), None)
    if loai == "SPLINE":
        return next(iter(e.flattening(0.01)), None)
    if loai == "POLYLINE":
        return next(iter(e.points()), None)
    return None


def dem(duong_dan: Path, khung: tuple | None = None, don_vi_ve: str | None = None):
    doc = ezdxf.readfile(duong_dan)
    canh_bao: list[str] = []
    if don_vi_ve:
        he_so = {"mm": 0.001, "cm": 0.01, "m": 1.0}[don_vi_ve]
    else:
        he_so = HE_SO_M.get(doc.header.get("$INSUNITS", 0))
        if he_so is None:
            raise ValueError("Bản vẽ không khai báo đơn vị. Chạy lại với --don-vi-ve mm (hoặc cm, m).")

    blocks: dict[str, int] = defaultdict(int)
    layers: dict[str, float] = defaultdict(float)
    vi_tri: dict[tuple, int] = defaultdict(int)
    layer_tat: set[str] = set()
    la: dict[str, int] = defaultdict(int)

    def trong_khung(e) -> bool:
        if khung is None:
            return True
        p = diem_dai_dien(e)
        return p is not None and khung[0] <= p[0] <= khung[2] and khung[1] <= p[1] <= khung[3]

    def dem_insert(e, nhan: int, cap: int) -> None:
        ten = ten_goc(doc, e)
        sl = nhan * e.mcount
        blocks[ten] += sl
        dinh_nghia = doc.blocks.get(e.dxf.name)
        if dinh_nghia is None:
            canh_bao.append(f"Block '{ten}' không có định nghĩa.")
            return
        if dinh_nghia.block.is_xref:
            canh_bao.append(f"'{ten}' là XREF: nội dung bên trong CHƯA được đếm, cần Bind rồi xuất lại.")
            return
        if cap > 20:
            raise ValueError(f"Block '{ten}' lồng nhau quá sâu hoặc lồng vòng.")
        for con in dinh_nghia:
            if con.dxftype() == "INSERT":
                dem_insert(con, sl, cap + 1)

    for e in doc.modelspace():
        if not trong_khung(e):
            continue
        layer = e.dxf.layer
        if doc.layers.has_entry(layer):
            l = doc.layers.get(layer)
            if l.is_off() or l.is_frozen():
                layer_tat.add(layer)
        if e.dxftype() == "INSERT":
            dem_insert(e, 1, 0)
            p = e.dxf.insert
            vi_tri[(ten_goc(doc, e), round(p.x, 3), round(p.y, 3))] += 1
        else:
            dai = chieu_dai(e)
            if dai is not None:
                layers[layer] += dai * he_so
            elif e.dxftype() == "ACAD_PROXY_ENTITY" or isinstance(e, DXFTagStorage):
                la[e.dxftype()] += 1

    if not blocks and not layers:
        canh_bao.append("Không thấy đối tượng nào trong Model (hoặc trong khung). Kiểm tra lại file, khung, hoặc bản vẽ nằm ở Layout.")
    for l in doc.layouts:
        n = 0 if l.name == "Model" else sum(e.dxftype() == "INSERT" for e in l)
        if n:
            canh_bao.append(f"Layout '{l.name}' có {n} block không được đếm (chỉ đếm trong Model).")
    for loai, n in la.items():
        canh_bao.append(f"Có {n} đối tượng '{loai}' của phần mềm khác, KHÔNG đếm được. Dùng EXPORTTOAUTOCAD hoặc Explode trên bản copy.")

    chong = defaultdict(int)
    for (ten, _, _), n in vi_tri.items():
        if n > 1:
            chong[ten] += n - 1
    for ten, n in chong.items():
        canh_bao.append(f"Block '{ten}' có {n} đối tượng nằm chồng đúng vị trí (nghi copy đè); vẫn đang được đếm.")
    for l in sorted(layer_tat):
        canh_bao.append(f"Layer '{l}' đang tắt/đóng băng nhưng đối tượng trên đó VẪN được đếm.")
    for ten in blocks:
        if ten.startswith("*U"):
            canh_bao.append(f"Block ẩn '{ten}' không truy được tên gốc.")
    return dict(blocks), dict(layers), sorted(set(canh_bao))


def ap_anh_xa(blocks, layers, anh_xa, khu_vuc, nguon):
    """Đổi tên block/layer sang mã BOQ. Trả về (dòng khối lượng, cảnh báo)."""
    dm = doc_danh_muc()
    gom: dict[tuple, float] = defaultdict(float)
    cb = []
    for i, d in enumerate(anh_xa, 2):
        if d["ma"] not in dm:
            raise ValueError(f"anh-xa dòng {i}: mã '{d['ma']}' không có trong danh mục.")
        if d["loai"] not in ("block", "layer"):
            raise ValueError(f"anh-xa dòng {i}: loai phải là block hoặc layer.")
        dv = dm[d["ma"]]["don_vi"]
        if d["loai"] == "layer" and dv != "m":
            raise ValueError(f"anh-xa dòng {i}: layer chỉ cho chiều dài (m) nhưng {d['ma']} dùng '{dv}'.")
        if d["loai"] == "block" and dv == "m":
            raise ValueError(f"anh-xa dòng {i}: {d['ma']} tính bằng m, không đếm bằng block được.")
        kho = blocks if d["loai"] == "block" else layers
        if d["ten"] not in kho:
            cb.append(f"anh-xa dòng {i}: không thấy {d['loai']} '{d['ten']}' trong bản vẽ.")
        he_so = doc_so(d.get("he_so"), f"anh-xa dòng {i}")
        gom[(d["ma"], d.get("quy_cach", ""))] += kho.get(d["ten"], 0) * (1 if he_so is None else he_so)
    da_dung = {d["ten"] for d in anh_xa if d["loai"] == "block"}
    for ten in sorted(set(blocks) - da_dung):
        cb.append(f"Block '{ten}' ({blocks[ten]}) chưa được ánh xạ: xác nhận có phải vật tư không.")
    dong = [
        dict(ma=ma, ten=dm[ma]["ten"], quy_cach=qc, khu_vuc=khu_vuc, don_vi=dm[ma]["don_vi"],
             khoi_luong=round(kl, 3), nguon=nguon)
        for (ma, qc), kl in gom.items()
    ]
    return dong, cb


def main() -> int:
    utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dxf", type=Path)
    p.add_argument("--anh-xa", type=Path)
    p.add_argument("--khu-vuc", default="")
    p.add_argument("--khung", help="x1,y1,x2,y2: chỉ đếm trong khung này (tách tầng, bỏ bảng ký hiệu)")
    p.add_argument("--don-vi-ve", choices=["mm", "cm", "m"])
    p.add_argument("--xuat", type=Path, default=Path("ban-ve.csv"))
    a = p.parse_args()
    khung = None
    if a.khung:
        x1, y1, x2, y2 = (float(x) for x in a.khung.split(","))
        khung = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
    blocks, layers, cb = dem(a.dxf, khung, a.don_vi_ve)
    if a.anh_xa:
        dong, cb2 = ap_anh_xa(blocks, layers, doc_csv(a.anh_xa), a.khu_vuc, a.dxf.name)
        cb += cb2
        ghi_csv(a.xuat, dong, COT)
        print(f"Đã ghi {len(dong)} dòng vào {a.xuat} (Draft)")
    else:
        print("BLOCK (số lượng)")
        for ten, n in sorted(blocks.items()):
            print(f"  {n:>8}  {ten}")
        print("LAYER (tổng chiều dài nét, m)")
        for ten, m in sorted(layers.items()):
            print(f"  {m:>12.3f}  {ten}")
    for c in cb:
        print("CẢNH BÁO:", c)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, ezdxf.DXFError) as loi:
        raise SystemExit(f"LỖI: {loi}")
