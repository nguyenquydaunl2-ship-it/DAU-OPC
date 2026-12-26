# PCCC-QS-OPC

Công ty Một người (OPC) cho công việc phòng cháy chữa cháy (PCCC) và bóc tách khối lượng (QS).

```text
<thư mục cha>/
├── DAU-OPC/            kho Git này
│   └── my-opc-core/    quy tắc, biểu mẫu, công cụ, bộ nhớ (chỉ C0-C1)
└── projects/           dữ liệu dự án C2, NGOÀI Git
```

## Cài đặt một lần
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
   python my-opc-core/tools/dem_dxf.py ../projects/DA001/02_doi_chieu/tang1.dxf --anh-xa ../projects/DA001/02_doi_chieu/anh-xa.csv --khu-vuc "Tầng 1" --xuat ../projects/DA001/02_doi_chieu/ban-ve.csv
   ```
5. Copy `templates/checklist-boq-pccc.xlsx` sang dự án, nhập BOQ (không có giá), rồi đối chiếu.
   ```bash
   python my-opc-core/tools/doi_chieu.py ../projects/DA001/02_doi_chieu/ban-ve.csv ../projects/DA001/01_lam_viec/checklist-boq-pccc.xlsx --xuat ../projects/DA001/02_doi_chieu/ket-qua.csv
   ```
6. Ghi điểm chưa rõ vào sheet `RFI`, trình chủ OPC duyệt.

## Quy trình rà soát kỹ thuật (fp)
1. Copy `templates/ra-soat-ky-thuat-pccc.xlsx` sang `01_lam_viec/` của dự án, chọn hệ trong phạm vi.
2. Điền theo `roles/fp/quy-tac-ra-soat.md`, trị số yêu cầu lấy từ bản gốc của văn bản.
3. Kiểm phiếu và hiệu lực văn bản:
   ```bash
   python my-opc-core/tools/ra_soat_fp.py ../projects/DA001/01_lam_viec/ra-soat-ky-thuat-pccc.xlsx --xuat ../projects/DA001/04_draft/ton-tai.csv
   ```

## Công cụ
| Tệp | Việc |
|---|---|
| `tools/dem_dxf.py` | Đếm block, đo chiều dài theo layer (hiểu block động, block lồng) |
| `tools/doi_chieu.py` | Thiếu, trùng, sai đơn vị, lệch; vật tư phụ sót; công thức bị gõ đè |
| `tools/ra_soat_fp.py` | Kiểm phiếu rà soát kỹ thuật, thông số lệch giữa tài liệu, văn bản làm căn cứ |
| `tools/kiem_tra_hieu_luc.py` | Viện dẫn hết hiệu lực, bài học quá hạn |
| `tools/sao_luu.py` | Sao lưu `{TenDuAn}_{YYYYMMDD}_{HHMM}_BAK` có kiểm tra khớp |
| `tools/tao_du_an.py` | Tạo thư mục dự án ngoài Git |
| `tools/kiem_tra_kho.py` | Chặn tệp dự án và đơn giá trước khi commit |
| `tools/tao_checklist.py`, `tools/tao_ra_soat_fp.py` | Tạo lại mẫu Excel sau khi sửa danh mục |

## Giới hạn cần biết
- Chiều dài đo từ nét vẽ 2D: chưa gồm ống đứng, đoạn lên xuống. Bổ sung từ sơ đồ không gian.
- XREF không được đếm: cần Bind trước khi xuất DXF. Nét nằm trong block cũng không được đo chiều dài.
- PDF không đếm tự động. Số đếm từ PDF phải do người xác nhận.
- Công thức mẫu Excel đã kiểm bằng LibreOffice, chưa kiểm trên Microsoft Excel.
