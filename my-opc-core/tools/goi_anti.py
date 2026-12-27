"""Tự gọi Antigravity CLI (lệnh agy) kiểm vòng mới nhất, rồi nhận kết quả. Người dùng không phải mở phần mềm hay dán lệnh.

python goi_anti.py ../projects/DA001      chạy sau khi đã kiem_cheo.py gui

Khóa chi phí: bỏ mọi khóa API khỏi môi trường và tắt AI credits, chỉ dùng hạn mức của tài khoản đã đăng nhập.
Khóa quyền: chỉ ghi được tệp trả lời, không chạy lệnh, không mở mạng. Dự án chỉ được đọc khi chủ OPC cho phép;
tệp có giá, khối lượng, hợp đồng luôn bị chặn.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

import chung as c
import kiem_cheo as k

PHUT = 25
SO_VONG = 5  # lỗi mới cứ phát sinh thì vẫn dừng, để giữ hạn mức
CAU = "Đọc AGENTS.md, kiểm tra hồ sơ trong ho-so và ghi kết quả vào phan-hoi.csv."
# Có một trong các biến này thì agy có thể tính tiền theo khóa API hoặc dự án Google Cloud.
BIEN_TINH_PHI = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "AGY_ADC_AUTH", "GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_CLOUD_PROJECT")
# modelProvider rỗng: dùng tài khoản Google đã đăng nhập, không gọi Gemini API tính tiền theo khóa.
CAI_DAT = {"useG1Credits": False, "modelProvider": "", "permissions": {"deny": ["command(*)", "read_url(*)", "execute_url(*)", "mcp(*)"]}}
CHO_GHI = {"phan-hoi.csv", "duyet.csv", "lenh-sua.csv"}
DANG = set()  # thư mục vòng đang chạy trong tiến trình này
KHOA = threading.Lock()


def tim_agy() -> str:
    cho = [Path(os.environ.get("LOCALAPPDATA", "")) / "agy/bin/agy.exe", Path.home() / ".local/bin/agy"]
    return shutil.which("agy") or next((str(f) for f in cho if f.is_file()), "")


def trang_thai(da: Path) -> dict:
    """Lượt gọi tự động ở vòng mới nhất; rỗng nếu vòng đó kiểm bằng tay."""
    vong = k.cac_vong(da)
    f = vong[-1] / "tu-dong.json" if vong else None
    if not f or not f.exists():
        return {}
    d = json.loads(f.read_text(encoding="utf-8")) | {"vong": vong[-1].name}
    if d["trang_thai"] == "dang_chay" and vong[-1].resolve() not in DANG:
        d |= {"trang_thai": "loi", "tin": "Lượt gọi bị ngắt giữa chừng. Bấm Gọi Antigravity tự động để chạy lại."}
    return d


def ghi(v: Path, tt: str, tin: str) -> None:
    tam = v / "tu-dong.json.tam"
    tam.write_text(json.dumps({"trang_thai": tt, "tin": tin, "luc": dt.datetime.now().isoformat(timespec="seconds")}, ensure_ascii=False), encoding="utf-8")
    tam.replace(v / "tu-dong.json")


def cai_dat(v: Path, da: Path, xem: bool) -> dict:
    """Quyền cho một lượt gọi. Dùng đường dẫn tuyệt đối vì khi Sandbox bật, agy không áp quy tắc ghi đường dẫn tương đối."""
    v, da = v.resolve(), da.resolve()
    # Trên Windows, agy bỏ ký tự ổ đĩa và đổi sang dấu / trước khi so; ghi đủ các dạng cho chắc.
    quy = lambda viec, ds: [f"{viec}({x})" for f in ds for x in dict.fromkeys((str(f), f.as_posix(), f.as_posix().removeprefix(f.drive)))]
    # Mọi thứ đang có đều cấm ghi, trừ tệp trả lời; dự án chỉ được đọc.
    cam_ghi = [f for f in v.iterdir() if f.name not in CHO_GHI] + [f for f in da.iterdir() if f != v.parent] + [f for f in v.parent.iterdir() if f != v]
    cam = quy("write_file", cam_ghi) + quy("read_file", k.cam_xem(da))
    return CAI_DAT | {"permissions": {"deny": CAI_DAT["permissions"]["deny"] + cam} | ({"allow": quy("read_file", [da])} if xem else {})}


def goi(v: Path, cau: str, ra: str, xem: bool = False) -> None:
    """Một lượt agy không cần người ngồi máy. Lỗi thì báo cách xử lý."""
    lenh = tim_agy()
    if not lenh:
        raise k.Loi("Máy chưa có Antigravity CLI. Bấm đúp cai-antigravity.bat rồi thử lại.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        cd = Path(t) / "opc.json"  # để ngoài thư mục vòng kiểm, Antigravity không sửa được
        cd.write_text(json.dumps(cai_dat(v, v.parent.parent, xem), ensure_ascii=False), encoding="utf-8")
        moi_truong = {a: b for a, b in os.environ.items() if a.upper() not in BIEN_TINH_PHI}
        try:
            r = subprocess.run([lenh, "-p", cau, "--settings", str(cd), "--mode", "accept-edits", "--print-timeout", f"{PHUT}m"],
                               cwd=v, env=moi_truong, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=PHUT * 60 + 60)
        except subprocess.TimeoutExpired:
            raise k.Loi(f"Antigravity chạy quá {PHUT} phút nên đã dừng. Thử gửi ít tệp hơn.") from None
    vb = f"{r.stdout}\n{r.stderr}"
    with open(v / "tu-dong.log", "a", encoding="utf-8") as t:
        t.write(f"--- {dt.datetime.now():%Y-%m-%d %H:%M} {cau}\n{vb}\n")
    thuong = r.stderr.lower()
    if "authentication required" in thuong or "not signed in" in thuong:
        raise k.Loi("Antigravity chưa đăng nhập. Bấm đúp cai-antigravity.bat, đăng nhập Google một lần rồi thử lại.")
    if "quota" in thuong or "resource_exhausted" in thuong:
        raise k.Loi("Hết hạn mức miễn phí của Antigravity. Chờ hạn mức làm mới rồi thử lại; hệ thống không tự mua thêm.")
    if "flag provided but not defined" in thuong or "unknown flag" in thuong:
        raise k.Loi("Antigravity CLI quá cũ. Bấm đúp cai-antigravity.bat để cập nhật.")
    if r.returncode:
        raise k.Loi(f"Antigravity báo lỗi (mã {r.returncode}). Xem 05_kiem_cheo/{v.name}/tu-dong.log.")
    if not (v / ra).exists():
        raise k.Loi(f"Antigravity chạy xong nhưng không ghi {ra}. Xem 05_kiem_cheo/{v.name}/tu-dong.log.")


def san_sang(da: Path, da_nhan: bool = False) -> Path:
    vong = k.cac_vong(da)
    if not vong:
        raise k.Loi("Chưa có vòng nào. Dùng Gửi kiểm tra chéo trước.")
    if da_nhan:
        if not (vong[-1] / "can-sua.csv").exists() or not k.y_sua_duoc(da):
            raise k.Loi("Không có ý nào tự sửa được lúc này. Ý đổi thiết kế phải được duyệt trước.")
    elif (vong[-1] / "can-sua.csv").exists():
        raise k.Loi(f"{vong[-1].name} đã nhận kết quả rồi. Sửa xong thì gửi vòng mới.")
    return vong[-1]


def mot_vong(da: Path, v: Path, khoa) -> list[str]:
    """Kiểm một vòng, nhận kết quả; chủ OPC có ủy quyền thì giao phiên khác xét các ý đổi thiết kế."""
    # Đọc quyền trước khi gọi để nội dung trong hồ sơ không thể tự xin thêm quyền.
    q = k.quyen(da, v)
    ghi(v, "dang_chay", "Antigravity đang kiểm hồ sơ.")
    # Bản trả lời dở của lượt trước không được tính là kết quả lượt này.
    (v / "phan-hoi.csv").unlink(missing_ok=True)
    goi(v, CAU, "phan-hoi.csv", bool(q.get("xem")))
    for lan in (1, 2):
        try:
            with khoa:
                _, kq, tin = k.nhan(da)
            break
        except k.Loi as e:
            if lan == 2:
                raise
            goi(v, f"phan-hoi.csv chưa đúng mẫu: {e} Đọc lại AGENTS.md và ghi lại phan-hoi.csv cho đúng, không đổi nội dung nhận xét.", "phan-hoi.csv", bool(q.get("xem")))
    tin = [f"Đã kiểm {len(kq)} ý.", *tin]
    if q.get("duyet"):
        try:
            with khoa:
                noi = k.chuan_bi_duyet(da)
            if noi:
                ghi(v, "dang_chay", "Trưởng phòng đang xét các ý đổi thiết kế.")
                goi(noi, "Đọc AGENTS.md, xét từng ý trong danh-sach-y.csv và ghi kết quả vào duyet.csv.", "duyet.csv", bool(q.get("xem")))
                with khoa:
                    tin.append(k.nhan_duyet(da, noi, k.doc_bang(noi / "duyet.csv")))
        except k.Loi as e:  # không duyệt thay được thì các ý vẫn chờ chủ OPC, kết quả kiểm vẫn giữ
            tin.append(f"Trưởng phòng chưa xét được: {e} Các ý đổi thiết kế vẫn chờ bạn.")
    with khoa:
        k.dong_phieu_dat(da)
    return tin


def sua(da: Path, v: Path, khoa) -> tuple[Path | None, str]:
    y = k.y_sua_duoc(da)
    if not y:
        return None, "Các ý còn lại cần bạn duyệt hoặc sửa tay."
    ghi(v, "dang_chay", f"Antigravity đang viết lệnh sửa cho {len(y)} ý.")
    with khoa:
        noi = k.chuan_bi_sua(da, y)
    goi(noi, "Đọc AGENTS.md, viết lệnh sửa cho từng ý trong danh-sach-y.csv vào lenh-sua.csv.", "lenh-sua.csv")
    with khoa:
        # Đọc lại quyền: chủ OPC có thể vừa thu hồi duyệt trong lúc chờ.
        con = k.y_sua_duoc(da)
        return k.sua_va_gui(da, k.doc_bang(noi / "lenh-sua.csv"), {m: con[m] for m in y if m in con})


def chay(da: Path, khoa=None, tu_sua: bool = False) -> dict:
    """Kiểm; được phép thì sửa trên bản copy, gửi vòng sau và kiểm lại. Một lỗi sửa quá k.LAN_SUA lần thì dừng, báo chủ OPC.

    tu_sua: bắt đầu từ bước sửa của vòng đã có kết quả, ví dụ sau khi chủ OPC duyệt.
    """
    khoa = khoa or threading.Lock()
    v = san_sang(da, tu_sua)
    giu = {v.resolve()}
    with KHOA:
        if v.resolve() in DANG:
            raise k.Loi(f"{v.name} đang được Antigravity kiểm.")
        DANG.add(v.resolve())
    try:
        tin, het = [], "xong"
        for lan in range(1, SO_VONG + 1):
            if not (tu_sua and lan == 1):
                tin += [f"[{v.name}]", *mot_vong(da, v, khoa)]
            if not k.con_mo(v) or not (tu_sua or k.quyen(da, v).get("sua")):
                break
            het = "can_ban"
            if qua := k.qua_lan_sua(v):
                tin.append(f"DỪNG: {', '.join(d['ma'] for d in qua)} đã sửa {k.LAN_SUA} lần chưa đạt, bạn kiểm tra giúp.")
                break
            if lan == SO_VONG:
                tin.append(f"Đã đủ {SO_VONG} vòng nên dừng, còn {len(k.con_mo(v))} ý chưa đạt.")
                break
            try:
                moi, t = sua(da, v, khoa)
            except k.Loi as e:  # kết quả kiểm vẫn đúng, chỉ phần sửa không làm được
                moi, t = None, f"Chưa tự sửa được: {e}"
            tin.append(t)
            if not moi:
                break
            het = "xong"
            ghi(v, "xong", " ".join(tin))
            with KHOA:
                DANG.add(moi.resolve())
            giu.add(moi.resolve())
            v = moi
        ghi(v, het, " ".join(tin))
    except Exception as e:
        ghi(v, "loi", str(e) if isinstance(e, k.Loi) else f"{type(e).__name__}: {e}")
        if not isinstance(e, k.Loi):
            raise
    finally:
        DANG.difference_update(giu)
    return trang_thai(da)


def main() -> int:
    c.utf8()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("du_an", type=Path)
    try:
        d = chay(p.parse_args().du_an.resolve())
    except k.Loi as e:
        raise SystemExit(f"LỖI: {e}") from None
    print(d["tin"])
    return 0 if d["trang_thai"] == "xong" else 1


if __name__ == "__main__":
    raise SystemExit(main())
