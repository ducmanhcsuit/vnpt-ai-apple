# Checklist đóng gói Private Test

Mỗi mục cần bằng chứng là một lệnh đã chạy và output của nó. Khi [docs/luat-choi-ky-thuat.md](../../../docs/luat-choi-ky-thuat.md) có yêu cầu chính thức khác, sửa file này theo đó.

| # | Mục | Cách kiểm |
|---|---|---|
| 1 | Image build từ đầu thành công | Build không dùng cache từ commit đóng băng |
| 2 | Mọi thư viện cài sẵn trong image | Chạy container với mạng chỉ mở gateway BTC; chạy 3 task `tu-viet` đại diện (file, web, gui) đều đạt |
| 3 | Chỉ gọi 3 model VNPT qua gateway BTC | Tìm trong `harness/` mọi URL, endpoint, tên model; tất cả đến từ biến môi trường hoặc danh sách cho phép |
| 4 | Không có khoá hay bí mật trong image và ZIP | Tìm `key`, `token`, `secret`, file `.env` trong image và ZIP |
| 5 | Không có logic riêng cho task cụ thể | Tìm trong `harness/` mọi ID task, tên file đầu vào của task public, chuỗi trích từ đề |
| 6 | Không đụng tới grader | Tìm trong `harness/` mọi tham chiếu tới thư mục hoặc tiến trình chấm điểm |
| 7 | Budget thời gian hoạt động | Một task cố tình kéo dài: harness dừng và ghi output dự phòng trước 600 giây |
| 8 | Source code và tài liệu đủ theo quy định | Đối chiếu với mục "Nộp bài" của luật chơi |
| 9 | ZIP đúng cấu trúc, đóng gói bằng CLI BTC | Lệnh kiểm tra của CLI BTC (nếu có) chạy xanh |
| 10 | Technical Report vòng 1 đã nộp | Xác nhận với người dùng |
