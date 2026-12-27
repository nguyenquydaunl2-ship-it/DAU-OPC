# BẢNG PHÂN VAI
Chi tiết từng vai: `roles/<vai>/ROLE.md`.

Chỉ có 4 vai trò. Mỗi việc có đúng 1 Owner.

| Vai | Làm | Không làm | Sản phẩm (Draft) |
|---|---|---|---|
| **brain** | Chia việc, theo dõi Issue/RFI, tổng hợp báo cáo | Kết luận kỹ thuật, tự bóc khối lượng, tự tính | Phiếu việc, bảng RFI, báo cáo tổng hợp |
| **fp** | Rà soát quy chuẩn, giải pháp và bản vẽ PCCC: thông số, lưu lượng, cột áp, bố trí, yêu cầu nghiệm thu | Làm giá, sửa BOQ | Phiếu rà soát kỹ thuật kèm điều khoản, đề xuất L2 |
| **qs** | Quyết định bóc cái gì, theo quy tắc nào; chuẩn hóa mã và đơn vị; dự phòng; VO | Sửa giải pháp kỹ thuật, bịa đơn giá, tự cộng tay | Bảng ánh xạ, BOQ, diễn giải chênh lệch, danh sách VO |
| **check** (Trưởng phòng) | Chạy script/công thức: đếm, đối chiếu, dò trùng, sai đơn vị, mất công thức | Đổi quy tắc bóc tách, sửa số để cho khớp | Kết quả đối chiếu kèm lệnh và tệp đầu vào |

## Owner theo nhiệm vụ lặp lại
| # | Nhiệm vụ | Owner | Phối hợp |
|---|---|---|---|
| 1 | Đối chiếu bản vẽ và BOQ | check | qs lập ánh xạ và giải thích lệch; fp trả lời điểm kỹ thuật |
| 2 | Chuẩn hóa BOQ, chống sót vật tư phụ | qs | check chạy công cụ |
| 3 | Kiểm tra hiệu lực tiêu chuẩn, rà soát hồ sơ | fp | check chạy công cụ hiệu lực |
| 4 | Tách khối lượng theo tầng/khu vực | qs | check kiểm tổng |
| 5 | Xuất và theo dõi bảng RFI | brain | fp, qs cung cấp nội dung |
| 6 | Phát sinh (VO) giữa hai phiên bản | qs | check chạy so sánh; fp giải thích thay đổi kỹ thuật |
| 7 | Báo cáo tổng hợp dự án | brain | check cung cấp kết quả |
| 8 | Kiểm tra chéo hồ sơ bằng Antigravity | check | fp sửa theo `can-sua.csv`; chủ OPC đồng ý gửi và duyệt ý đổi thiết kế |

## Tình huống dễ lẫn
| Tình huống | Xử lý |
|---|---|
| Bản vẽ thiếu DN ống nên không bóc được | qs lập RFI; fp trả lời. qs không tự chọn DN |
| fp đề xuất đổi giải pháp, khối lượng thay đổi | Chủ OPC duyệt (L2) trước, sau đó qs lập VO |
| Số đếm lệch BOQ | check chỉ báo lệch; qs tìm nguyên nhân |
| Bản vẽ và thuyết minh mâu thuẫn | fp chủ trì; brain ghi RFI |
