# SỔ ĐĂNG KÝ
- `danh-muc-boq.csv`: nguồn duy nhất cho mã, đơn vị và quan hệ hạng mục chính - vật tư phụ (`kem_theo`). `muc`: `bat_buoc` cho kết quả SÓT, `tuy_dieu_kien` cho kết quả HỎI LẠI.
- `ra-soat-fp.csv`, `thong-so-fp.csv`: danh sách rà soát kỹ thuật và thông số đối chiếu chéo. Sửa xong chạy `tools/tao_ra_soat_fp.py`.
- `tieu-chuan.csv`: hiệu lực văn bản PCCC.

## Cách xác nhận một tiêu chuẩn
Sổ lập ngày 2026-12-26 từ **nguồn thứ cấp** trên mạng nên cột `doi_chieu_ban_goc` còn trống và mọi mục đang bị chặn. Với từng văn bản:
1. Tra tại nguồn chính thức: cơ sở dữ liệu pháp luật quốc gia, Công báo, cổng tiêu chuẩn quốc gia.
2. Sửa `trang_thai` và `hieu_luc_tu` cho đúng.
3. Ghi ngày đối chiếu (YYYY-MM-DD) vào `doi_chieu_ban_goc`.
4. Đặt `ra_lai` tối đa 6 tháng (phap_luat) hoặc 12 tháng (tcvn) sau ngày đó.
5. Chạy `tools/kiem_tra_hieu_luc.py`.

`trang_thai`: `con_hieu_luc`, `chua_hieu_luc`, `bi_thay_the`, `can_kiem_tra`. Sửa bằng trình soạn thảo văn bản hoặc nhập CSV vào Excel với cột kiểu Text, để Excel không đổi định dạng ngày.
