"""Nối lại bộ nhớ và dự án khi bản mới được giải nén sang thư mục khác.

ZIP phát hành không có memory/ mà có memory-goc/, để chép đè không bao giờ mất bài học đã duyệt.
Thiếu memory/ thì chép từ bản DAU-OPC nằm gần đó có nhiều bài đã duyệt nhất, không có thì dùng memory-goc/.
Chỉ chép, không xóa và không sửa bản cũ.
"""
from __future__ import annotations

import json
import os
import shutil
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import chung as c
import du_lieu


def ban_khac(core: Path) -> list[Path]:
    """Các thư mục my-opc-core khác trong hai cấp thư mục chứa bản này. Không quét cả ổ đĩa."""
    goc = core.parent.parent
    thay = {f.resolve() for g in dict.fromkeys((goc, goc.parent)) for mau in ("my-opc-core", "*/my-opc-core", "*/*/my-opc-core") for f in g.glob(mau) if f.is_dir()}
    return sorted(thay - {core.resolve()})


def so_bai(bo_nho: Path) -> int:
    return sum(f.read_text(encoding="utf-8", errors="replace").count("\nid: BH-") for f in (bo_nho / "roles").glob("*.md"))


def bo_nho(core: Path = c.CORE) -> str:
    """Trả về câu báo cho người dùng, rỗng nếu không phải làm gì."""
    dich = core / "memory"
    if (dich / "roles" / "brain.md").is_file():
        return ""
    cu = max((k / "memory" for k in ban_khac(core)), key=so_bai, default=None)
    n = so_bai(cu) if cu else 0
    nguon = cu if n else core / "memory-goc"
    if not nguon.is_dir():
        raise SystemExit("LỖI: thiếu thư mục my-opc-core\\memory. Chép thư mục này từ bản DAU-OPC cũ sang rồi mở lại.")
    dich.mkdir(exist_ok=True)
    for f in sorted(nguon.rglob("*")):  # tệp đã có thì giữ
        d = dich / f.relative_to(nguon)
        if f.is_file() and not d.exists():
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, d)
    return f"Đã chép {n} bài học đã duyệt từ {cu}" if n else "Tạo bộ nhớ mới, chưa có bài học nào được duyệt."


# Lựa chọn của chủ OPC để ngoài thư mục cài đặt nên bản sau vẫn nhớ.
NHO = Path.home() / ".dau-opc.json"


def lan_cuoi(kho: Path) -> float:
    """Lần làm việc gần nhất trong thư mục projects."""
    return max((f.stat().st_mtime for d in du_lieu.ds_du_an(kho) for con in ("01_lam_viec", "04_draft", "05_kiem_cheo") for f in (d / con).rglob("*") if f.is_file()), default=0)


