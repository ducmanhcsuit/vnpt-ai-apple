# Báo cáo kỹ thuật: harness Track 2, The Builder

## 1. Thông tin đội

- Email đăng ký: **[ĐIỀN]**
- Tên đội: **[ĐIỀN]**
- Thành viên: **[ĐIỀN]**

## 2. Tổng quan harness

Harness là một agent tổng quát, dùng chung một vòng lặp và một bộ công cụ cho mọi loại task. Mã không chứa quy tắc riêng cho task nào.

### Luồng xử lý một task

1. **Chuẩn bị.** Đưa vào môi trường task một file trợ giúp và bốn thư viện Python (đọc Excel, ảnh, web), cài từ gói mang theo nên không cần mạng.
2. **Vòng lặp.** Mỗi bước, model nhận đề, hội thoại đã lược và chọn công cụ. Harness chạy công cụ trong môi trường task rồi trả kết quả về.
3. **Tự kiểm tra.** Lần gọi `finish` đầu tiên không kết thúc ngay: harness đưa lại đề và yêu cầu so kết quả đã lưu với từng yêu cầu. Harness cũng tự đối chiếu file kết quả với mẫu trong đề (thiếu file, thiếu khóa, sai kiểu).
4. **Kiểm soát thời gian.** Harness nhắc khi đã dùng nửa thời gian và khi còn khoảng 110 giây, để agent làm xong thao tác bắt buộc và ghi kết quả trước khi hết giờ. Gateway hỏng giữa chừng thì phần đã làm vẫn được giữ.

### Công cụ

| Công cụ | Dùng để |
|---|---|
| `run_shell` | Chạy lệnh trong môi trường task: đọc, ghi file, tính toán, gọi web app mà đề nêu |
| `view_image` | Xem ảnh hoặc trang PDF, có thể cắt và phóng to một vùng |
| `gui` | Chụp màn hình, bấm chuột, gõ phím. Chỉ có ở task màn hình |
| `finish` | Báo hoàn thành |

### Cách dùng các mô hình

- **V Pro** là model chính cho mọi bước, vì định vị nút trên ảnh màn hình chính xác hơn trong thử nghiệm của đội.
- **V Swift** và **V Flash** là dự phòng: gọi lỗi hai lần liên tiếp thì chuyển sang model kế tiếp. Riêng task màn hình là bốn lần, vì model dự phòng bấm kém chính xác hơn.
- Câu trả lời được đọc theo stream. Im lặng quá 12 giây thì gửi thêm một request dự phòng, giữ request cũ và dùng cái trả lời trước; câu trả lời dài vẫn đang chạy thì được chờ.
- Gặp mã 429 thì harness tự giảm nhịp gọi rồi nới dần.

### Làm việc với môi trường

- **Dòng lệnh và file.** Kết quả lệnh dài được cắt bớt, phần hội thoại cũ được rút gọn để giảm token. Harness báo ngay khi có file tạo nhầm chỗ hoặc file kết quả có giá trị rỗng.
- **Web app.** Khi một lần gửi biểu mẫu có kết quả không rõ ràng, harness nhắc xem trạng thái thật trước khi gửi lại, để không ghi trùng. Khi script Python gửi lại đúng nội dung đã ghi thành công, harness trả lại kết quả cũ thay vì ghi lần hai. Nội dung tiếng Việt viết thiếu dấu bị dừng trước khi gửi.
- **Màn hình.** Task màn hình chỉ được thao tác qua ảnh chụp, chuột và bàn phím. Harness chặn lệnh gọi thẳng máy chủ màn hình và những địa chỉ đề không nêu.

## 3. Thành phần bên ngoài

| Thành phần | Phiên bản | Giấy phép | Vai trò |
|---|---|---|---|
| Harbor | 0.27.0 | Apache-2.0 | Khung chạy agent theo quy định của BTC |
| openai (Python SDK) | 3.74.1 | Apache-2.0 | Gọi gateway |
| openpyxl | 3.1.5 | MIT | Đọc, ghi Excel trong môi trường task |
| pillow | 13.0.0 | MIT-CMU | Xử lý ảnh trong môi trường task |
| requests | 2.34.2 | Apache-2.0 | Gọi web app trong môi trường task |
| beautifulsoup4 | 4.15.0 | MIT | Đọc HTML trong môi trường task |

Bảy gói phụ thuộc của bốn thư viện cuối nằm cùng thư mục `harness/wheels/`: certifi (MPL-2.0), charset-normalizer, et_xmlfile, soupsieve, urllib3 (MIT), idna (BSD-3-Clause), typing_extensions (PSF-2.0).

Đội tự phát triển: vòng lặp, công cụ, prompt, lược hội thoại, đọc stream và điều nhịp, mã thao tác màn hình.

## 4. Kết quả vòng 1

Điểm vòng public: **[ĐIỀN điểm cuối]**. Tới 28/12/2026 điểm cao nhất là 89,6.

## 5. Cam kết

Đội cam kết harness chỉ dùng 3 mô hình do BTC cung cấp qua gateway của BTC, không dùng dịch vụ hay mô hình AI nào khác, và không ghi sẵn đáp án.
