"""Đọc dữ liệu một dự án (phiếu việc, RFI, kết quả kiểm tra) cho báo cáo và giao diện web."""
from __future__ import annotations

import datetime as dt
from collections import Counter
from pathlib import Path

import yaml

import chung as c
from bao_cao import doc_rfi, kiem_phieu

THU_MUC_AN = {"_BAK", "00_goc"}


def ds_du_an(goc: Path) -> list[Path]:
    return sorted(d for d in goc.glob("*") if (d / "04_draft").is_dir())


def tim(da: Path, mau: str) -> list[Path]:
    return [f for f in sorted(da.rglob(mau))
            if not THU_MUC_AN & set(f.relative_to(da).parts) and not f.name.startswith("~$")]


def doc_phieu(da: Path) -> tuple[list[dict], list[str]]:
    """Trả về danh sách phiếu và danh sách tệp không đọc được."""
    ds, hong = [], []
    for f in tim(da, "*.yaml"):
        try:
            d = yaml.safe_load(f.read_text(encoding="utf-8"))
        except (yaml.YAMLError, UnicodeDecodeError):
            hong.append(f.name)
            continue
        if isinstance(d, dict) and "owner" in d:
            ds.append(d | {"_tep": f.relative_to(da).as_posix(), "_can_chu_y": kiem_phieu(d, dt.date.today())})
    return ds, hong


def ket_qua_kiem_tra(da: Path) -> list[dict]:
    ds = []
    for f in tim(da, "*.csv"):
        dong = c.doc_csv(f)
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
    return {"ma": da.name, "phieu": phieu, "rfi": rfi, "ket_qua": ket_qua_kiem_tra(da), "tep_hong": hong}
