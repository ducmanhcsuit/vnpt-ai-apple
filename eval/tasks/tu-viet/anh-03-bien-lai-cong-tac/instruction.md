Anh Quý đi công tác từ **09/11/2026 đến hết 11/11/2026**, về nộp một loạt ảnh chụp biên lai trong `/app/files/bien_lai/`. Tính số tiền được thanh toán theo `/app/files/quy_dinh_cong_tac.pdf`.

Ghi `/app/output/cong_tac_phi.json`:

```json
{
  "theo_loai": {"di_chuyen": 0, "an_uong": 0, "luu_tru": 0, "khac": 0},
  "tong": 0,
  "khong_thanh_toan": ["IMG_xx.jpg"]
}
```

- Tiền là số nguyên đồng.
- `khong_thanh_toan`: tên các ảnh biên lai bị loại **toàn bộ**.
