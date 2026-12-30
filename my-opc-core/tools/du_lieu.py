"""Đọc dữ liệu một dự án (phiếu việc, RFI, kết quả kiểm tra) cho báo cáo và giao diện web."""
from __future__ import annotations

import datetime as dt
import json
import re
from collections import Counter
from pathlib import Path

import yaml

import chung as c
from bao_cao import doc_rfi, kiem_phieu

# ho-so: bản copy gửi kiểm tra chéo, đọc vào sẽ bị tính hai lần.
THU_MUC_AN = {"_BAK", "00_goc", "ho-so"}


DAU_HIEU = {"01_lam_viec", "04_draft", "05_kiem_cheo"}  # có một trong ba thư mục này là dự án, thiếu thư mục con vẫn mở được


def la_du_an(d: Path) -> bool:
    return any((d / t).is_dir() for t in DAU_HIEU)


def la_kho_chung(goc: Path) -> bool:
    """Kho cố định ngoài các bản cài, mỗi công ty hoặc mỗi người một thư mục, dự án nằm trong đó."""
    return (goc / "_he-thong" / "kho-chung.json").is_file()


def ds_du_an(goc: Path) -> list[Path]:
    ds = [d for d in goc.glob("*") if la_du_an(d)]
    if la_kho_chung(goc):
        ds += [d for n in goc.glob("*") if not n.name.startswith("_") and n not in ds for d in n.glob("*") if la_du_an(d)]
    return sorted(ds, key=lambda d: (d.name, str(d)))


def ten_thu_muc(ten: str) -> str:
    """Tên công ty hoặc tên người thành tên thư mục hợp lệ trên Windows."""
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "-", ten).strip(" .-_") or "Chưa xếp"


MAU_SAN = {"checklist-boq-pccc.xlsx", "ra-soat-ky-thuat-pccc.xlsx", "TASK-0001.yaml"}


def con_trong(da: Path) -> bool:
    """Dự án vừa tạo, chưa có hồ sơ, vòng kiểm hay phiếu việc nào."""
    if any(f.name not in MAU_SAN for f in (da / "01_lam_viec").rglob("*") if f.is_file()) or thu_thap(da)["rfi"]:
        return False
    return not any(f.is_file() for t in ("00_goc", "02_doi_chieu", "03_rfi", "04_draft", "05_kiem_cheo") for f in (da / t).rglob("*")) and not any(p.get("tieu_de") for p in doc_phieu(da)[0])


SO_NGAN = 3


def luu_tru(da: Path) -> dict:
    """ngay: ngày chủ OPC đánh dấu hoàn thiện, rỗng là còn dở dang. ngan: ngăn tủ 0-2, None là chưa xếp."""
    try:
        d = json.loads((da / "hoan-thien.json").read_text(encoding="utf-8"))
        return {"ngay": str(d.get("ngay") or ""), "ngan": d.get("ngan") if d.get("ngan") in range(SO_NGAN) else None, "ten_ngan": str(d.get("ten_ngan") or "")}
    except (OSError, ValueError, AttributeError):
        return {"ngay": "", "ngan": None, "ten_ngan": ""}


def ghi_luu_tru(da: Path, **doi) -> None:
    (da / "hoan-thien.json").write_text(json.dumps(luu_tru(da) | doi, ensure_ascii=False), encoding="utf-8")


def tim(da: Path, mau: str) -> list[Path]:
    return [f for f in sorted(da.rglob(mau))
            if not THU_MUC_AN & set(f.relative_to(da).parts) and not f.name.startswith("~$")]


def doc_phieu(da: Path) -> tuple[list[dict], list[str]]:
    """Trả về danh sách phiếu và danh sách tệp không đọc được."""
    ds, hong = [], []
    for f in tim(da, "*.yaml"):
        try:
            d = yaml.safe_load(f.read_text(encoding="utf-8"))
        except (yaml.YAMLError, UnicodeDecodeError, OSError):
            hong.append(f.name)
            continue
        if isinstance(d, dict) and "owner" in d:
            ds.append(d | {"_tep": f.relative_to(da).as_posix(), "_can_chu_y": kiem_phieu(d, dt.date.today())})
    return ds, hong


def ghi_phieu(f: Path, d: dict, che_do: str = "w") -> None:
    with open(f, che_do, encoding="utf-8") as t:
        yaml.safe_dump(d, t, allow_unicode=True, sort_keys=False)


def tao_phieu(da: Path, tieu_de: str, owner: str, cap: str, muc_tieu: str = "", trang_thai: str = "moi",
              han: dt.date | None = None, he: list[str] | None = None, **them) -> str:
    so = [int(m.group(1)) for d in doc_phieu(da)[0] if (m := re.search(r"(\d+)$", str(d.get("id"))))]
    ma = f"TASK-{max(so, default=0) + 1:04}"
    ghi_phieu(da / "01_lam_viec" / f"{ma}.yaml", {
        "id": ma, "tieu_de": tieu_de, "du_an": da.name, "owner": owner, "phoi_hop": [], "cap_tham_quyen": cap,
        "muc_bao_mat": "C2", "trang_thai": trang_thai, "ngay_tao": dt.date.today(), "han": han, "muc_tieu": muc_tieu,
        "pham_vi": {"he": he or []}, "dau_ra": [], "sao_luu": {"can_ghi_file_chinh": False, "ban_bak": ""},
        "phe_duyet": {"quyet_dinh": "", "ngay": "", "ghi_chu": ""}, **them}, "x")
    return ma


def sua_phieu(da: Path, ma: str, **doi) -> None:
    for d in doc_phieu(da)[0]:
        if d.get("id") == ma:
            ghi_phieu(da / d["_tep"], {k: v for k, v in d.items() if not k.startswith("_")} | doi)


def ket_qua_kiem_tra(da: Path) -> list[dict]:
    ds = []
    for f in tim(da, "*.csv"):
        try:
            dong = c.doc_csv(f)
        except (UnicodeDecodeError, OSError):  # Excel lưu sai bảng mã hoặc đang khóa tệp: bỏ qua, không làm hỏng cả trang
            continue
        khoa = next((k for k in ("ket_qua", "kiem_phieu", "loai", "thay_doi") if dong and k in dong[0]), None)
        if khoa is None or (khoa == "loai" and "o" not in dong[0]):
            continue
        ds.append({"tep": f.relative_to(da).as_posix(), "luc": dt.datetime.fromtimestamp(f.stat().st_mtime),
                   "dem": Counter(d[khoa] for d in dong).most_common()})
    return sorted(ds, key=lambda x: x["luc"], reverse=True)


def thu_thap(da: Path) -> dict:
    phieu, hong = doc_phieu(da)
    rfi = []
    for f in tim(da, "*.xlsx"):
        try:
            rfi += doc_rfi(f)
        except Exception:  # tệp hỏng hoặc đang mở dở: báo tên, không làm hỏng cả trang
            hong.append(f.name)
    return {"ma": da.name, "phieu": phieu, "rfi": rfi, "ket_qua": ket_qua_kiem_tra(da), "tep_hong": hong, "hoan_thien": luu_tru(da)["ngay"], "ngan": luu_tru(da)["ngan"]}
