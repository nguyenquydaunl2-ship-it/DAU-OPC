"""Gom phiếu việc, RFI và kết quả kiểm tra của một dự án thành báo cáo Draft (vai brain).

python bao_cao.py ../projects/DA001
Ghi vào 04_draft/bao-cao-{YYYYMMDD}_{HHMM}.md. Không đọc cột đơn giá.
"""
from __future__ import annotations

import argparse
import datetime as dt
from collections import Counter
from pathlib import Path

import openpyxl
import yaml

import chung as c

VAI = ("brain", "fp", "qs", "check")
CAP = ("L0", "L1", "L2", "L3")
TRANG_THAI = ("moi", "dang_lam", "cho_rfi", "cho_duyet", "xong")


def kiem_phieu(d: dict, hom_nay: dt.date) -> list[str]:
    loi = []
    if d.get("owner") not in VAI:
        loi.append("Owner phải là đúng 1 trong 4 vai")
    if d.get("cap_tham_quyen") not in CAP:
        loi.append("cấp thẩm quyền sai")
    if d.get("trang_thai") not in TRANG_THAI:
        loi.append("trạng thái sai")
    if d.get("muc_bao_mat") == "C3":
        loi.append("C3 không được giao cho AI")
    if d.get("trang_thai") == "xong":
        if d.get("cap_tham_quyen") in ("L2", "L3") and (d.get("phe_duyet") or {}).get("quyet_dinh") != "duyet":
            loi.append("đã xong nhưng chưa có phê duyệt của chủ OPC")
        sl = d.get("sao_luu") or {}
        if sl.get("can_ghi_file_chinh") and not sl.get("ban_bak"):
            loi.append("ghi file chính nhưng không ghi tên bản BAK")
    elif isinstance(d.get("han"), dt.date) and d["han"] < hom_nay:
        loi.append(f"quá hạn {d['han']}")
    return loi


def doc_rfi(f: Path) -> list[dict]:
    wb = openpyxl.load_workbook(f, read_only=True, data_only=True)
    try:
        if "RFI" not in wb.sheetnames:
            return []
        ds = []
        for r in wb["RFI"].iter_rows(min_row=5, max_col=10, values_only=True):
            if r[0]:
                ds.append(dict(so=str(r[0]), ngay=r[1], noi_dung=r[5] or "", trang_thai=r[9] or "Mở", tep=f.name))
        return ds
    finally:
        wb.close()


def o(v) -> str:
    return str("" if v is None else v).replace("|", "/").replace("\n", " ")


