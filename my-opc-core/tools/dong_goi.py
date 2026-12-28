"""Đóng gói một ZIP dùng cho cả cài mới lẫn chép đè: python dong_goi.py <tệp.zip>. Lấy từ commit hiện tại."""
from __future__ import annotations

import argparse
import io
import subprocess
import zipfile
from pathlib import Path

import chung as c


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tep", type=Path)
    a = p.parse_args()
    du = subprocess.run(["git", "archive", "--format=zip", "--prefix=DAU-OPC/", "HEAD"], cwd=c.CORE.parent, check=True, capture_output=True).stdout
    with zipfile.ZipFile(io.BytesIO(du)) as vao, zipfile.ZipFile(a.tep, "w", zipfile.ZIP_DEFLATED) as ra:
        for m in vao.infolist():
            nd = vao.read(m)
            m.filename = m.filename.replace("DAU-OPC/my-opc-core/memory/", "DAU-OPC/my-opc-core/memory-goc/")
            ra.writestr(m, nd, zipfile.ZIP_DEFLATED)
    print(a.tep)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
