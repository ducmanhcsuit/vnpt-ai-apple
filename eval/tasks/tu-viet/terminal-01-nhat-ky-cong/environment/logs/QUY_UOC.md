# Quy ước đọc nhật ký cổng API

- `gw1`: `<giờ UTC> <dịch vụ> <đường dẫn> <mã trạng thái> <thời gian>ms rid=<mã yêu cầu>`
- `gw2`: mỗi dòng một JSON, giờ Việt Nam.
- `gw3`: `<giây epoch>|<mã yêu cầu>|<dịch vụ>|<mã trạng thái>|<thời gian tính bằng giây>|<đường dẫn>`
- Một yêu cầu có thể được ghi ở nhiều máy, hoặc lặp lại ở chỗ xoay tệp. Cùng mã yêu cầu thì tính một lần.
- `/healthz` là lượt tự kiểm tra, không tính là yêu cầu.
- Bảo trì theo lịch ngày 03/12/2026: `thanh-toan` từ 02:00 đến trước 03:00 giờ Việt Nam. Yêu cầu của dịch vụ này trong khung đó không tính vào bất kỳ số liệu nào.
- Lỗi là mã trạng thái từ 500 trở lên. 404 và 429 không phải lỗi hệ thống.
- p95 tính theo thứ hạng gần nhất: sắp thời gian xử lý tăng dần, lấy phần tử thứ ceil(0,95 × n), đếm từ 1.
