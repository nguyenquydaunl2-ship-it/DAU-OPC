"""Nối lại bộ nhớ và dự án khi bản mới được giải nén sang thư mục khác.

ZIP phát hành không có memory/ mà có memory-goc/, để chép đè không bao giờ mất bài học đã duyệt.
Thiếu memory/ thì chép từ bản DAU-OPC nằm gần đó có nhiều bài đã duyệt nhất, không có thì dùng memory-goc/.
Chỉ chép, không xóa và không sửa bản cũ.
"""
from __future__ import annotations

import shutil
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


def thu_muc_du_an(core: Path = c.CORE) -> tuple[Path, str]:
    """Bản mới chưa có dự án thì mở tại chỗ thư mục projects của bản cũ, không chép."""
    rieng = core.parent.parent / "projects"
    if du_lieu.ds_du_an(rieng):
        return rieng, ""
    cu = max((k.parent.parent / "projects" for k in ban_khac(core)), key=lambda p: len(du_lieu.ds_du_an(p)), default=rieng)
    return (cu, f"Dùng {len(du_lieu.ds_du_an(cu))} dự án có sẵn ở {cu}") if du_lieu.ds_du_an(cu) else (rieng, "")


if __name__ == "__main__":
    c.utf8()
    print(bo_nho() or "Bộ nhớ đã có.")
