Chị Hạnh bên nhân sự cần chốt tiền tăng ca tháng **11/2026** của kho trung tâm.

Trong `/app/files/` có bảng quẹt thẻ `chấm công tháng 11.csv`, `danh sách nhân viên.xlsx` và quy định `quy_dinh_tang_ca.pdf`. Tính theo đúng quy định, không sửa các tệp gốc.

Ghi hai tệp CSV (UTF-8, phân cách bằng dấu phẩy, có dòng tiêu đề):

- `/app/output/tang_ca.csv` với các cột `ma_nv,gio_ngay_thuong,gio_cuoi_tuan,tien_tang_ca`: mỗi nhân viên đang làm một dòng. Số giờ ghi dạng thập phân, dùng dấu chấm (ví dụ `12.25`), không có giờ nào thì ghi `0`. Tiền là số nguyên đồng.
- `/app/output/thieu_du_lieu.csv` với các cột `ma_nv,ngay`: mỗi ngày công thiếu giờ vào hoặc giờ ra của nhân viên đang làm một dòng, ngày ghi dạng `YYYY-MM-DD`.
