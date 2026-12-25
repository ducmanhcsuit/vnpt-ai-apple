# Checklist đóng gói Private Test

Đóng gói bằng `bash nop-bai/dong-goi.sh` (WSL, gốc repo): lệnh này tự kiểm mục 1, 4, 8 và 9, kết quả ở `build/nop-bai/`.

Mỗi mục cần bằng chứng là một lệnh đã chạy và output của nó. Khi [docs/luat-choi-ky-thuat.md](../../../docs/luat-choi-ky-thuat.md) có yêu cầu chính thức khác, sửa file này theo đó.

| # | Mục | Cách kiểm |
|---|---|---|
| 1 | Image build từ đầu thành công | Build không dùng cache từ commit đóng băng |
| 2 | Chạy được khi môi trường task không có mạng | Chạy 3 task đại diện (file, web, gui) với `allowed_hosts` bỏ PyPI và Debian, `VNPTAI_MODELS` theo thứ tự v-flash, v-swift, v-pro; đều đạt |
| 3 | Chỉ gọi 3 model VNPT qua gateway BTC | Tìm trong `harness/` mọi URL, endpoint, tên model; tất cả đến từ biến môi trường hoặc danh sách cho phép |
| 4 | Không có khoá hay bí mật trong image và ZIP | Tìm `key`, `token`, `secret`, file `.env` trong image và ZIP |
| 5 | Không có logic riêng cho task cụ thể | Tìm trong `harness/` mọi ID task, tên file đầu vào của task public, chuỗi trích từ đề |
| 6 | Không đụng tới grader | Tìm trong `harness/` mọi tham chiếu tới thư mục hoặc tiến trình chấm điểm |
| 7 | Budget thời gian hoạt động | Một task cố tình kéo dài: harness dừng và ghi output dự phòng trước 600 giây |
| 8 | Source code và tài liệu đủ theo quy định | Đối chiếu với mục "Nộp bài" của luật chơi |
| 9 | `code.zip` và `image.tar.gz` đúng quy định | `dong-goi.sh` chạy hết không báo HỎNG hay CHƯA NỘP ĐƯỢC |
| 10 | `bao_cao_ky_thuat.pdf` có trong `code.zip`, tối đa 5 trang, đủ 5 phần | Mở PDF trong ZIP; người dùng xác nhận thông tin đội |
| 11 | Drive mở quyền xem cho mọi người có liên kết; sha256 trên portal khớp | Tải lại hai file từ liên kết ở cửa sổ ẩn danh, chạy `sha256sum`, so với `build/nop-bai/sha256.txt` |
