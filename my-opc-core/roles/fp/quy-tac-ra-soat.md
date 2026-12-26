# QUY TẮC RÀ SOÁT KỸ THUẬT PCCC
Trạng thái: Draft, chờ chủ OPC duyệt.

## Một dòng kết luận hợp lệ
| Kết luận | Bắt buộc có |
|---|---|
| ĐẠT | Văn bản đủ năm, điều/bảng, vị trí trên bản vẽ; trị số nếu yêu cầu là con số |
| KHÔNG ĐẠT | Như trên, thêm hướng xử lý hoặc số RFI |
| CHƯA ĐỦ SỐ LIỆU | Số RFI |
| KHÔNG ÁP DỤNG | Lý do |

- Trị số yêu cầu lấy từ **bản gốc** của văn bản. Không ghi theo trí nhớ, không chép từ hồ sơ cũ.
- Cột "Văn bản áp dụng" trong mẫu là gợi ý nơi cần tra, chưa phải xác nhận điều khoản. Tra không thấy thì sửa lại.
- Ghi "Nội bộ" ở cột văn bản khi dòng chỉ kiểm tính nhất quán của hồ sơ; khi đó không cần điều/bảng.
- Hồ sơ có hai trị số khác nhau: ghi LỆCH, lập RFI, không tự chọn một bên.

## Mức độ
- **A:** ảnh hưởng an toàn hoặc pháp lý. Phải xử lý trước khi phát hành.
- **B:** thiếu đồng bộ hồ sơ. Sửa trước khi phát hành nếu kịp; để lại thì chủ OPC quyết định.

## Bẫy thường gặp
| Hệ | Bẫy | Cách bắt |
|---|---|---|
| Chung | Thuyết minh chép từ dự án khác, còn quy mô hoặc tiêu chuẩn cũ | THONG_SO, công cụ hiệu lực |
| Chữa cháy nước | Bơm trên nguyên lý khác bảng tính | TS-07, TS-08 |
| Chữa cháy nước | DN đổi trên mặt bằng nhưng bảng tính giữ nguyên | CC-13 |
| Chữa cháy nước | Đầu phun bị dầm, ống gió, giá kệ che | CC-04, chồng lớp các bộ môn |
| Báo cháy | Trần giả hoặc vách ngăn thêm sau, đầu báo không cập nhật | BC-03 |
| Báo cháy | Đầu báo đặt sát miệng gió | BC-04 |
| Đèn EXIT | Mũi tên dẫn tới cửa đã bị kiến trúc bỏ | DS-04 |
| Hút khói | Có hút, thiếu cấp bù | HK-04 |
| Liên động | Báo cháy ghi điều khiển quạt nhưng tủ quạt không có đầu nhận tín hiệu | DI-04 |
| Nghiệm thu | Áp dụng thủ tục cũ khi quy định vừa thay đổi | NT-01 |

## Mẫu đề xuất L2
| Mục | Nội dung |
|---|---|
| Hiện trạng | Vị trí, trị số hiện tại |
| Vì sao phải đổi | Mã dòng rà soát, điều/bảng |
| Phương án | Tối đa 2, nêu phương án khuyến nghị |
| Kiểm tra bằng | Lệnh hoặc bảng tính do `check` chạy |
| Ảnh hưởng | Khối lượng (`qs` tính), hệ khác, tiến độ thẩm định |
| Quyết định của chủ OPC | Duyệt / Sửa lại / Từ chối, ngày |

Không ghi giá vào đề xuất.
