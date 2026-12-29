# BẢNG PHÂN VAI
Chi tiết từng vai: `roles/<vai>/ROLE.md`.

Chỉ có 4 vai trò. Mỗi việc có đúng 1 Owner.

| Vai | Làm | Không làm | Sản phẩm (Draft) |
|---|---|---|---|
| **brain** | Chia việc, theo dõi Issue/RFI, tổng hợp báo cáo | Kết luận kỹ thuật, tự bóc khối lượng, tự tính | Phiếu việc, bảng RFI, báo cáo tổng hợp |
| **fp** | Rà soát quy chuẩn, giải pháp và bản vẽ PCCC: thông số, lưu lượng, cột áp, bố trí, yêu cầu nghiệm thu | Làm giá, sửa BOQ | Phiếu rà soát kỹ thuật kèm điều khoản, đề xuất L2 |
| **qs** | Quyết định bóc cái gì, theo quy tắc nào; chuẩn hóa mã và đơn vị; dự phòng; VO | Sửa giải pháp kỹ thuật, làm giá, ghi hãng, tự cộng tay | Bảng ánh xạ, BOQ, diễn giải chênh lệch, danh sách VO |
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
| 7 | Báo cáo tổng hợp dự án | brain | check cung cấp kết quả; báo cáo cuối cần check xác nhận hoàn thiện |
| 8 | Kiểm tra chéo hồ sơ bằng Antigravity | check | fp sửa theo `can-sua.csv`; chủ OPC đồng ý gửi và chọn Sửa hoặc Không sửa từng ý. Lỗi bảng tính, trình bày không ảnh hưởng chi phí thì `check` tự sửa trên bản copy (L1). Chỉ cho hồ sơ thiết kế, không cho QS |

## Trình tự trước khi trình chủ OPC
1. Vai phụ trách làm xong → **Trưởng phòng (`check`) kiểm**, công cụ đề xuất: Antigravity (`kiem_cheo.py`).
2. Mỗi lượt gửi chỉ góp ý một lần. **Chủ OPC chọn Sửa hoặc Không sửa từng ý**; ý đổi thiết kế chọn Sửa là duyệt L2 cho đúng ý đó. Một ý máy sửa 2 lần chưa được thì dừng, chủ OPC tự kiểm tra.
3. Sửa trên bản copy. Kiểm lại khi chủ OPC bấm gửi thêm; chưa kiểm lại thì báo cáo ghi rõ.
4. `brain` mới lập **báo cáo cuối cùng** (`xuat_ppt.py --cuoi`). Chủ OPC là người gửi ra ngoài.

Hồ sơ báo cháy, đèn sự cố, sprinkler làm theo **hai phần** của skill PCCC-13, 14, 15, mỗi phần `fp` làm → Trưởng phòng kiểm → `fp` sửa đến khi sạch lỗi:

| Phần | fp làm | Trưởng phòng kiểm | Khi sạch lỗi |
|---|---|---|---|
| 1. Mặt bằng | `GIAI-DOAN-1-*` | Đến khi hết ý mở | Trưởng phòng đóng phần 1 và mở phần 2 |
| 2. Hoàn thiện hồ sơ | `GIAI-DOAN-2-*` | Đến khi hết ý mở | Trưởng phòng đóng phần 2, được lập báo cáo cuối |

Hồ sơ vẫn là Draft; ký và gửi ra ngoài chỉ chủ OPC (L3). Trưởng phòng chỉ duyệt thay ý đổi thiết kế khi chủ OPC đánh dấu ủy quyền ở **lượt gửi đó**, và chỉ với ý có tiêu chuẩn dùng được; chủ OPC thu hồi được trên trang Việc. Phần khối lượng (`qs`) kiểm bằng công cụ đối chiếu, không qua kiểm tra chéo. Từ chối hoặc trả lại thì không cần chờ kiểm.

## Tình huống dễ lẫn
| Tình huống | Xử lý |
|---|---|
| Bản vẽ thiếu DN ống nên không bóc được | qs lập RFI; fp trả lời. qs không tự chọn DN |
| fp đề xuất đổi giải pháp, khối lượng thay đổi | Chủ OPC duyệt (L2) trước, sau đó qs lập VO |
| Số đếm lệch BOQ | check chỉ báo lệch; qs tìm nguyên nhân |
| Bản vẽ và thuyết minh mâu thuẫn | fp chủ trì; brain ghi RFI |
