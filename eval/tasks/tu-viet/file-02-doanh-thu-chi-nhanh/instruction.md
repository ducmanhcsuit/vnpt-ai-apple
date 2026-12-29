Bốn chi nhánh gửi số liệu bán hàng về, mỗi nơi một kiểu tệp, nằm trong `/app/files/chi nhánh/`. Nhờ bạn gộp thành báo cáo doanh thu **quý IV/2026** theo `/app/files/huong_dan.txt`. Giữ nguyên các tệp gốc.

1. `/app/output/doanh_thu.csv` (UTF-8, phân cách bằng dấu phẩy, có tiêu đề) gồm các cột `chi_nhanh,thang,nhom_hang,doanh_thu`:
   - `chi_nhanh` là tên tệp không có đuôi (`Hà Nội`, `Đà Nẵng`, `Cần Thơ`, `Hải Phòng`), `thang` dạng `2026-10`, `nhom_hang` là tên chuẩn đầy đủ, `doanh_thu` là số nguyên đồng.
   - Chỉ ghi những tổ hợp có phát sinh chứng từ trong kỳ.
2. `/app/output/tom_tat.json`:

```json
{"tong_doanh_thu": 0, "theo_chi_nhanh": {"Hà Nội": 0, "Đà Nẵng": 0, "Cần Thơ": 0, "Hải Phòng": 0}, "chi_nhanh_cao_nhat": "<tên chi nhánh>"}
```
