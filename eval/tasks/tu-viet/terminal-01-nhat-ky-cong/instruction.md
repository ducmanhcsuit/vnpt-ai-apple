Sáng mai họp giao ban, anh cần số liệu cổng API của ngày **03/12/2026 (giờ Việt Nam)**.

Nhật ký của ba máy nằm trong `/app/logs/`, có cả tệp đã xoay và nén. Cách đọc và cách tính ghi trong `/app/logs/QUY_UOC.md`. Chỉ đọc, không sửa gì trong thư mục này.

Ghi `/app/output/bao_cao.json`:

```json
{
  "ngay": "2026-12-03",
  "dich_vu": {"<tên dịch vụ>": {"so_yeu_cau": 0, "so_loi": 0, "ty_le_loi": 0.0, "p95_ms": 0}},
  "gio_vuot_nguong": [{"dich_vu": "<tên dịch vụ>", "gio": "HH:00", "so_loi": 0}]
}
```

- `ty_le_loi` là phần trăm, làm tròn hai chữ số thập phân. `p95_ms` là số nguyên mili giây.
- `gio_vuot_nguong`: những giờ mà dịch vụ có từ 15 yêu cầu trở lên và tỷ lệ lỗi **trên** 5%.
