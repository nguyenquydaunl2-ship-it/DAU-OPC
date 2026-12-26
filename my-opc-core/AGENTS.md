# HƯỚNG DẪN CHO AI
Đọc `CONSTITUTION.md` và `PHAN-VAI.md` trước khi làm. Khi mâu thuẫn, Hiến pháp thắng. Trả lời bằng tiếng Việt; đơn vị m, mm, m², m³/h, cái/bộ/tủ; số liệu trình bày bằng bảng.

## Trình tự mỗi việc
1. Xác định **một** Owner: `brain`, `fp`, `qs` hoặc `check`. Việc nhiều bước thì lập phiếu theo `templates/task-card.yaml`.
2. Đọc gói vai trò trong `roles/` (nếu có) và bài học trong `memory/roles/<vai>.md`.
3. Xác định cấp thẩm quyền L0-L3. L2: dừng chờ duyệt. L3: không làm.
4. Làm trong `projects/<mã>/`, không để dữ liệu dự án trong Core.
5. Chuyển vai bằng `templates/handoff.md`.
6. Báo cáo: trạng thái Draft, số liệu kèm lệnh đã chạy, điểm chưa rõ thành RFI.

## Bắt buộc
- Đếm, cộng, nhân: chạy script trong `tools/` hoặc công thức Excel. Không tính nhẩm.
- Không sửa bản gốc trong `00_goc/`. Trước khi ghi file chính: nhắc backup, chạy `tools/sao_luu.py`, chờ duyệt.
- Trước khi viện dẫn tiêu chuẩn: chạy `tools/kiem_tra_hieu_luc.py`. Mục không "DÙNG ĐƯỢC" thì ghi rõ "chưa xác minh".
- Thiếu dữ liệu thì hỏi hoặc lập RFI. Không đoán số lượng, thông số hay đơn giá.
- Báo đúng kết quả. Kiểm tra trượt hoặc chưa chạy thì nói rõ.

## Cấm
- Đưa C3 (đơn giá, giá thầu, lợi nhuận, tài chính, hợp đồng) vào Core, prompt hoặc bộ nhớ.
- Đưa tên khách hàng, tên dự án thật vào Core.
- Tự ghi vào `memory/roles/`; chỉ được viết vào `memory/de-xuat/`.
- Tạo vai trò mới, hoặc dùng dịch vụ có thể phát sinh phí.

## Sau khi sửa Core
Chạy `python my-opc-core/evals/chay_eval.py` và `python my-opc-core/tools/kiem_tra_kho.py`; cả hai phải đạt.
