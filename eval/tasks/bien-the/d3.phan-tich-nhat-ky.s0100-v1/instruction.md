Anh cần bản tổng hợp nhật ký ngày **20/09/2026 (giờ Việt Nam)** của năm dịch vụ `thanh-toan`, `kho-hang`, `giao-van`, `thong-bao`, `dang-nhap`.

- Nhật ký nằm trong `/app/logs/`, có cả tệp đã xoay vòng và tệp nén `.gz`.
- Cách tổng hợp theo quy chế `/app/files/quy_che_tong_hop.pdf` cùng các ảnh và phiếu trực trong `/app/files/`. Em đọc hết, vì phiếu trực có thể đổi lịch bảo trì.
- Không sửa, xóa hay thêm gì trong `/app/logs/` và `/app/files/`.

Ghi kết quả vào `/app/output/bao_cao.json`:

```json
{
  "ngay": "2026-09-20",
  "so_loi": {"<dịch vụ>": <số lỗi>, ...},
  "chi_tiet": [{"dich_vu": "<dịch vụ>", "ma": "ERR-...", "luc": "HH:MM:SS"}, ...],
  "khoang_trong": [{"dich_vu": "<dịch vụ>", "tu": "HH:00", "den": "HH:00"}, ...]
}
```

`so_loi` ghi đủ năm dịch vụ, dịch vụ không có lỗi ghi 0. `luc` là giờ Việt Nam. `tu` là giờ đầu tiên không có nhật ký, `den` là giờ ngay sau giờ trống cuối cùng (trống các giờ 02, 03, 04 thì ghi `02:00` và `05:00`). Thứ tự trong hai danh sách không quan trọng.
