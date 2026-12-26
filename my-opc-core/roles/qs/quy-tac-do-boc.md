# QUY TẮC ĐO BÓC PCCC
Trạng thái: Draft, chờ chủ OPC duyệt. Đây là quy ước nội bộ, không thay thế quy định đo bóc của hợp đồng.

| Đối tượng | Đơn vị | Quy ước | Bẫy thường gặp |
|---|---|---|---|
| Ống nước | m | Theo tim tuyến, tách DN, vật liệu, kiểu nối; cộng ống đứng | Quên ống đứng và đoạn xuống đầu phun |
| Phụ kiện ống | cái/bộ | Đếm theo loại và DN; tê thu ghi cả hai cỡ | Tính theo % ống rồi lại đếm riêng, thành trùng |
| Đầu phun, đầu báo, đèn | cái | Đếm ký hiệu, tách quy cách | Đếm cả bảng ký hiệu; thiếu tầng điển hình |
| Tủ họng nước | bộ | Ghi rõ bộ gồm những gì | Van, cuộn vòi, lăng phun bị tính hai lần |
| Đầu báo tia chiếu | bộ | 1 bộ = cặp phát-thu hoặc phát-phản xạ | Đếm hai đầu thành hai bộ |
| Dây, cáp | m | Theo tuyến, cộng đoạn đứng và đầu chờ; tách tiết diện | Nhầm chiều dài tuyến với tổng chiều dài sợi |
| Ống gió | m² | Diện tích khai triển, tách cỡ và độ dày | Lẫn diện tích phụ kiện, bọc chống cháy |
| Sơn ống | m² | Diện tích mặt ngoài theo đường kính ngoài | Dùng DN thay cho đường kính ngoài |
| Chèn bịt chống cháy | vị trí | Đếm chỗ xuyên kết cấu ngăn cháy | Bỏ sót vì không nằm trong bản vẽ hệ nào |
| Thử áp, chạy thử | hệ | Một dòng riêng, hoặc ghi "đã gồm trong..." | Mỗi bên tưởng bên kia đã tính |

## Mã và quy cách
- Một dòng BOQ = mã + quy cách + khu vực. Ba giá trị này phải viết giống nhau ở bản vẽ và BOQ.
- Mã mới: thêm vào `registry/danh-muc-boq.csv` rồi chạy `tools/tao_checklist.py`.
