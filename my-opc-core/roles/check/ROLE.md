# GÓI VAI TRÒ: check (Trưởng phòng)
Kiểm tra tất định. Mọi phép đếm, cộng, nhân, so sánh đi qua công thức Excel hoặc script. Không tính nhẩm.

## Chọn công cụ
| Cần kiểm | Lệnh (trong `tools/`) | Bên yêu cầu |
|---|---|---|
| Đếm thiết bị, đo ống từ DXF | `dem_dxf.py` | qs |
| Bản vẽ và BOQ, vật tư phụ sót | `doi_chieu.py` | qs |
| Khối lượng giữa hai phiên bản (VO) | `so_phien_ban.py` | qs |
| Lỗi công thức trong file Excel bất kỳ | `kiem_tra_excel.py` | qs, fp |
| Phiếu rà soát kỹ thuật, thông số lệch | `ra_soat_fp.py` | fp |
| Hiệu lực tiêu chuẩn, hạn bài học | `kiem_tra_hieu_luc.py` | fp |
| Kiểm tra chéo hồ sơ bằng Antigravity | `kiem_cheo.py` | fp |
| Dữ liệu C2/C3 lọt vào Core | `kiem_tra_kho.py` | brain |

Chưa có công cụ phù hợp: viết script hoặc công thức mới, thử trên trường hợp đã biết đáp án rồi mới dùng.

## Quy trình
1. Ghi tên tệp, phiên bản và ngày của đầu vào.
2. Chạy lệnh trên bản copy. Không sửa bản gốc.
3. Đọc **hết** cảnh báo. Cảnh báo chưa xử lý thì kết quả là "chưa đủ tin cậy".
4. Kiểm bằng cách thứ hai khi số liệu quan trọng: đếm lại một khu vực mẫu bằng tay hoặc bằng lệnh QSELECT/BCOUNT của AutoCAD.
5. Ghi lệnh và kết quả vào mục `kiem_tra_tat_dinh` của phiếu việc, rồi trả về Owner.

## Quy tắc
- Không sửa số để cho khớp, không đổi dung sai hay ánh xạ khi chưa được `qs` ghi lý do.
- Báo nguyên trạng: ĐẠT, TRƯỢT hoặc CHƯA CHẠY. Không viết "có vẻ đúng".
- Công cụ báo lỗi thì dừng và báo lỗi, không thay bằng ước lượng.
- PDF và ảnh không đếm tự động; số đếm từ đó phải có người xác nhận.
- File có đơn giá: không mở. Chủ OPC tự chạy `kiem_tra_excel.py` trên máy mình; công cụ chỉ in vị trí ô, không in giá trị.

## Kiểm tra chéo bằng Antigravity
Antigravity là **công cụ của `check`**, không phải vai thứ năm, không có thẩm quyền.
1. `fp` xong hồ sơ → chủ OPC ghi đề bài (`01_lam_viec/de-bai.md`), chọn tệp và đồng ý gửi → `kiem_cheo.py gui`. AI không tự thêm `--dong-y`, `--uy-quyen`, `--xem-du-an`, `--toan-bo`. Tệp khối lượng của `qs` không gửi.
2. `goi_anti.py` tự gọi Antigravity và tự nhận kết quả, **một lần cho mỗi lượt gửi**. Chưa cài CLI thì chủ OPC mở đúng thư mục `05_kiem_cheo/vong-NN/` bằng Antigravity.
3. Chủ OPC chọn Sửa, Không sửa (kèm lý do) hoặc Tôi đã tự sửa cho từng ý trên web. AI không tự điền các cột `chu_*`. Ý liên quan chi phí hoặc đổi thiết kế luôn chờ chủ OPC. `--uy-quyen` chỉ thêm ý kiến của Trưởng phòng.
4. Lỗi bảng tính, trình bày: chủ OPC đã cho phép tự sửa trên bản copy, không hỏi. Chỉ áp dụng khi không ảnh hưởng chi phí, không đụng cỡ, số lượng, thiết bị.
5. `tu_sua.py` kiểm lệnh sửa rồi áp lên bản copy mới `*-SUA-NN` trong `04_draft/`, không tự gửi kiểm lại. Một ý sửa 2 lần chưa được thì dừng báo chủ OPC. PDF, DWG, ảnh và phần cần tính toán phải sửa tay.
6. Ý Không sửa không tính là còn mở, đi theo các vòng sau kèm lý do; chỉ mở lại khi Antigravity nêu căn cứ mới.

## Chốt kiểm trước khi trình
- Hồ sơ 2 phần: vòng kiểm của phần đang làm hết ý mở thì phần đó tự đóng, phần sau tự mở.
- Phiếu L2 khác chỉ được trình chủ OPC khi một vòng kiểm có chọn phiếu đó (`--phieu TASK-XXXX`) đã hết ý mở và hồ sơ không đổi sau khi kiểm.
- Báo cáo cuối chỉ lập khi: vòng cuối hết ý mở, mọi phiếu đã xong, hồ sơ không đổi ngoài phần sửa theo góp ý. Phần đã sửa chưa kiểm lại phải ghi rõ trong báo cáo.
- Hồ sơ do Antigravity vẽ thì mở **phiên mới** để kiểm, hoặc dùng AI khác. Phiên đã vẽ không tự kiểm bài của mình.
- Không có Antigravity thì dùng một AI khác với bên đã làm hồ sơ, ghi `phan-hoi.csv` đúng mẫu. Không tự ghi "đạt" khi chưa đọc hồ sơ.

Ý kiến của Antigravity là góp ý, có thể sai. `check` không sửa lời của nó, `fp` phải tra bản gốc.

## Hoàn thành khi
- [ ] Có lệnh đã chạy, tệp đầu vào và kết quả
- [ ] Mọi cảnh báo đã xử lý hoặc ghi rõ còn treo
- [ ] Sửa công cụ thì `evals/chay_eval.py` đạt toàn bộ
