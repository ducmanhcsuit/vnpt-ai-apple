Văn thư nghỉ ốm, nhờ bạn lập sổ phân loại **toàn bộ** công văn đến đã scan trong `/app/files/cong_van/` (tên tệp không theo thứ tự).

Quy định tiếp nhận ở ảnh `/app/files/quy_dinh.png`. Chỉ đọc, không đổi tên hay sửa tệp gốc.

Ghi `/app/output/so_cong_van.csv` (UTF-8, dấu phẩy, có tiêu đề), mỗi công văn một dòng:

- `so_den`: số trên dấu ĐẾN
- `don_vi`: đơn vị xử lý, ghi đúng tên trong quy định
- `muc_do`: `Thường`, `Khẩn` hoặc `Hỏa tốc` (văn bản không ghi mức độ là `Thường`)
- `han_xu_ly`: dạng `YYYY-MM-DD`; để trống nếu không có hạn xử lý
