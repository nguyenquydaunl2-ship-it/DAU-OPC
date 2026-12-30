"""Trung tâm điều hành: giao diện web chạy ngay trên máy này, không cần mạng.

python trung_tam.py [--goc thu-muc-projects] [--cong 8765] [--khong-mo]
Chỉ nhận kết nối từ chính máy này. Web chỉ gọi các công cụ sẵn có; không tự tính khối lượng.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import webbrowser
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlparse

import yaml

import chung as c
import du_lieu
import goi_anti
import khoi_phuc
import kiem_cheo
from bao_cao import CAP, TRANG_THAI, VAI
from kiem_tra_hieu_luc import vien_dan, xet_bai_hoc, xet_van_ban
from kiem_tra_kho import quet
from menu import moi

TOOLS = Path(__file__).resolve().parent
WEB = TOOLS / "web"
# Không hỏi Windows: Registry có máy khai .js là text/plain, trình duyệt sẽ từ chối chạy.
KIEU_TEP = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
BO_NHO = c.CORE / "memory" / "roles"
DE_XUAT = c.CORE / "memory" / "de-xuat"
TOI_DA = 300 * 1024 * 1024
KHOI_YAML = re.compile(r"```yaml\n(.*?)```", re.S)
DUOI_BAN_VE_BOQ = {".dxf": "02_doi_chieu", ".csv": "01_lam_viec", ".xlsx": "01_lam_viec"}
KHOA = threading.Lock()
KHOA_CSV = threading.Lock()


class LoiNhap(ValueError):
    """Dữ liệu người dùng nhập chưa đúng; hiện nguyên văn lên giao diện."""


class TrungTam:
    def __init__(self, goc: Path):
        self.rac: dict[str, str] = {}  # dự án trong Thùng rác vừa tìm thấy: chỗ nằm, mã
        self.dat_goc(goc)

    def dat_goc(self, goc: Path) -> None:
        self.goc = goc
        self.he_thong = goc / "_he-thong"
        self.kho_tc = self.he_thong / "tieu-chuan"  # tiêu chuẩn tải lên, đi cùng thư mục projects khi đổi máy

    # ---- đường dẫn an toàn ----
    def du_an(self, ma) -> Path:
        d = next((x for x in du_lieu.ds_du_an(self.goc) if x.name == ma), None)
        if d is None:
            raise LoiNhap("Chưa chọn dự án hoặc dự án không tồn tại.")
        (d / "04_draft").mkdir(exist_ok=True)  # dự án chép thiếu thư mục trống vẫn chạy được mọi công cụ
        return d

    @staticmethod
    def trong(goc: Path, duong_dan: str) -> Path:
        f = (goc / str(duong_dan)).resolve()
        if not f.is_relative_to(goc.resolve()) or not f.is_file():
            raise LoiNhap(f"Không thấy tệp '{duong_dan}'.")
        return f

    # ---- cấu hình riêng của máy, nằm ngoài Git ----
    def cau_hinh(self) -> dict:
        f = self.he_thong / "cau-hinh.json"
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"thu_vien": r"D:\TIEU CHUẨN\TIEU CHUẨN 2025"}

    def luu_cau_hinh(self, b: dict) -> dict:
        self.he_thong.mkdir(parents=True, exist_ok=True)
        d = {"thu_vien": str(b.get("thu_vien", "")).strip().strip('"')}
        (self.he_thong / "cau-hinh.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        return {"thong_bao": "Đã lưu." if Path(d["thu_vien"]).is_dir() else "Đã lưu, nhưng không thấy thư mục này trên máy."}

    # ---- đọc ----
    @staticmethod
    def thu_thap(da: Path) -> dict:
        d = du_lieu.thu_thap(da)
        for p in d["phieu"]:
            if p.get("trang_thai") == "cho_duyet":
                p["_cho_kiem"] = kiem_cheo.cho_kiem(da, p)
            if p.get("trang_thai") != "xong":
                p["_khoa"] = kiem_cheo.bi_khoa(da, p)
        bc = sorted((da / "04_draft").glob("bao-cao-cuoi-*.pptx"), key=lambda f: f.stat().st_mtime) if d["hoan_thien"] else []
        return d | {"tu_dong": goi_anti.trang_thai(da), "bao_cao": bc[-1].relative_to(da).as_posix() if bc else ""}

    def tong_quan(self, _q) -> dict:
        da = [self.thu_thap(d) for d in du_lieu.ds_du_an(self.goc)]
        dem = Counter(xet_van_ban(sh, so, dt.date.today())[0] for so in [self.so()] for sh in so)
        nhat_ky = self.he_thong / "nhat-ky.csv"
        return {"du_an": da, "hieu_luc": dem.most_common(), "de_xuat": len(self.ds_de_xuat()),
                "nhat_ky": c.doc_csv(nhat_ky)[-12:][::-1] if nhat_ky.exists() else [], "goc": str(self.goc), "ngan_tu": self.ngan_tu(), "kho_chung": du_lieu.la_kho_chung(self.goc), "kho_de_nghi": str(khoi_phuc.kho_mac_dinh())}

    def kho_du_an(self, _q) -> dict:
        """Các thư mục projects trên máy, vì mỗi lần giải nén bản mới có thể còn dữ liệu ở bản cũ."""
        nay = self.goc.resolve()
        ds = dict.fromkeys([*khoi_phuc.ds_kho(), *([nay] if du_lieu.ds_du_an(nay) else [])])
        return {"kho": [self._mot_kho(k) for k in ds]}

    def _mot_kho(self, k: Path) -> dict:
        def mot(d: Path) -> dict:
            vong = kiem_cheo.cac_vong(d)
            try:
                y = len(kiem_cheo.con_mo(kiem_cheo.vong_co_kq(d))) if vong else 0
            except (kiem_cheo.Loi, OSError):  # một bảng góp ý hỏng không được chặn việc mở các dự án khác
                y = 0
            return {"ma": d.name, "vong": len(vong), "y": y}
        return {"goc": str(k), "dang_mo": k == self.goc.resolve(), "luc": dt.datetime.fromtimestamp(khoi_phuc.lan_cuoi(k)), "du_an": [mot(d) for d in du_lieu.ds_du_an(k)]}

    def tim_du_an(self, q) -> dict:
        """Tìm trên mọi ổ đĩa theo mã; bỏ trống mã thì tìm mọi dự án. Bản nhiều góp ý đứng đầu."""
        thay, rac, het_gio = khoi_phuc.quet_may(str(q.get("ma", "")))
        kho = [self._mot_kho(k) for k in dict.fromkeys(map(khoi_phuc.kho_cua, thay))]
        return {"kho": sorted(kho, key=lambda k: (sum(d["y"] for d in k["du_an"]), k["luc"]), reverse=True), "rac": [x for x, _ in rac], "het_gio": het_gio,
                "rac_ct": sorted((self._xem_rac(x, d) for x, d in rac), key=lambda x: (x["vong"], x["y"], not x["trong"], x["luc"]), reverse=True)}

    def _xem_rac(self, cu: str, d: Path) -> dict:
        self.rac[str(d)] = cu.split("\\")[-1]
        vong = kiem_cheo.cac_vong(d)
        try:
            y = len(kiem_cheo.con_mo(kiem_cheo.vong_co_kq(d)))
        except (kiem_cheo.Loi, OSError):
            y = 0
        return {"ma": self.rac[str(d)], "cu": cu, "o": str(d), "vong": len(vong), "y": y, "trong": du_lieu.con_trong(d), "luc": max((f.stat().st_mtime for f in d.rglob("*") if f.is_file()), default=0)}

    def cuu_tu_rac(self, b: dict) -> dict:
        """Chép dự án từ Thùng rác về thư mục đang mở. Không đụng tới Thùng rác."""
        o = str(b.get("o", ""))
        if o not in self.rac or not Path(o).is_dir():  # chỉ nhận đúng chỗ máy vừa tìm thấy
            raise LoiNhap("Không còn thấy dự án này trong Thùng rác. Tìm lại rồi thử.")
        ten = self.rac[o]
        so = self._so_ngan(b) if b.get("ngan") not in ("", None) else du_lieu.luu_tru(Path(o))["ngan"]
        if bo := self._chep_vao(Path(o), self.goc, so, self.ngan_tu(), ten):
            raise LoiNhap(bo + ".")
        self.ghi_nhat_ky("Lấy lại từ Thùng rác", ten, "Xong")
        return {"thong_bao": f"Đã lấy {ten} từ Thùng rác về {self.du_an(ten)}."}

    def doi_kho(self, b: dict) -> dict:
        kho = khoi_phuc.tim_kho(str(b.get("duong_dan", "")))
        if kho is None:
            raise LoiNhap("Không thấy dự án nào ở đường dẫn này. Dán đường dẫn thư mục projects hoặc thư mục của dự án.")
        if goi_anti.DANG:
            raise LoiNhap("Antigravity đang chạy, chờ xong rồi đổi thư mục.")
        khoi_phuc.ghi_nho(kho)
        self.dat_goc(kho)
        return {"thong_bao": f"Đang mở {kho}. Lần sau tự mở lại thư mục này."}

    def chi_tiet(self, q) -> dict:
        da = self.du_an(q.get("ma"))
        tong_hop = kiem_cheo.xuat_ket_qua(da)
        tep = [{"tep": f.relative_to(da).as_posix(), "kb": round(f.stat().st_size / 1024, 1),
                "luc": dt.datetime.fromtimestamp(f.stat().st_mtime)}
               for f in sorted(da.rglob("*")) if f.is_file() and not f.name.startswith("~$")]
        vong, bang_hong = [v for v in kiem_cheo.cac_vong(da) if (v / "can-sua.csv").exists()], ""
        try:
            kiem_cheo.con_mo(vong[-1] if vong else None)
        except (kiem_cheo.Loi, OSError) as loi:  # vẫn mở dự án, chỉ báo bảng góp ý không đọc được
            bang_hong, vong = f"{vong[-1].name}/can-sua.csv: {loi}", []
        chon = kiem_cheo.chon_san(da)
        d = self.thu_thap(da)
        if bang_hong:
            d["tep_hong"].append(bang_hong)
        for p in d["phieu"]:
            if p.get("phan") and p.get("trang_thai") != "xong":
                p["_thieu_ho_so"] = kiem_cheo.chua_co_ho_so(da, p, [da / t for t in chon])
        try:
            rfi_moi = [] if bang_hong else kiem_cheo.rfi_de_xuat(da)
        except Exception:  # file RFI hỏng hoặc đang mở dở, tên tệp đã nằm trong tep_hong
            rfi_moi = []
        return d | {"rfi_moi": rfi_moi, "trong": du_lieu.con_trong(da), "tep": tep, "tong_hop": tong_hop, "duong_dan": str(da), "loi_mo": kiem_cheo.con_mo(vong[-1]) if vong else [], "khong_nhan": kiem_cheo.khong_nhan(vong[-1]) if vong else [], "sua_xong": kiem_cheo.sua_xong(vong[-1]) if vong else [],
                    "can_goi_them": len(kiem_cheo.thieu_lenh(da)) if vong and vong[-1] == kiem_cheo.cac_vong(da)[-1] else 0, "de_bai": kiem_cheo.doc_de_bai(da), "vong_loi": vong[-1].name if vong else "", "nhap": self.doc_nhap(da, vong[-1].name if vong else ""), "nhat_ky": self.nhat_ky_du_an(da)[-200:][::-1], "chon_san": chon,
                                    "vong_cho": next((v.name for v in kiem_cheo.cac_vong(da)[-1:] if v not in vong), ""), "chua_xong": [f"Không đọc được bảng góp ý {bang_hong}"] if bang_hong else kiem_cheo.chua_xong(da), "co_agy": bool(goi_anti.tim_agy())}

    @staticmethod
    def so() -> dict[str, dict]:
        return {d["so_hieu"]: d for d in c.doc_csv(c.TIEU_CHUAN)}

    def tieu_chuan(self, _q) -> dict:
        so = self.so()
        thu_vien = Path(self.cau_hinh()["thu_vien"])
        co = bool(self.cau_hinh()["thu_vien"]) and thu_vien.is_dir()
        tep = [f.relative_to(thu_vien).as_posix() for f in sorted(thu_vien.rglob("*"))
               if f.is_file() and f.suffix.lower() in (".pdf", ".doc", ".docx", ".xlsx")][:2000] if co else []
        tai = [f.relative_to(self.kho_tc).as_posix() for f in sorted(self.kho_tc.rglob("*")) if f.is_file() and f.suffix != ".dang-tai"] if self.kho_tc.is_dir() else []
        cua = lambda sh: [t for t in tai if t.split("/")[0] == self._ngan_tc(sh) and "/" in t]
        return {"so": [d | dict(zip(("nhan", "ly_do"), xet_van_ban(sh, so, dt.date.today()))) | {"tep": cua(sh)} for sh, d in so.items()],
                "tep_khac": [t for t in tai if not any(t in cua(sh) for sh in so)],
                "thu_vien": self.cau_hinh()["thu_vien"], "co_thu_vien": co, "tep": tep}

    @staticmethod
    def _ngan_tc(so_hieu: str) -> str:
        return re.sub(r'[<>:"/\\|?*\s]+', "-", so_hieu).strip("-. ")

    def tai_tieu_chuan(self, q: dict, luong, dai: int) -> dict:
        """Lưu bản gốc tiêu chuẩn. Không đổi sổ hiệu lực: tải lên chưa phải là đã đối chiếu."""
        so_hieu, ten = q.get("so_hieu", ""), self._ten_tep(q)
        if so_hieu and so_hieu not in self.so():
            raise LoiNhap("Văn bản này không có trong sổ.")
        if Path(ten).suffix.lower() not in (".pdf", ".doc", ".docx"):
            raise LoiNhap("Chỉ nhận tệp PDF hoặc Word.")
        dich = self.kho_tc / (self._ngan_tc(so_hieu) if so_hieu else "") / ten
        if dich.exists():
            raise LoiNhap(f"{ten} đã có. Đổi tên tệp rồi tải lại.")
        dich.parent.mkdir(parents=True, exist_ok=True)
        self._ghi_luong(luong, dai, dich)
        self.ghi_nhat_ky("tai_tieu_chuan", so_hieu or "Văn bản khác", ten)
        return {"thong_bao": f"Đã lưu {ten}" + (f" cho {so_hieu}." if so_hieu else ".") + " Còn phải đọc và đối chiếu."}

    def tra_cuu(self, _q) -> dict:
        so, hom_nay = self.so(), dt.date.today()
        return {"dong": [d | {"nhan": xet_van_ban(d["van_ban"], so, hom_nay)[0]}
                         for d in c.doc_csv(c.CORE / "registry" / "tra-cuu.csv")]}

    def bo_nho(self, _q) -> dict:
        return {"vai": [{"vai": v, "noi_dung": (BO_NHO / f"{v}.md").read_text(encoding="utf-8"),
                         "xet": xet_bai_hoc((BO_NHO / f"{v}.md").read_text(encoding="utf-8"), dt.date.today())} for v in VAI]}

    def bo_nao(self, _q) -> dict:
        """Sơ đồ vai → bài học → văn bản → hệ, dựng từ đúng các tệp đang dùng, không có dữ liệu dự án."""
        so, hom_nay = self.so(), dt.date.today()
        nut = {f"vai:{v}": {"cot": 0, "ten": v} for v in VAI}
        noi = Counter()

        def them_vb(sh: str) -> str:
            nhan, ly_do = xet_van_ban(sh, so, hom_nay)
            d = so.get(sh, {})
            nut.setdefault(f"vb:{sh}", {"cot": 2, "ten": sh, "mo_ta": d.get("ten", ""), "nhan": nhan, "ly_do": ly_do, "ra_lai": d.get("ra_lai", "")})
            return f"vb:{sh}"

        def them_bai(khoa: str, vai: str, ten: str, nhan: str, ly_do: str, vb: str) -> None:
            nut[khoa] = {"cot": 1, "ten": ten, "nhan": nhan, "ly_do": ly_do, "noi_dung": vb}
            if vai:
                noi[f"vai:{vai}", khoa] += 1
            for sh in vien_dan(" ".join(KHOI_YAML.findall(vb))):
                noi[khoa, them_vb(sh)] += 1

        for sh in so:
            them_vb(sh)
        for v in VAI:
            for vb in re.split(r"^(?=##\s)", (BO_NHO / f"{v}.md").read_text(encoding="utf-8"), flags=re.M):
                for ma, nhan, ly_do in xet_bai_hoc(vb, hom_nay):
                    them_bai(f"bh:{ma}", v, vb.splitlines()[0].lstrip("# "), nhan, ly_do, vb)
        for d in self.ds_de_xuat():
            them_bai(f"dx:{d['tep']}", d["vai"], d["tieu_de"], "CHƯA ĐẠT KIỂM TRA" if d["loi"] else "CHỜ BẠN DUYỆT", "; ".join(d["loi"]), d["noi_dung"])
        for ten, cot_he, cot_vb, dem in (("tra-cuu.csv", "he", "van_ban", "tri_so"), ("ra-soat-fp.csv", "nhom", "can_tra", "ra_soat")):
            for d in c.doc_csv(c.CORE / "registry" / ten):
                he = nut.setdefault(f"he:{d[cot_he]}", {"cot": 3, "ten": d[cot_he], "tri_so": 0, "ra_soat": 0})
                he[dem] += 1
                for sh in vien_dan(d[cot_vb]):
                    noi[them_vb(sh), f"he:{d[cot_he]}"] += 1
        return {"nut": [{"id": k, **n} for k, n in nut.items()], "noi": [[a, b, n] for (a, b), n in noi.items()]}

    def tai_lieu(self, _q) -> dict:
        return {"vai": [{"vai": v, "noi_dung": (c.CORE / "roles" / v / "ROLE.md").read_text(encoding="utf-8")} for v in VAI],
                "hien_phap": (c.CORE / "CONSTITUTION.md").read_text(encoding="utf-8")}

    # ---- bộ nhớ ----
    def _xet_de_xuat(self, f: Path) -> dict:
        vb = f.read_text(encoding="utf-8")
        khoi = KHOI_YAML.findall(vb)
        loi, d = [], {}
        try:
            d = (yaml.safe_load(khoi[0]) or {}) if len(khoi) == 1 else {}
        except yaml.YAMLError:
            loi.append("khối yaml sai cú pháp")
        if len(khoi) != 1:
            loi.append("phải có đúng 1 khối yaml")
        ma = str(d.get("id", ""))
        m = re.fullmatch(r"BH-(BRAIN|FP|QS|CHECK)-\d{3,}", ma)
        vai = m.group(1).lower() if m else ""
        if d and not m:
            loi.append("id phải dạng BH-QS-001")
        # Thử điền người duyệt rồi chạy đúng bộ kiểm tra bài học đang dùng cho bộ nhớ chính thức.
        dien, n = re.subn(r"^nguoi_duyet:.*$", f'nguoi_duyet: "Chủ OPC, {dt.date.today()}"', vb, flags=re.M)
        if n != 1:
            loi.append("thiếu dòng nguoi_duyet")
        elif not loi:
            loi += [f"{nhan}: {ly_do}" for _, nhan, ly_do in xet_bai_hoc(dien, dt.date.today()) if nhan != "DÙNG ĐƯỢC"]
        if vai and re.search(rf"^id:\s*{ma}\b", (BO_NHO / f"{vai}.md").read_text(encoding="utf-8"), re.M):
            loi.append("id này đã có trong bộ nhớ")
        loi += quet(f.name, vb.encode())
        td = re.search(r"^#+\s*(.+)$", vb, re.M)
        return {"tep": f.name, "id": ma, "vai": vai, "tieu_de": td.group(1) if td else f.stem,
                "noi_dung": vb, "loi": loi, "_dien": dien}

    def ds_de_xuat(self) -> list[dict]:
        return [self._xet_de_xuat(f) for f in sorted(DE_XUAT.glob("*.md"))]

    def de_xuat(self, _q) -> dict:
        ls = self.he_thong / "lich-su-bo-nho.csv"
        return {"cho": [{k: v for k, v in d.items() if k != "_dien"} for d in self.ds_de_xuat()],
                "lich_su": c.doc_csv(ls)[::-1] if ls.exists() else []}

    def _them_csv(self, ten: str, dong: dict) -> None:
        self.he_thong.mkdir(parents=True, exist_ok=True)
        f = self.he_thong / ten
        with KHOA_CSV:
            c.ghi_csv(f, (c.doc_csv(f) if f.exists() else []) + [dong], list(dong))

    def ghi_nhat_ky(self, viec: str, noi: str, ket_qua: str) -> None:
        self._them_csv("nhat-ky.csv", {"luc": f"{dt.datetime.now():%Y-%m-%d %H:%M}", "viec": viec, "noi": noi, "ket_qua": ket_qua})
        da = next((d for d in du_lieu.ds_du_an(self.goc) if d.name == noi), None)
        if da is None:
            return
        # Dự án giữ nhật ký riêng để chép một thư mục là đủ. Lần đầu lấy cả phần đã ghi ở nhật ký chung.
        with KHOA_CSV:
            try:
                f = da / "nhat-ky.csv"
                cu = self.nhat_ky_du_an(da)
                moi = {"luc": f"{dt.datetime.now():%Y-%m-%d %H:%M}", "viec": viec, "chi_tiet": ket_qua}
                c.ghi_csv(f, cu + [moi] if f.exists() else cu, list(moi))
            except OSError:  # tệp đang mở trong Excel: nhật ký chung vẫn có, không chặn việc đang làm
                pass

    def nhat_ky_du_an(self, da: Path) -> list[dict]:
        f = da / "nhat-ky.csv"
        if f.exists():
            return c.doc_csv(f)
        chung_ = self.he_thong / "nhat-ky.csv"
        return [{"luc": d["luc"], "viec": d["viec"], "chi_tiet": d["ket_qua"]} for d in (c.doc_csv(chung_) if chung_.exists() else []) if d["noi"] == da.name]

    def duyet_bo_nho(self, b: dict) -> dict:
        ds = []
        for ten in b.get("tep") or []:
            f = self.trong(DE_XUAT, ten)
            d = self._xet_de_xuat(f)
            if d["loi"]:
                raise LoiNhap(f"{ten} chưa đạt: {'; '.join(d['loi'])}")
            if d["noi_dung"] != (b.get("noi_dung") or {}).get(ten):
                raise LoiNhap(f"{ten} đã thay đổi sau khi mở trang. Tải lại rồi đọc lại trước khi duyệt.")
            ds.append((f, d))
        if len({d["id"] for _, d in ds}) != len(ds):
            raise LoiNhap("Có hai đề xuất trùng id.")
        if not ds:
            raise LoiNhap("Chưa chọn đề xuất nào.")
        dich = set()
        for f, d in ds:
            vai = BO_NHO / f"{d['vai']}.md"
            vb = vai.read_text(encoding="utf-8").replace(" Hiện chưa có bài học nào.", "").rstrip()
            vai.write_text(f"{vb}\n\n{d['_dien'].strip()}\n", encoding="utf-8")
            f.unlink()
            dich |= {vai, f}
        cm = self._commit(sorted(dich), f"Duyệt {len(ds)} bài học vào bộ nhớ: {', '.join(d['id'] for _, d in ds)}")
        for _, d in ds:
            self._them_csv("lich-su-bo-nho.csv", {"luc": f"{dt.datetime.now():%Y-%m-%d %H:%M}", "quyet_dinh": "Đã duyệt",
                           "id": d["id"], "tieu_de": d["tieu_de"], "dich": f"memory/roles/{d['vai']}.md", "ly_do": ""})
        return {"thong_bao": f"Đã duyệt {len(ds)} mục. {cm}"}

    def tu_choi_bo_nho(self, b: dict) -> dict:
        f = self.trong(DE_XUAT, b.get("tep", ""))
        ly_do = str(b.get("ly_do", "")).strip()
        if not ly_do:
            raise LoiNhap("Ghi lý do từ chối để lần sau không đề xuất lại.")
        d = self._xet_de_xuat(f)
        kho = self.he_thong / "tu-choi"
        kho.mkdir(parents=True, exist_ok=True)
        shutil.move(f, moi(kho, f.stem, ".md"))
        self._them_csv("lich-su-bo-nho.csv", {"luc": f"{dt.datetime.now():%Y-%m-%d %H:%M}", "quyet_dinh": "Từ chối",
                       "id": d["id"], "tieu_de": d["tieu_de"], "dich": "", "ly_do": ly_do})
        return {"thong_bao": "Đã từ chối và lưu lại lý do."}

    @staticmethod
    def _commit(tep: list[Path], loi_nhan: str) -> str:
        """Commit đúng các tệp bộ nhớ trên nhánh đang mở. Không bao giờ push."""
        def git(*a):
            return subprocess.run(["git", "-C", str(c.CORE.parent), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
        try:
            if git("rev-parse", "--is-inside-work-tree").returncode:
                return "Chưa commit: thư mục này không phải kho Git."
            theo_doi = [str(t) for t in tep if t.exists() or git("ls-files", "--error-unmatch", str(t)).returncode == 0]
            git("add", "-A", "--", *theo_doi)
            kq = git("commit", "-m", loi_nhan, "--", *theo_doi)
            if kq.returncode:
                return "Đã ghi vào bộ nhớ nhưng chưa commit được: " + (kq.stderr or kq.stdout).strip()[-300:]
            return f"Commit {git('rev-parse', '--short', 'HEAD').stdout.strip()} (chưa đẩy lên GitHub)."
        except FileNotFoundError:
            return "Chưa commit: máy không có Git."

    # ---- dự án và phiếu việc ----
    def _cong_cu(self, ten: str, *tham_so) -> tuple[int, str]:
        kq = subprocess.run([sys.executable, "-X", "utf8", str(TOOLS / ten), *map(str, tham_so)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=900)
        return kq.returncode, (kq.stdout + kq.stderr).strip()

    # ---- kho cố định, chia thư mục theo công ty hoặc theo người ----
    def _cho_luu(self, kho: Path, ngan: int | None, ten: list[str]) -> Path:
        if not du_lieu.la_kho_chung(kho):
            return kho
        return kho / (du_lieu.ten_thu_muc(ten[ngan]) if ngan is not None else "Chưa xếp")

    def _chep_vao(self, da: Path, kho: Path, ngan: int | None, ten: list[str], ma: str = "") -> str:
        """Chép một dự án vào kho, đối chiếu từng tệp rồi mới đặt vào chỗ. Bản nguồn giữ nguyên. Trả về câu báo nếu bỏ qua."""
        ma = ma or da.name
        cu = next((d for d in du_lieu.ds_du_an(kho) if d.name.lower() == ma.lower()), None)
        if cu and not du_lieu.con_trong(cu):
            return f"{ma} đang có dữ liệu ở {cu}, giữ bản đó"
        tam = kho / "_he-thong" / "dang-chep" / f"{ma}-{secrets.token_hex(4)}"
        try:
            shutil.copytree(da, tam, ignore=shutil.ignore_patterns("~$*"))
            dau = lambda g: {f.relative_to(g).as_posix(): kiem_cheo.dau_vet(f) for f in g.rglob("*") if f.is_file() and not any(p.startswith("~$") for p in f.relative_to(g).parts)}
            if dau(da) != dau(tam):
                raise LoiNhap(f"Chép {ma} chưa khớp bản nguồn, đã dừng. Bản nguồn vẫn nguyên, thử lại.")
            if cu:  # bản trống trùng mã: cất riêng, không xóa
                cat = kho / "_he-thong" / "ban-trong"
                cat.mkdir(parents=True, exist_ok=True)
                cu.rename(cat / f"{cu.name}-{secrets.token_hex(4)}")
            dich = self._cho_luu(kho, ngan, ten) / ma
            dich.parent.mkdir(parents=True, exist_ok=True)
            tam.rename(dich)
        except (OSError, shutil.Error) as loi:
            raise LoiNhap(f"Không chép được {ma}: tệp đang mở, ổ đầy hoặc không có quyền ghi. Đóng Excel, AutoCAD rồi thử lại. Bản nguồn vẫn nguyên. ({str(loi)[:150]})") from None
        finally:
            shutil.rmtree(tam, ignore_errors=True)
        du_lieu.ghi_luu_tru(dich, ngan=ngan, ten_ngan=ten[ngan] if ngan is not None else "")
        return ""

    def lap_rfi(self, b: dict) -> dict:
        da = self.du_an(b.get("du_an"))
        try:
            n = kiem_cheo.lap_rfi(da)
        except (OSError, KeyError, kiem_cheo.Loi):
            raise LoiNhap(f"Không ghi được {kiem_cheo.TEP_RFI}. Đóng tệp này trong Excel rồi bấm lại.") from None
        self.ghi_nhat_ky("Lập RFI", da.name, f"{n} RFI Draft")
        return {"thong_bao": f"Đã ghi {n} RFI Draft vào {kiem_cheo.TEP_RFI}."}

    def tao_kho(self, b: dict) -> dict:
        """Lập kho cố định và chép mọi dự án đang mở vào, theo công ty hoặc người chủ OPC chọn."""
        kho = Path(str(b.get("duong_dan", "")).strip().strip('"'))
        if not kho.is_absolute() or kho == Path(kho.anchor):
            raise LoiNhap("Nhập đường dẫn đầy đủ của một thư mục, ví dụ G:\\DAU-OPC-DU-AN.")
        kho = kho.resolve()
        if goi_anti.DANG:
            raise LoiNhap("Antigravity đang chạy, chờ xong rồi chuyển.")
        nay = self.goc.resolve()
        if du_lieu.la_kho_chung(nay):
            raise LoiNhap(f"Đang dùng kho chung ở {nay} rồi.")
        if kho.is_relative_to(nay) or nay.is_relative_to(kho) or kho.is_relative_to(c.CORE.parent.resolve()) or any((x / ".git").exists() for x in (kho, *kho.parents)):
            raise LoiNhap("Kho phải nằm ngoài thư mục cài đặt và ngoài thư mục dự án đang mở.")
        if kho.exists() and any(kho.iterdir()) and not du_lieu.la_kho_chung(kho):
            raise LoiNhap(f"{kho} đã có dữ liệu khác. Chọn thư mục mới.")
        ten, xep = self.ngan_tu(), b.get("xep") or {}
        ds = du_lieu.ds_du_an(nay)
        viec = [(d, self._so_ngan({"ngan": xep[d.name]}) if d.name in xep else du_lieu.luu_tru(d)["ngan"]) for d in ds]
        try:
            (kho / "_he-thong").mkdir(parents=True, exist_ok=True)
            can = sum(f.stat().st_size for f in nay.rglob("*") if f.is_file())
            if shutil.disk_usage(kho).free < can * 1.05:
                raise LoiNhap(f"Ổ đĩa không đủ chỗ: cần khoảng {can // 1048576 + 1} MB.")
            for f in sorted(self.he_thong.rglob("*")):  # tiêu chuẩn đã tải, cấu hình, nhật ký; tệp đã có trong kho thì giữ
                d = kho / "_he-thong" / f.relative_to(self.he_thong)
                if f.is_file() and not d.exists():
                    d.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, d)
            (kho / "_he-thong" / "kho-chung.json").write_text(json.dumps({"tao": dt.date.today().isoformat(), "tu": str(nay)}, ensure_ascii=False), encoding="utf-8")
        except OSError as loi:
            raise LoiNhap(f"Không ghi được vào {kho}: {loi.strerror or loi}. Chọn thư mục khác.") from None
        bo = [x for d, n in viec if (x := self._chep_vao(d, kho, n, ten))]
        khoi_phuc.ghi_nho(kho)
        self.dat_goc(kho)
        for t in ten:
            (kho / du_lieu.ten_thu_muc(t)).mkdir(exist_ok=True)
        self._ghi_ngan(self.ngan_tu())
        self._them_csv("nhat-ky.csv", {"luc": f"{dt.datetime.now():%Y-%m-%d %H:%M}", "viec": "Lập kho chung", "noi": str(kho), "ket_qua": f"{len(ds) - len(bo)} dự án"})
        return {"thong_bao": f"Đã chép {len(ds) - len(bo)} dự án vào {kho}, đối chiếu đủ tệp. Bản cũ vẫn nguyên." + (f" Bỏ qua: {'; '.join(bo)}." if bo else "")}

    def nhap_vao_kho(self, b: dict) -> dict:
        """Dự án tìm thấy ở nơi khác thì chép vào kho chung, không chuyển sang làm việc ở thư mục cũ."""
        if not du_lieu.la_kho_chung(self.goc):
            raise LoiNhap("Chưa lập kho chung.")
        nguon = khoi_phuc.tim_kho(str(b.get("duong_dan", "")))
        da = next((d for d in du_lieu.ds_du_an(nguon) if d.name == b.get("ma")), None) if nguon else None
        if da is None:
            raise LoiNhap("Không còn thấy dự án này ở thư mục đã tìm.")
        so = self._so_ngan(b) if b.get("ngan") not in ("", None) else du_lieu.luu_tru(da)["ngan"]
        if bo := self._chep_vao(da, self.goc, so, self.ngan_tu()):
            raise LoiNhap(bo + ".")
        self.ghi_nhat_ky("Chép vào kho", da.name, str(da))
        return {"thong_bao": f"Đã chép {da.name} vào {self.du_an(da.name)}. Bản cũ ở {da} vẫn nguyên."}

    def _ve_dung_cho(self, ten: list[str]) -> None:
        """Đổi công ty hoặc đổi tên thì thư mục dự án chuyển theo, chỉ trong kho chung."""
        for da in du_lieu.ds_du_an(self.goc):
            dich = self._cho_luu(self.goc, du_lieu.luu_tru(da)["ngan"], ten) / da.name
            if dich == da:
                continue
            if dich.exists():
                raise LoiNhap(f"{dich} đã có, không ghi đè.")
            cu = da.parent
            try:
                dich.parent.mkdir(exist_ok=True)
                da.rename(dich)
            except OSError:
                raise LoiNhap(f"Chưa chuyển được thư mục {da.name}: có tệp đang mở. Đóng Excel, AutoCAD rồi chọn lại.") from None
            if cu != self.goc and not any(cu.iterdir()):
                cu.rmdir()

    def tao_du_an(self, b: dict) -> dict:
        ten, so, chung_ = str(b.get("ma", "")).strip(), self._so_ngan(b), du_lieu.la_kho_chung(self.goc)
        if any(d.name.lower() == ten.lower() for d in du_lieu.ds_du_an(self.goc)):
            raise LoiNhap(f"Dự án {ten} đã tồn tại, không ghi đè.")
        ma, ra = self._cong_cu("tao_du_an.py", f"--goc={self._cho_luu(self.goc, so, self.ngan_tu()) if chung_ else self.goc}", "--", ten)
        if ma:
            raise LoiNhap(ra.removeprefix("LỖI: "))
        if so is not None:
            du_lieu.ghi_luu_tru(self.du_an(ten), ngan=so, ten_ngan=self.ngan_tu()[so])
        self.ghi_nhat_ky("Tạo dự án", b["ma"].strip(), "Xong")
        return {"thong_bao": f"Đã tạo dự án {b['ma'].strip()}.", "ma": b["ma"].strip()}

    # ---- tủ lưu trữ: tên ngăn là C2, chỉ nằm trong projects/_he-thong ----
    def ngan_tu(self) -> list[str]:
        """Tên đã lưu, không có thì lấy ngan-tu.txt đặt cạnh OPC.bat, không có nữa thì tên chung."""
        try:
            ds = json.loads((self.he_thong / "ngan-tu.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            f = c.CORE.parent / "ngan-tu.txt"
            ds = f.read_text(encoding="utf-8-sig").splitlines() if f.is_file() else self._ngan_trong_du_an()
        ds = [str(x).strip()[:40] for x in ds][:du_lieu.SO_NGAN] if isinstance(ds, list) else []
        return [ds[i] if i < len(ds) and ds[i] else f"Ngăn {i + 1}" for i in range(du_lieu.SO_NGAN)]

    def _ngan_trong_du_an(self) -> list[str]:
        ten = {x["ngan"]: x["ten_ngan"] for x in map(du_lieu.luu_tru, du_lieu.ds_du_an(self.goc)) if x["ngan"] is not None}
        return [ten.get(i, "") for i in range(du_lieu.SO_NGAN)]

    def _ghi_ngan(self, ds: list[str]) -> None:
        for da in du_lieu.ds_du_an(self.goc):
            x = du_lieu.luu_tru(da)
            if x["ngan"] is not None and x["ten_ngan"] != ds[x["ngan"]]:
                du_lieu.ghi_luu_tru(da, ten_ngan=ds[x["ngan"]])
        self.he_thong.mkdir(parents=True, exist_ok=True)
        (self.he_thong / "ngan-tu.json").write_text(json.dumps(ds, ensure_ascii=False), encoding="utf-8")
        if du_lieu.la_kho_chung(self.goc):
            self._ve_dung_cho(ds)

    @staticmethod
    def _so_ngan(b: dict) -> int | None:
        if b.get("ngan") in ("", None):
            return None
        if str(b["ngan"]) not in map(str, range(du_lieu.SO_NGAN)):
            raise LoiNhap("Không có ngăn tủ này.")
        return int(b["ngan"])

    def doi_ten_ngan(self, b: dict) -> dict:
        ds = [str(x).strip() for x in b.get("ten") or []]
        if len(ds) != du_lieu.SO_NGAN or not all(ds) or max(map(len, ds)) > 40:
            raise LoiNhap("Mỗi ngăn cần một tên, tối đa 40 ký tự.")
        if du_lieu.la_kho_chung(self.goc) and (goi_anti.DANG or len({du_lieu.ten_thu_muc(x).lower() for x in ds} | {"chưa xếp"}) != len(ds) + 1):
            raise LoiNhap("Tên các công ty phải khác nhau, và chờ Antigravity chạy xong rồi đổi.")
        self._ghi_ngan(ds)
        return {"thong_bao": "Đã đổi tên ngăn tủ."}

    def xep_ngan(self, b: dict) -> dict:
        da, so = self.du_an(b.get("du_an")), self._so_ngan(b)
        if du_lieu.la_kho_chung(self.goc) and goi_anti.DANG:
            raise LoiNhap("Antigravity đang chạy, chờ xong rồi đổi công ty.")
        du_lieu.ghi_luu_tru(da, ngan=so)
        self._ghi_ngan(self.ngan_tu())
        return {"thong_bao": f"Đã xếp {da.name} vào {self.ngan_tu()[so]}." if so is not None else f"{da.name} chưa xếp ngăn."}

    def hoan_thien(self, b: dict) -> dict:
        """Chủ OPC tự xếp dự án vào mục Đã hoàn thiện hoặc mở lại; chỉ ghi dấu, không chuyển tệp."""
        da = self.du_an(b.get("du_an"))
        if not b.get("xong"):
            du_lieu.ghi_luu_tru(da, ngay="")
            self.ghi_nhat_ky("Mở lại dự án", da.name, "Xong")
            return {"thong_bao": f"Đã đưa {da.name} về mục Dự án."}
        if goi_anti.trang_thai(da).get("trang_thai") == "dang_chay":
            raise LoiNhap("Antigravity đang kiểm dự án này, chờ xong rồi đánh dấu.")
        rfi = [r for r in du_lieu.thu_thap(da)["rfi"] if r.get("trang_thai") != "Đóng"]
        con = kiem_cheo.chua_xong(da) + ([f"Còn {len(rfi)} RFI chưa đóng."] if rfi else [])
        if con and not b.get("dong_y"):
            return {"con": con}
        du_lieu.ghi_luu_tru(da, ngay=dt.date.today().isoformat(), **({"ngan": self._so_ngan(b)} if "ngan" in b else {}))
        self._ghi_ngan(self.ngan_tu())
        self.ghi_nhat_ky("Hoàn thiện dự án", da.name, "Còn điểm chưa xong" if con else "Xong")
        return {"thong_bao": f"Đã chuyển {da.name} sang mục Đã hoàn thiện."}

    def giao_viec(self, b: dict) -> dict:
        da = self.du_an(b.get("du_an"))
        td = str(b.get("tieu_de", "")).strip()
        if not td or b.get("owner") not in VAI or b.get("cap") not in CAP:
            raise LoiNhap("Cần có tên việc, 1 Owner và cấp thẩm quyền.")
        if quet("phieu.txt", json.dumps(b, ensure_ascii=False).encode()):
            raise LoiNhap("Nội dung có số tiền hoặc đơn giá (C3). Bỏ ra trước khi giao việc.")
        with KHOA:
            ma = du_lieu.tao_phieu(da, td, b["owner"], b["cap"], str(b.get("muc_tieu", "")).strip(),
                                   "cho_duyet" if b["cap"] in ("L2", "L3") else "moi",
                                   dt.date.fromisoformat(b["han"]) if b.get("han") else None, b.get("he"))
        self.ghi_nhat_ky("Giao việc", da.name, f"{ma} cho {b['owner']}")
        return {"thong_bao": f"Đã tạo {ma}.", "id": ma}

    def mo_ho_so(self, b: dict) -> dict:
        da = self.du_an(b.get("du_an"))
        try:
            with KHOA:
                m1, m2 = kiem_cheo.mo_ho_so(da, str(b.get("he", "")))
        except kiem_cheo.Loi as e:
            raise LoiNhap(str(e)) from None
        self.ghi_nhat_ky("Mở hồ sơ 2 phần", da.name, f"{m1}, {m2}")
        return {"thong_bao": f"Đã tạo {m1} (phần 1) và {m2} (phần 2, đang khóa)."}

    @staticmethod
    def _tep_nhap(da: Path, vong: str) -> Path:
        v = next((v for v in kiem_cheo.cac_vong(da) if v.name == vong), None)
        if v is None:
            raise LoiNhap("Không có vòng kiểm này.")
        return v / "nhap-chon.json"

    def doc_nhap(self, da: Path, vong: str) -> list[dict]:
        try:
            ds = json.loads(self._tep_nhap(da, vong).read_text(encoding="utf-8")) if vong else []
            return ds if isinstance(ds, list) else []
        except (OSError, ValueError):
            return []

    def luu_nhap(self, b: dict) -> dict:
        """Lựa chọn chưa bấm lưu cũng nằm trong thư mục dự án, không nằm trong trình duyệt."""
        f = self._tep_nhap(self.du_an(b.get("du_an")), str(b.get("vong", "")))
        nd = json.dumps([{k: str(x.get(k, ""))[:500] for k in ("ma", "quyet", "ly_do")} for x in (b.get("chon") or [])[:1000]], ensure_ascii=False)
        if quet("nhap.txt", nd.encode()):
            raise LoiNhap("Lý do có đơn giá hoặc số tiền, không lưu được. Chỉ ghi lý do, không ghi giá.")
        f.write_text(nd, encoding="utf-8")
        return {"thong_bao": "Đã lưu nháp."}

    def chon_y(self, b: dict) -> dict:
        da = self.du_an(b.get("du_an"))
        try:
            tin = kiem_cheo.chon_y(da, str(b.get("vong", "")), b.get("chon") or [])
        except kiem_cheo.Loi as e:
            raise LoiNhap(str(e)) from None
        xong = {x.get("ma") for x in b.get("chon") or []}
        self._tep_nhap(da, str(b.get("vong", ""))).write_text(json.dumps([x for x in self.doc_nhap(da, str(b.get("vong", ""))) if x.get("ma") not in xong], ensure_ascii=False), encoding="utf-8")
        self.ghi_nhat_ky("Chọn Sửa, Không sửa", da.name, ", ".join(f"{x.get('ma')}: {x.get('quyet') or 'bỏ chọn'}" for x in b.get("chon") or []))
        return {"thong_bao": tin}

    def cap_nhat_viec(self, b: dict) -> dict:
        da = self.du_an(b.get("du_an"))
        f = self.trong(da, b.get("tep", ""))
        if f.suffix != ".yaml":
            raise LoiNhap("Đây không phải phiếu việc.")
        d = yaml.safe_load(f.read_text(encoding="utf-8"))
        if b.get("quyet_dinh") != "tu_choi" and (khoa := kiem_cheo.bi_khoa(da, d)):
            raise LoiNhap(khoa)
        if b.get("quyet_dinh"):
            if d.get("kiem_cheo") and d.get("cac_y") and d.get("cap_tham_quyen") == "L2" and b["quyet_dinh"] != "thu_hoi":
                raise LoiNhap("Phiếu này duyệt theo từng ý: vào trang dự án, bảng Ý cần xử lý, chọn Sửa hoặc Không sửa.")
            if b["quyet_dinh"] not in ("duyet", "sua_lai", "tu_choi", "thu_hoi"):
                raise LoiNhap("Quyết định không hợp lệ.")
            if b["quyet_dinh"] == "thu_hoi" and not (d.get("phe_duyet") or {}).get("nguoi"):
                raise LoiNhap("Chỉ thu hồi được việc do Trưởng phòng duyệt thay.")
            # Bước 1 Trưởng phòng kiểm đạt, bước 2 chủ OPC mới duyệt. Từ chối và trả lại thì lúc nào cũng được.
            if b["quyet_dinh"] == "duyet" and (thieu := kiem_cheo.cho_kiem(da, d)):
                raise LoiNhap(thieu)
            d["phe_duyet"] = {"quyet_dinh": b["quyet_dinh"], "ngay": dt.date.today(), "ghi_chu": str(b.get("ghi_chu", ""))}
            # Duyệt chỉ mở khóa cho việc này; từ chối thì đóng phiếu.
            # Phiếu hai phần được duyệt trên bản đã làm xong nên duyệt là đóng.
            d["trang_thai"] = {"duyet": "xong" if d.get("phan") else "dang_lam", "sua_lai": "moi", "tu_choi": "xong", "thu_hoi": "cho_duyet"}[b["quyet_dinh"]]
        elif b.get("trang_thai") in TRANG_THAI:
            pd = (d.get("phe_duyet") or {}).get("quyet_dinh")
            if d.get("cap_tham_quyen") in ("L2", "L3") and b["trang_thai"] in (("xong",) if d.get("phan") else ("dang_lam", "xong")) and pd != "duyet":
                raise LoiNhap("Việc L2/L3 phải được duyệt trước.")
            # Người làm không tự xác nhận mình đã sửa đúng.
            if b["trang_thai"] == "xong" and d.get("kiem_cheo") and (vuong := kiem_cheo.con_vuong(da, d["kiem_cheo"], d["cap_tham_quyen"], d.get("cac_y"))):
                raise LoiNhap(vuong)
            d["trang_thai"] = b["trang_thai"]
        else:
            raise LoiNhap("Trạng thái không hợp lệ.")
        du_lieu.ghi_phieu(f, d)
        self.ghi_nhat_ky("Cập nhật việc", da.name, f"{d.get('id')}: {b.get('quyet_dinh') or b.get('trang_thai')}")
        return {"thong_bao": f"Đã cập nhật {d.get('id')}."}

    @staticmethod
    def _ten_tep(q: dict) -> str:
        ten = Path(q.get("ten", "").replace("\\", "/")).name
        if not ten or ten.startswith(".") or re.search(r'[<>:"|?*\x00-\x1f]', ten):
            raise LoiNhap("Tên tệp không hợp lệ.")
        return ten

    @staticmethod
    def _ghi_luong(luong, dai: int, dich: Path) -> None:
        """Ghi qua tệp tạm để mất kết nối không để lại tệp dở mang tên thật."""
        tam = dich.with_name(dich.name + ".dang-tai")
        try:
            with open(tam, "wb") as t:
                while dai > 0:
                    khoi = luong.read(min(dai, 1 << 20))
                    if not khoi:
                        raise LoiNhap("Tải lên bị ngắt giữa chừng. Hãy thử lại.")
                    t.write(khoi)
                    dai -= len(khoi)
            tam.rename(dich)
        finally:
            tam.unlink(missing_ok=True)

    def tai_len(self, q: dict, luong, dai: int) -> dict:
        """Bản gốc vào 00_goc; DXF và BOQ có thêm một bản copy để làm việc. Không ghi đè tệp đã có."""
        da = self.du_an(q.get("ma"))
        ten = self._ten_tep(q)
        goc = da / "00_goc" / ten
        phu = DUOI_BAN_VE_BOQ.get(goc.suffix.lower())
        for f in filter(None, (goc, da / phu / ten if phu else None)):
            if f.exists():
                raise LoiNhap(f"{f.relative_to(da).as_posix()} đã có. Đổi tên tệp (thêm phiên bản) rồi tải lại.")
        self._ghi_luong(luong, dai, goc)
        if phu:
            shutil.copy2(goc, da / phu / ten)
        self.ghi_nhat_ky("Tải tệp", da.name, ten)
        return {"thong_bao": f"Đã lưu {ten} vào 00_goc" + (f" và bản làm việc ở {phu}." if phu else ".")}

    # ---- chạy công cụ ----
    def goi_tu_dong(self, da: Path, tu_sua: bool = False) -> str:
        """Chạy nền vì Antigravity có thể mất nhiều phút; trang dự án tự cập nhật khi xong."""
        try:
            v = goi_anti.san_sang(da, tu_sua)
        except kiem_cheo.Loi as e:
            raise LoiNhap(str(e)) from None
        # Sửa bằng lệnh đã có sẵn thì chạy trên máy, không cần Antigravity.
        if not goi_anti.tim_agy() and (not tu_sua or len(kiem_cheo.thieu_lenh(da)) == len(kiem_cheo.y_sua_duoc(da))):
            raise LoiNhap("Máy chưa có Antigravity CLI. Bấm đúp cai-antigravity.bat rồi thử lại.")
        if v.resolve() in goi_anti.DANG:
            raise LoiNhap(f"{v.name} đang được Antigravity kiểm.")

        def nen():
            try:
                d = goi_anti.chay(da, KHOA, tu_sua)
                self.ghi_nhat_ky("Antigravity tự động", da.name, f"{v.name}: {d.get('trang_thai')}")
            except Exception as e:  # lỗi đã nằm trong tu-dong.json
                self.ghi_nhat_ky("Antigravity tự động", da.name, f"{v.name}: lỗi {type(e).__name__}")
        threading.Thread(target=nen, daemon=True).start()
        return f"Đã giao {v.name} cho Antigravity. Kết quả tự về trang này, bạn làm việc khác được. Đừng đóng cửa sổ đen."

    def chay(self, b: dict) -> dict:
        da, viec = self.du_an(b.get("du_an")), b.get("viec")
        dc, ra = da / "02_doi_chieu", None

        def tep(khoa: str) -> Path:
            if not b.get(khoa):
                raise LoiNhap("Chưa chọn đủ tệp.")
            return self.trong(da, b[khoa])

        def nhieu(khoa: str) -> list[Path]:
            if not b.get(khoa):
                raise LoiNhap("Chưa chọn đủ tệp.")
            return [self.trong(da, x) for x in b[khoa]]

        if viec == "xem_dxf":
            lenh = ["dem_dxf.py", tep("dxf")]
        elif viec == "dem_dxf":
            ax = dc / "anh-xa.csv"
            if not ax.exists():
                c.ghi_csv(ax, [], ["loai", "ten", "ma", "quy_cach", "he_so"])
                raise LoiNhap("Đã tạo 02_doi_chieu/anh-xa.csv trống. Mở bằng Excel, điền tên block/layer và mã BOQ, lưu lại rồi chạy lại.")
            kv = str(b.get("khu_vuc", "")).strip()
            if not kv:
                raise LoiNhap("Nhập tên khu vực/tầng, viết đúng như trong BOQ.")
            f = tep("dxf")
            ra = moi(dc, f"kl-{f.stem}", ".csv")
            lenh = ["dem_dxf.py", f, "--anh-xa", ax, f"--khu-vuc={kv}", "--xuat", ra]
            if str(b.get("khung", "")).strip():
                lenh.append(f"--khung={b['khung'].strip()}")
        elif viec == "doi_chieu":
            ra = moi(dc, "ket-qua", ".csv")
            lenh = ["doi_chieu.py", *nhieu("ban_ve"), tep("boq"), "--xuat", ra]
        elif viec == "phat_sinh":
            ra = moi(dc, "vo", ".csv")
            lenh = ["so_phien_ban.py", "--cu", *nhieu("cu"), "--moi", *nhieu("moi"), "--xuat", ra]
        elif viec == "ra_soat":
            ra = moi(dc, "ton-tai", ".csv")
            lenh = ["ra_soat_fp.py", tep("xlsx"), "--xuat", ra]
        elif viec == "kiem_excel":
            lenh = ["kiem_tra_excel.py", tep("xlsx")]
        elif viec == "sao_luu":
            lenh = ["sao_luu.py", da.name, tep("tep"), "--den", da / "_BAK"]
        elif viec == "kiem_cheo_gui":
            if b.get("dong_y") != "co":
                raise LoiNhap("Cần đánh dấu đồng ý đưa hồ sơ sang Antigravity.")
            if b.get("toan_bo") != "co" and not b.get("phieu") and (v := kiem_cheo.da_kiem_roi(da, nhieu("ho_so"))):
                raise LoiNhap(f"Hồ sơ này không đổi so với {v}, kết quả đã lưu trong dự án nên không gửi lại để khỏi tốn lượt. Xem 05_kiem_cheo/{kiem_cheo.TEP_KQ}. Vẫn muốn kiểm lại thì tích Kiểm lại toàn bộ hồ sơ.")
            if any(k in b for k in kiem_cheo.MUC_DE_BAI):
                try:
                    kiem_cheo.ghi_de_bai(da, b)
                except kiem_cheo.Loi as e:
                    raise LoiNhap(str(e)) from None
            lenh = ["kiem_cheo.py", "gui", da, f"--ghi-chu={b.get('ghi_chu', '')}", "--dong-y", "--tep", *(t.relative_to(da.resolve()).as_posix() for t in nhieu("ho_so")), "--phieu", *map(str, b.get("phieu", [])),
                    *(["--uy-quyen"] if b.get("uy_quyen") == "co" and b.get("tu_dong") == "co" else []), *(["--xem-du-an"] if b.get("xem_du_an") == "co" else []), *(["--toan-bo"] if b.get("toan_bo") == "co" else [])]
        elif viec == "kiem_cheo_tu_dong":
            return {"ma_thoat": 0, "van_ban": self.goi_tu_dong(da), "tep": "", "bang": []}
        elif viec == "kiem_cheo_tu_sua":
            if b.get("dong_y") != "co" and goi_anti.tim_agy() and kiem_cheo.thieu_lenh(da):
                raise LoiNhap("Cần đánh dấu đồng ý đưa bản đã sửa sang Antigravity.")
            return {"ma_thoat": 0, "van_ban": self.goi_tu_dong(da, True), "tep": "", "bang": []}
        elif viec == "kiem_cheo_nhan":
            if goi_anti.trang_thai(da).get("trang_thai") == "dang_chay":
                raise LoiNhap("Antigravity đang kiểm, kết quả sẽ tự về.")
            vong = kiem_cheo.cac_vong(da)
            ra = vong[-1] / "can-sua.csv" if vong and not (vong[-1] / "can-sua.csv").exists() else None
            lenh = ["kiem_cheo.py", "nhan", da]
        elif viec == "bao_cao_ppt":
            ra = moi(da / "04_draft", f"bao-cao-{da.name}", ".pptx")
            lenh = ["xuat_ppt.py", da, "--xuat", ra]
        elif viec == "bao_cao_cuoi":
            ra = moi(da / "04_draft", f"bao-cao-cuoi-{da.name}", ".pptx")
            lenh = ["xuat_ppt.py", da, "--cuoi", "--xuat", ra]
        elif viec == "bao_cao_md":
            lenh = ["bao_cao.py", da]
        else:
            raise LoiNhap("Không có công cụ này.")
        ma, vb = self._cong_cu(*lenh)
        if viec == "kiem_cheo_gui" and ma == 0 and b.get("tu_dong") == "co":
            vb = self.goi_tu_dong(da)
        co = ra is not None and ra.exists()
        self.ghi_nhat_ky(viec, da.name, ra.name if co else ("Xong" if ma == 0 else "Có điểm cần xem"))
        bang = c.doc_csv(ra)[:1000] if co and ra.suffix == ".csv" else []
        return {"ma_thoat": ma, "van_ban": vb, "tep": ra.relative_to(da).as_posix() if co else "", "bang": bang}

    def tep_tai_ve(self, q: dict) -> Path:
        if q.get("kho") == "tieu_chuan":
            return self.trong(self.kho_tc, q.get("tep", ""))
        if q.get("kho") == "thu_vien":
            return self.trong(Path(self.cau_hinh()["thu_vien"]), q.get("tep", ""))
        return self.trong(self.du_an(q.get("ma")), q.get("tep", ""))


GET = ("tong_quan", "chi_tiet", "kho_du_an", "tim_du_an", "tieu_chuan", "tra_cuu", "bo_nho", "bo_nao", "tai_lieu", "de_xuat")
POST = ("luu_cau_hinh", "duyet_bo_nho", "tu_choi_bo_nho", "tao_du_an", "giao_viec", "mo_ho_so", "cap_nhat_viec", "chon_y", "luu_nhap", "doi_kho", "hoan_thien", "xep_ngan", "doi_ten_ngan", "tao_kho", "nhap_vao_kho", "lap_rfi", "cuu_tu_rac", "chay")
KHOA_GHI = {"luu_cau_hinh", "duyet_bo_nho", "tu_choi_bo_nho", "tao_du_an", "cap_nhat_viec", "chon_y", "luu_nhap", "doi_kho", "hoan_thien", "xep_ngan", "doi_ten_ngan", "tao_kho", "nhap_vao_kho", "lap_rfi", "cuu_tu_rac"}


class MayChu(ThreadingHTTPServer):
    """Windows cho hai chương trình dùng chung một cổng khi bật SO_REUSEADDR, trình duyệt sẽ vào nhầm bản cũ. Phải giữ cổng riêng."""
    allow_reuse_address = os.name != "nt"

    def server_bind(self) -> None:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def tao_may_chu(goc: Path, cong: int) -> ThreadingHTTPServer:
    tt, the = TrungTam(goc.resolve()), secrets.token_urlsafe(24)

    class XuLy(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def tra(self, ma: int, du_lieu_: bytes, loai: str, **them) -> None:
            self.send_response(ma)
            for k, v in {"Content-Type": loai, "Content-Length": len(du_lieu_), "Cache-Control": "no-store",
                         "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY",
                         "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:",
                         }.items() | them.items():
                self.send_header(k.replace("_", "-"), str(v))
            self.end_headers()
            self.wfile.write(du_lieu_)

        def tra_json(self, ma: int, d) -> None:
            self.tra(ma, json.dumps(d, ensure_ascii=False, default=str).encode(), "application/json; charset=utf-8")

        def hop_le(self) -> bool:
            # Chặn trang web lạ trỏ tên miền về 127.0.0.1 để gọi vào đây.
            ten = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if ten in ("127.0.0.1", "localhost"):
                return True
            self.tra_json(403, {"loi": "Chỉ mở được từ chính máy này."})
            return False

        def lam(self, ham) -> None:
            try:
                self.tra_json(200, ham())
            except (LoiNhap, ValueError) as loi:
                self.tra_json(400, {"loi": str(loi)})
            except PermissionError as loi:
                self.tra_json(400, {"loi": f"Không ghi/đọc được {loi.filename}. Nếu đang mở bằng Excel thì đóng lại."})
            except Exception as loi:  # giữ máy chủ sống, vẫn hiện lỗi thật cho người dùng
                self.tra_json(500, {"loi": f"{type(loi).__name__}: {loi}"})

        def do_GET(self):
            if not self.hop_le():
                return
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            ten = u.path.removeprefix("/api/")
            if u.path.startswith("/api/") and ten in GET:
                return self.lam(lambda: getattr(tt, ten)(q))
            if u.path == "/tep":
                try:
                    f = tt.tep_tai_ve(q)
                except LoiNhap as loi:
                    return self.tra_json(404, {"loi": str(loi)})
                loai = "application/pdf" if f.suffix.lower() == ".pdf" else "application/octet-stream"
                kieu = "inline" if loai == "application/pdf" else "attachment"
                return self.tra(200, f.read_bytes(), loai, Content_Disposition=f"{kieu}; filename*=UTF-8''{quote(f.name)}")
            f = WEB / {"/": "index.html"}.get(u.path, unquote(u.path).lstrip("/"))
            if f.resolve().parent != WEB or not f.is_file():
                return self.tra_json(404, {"loi": "Không có trang này."})
            nd = f.read_bytes()
            if f.name == "index.html":
                nd = nd.replace(b"__THE__", the.encode())
            self.tra(200, nd, KIEU_TEP.get(f.suffix, "text/plain") + "; charset=utf-8")

        def do_POST(self):
            if not self.hop_le():
                return
            if not secrets.compare_digest(self.headers.get("X-OPC-The", ""), the):
                self.close_connection = True
                return self.tra_json(403, {"loi": "Phiên đã cũ. Tải lại trang (F5)."})
            dai = int(self.headers.get("Content-Length") or 0)
            u = urlparse(self.path)
            ten = u.path.removeprefix("/api/")
            if dai > TOI_DA:
                self.close_connection = True
                return self.tra_json(413, {"loi": "Tệp lớn hơn 300 MB. Chép thẳng vào thư mục dự án."})
            if ten in ("tai_len", "tai_tieu_chuan"):
                self.close_connection = True
                return self.lam(lambda: getattr(tt, ten)({k: v[0] for k, v in parse_qs(u.query).items()}, self.rfile, dai))
            than = self.rfile.read(dai)
            if ten not in POST:
                return self.tra_json(404, {"loi": "Không có chức năng này."})

            def chay():
                b = json.loads(than or b"{}")
                if ten in KHOA_GHI:
                    with KHOA:
                        return getattr(tt, ten)(b)
                return getattr(tt, ten)(b)
            self.lam(chay)

    return MayChu(("127.0.0.1", cong), XuLy)


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--goc", type=Path, help="thư mục dự án; bỏ trống thì tự tìm")
    p.add_argument("--cong", type=int, default=8765)
    p.add_argument("--khong-mo", action="store_true", help="không tự mở trình duyệt")
    a = p.parse_args()
    bao = [khoi_phuc.bo_nho()]
    if a.goc is None:
        a.goc, tin = khoi_phuc.thu_muc_du_an()
        bao.append(tin)
    for cong in range(a.cong, a.cong + 10):
        try:
            mc = tao_may_chu(a.goc, cong)
            break
        except OSError:
            continue
    else:
        raise SystemExit("LỖI: không mở được cổng nào. Đóng các cửa sổ OPC cũ rồi thử lại.")
    dia_chi = f"http://127.0.0.1:{cong}/"
    ban = re.search(r"Bản \d[\d.\-]*", (WEB / "app.js").read_text(encoding="utf-8"))
    if cong != a.cong:
        print(f"CHÚ Ý: có cửa sổ DAU-OPC khác đang mở. Đóng cửa sổ và tab trình duyệt cũ, chỉ dùng {dia_chi}\n")
    print(*filter(None, bao), sep="\n")
    print(f"{ban.group() if ban else ''}\nDAU-OPC đang chạy tại {dia_chi}\nThư mục dự án: {a.goc.resolve()}\nGiữ cửa sổ này mở khi làm việc. Đóng cửa sổ là tắt.", flush=True)
    if not a.khong_mo:
        webbrowser.open(dia_chi)
    try:
        mc.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