def lap(du_an: Path, luc: dt.datetime) -> str:
    def tim(mau: str) -> list[Path]:
        return [f for f in sorted(du_an.rglob(mau))
                if not {"_BAK", "00_goc", "ho-so"} & set(f.relative_to(du_an).parts) and not f.name.startswith("~$")]

    phieu = []
    for f in tim("*.yaml"):
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        if isinstance(d, dict) and "owner" in d:
            phieu.append((f, d, kiem_phieu(d, luc.date())))
    rfi = [r for f in tim("*.xlsx") for r in doc_rfi(f)]
    mo = [r for r in rfi if r["trang_thai"] != "Đóng"]

    dong = [f"# BÁO CÁO TỔNG HỢP {du_an.name}", "",
            f"**TRẠNG THÁI: DRAFT** · Lập {luc:%Y-%m-%d %H:%M} · Chưa được chủ OPC duyệt", "", "## 1. Phiếu việc", ""]
    if phieu:
        dong += ["| Mã | Việc | Owner | Cấp | Trạng thái | Cần chú ý |", "|---|---|---|---|---|---|"]
        dong += [f"| {o(d.get('id'))} | {o(d.get('tieu_de'))} | {o(d.get('owner'))} | {o(d.get('cap_tham_quyen'))} "
                 f"| {o(d.get('trang_thai'))} | {o('; '.join(loi))} |" for _, d, loi in phieu]
    else:
        dong.append("Chưa có phiếu việc.")
    dong += ["", "## 2. Chờ chủ OPC quyết định", ""]
    cho = [d for _, d, _ in phieu if d.get("trang_thai") != "xong"
           and (d.get("trang_thai") == "cho_duyet" or d.get("cap_tham_quyen") in ("L2", "L3"))]
    dong += [f"- {o(d.get('id'))} ({o(d.get('cap_tham_quyen'))}): {o(d.get('tieu_de'))}" for d in cho] or ["Không có."]
    dong += ["", f"## 3. RFI chưa đóng: {len(mo)}/{len(rfi)}", ""]
    if mo:
        dong += ["| Số | Ngày | Nội dung | Trạng thái | Số ngày | Tệp |", "|---|---|---|---|---|---|"]
        for r in mo:
            ngay = r["ngay"].date() if isinstance(r["ngay"], dt.datetime) else r["ngay"]
            tuoi = (luc.date() - ngay).days if isinstance(ngay, dt.date) else "thiếu ngày"
            dong.append(f"| {o(r['so'])} | {o(ngay)} | {o(r['noi_dung'])} | {o(r['trang_thai'])} | {tuoi} | {o(r['tep'])} |")
    trung = [k for k, n in Counter(r["so"] for r in rfi).items() if n > 1]
    if trung:
        dong += ["", f"Số RFI bị trùng: {', '.join(trung)}"]
    dong += ["", "## 4. Kết quả kiểm tra", ""]
    co = False
    for f in tim("*.csv"):
        ds = c.doc_csv(f)
        khoa = next((k for k in ("ket_qua", "kiem_phieu", "loai", "thay_doi") if ds and k in ds[0]), None)
        # anh-xa.csv cũng có cột "loai" nhưng không phải kết quả kiểm tra
        if khoa is None or (khoa == "loai" and "o" not in ds[0]):
            continue
        co = True
        ngay = dt.datetime.fromtimestamp(f.stat().st_mtime)
        dong += [f"**{f.relative_to(du_an).as_posix()}** (tạo {ngay:%Y-%m-%d %H:%M})", "", "| Kết quả | Số dòng |", "|---|---|"]
        dong += [f"| {o(k)} | {n} |" for k, n in Counter(d[khoa] for d in ds).most_common()] + [""]
    if not co:
        dong.append("Chưa có kết quả kiểm tra.")
    vong = sorted(du_an.glob("05_kiem_cheo/vong-*/can-sua.csv"))
    if khong := [d for d in c.doc_csv(vong[-1]) if d.get("chu_quyet") == "khong_sua"] if vong else []:
        dong += ["", "### Ý chủ OPC không chấp nhận sửa", "", "| Mã | Mức | Tệp, vị trí | Đề xuất của người kiểm | Lý do không sửa |", "|---|---|---|---|---|"]
        dong += [f"| {o(d['ma'])} | {o(d['muc_do'])} | {o(d['tep'])}, {o(d['vi_tri'])} | {o(d['de_xuat'])} | {o(d['chu_ly_do'])} |" for d in khong]
    dong += ["", "## 5. Nhận định của brain", "", "- (điền: tối đa 5 điểm quan trọng nhất, dẫn tới dòng ở mục 1-4)", "",
             "## 6. Phê duyệt", "", "Chủ OPC: ................  Ngày: ................", ""]
    return "\n".join(dong)


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("du_an", type=Path)
    a = p.parse_args()
    if not (a.du_an / "04_draft").is_dir():
        raise ValueError(f"{a.du_an} không phải thư mục dự án tạo bằng tao_du_an.py.")
    luc = dt.datetime.now()
    ra = a.du_an / "04_draft" / f"bao-cao-{luc:%Y%m%d_%H%M}.md"
    if ra.exists():
        raise ValueError(f"{ra.name} đã có. Chờ sang phút sau rồi chạy lại.")
    ra.write_text(lap(a.du_an.resolve(), luc), encoding="utf-8")
    print(f"Đã ghi {ra} (Draft)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, yaml.YAMLError) as loi:
        raise SystemExit(f"LỖI: {loi}")
