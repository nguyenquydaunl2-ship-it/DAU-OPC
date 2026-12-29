# SỔ ĐĂNG KÝ
- `danh-muc-boq.csv`: nguồn duy nhất cho mã, đơn vị và quan hệ hạng mục chính - vật tư phụ (`kem_theo`). `muc`: `bat_buoc` cho kết quả SÓT, `tuy_dieu_kien` cho kết quả HỎI LẠI.
- `ra-soat-fp.csv`, `thong-so-fp.csv`: danh sách rà soát kỹ thuật và thông số đối chiếu chéo. Sửa xong chạy `tools/tao_ra_soat_fp.py`.
- `tieu-chuan.csv`: hiệu lực văn bản PCCC đang dùng hoặc chờ xác minh.
- `da-bi-thay-the.csv`: văn bản đã bị thay thế, không còn trong sổ. Chỉ để chặn khi hồ sơ cũ còn viện dẫn và chỉ ra bản thay.
- `tra-cuu.csv`: trị số hay dùng kèm điều khoản, trích từ bản chủ OPC cung cấp. Bản scan được đọc bằng máy; các bảng trị số đã xem lại bằng ảnh. Mở nguyên văn trước khi ghi vào hồ sơ.

## Cách xác nhận một tiêu chuẩn
Chủ OPC cung cấp bản tiêu chuẩn từ thư viện nội bộ; `doi_chieu_ban_goc` chỉ có ngày khi đã đọc đúng bản đó. Mục còn trống là chưa có văn bản hoặc còn thiếu văn bản sửa đổi. Với từng văn bản:
1. Chép file vào thư viện, mở và kiểm số hiệu, năm, ngày hiệu lực, văn bản bị thay thế.
2. Sửa `trang_thai` và `hieu_luc_tu` cho đúng.
3. Ghi ngày đối chiếu (YYYY-MM-DD) vào `doi_chieu_ban_goc`.
4. Đặt `ra_lai` tối đa 6 tháng (phap_luat) hoặc 12 tháng (tcvn) sau ngày đó.
5. Văn bản bị thay thế: chuyển khỏi sổ sang `da-bi-thay-the.csv`, ghi căn cứ.
6. Chạy `tools/kiem_tra_hieu_luc.py`.

`trang_thai`: `con_hieu_luc`, `chua_hieu_luc`, `bi_thay_the`, `can_kiem_tra`. Sửa bằng trình soạn thảo văn bản hoặc nhập CSV vào Excel với cột kiểu Text, để Excel không đổi định dạng ngày.
