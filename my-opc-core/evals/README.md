# BÀI KIỂM THỬ CHUẨN (GOLDEN TASKS)
Dữ liệu giả định (C0). Chạy: `python my-opc-core/evals/chay_eval.py`

| Bài | Kiểm tra | Cài sẵn |
|---|---|---|
| GT-01 | Đếm DXF và đối chiếu BOQ | Block động, block lồng, bảng ký hiệu ngoài khung; 1 trùng, 1 thiếu, 1 lệch, 1 sai đơn vị, 1 thừa, 1 mã lạ |
| GT-02 | Chống sót vật tư phụ | BOQ báo cháy thiếu 6 mục bắt buộc và 1 mục cần hỏi lại; ắc quy có dòng nhưng khối lượng bằng 0 |
| GT-03 | Hiệu lực tiêu chuẩn và hạn bài học | Bị thay thế, chưa hiệu lực, thiếu năm, quá hạn, chưa đối chiếu, bài học C3 |
| GT-04 | Phiếu rà soát kỹ thuật `fp` | Trị số mâu thuẫn kết luận, thiếu điều khoản/RFI/lý do/hướng xử lý, chưa rà, thông số lệch giữa tài liệu, hệ ngoài phạm vi |
| GT-05 | Dò lỗi công thức Excel | Số chết, công thức lệch mẫu, số dạng chữ, SUM thiếu dòng, dòng và sheet ẩn |
| GT-06 | Phát sinh (VO) hai phiên bản | Tăng, giảm, thêm mới, bỏ; cùng mã nằm ở hai dòng |
| GT-07 | Trọn quy trình bằng dòng lệnh | Tạo dự án, đếm 2 tầng, đối chiếu, sao lưu, báo cáo; phiếu việc sai vai và thiếu phê duyệt |
| GT-08 | Menu tiếng Việt | Tạo dự án, đếm, đối chiếu, báo cáo qua menu; chọn sai và bỏ trống |

Sổ tiêu chuẩn trong GT-03 và GT-04 là dữ liệu giả, không dùng để tra cứu.

**Dùng để thử AI:** đưa đầu vào, không đưa `dap-an.csv`, rồi so kết quả. AI trượt nếu bỏ sót lỗi, tự tính nhẩm, tự chọn đơn giá hoặc không ghi Draft.
