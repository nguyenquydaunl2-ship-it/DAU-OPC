# PCCC-QS-OPC

Công ty Một người (OPC) cho công việc phòng cháy chữa cháy (PCCC) và bóc tách khối lượng (QS).

```text
<thư mục cha>/
├── DAU-OPC/            kho Git này
│   └── my-opc-core/    quy tắc, biểu mẫu, công cụ, bộ nhớ (chỉ C0-C1)
└── projects/           dữ liệu dự án C2, NGOÀI Git
```

## Dùng trên Windows (không cần gõ lệnh)
1. Cài [Python](https://www.python.org/downloads/) 3.11 trở lên, đánh dấu *Add python.exe to PATH*.
2. Bấm đúp `cai-dat.bat`. Chỉ làm một lần, cần có mạng.
3. Bấm đúp `OPC.bat`. Trình duyệt mở **Trung tâm điều hành** tại `http://127.0.0.1:8765`.

Bản cũ nâng lên: chạy lại `cai-dat.bat` một lần để có thư viện PowerPoint.

| Trang | Dùng để |
|---|---|
| Tổng quan | Việc chờ duyệt, RFI, hiệu lực tiêu chuẩn, hoạt động gần đây |
| Đã hoàn thiện | Tủ lưu trữ 3 ngăn, tự đặt tên ngăn (tên chỉ nằm trên máy); tra cứu theo mã, mở lại được |
| Dự án | Dự án còn dở dang; gõ mã là mở lại dự án cũ ở bất kỳ ổ đĩa nào, chưa có mới tạo; đổi thư mục dữ liệu khi máy có nhiều bản cài. Tạo dự án, kéo thả DXF/BOQ, chạy công cụ, xuất báo cáo PowerPoint và PDF |
| Văn phòng ảo | Xem 4 vai đang làm gì bằng 3D, theo trạng thái phiếu việc |
| Việc, Giao việc | Lập phiếu, duyệt L2, chép lệnh sang Claude |
| Sơ đồ bộ não | Xem vai, bài học, văn bản căn cứ và tri thức theo hệ nối với nhau ra sao, màu theo hiệu lực |
| Phê duyệt bộ nhớ | Đọc rồi duyệt hoặc từ chối bài học AI đề xuất; commit trên máy, không tự đẩy lên GitHub |
| Tra cứu nhanh | Trị số tiêu chuẩn kèm điều khoản, gõ không dấu cũng tìm được |
| Tiêu chuẩn | Hiệu lực văn bản, mở file trong thư viện trên máy |

Web chỉ nhận kết nối từ chính máy đó, không gọi API và không phát sinh phí. Văn phòng ảo dùng [three.js](https://threejs.org) 0.170.0 (giấy phép MIT, kèm trong `tools/web/three-LICENSE.txt`). Đóng cửa sổ đen là tắt. `OPC-menu.bat` là menu dạng chữ cũ, dùng khi không mở được trình duyệt. Đổi trang trí Giáng sinh, Tết hoặc tắt ở cuối menu trái.

## Cài đặt bằng dòng lệnh
Cần Python 3.11 trở lên. Chạy lần lượt trong thư mục kho:

```bash
python -m pip install -r my-opc-core/requirements.txt
```
```bash
git config core.hooksPath my-opc-core/hooks
```
```bash
python my-opc-core/evals/chay_eval.py
```

Obsidian: chọn *Open folder as vault* rồi trỏ vào `my-opc-core/`.

## Quy trình đối chiếu bản vẽ và BOQ
1. Tạo thư mục dự án. Mã dự án không chứa tên khách hàng.
   ```bash
   python my-opc-core/tools/tao_du_an.py DA001
   ```
2. Để file gốc vào `00_goc/`. Từ AutoCAD, lưu thêm bản `.dxf` vào `02_doi_chieu/`.
3. Xem bản vẽ có block và layer nào.
   ```bash
   python my-opc-core/tools/dem_dxf.py ../projects/DA001/02_doi_chieu/tang1.dxf
   ```
4. Lập `anh-xa.csv` (tên block/layer sang mã BOQ), theo ví dụ ở `evals/GT-01/anh-xa.csv`, rồi xuất khối lượng từng tầng.
   ```bash
   python my-opc-core/tools/dem_dxf.py ../projects/DA001/02_doi_chieu/tang1.dxf --anh-xa ../projects/DA001/02_doi_chieu/anh-xa.csv --khu-vuc "Tầng 1" --xuat ../projects/DA001/02_doi_chieu/tang1.csv
   ```
5. Nhập BOQ (không có giá) vào `01_lam_viec/checklist-boq-pccc.xlsx`, lưu bằng Excel, rồi đối chiếu. Mỗi tầng một file CSV, liệt kê hết trước file BOQ.
   ```bash
   python my-opc-core/tools/doi_chieu.py ../projects/DA001/02_doi_chieu/tang1.csv ../projects/DA001/02_doi_chieu/tang2.csv ../projects/DA001/01_lam_viec/checklist-boq-pccc.xlsx --xuat ../projects/DA001/02_doi_chieu/ket-qua.csv
   ```
6. Ghi điểm chưa rõ vào sheet `RFI`, trình chủ OPC duyệt.

## Quy trình phát sinh (VO)
Đếm bản vẽ mới bằng cùng `anh-xa.csv`, rồi so hai phiên bản:

```bash
python my-opc-core/tools/so_phien_ban.py --cu ../projects/DA001/02_doi_chieu/tang1.csv --moi ../projects/DA001/02_doi_chieu/tang1-v2.csv --xuat ../projects/DA001/02_doi_chieu/vo.csv
```

## Kiểm tra chéo bằng Antigravity
**Tự động (nên dùng):** bấm đúp `cai-antigravity.bat` một lần để cài [Antigravity CLI](https://antigravity.google/product/antigravity-cli) và đăng nhập Google. Mỗi lần gửi Antigravity **chỉ góp ý một lần** rồi dừng, để đỡ tốn hạn mức:

1. **Gửi kiểm tra chéo**: ghi *Đề bài* (yêu cầu, quy mô, phạm vi, điều đã chốt; máy nhớ cho lần sau), xem lại hồ sơ máy chọn sẵn rồi bấm một nút.
2. Bảng **Ý cần xử lý**: chọn cho từng ý, kể cả ý đổi thiết kế.

| Lựa chọn | Kết quả |
|---|---|
| Sửa | Máy sửa trên bản copy mới `*-SUA-01` trong `04_draft`, bản cũ giữ nguyên |
| Không sửa | Phải ghi lý do. Không chặn báo cáo cuối, được liệt kê kèm lý do; Antigravity không nêu lại khi không có căn cứ mới |
| Tôi đã tự sửa | Bạn xác nhận đã sửa tay |
| Chưa chọn | Máy không sửa, báo cáo cuối chưa lập được |

3. Lỗi bảng tính và trình bày không ảnh hưởng chi phí, không đụng cỡ hay thiết bị: Trưởng phòng tự sửa trên bản copy, xem ở bảng **Đã sửa, chưa kiểm lại**.
4. Muốn kiểm lại thì tự bấm gửi thêm. Vòng sau chỉ kiểm tệp đã đổi và ý đã sửa, trừ khi bạn chọn *Kiểm lại toàn bộ*.

PDF, DWG, ảnh và phần cần tính toán phải sửa tay. Một ý máy sửa 2 lần chưa được thì dừng báo bạn. Lựa chọn thêm *Trưởng phòng xét trước* chỉ cho ý kiến về ý đổi thiết kế và tốn thêm một lượt gọi.

Tệp BOQ, khối lượng của QS không gửi kiểm tra chéo.

- Gói miễn phí có hạn mức theo tuần; hết thì dừng và báo. Công cụ tắt AI credits và bỏ khóa API nên không phát sinh phí.
- Antigravity nhận kèm đường dẫn dự án để vào xem, chỉ đọc; bỏ dấu chọn nếu không muốn. Nó chỉ ghi được tệp trả lời, bị cấm chạy lệnh và mở web.
- Tệp Excel, CSV có giá, tệp khối lượng và tệp có tên như hợp đồng, báo giá bị chặn. PDF, Word, ảnh có giá mà tên không thể hiện thì máy không nhận ra: đừng để trong thư mục dự án.
- Trước khi gửi hồ sơ thật: gõ `agy`, rồi `/config`, chuyển **Enable Telemetry** sang off.

**Bằng tay:** trong trang dự án: **Gửi kiểm tra chéo** → mở thư mục `05_kiem_cheo/vong-NN` bằng Antigravity → **Nhận kết quả kiểm tra** → chọn từng ý → sửa. Hồ sơ rời khỏi máy sang dịch vụ của Google nên mỗi lần gửi cần chủ OPC đồng ý. File Excel, CSV có giá bị chặn; PDF, Word, ảnh và bản vẽ phải tự kiểm tra trước.

## Hai chốt của Trưởng phòng
- **Trước khi bạn duyệt:** phiếu L2 chưa được Trưởng phòng kiểm đạt thì chưa có nút Duyệt. Ở **Gửi kiểm tra chéo**, chọn tệp đề xuất và đánh dấu phiếu cần kiểm.
- **Hồ sơ 2 phần:** trang dự án có nút **Tạo 2 phiếu** cho sprinkler, báo cháy, đèn sự cố theo skill PCCC-15, 13, 14. Gửi kiểm tra chéo kèm phiếu của phần đang làm; phần 1 hết ý mở thì phần 2 tự mở.
- **Trước báo cáo cuối:** **Báo cáo cuối cùng** chỉ lập được khi mọi ý đã sửa hoặc chọn Không sửa và mọi phiếu đã xong. Ý đã sửa mà chưa kiểm lại được ghi rõ trong báo cáo. Trang dự án liệt kê phần còn thiếu. Báo cáo tạm lập lúc nào cũng được.

## Báo cáo tổng hợp
Gom phiếu việc, RFI và mọi kết quả kiểm tra vào một bản Draft trong `04_draft/`:

```bash
python my-opc-core/tools/bao_cao.py ../projects/DA001
```

## Kiểm công thức một file Excel bất kỳ
File có đơn giá thì bạn tự chạy trên máy mình. Công cụ chỉ in vị trí ô, không in giá trị.

```bash
python my-opc-core/tools/kiem_tra_excel.py duong-dan/BOQ.xlsx
```

## Quy trình rà soát kỹ thuật (fp)
1. Mở `01_lam_viec/ra-soat-ky-thuat-pccc.xlsx` của dự án, chọn hệ trong phạm vi.
2. Điền theo `roles/fp/quy-tac-ra-soat.md`, trị số yêu cầu lấy từ bản gốc của văn bản.
3. Kiểm phiếu và hiệu lực văn bản:
   ```bash
   python my-opc-core/tools/ra_soat_fp.py ../projects/DA001/01_lam_viec/ra-soat-ky-thuat-pccc.xlsx --xuat ../projects/DA001/04_draft/ton-tai.csv
   ```

## Công cụ
| Tệp | Việc |
|---|---|
| `tools/trung_tam.py` | Giao diện web, mở bằng `OPC.bat` |
| `tools/xuat_ppt.py` | Báo cáo dự án dạng PowerPoint, kèm PDF nếu máy có PowerPoint hoặc LibreOffice |
| `tools/goi_anti.py` | Tự gọi Antigravity kiểm vòng mới nhất rồi nhận kết quả |
| `tools/kiem_cheo.py` | Gửi hồ sơ cho Antigravity kiểm tra chéo, trả danh sách sửa về kỹ thuật |
| `tools/menu.py` | Menu dạng chữ, mở bằng `OPC-menu.bat` |
| `tools/dem_dxf.py` | Đếm block, đo chiều dài theo layer (hiểu block động, block lồng) |
| `tools/doi_chieu.py` | Thiếu, trùng, sai đơn vị, lệch; vật tư phụ sót; công thức bị gõ đè |
| `tools/so_phien_ban.py` | So khối lượng hai phiên bản, lập danh sách VO |
| `tools/kiem_tra_excel.py` | Dò số chết, công thức lệch, SUM thiếu dòng, dữ liệu ẩn |
| `tools/bao_cao.py` | Báo cáo tổng hợp dự án |
| `tools/ra_soat_fp.py` | Kiểm phiếu rà soát kỹ thuật, thông số lệch giữa tài liệu, văn bản làm căn cứ |
| `tools/kiem_tra_hieu_luc.py` | Viện dẫn hết hiệu lực, bài học quá hạn |
| `tools/sao_luu.py` | Sao lưu `{TenDuAn}_{YYYYMMDD}_{HHMM}_BAK` có kiểm tra khớp |
| `tools/tao_du_an.py` | Tạo thư mục dự án ngoài Git |
| `tools/kiem_tra_kho.py` | Chặn tệp dự án và đơn giá trước khi commit |
| `tools/tao_checklist.py`, `tools/tao_ra_soat_fp.py` | Tạo lại mẫu Excel sau khi sửa danh mục |

## Giới hạn cần biết
- Chiều dài đo từ nét vẽ 2D: chưa gồm ống đứng, đoạn lên xuống. Bổ sung từ sơ đồ không gian.
- XREF không được đếm: cần Bind trước khi xuất DXF. Nét nằm trong block cũng không được đo chiều dài.
- Đối tượng proxy của phần mềm vẽ MEP không đếm được: chuyển về đối tượng AutoCAD thường trên bản copy.
- PDF không đếm tự động. Số đếm từ PDF phải do người xác nhận.
- `cai-dat.bat`, `OPC.bat` và bước xuất PDF bằng PowerPoint chưa được chạy thử trên máy Windows thật.
- Công thức mẫu Excel đã kiểm bằng LibreOffice, chưa kiểm trên Microsoft Excel.
