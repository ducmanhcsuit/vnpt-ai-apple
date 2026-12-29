Đọc biên bản họp `/app/files/bien_ban_hop_so_14.pdf` và bản đính chính `/app/files/dinh_chinh_bien_ban_14.pdf`, rồi lập danh sách việc **còn phải làm** mang mã `14-xx` để chị Ly theo dõi.

Ghi `/app/output/viec.json`:

```json
{
  "cuoc_hop": 14,
  "viec": [{"ma": "14-xx", "nguoi": "<họ tên người chịu trách nhiệm, không ghi Ông/Bà>", "han": "YYYY-MM-DD"}],
  "viec_theo_nguoi": {"<họ tên>": <số việc>}
}
```

Hạn phải quy ra ngày cụ thể, đã tính cả nội dung đính chính. `viec_theo_nguoi` chỉ gồm người có việc trong danh sách.
