## BOQ sprinkler hay sót đầu phun dự phòng
```yaml
id: BH-QS-001
muc_bao_mat: C0
loai_can_cu: tcvn
van_ban: ["TCVN 7336:2021"]
ngay_kiem_chung: 2026-12-26
ra_lai: 2027-12-26
nguoi_duyet: ""
```
- **Tình huống:** BOQ chỉ có số đầu phun đếm trên mặt bằng.
- **Cách làm đúng:** thêm dòng CCN-SPKDP: 3 cái khi hệ dưới 100 đầu, 10 cái khi dưới 1000 đầu, 15 cái khi từ 1000 đầu trở lên. Hỏi fp về phần dự trữ phục vụ thử nghiệm.
- **Vì sao:** 5.1.12 TCVN 7336:2021 bắt buộc có đầu phun dự phòng, không thể hiện trên mặt bằng nên đếm DXF không ra.
- **Đã kiểm chứng bằng:** đọc trực tiếp điều 5.1.12; danh mục BOQ đã có mã này để công cụ báo sót.
- **Không áp dụng khi:** hồ sơ mời thầu ghi rõ chủ đầu tư tự cấp.
