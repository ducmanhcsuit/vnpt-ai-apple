Thủ kho chụp ba tờ kiểm kê viết tay gửi về: `/app/files/to_kiem_ke_1.jpg` đến `to_kiem_ke_3.jpg`. Đối chiếu với tồn sổ sách `/app/files/ton_so_sach.csv` rồi báo chênh lệch.

- Vật tư ghi chú hàng hỏng, bỏ thì số đếm coi như 0.
- Chênh lệch = số đếm trừ tồn sổ sách; giá trị = chênh lệch nhân đơn giá.

Ghi `/app/output/chenh_lech.json`, chỉ liệt kê vật tư có chênh lệch khác 0:

```json
{
  "chenh_lech": [{"ma": "VT-...", "chenh_lech": 0, "gia_tri": 0}],
  "tong_thieu": 0,
  "tong_thua": 0,
  "hang_hong": ["VT-..."]
}
```

`tong_thieu` là tổng giá trị các dòng thiếu (số âm hoặc 0), `tong_thua` là tổng giá trị các dòng thừa. Các số đều là số nguyên.