def da_nho(nho: Path) -> Path | None:
    try:
        p = Path(json.loads(nho.read_text(encoding="utf-8"))["projects"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return p if du_lieu.la_kho_chung(p) or du_lieu.ds_du_an(p) else None


def ghi_nho(kho: Path, nho: Path | None = None) -> None:
    (nho or NHO).write_text(json.dumps({"projects": str(kho)}, ensure_ascii=False), encoding="utf-8")


def ds_kho(core: Path = c.CORE, nho: Path | None = None) -> list[Path]:
    """Mọi thư mục projects có dự án, bản làm việc gần nhất đứng đầu."""
    khac = ban_khac(core)
    ung = [k.parent.parent / "projects" for k in (core, *khac)] + [k.parent / "projects" for k in khac]
    ds = {p.resolve() for p in (*ung, da_nho(nho or NHO), kho_mac_dinh(core)) if p and du_lieu.ds_du_an(p)}
    return sorted(ds, key=lan_cuoi, reverse=True)


def tim_kho(nhap: str) -> Path | None:
    """Nhận đường dẫn projects, thư mục cài đặt, hoặc chính thư mục một dự án."""
    p = Path(nhap.strip().strip('"'))
    if not nhap.strip() or not p.is_absolute():
        return None
    return next((x.resolve() for x in (p, p.parent, p.parent.parent) if du_lieu.la_kho_chung(x)), None) or next((x.resolve() for x in (p, p / "projects", p.parent / "projects", p.parent) if du_lieu.ds_du_an(x)), None)


def kho_mac_dinh(core: Path = c.CORE) -> Path:
    """Kho cố định đề nghị: cùng ổ đĩa với bản cài nhưng nằm ngoài, xóa bản cũ không mất dự án."""
    return (Path(core.resolve().anchor) if os.name == "nt" else Path.home()) / "DAU-OPC-DU-AN"


def kho_cua(da: Path) -> Path:
    return da.parent.parent if du_lieu.la_kho_chung(da.parent.parent) else da.parent


BO_QUA = {"windows", "program files", "program files (x86)", "programdata", "appdata", "node_modules", ".venv", ".git", "__pycache__", "system volume information", "proc", "sys", "dev"}


def o_dia() -> list[Path]:
    """Ổ cứng và ổ rời đang cắm. Bỏ ổ mạng và ổ đĩa quang vì rất chậm."""
    if os.name != "nt":
        return [Path.home()]
    import ctypes
    return [Path(f"{k}:\\") for k in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if ctypes.windll.kernel32.GetDriveTypeW(f"{k}:\\") in (2, 3)]


def ten_goc_trong_rac(muc: Path) -> str:
    """Thùng rác Windows đổi tên thư mục thành $R..., tên cũ nằm trong tệp $I... cùng đuôi."""
    try:
        b = muc.with_name("$I" + muc.name[2:]).read_bytes()
        return b[28 if b[0] == 2 else 24:].decode("utf-16-le").split("\0")[0]
    except (OSError, IndexError, UnicodeDecodeError):
        return ""


def quet_may(ma: str = "", goc: list[Path] | None = None, giay: float = 180, them: float = 10) -> tuple[list[Path], list[tuple[str, Path]], bool]:
    """Tìm dự án trên cả máy, chỉ đọc tên thư mục. Trả về thư mục dự án; dự án trong Thùng rác (đường dẫn cũ, chỗ đang nằm); và có hết giờ không."""
    han, ma, thay_luc = time.monotonic() + giay, ma.strip().lower(), []

    def mot(o: Path) -> tuple[list[Path], bool]:
        ds, cho = [], deque([(str(o), 0)])  # quét thư mục nông trước, dự án thường nằm gần gốc ổ đĩa
        while cho:
            if thay_luc and time.monotonic() >= min(han, thay_luc[0] + them):  # đã thấy đúng mã, chỉ tìm thêm bản khác một lúc
                return ds, False
            if time.monotonic() >= han:  # đồng hồ Windows nhảy bước 15,6 ms nên phải tính cả bằng
                return ds, True
            d, sau = cho.popleft()
            try:
                with os.scandir(d) as q:
                    con = [x.name for x in q if x.is_dir(follow_symlinks=False)]
            except OSError:
                continue
            if du_lieu.DAU_HIEU & set(con):
                if ma in Path(d).name.lower() or "$recycle.bin" in d.lower():
                    ds.append(Path(d))
                if ma and ma == Path(d).name.lower() and "$recycle.bin" not in d.lower() and any((Path(d) / "05_kiem_cheo").glob("vong-*")):  # bản trống trùng mã không được làm ngừng tìm
                    thay_luc.append(time.monotonic())
            elif sau < 12:
                cho += [(os.path.join(d, t), sau + 1) for t in con if t.lower() not in BO_QUA]
        return ds, False

    goc = o_dia() if goc is None else goc
    with ThreadPoolExecutor(max(1, len(goc))) as nhom:
        kq = list(nhom.map(mot, goc))
    thay, rac = [], []
    for d in (x for ds, _ in kq for x in ds):
        i = next((i for i, p in enumerate(d.parts) if p.lower() == "$recycle.bin"), None)
        if i is None:
            thay.append(d.resolve())
        elif len(d.parts) > i + 2:
            muc = Path(*d.parts[:i + 3])
            cu = "\\".join([ten_goc_trong_rac(muc) or muc.name, *d.parts[i + 3:]])
            if ma in cu.lower():
                rac.append((cu, d))
    return sorted(set(thay)), sorted(rac), any(h for _, h in kq)


def thu_muc_du_an(core: Path = c.CORE, nho: Path | None = None) -> tuple[Path, str]:
    """Mở tại chỗ, không chép: thư mục chủ OPC đã chọn, không có thì thư mục làm việc gần nhất."""
    rieng, ds = core.parent.parent / "projects", ds_kho(core, nho)
    mac = kho_mac_dinh(core)
    chon = da_nho(nho or NHO) or (mac if du_lieu.la_kho_chung(mac) else ds[0] if ds else rieng)
    tin = f"Dùng {len(du_lieu.ds_du_an(chon))} dự án có sẵn ở {chon}" if ds and chon.resolve() != rieng.resolve() else ""
    if len(ds) > 1:
        tin += f"\nCó {len(ds)} thư mục dự án trên máy. Thiếu dữ liệu thì vào trang Dự án để đổi."
    return chon, tin.strip()


if __name__ == "__main__":
    c.utf8()
    print(bo_nho() or "Bộ nhớ đã có.")
