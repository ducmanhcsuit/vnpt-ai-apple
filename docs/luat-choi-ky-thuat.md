# Luật chơi kỹ thuật

Chỉ ghi thông tin **chính thức** từ BTC, kèm nguồn (tài liệu, buổi khai mạc, trả lời hỏi đáp). Khi một mục [GIẢ ĐỊNH] trong [kế hoạch](ke-hoach-thi-dau.md) được xác nhận hoặc bác bỏ, ghi ở đây rồi sửa kế hoạch.

Nguồn, đều nằm trong `docs/`:

- **[API]** `VNPT-AI-Hackathon-2026_LLM-API-Integration_v1.2.pdf`, ngày 24/12/2026. So với v1.0 chỉ thêm mục 3.8 (hạn mức) và sửa cách xử lý mã 429.
- **[NỘP]** `Tài_liệu_mô_tả_phương_thức_nộp_bài_Track_2_The_Builder_Vòng_2.pdf`, phiên bản 1.0, 12/2026.

## Hạn mức gọi model

| | Vòng 1 và khi đội tự chạy [API 3.8] | Vòng 2 [NỘP 6.3] |
|---|---|---|
| Phạm vi | Cả đội, mọi task song song dùng chung | Riêng từng task |
| Request/phút | 20, chung cả 3 model | 30, chung cả 3 model |
| Token/phút | 200.000; V Flash 80.000, V Swift 66.700, **V Pro 53.300** | 300.000, chung cả 3 model |
| Token/ngày | 150 triệu; V Flash 60, V Swift 50, **V Pro 40 triệu** | không nêu |
| Request đồng thời | không nêu | 5 |

- Vượt hạn mức thì gateway trả 429. Hạn mức vòng 1 đặt lại sau mỗi phút: gặp 429 thì chờ sang phút kế tiếp [API 3.8].
- Vòng 2, **BTC không chạy lại task** vì lỗi gateway (429, 5xx, mất kết nối) hay hết giờ. Thời gian chờ và gọi lại tính vào thời gian của task [NỘP 6.3].
- Token tính điểm lấy từ phản hồi thành công; request lỗi 429, 5xx hay mất kết nối không tính [NỘP 6.3].

## Giao diện Harness ↔ Environment ở vòng 2

- Harness chạy trong container riêng cho mỗi task, uid 65534, không có mạng ngoài. File hệ thống chỉ đọc, trừ `/tmp` (1 GB), `/work` (1 GB, là HOME) và `self.logs_dir` [NỘP 6.1].
- Vẫn phải ghi `trajectory.json` vào `self.logs_dir` [NỘP 6.1].
- `VNPTAI_MODELS` theo thứ tự `v-flash`, `v-swift`, `v-pro`; `model_connection.model_id` là `v-flash`. Harness phải chọn model theo tên, không theo vị trí [NỘP 6.1].
- Gateway chỉ nhận `POST /v1/chat/completions` và `GET /v1/models` [NỘP 6.1].
- **Môi trường task không có mạng ngoài, kể cả PyPI và Debian.** Công cụ cần thêm thì đóng sẵn trong image harness rồi đưa vào bằng `upload_file` hoặc `upload_dir` [NỘP 6.2].
- `exec` trong môi trường task chạy bằng root [NỘP 6.2].
- **Task GUI chỉ được làm qua màn hình**; làm cách khác là vi phạm thể lệ và bị gỡ khỏi bảng kết quả [NỘP 6.2, 9].

## Tài nguyên khi chấm

- Container harness: 2 vCPU, 4 GB RAM; dữ liệu trong `/tmp` và `/work` tính vào RAM [NỘP 6.1].
- Thời gian mỗi task theo `task.toml`, như vòng public [NỘP 6.1].

## Nộp bài vòng 2

- **Chỉ nhận ngày 31/12/2026, từ 00:00 đến 23:59**, tối đa 3 lần, chỉ tính lần cuối [NỘP 1].
- Nộp hai file qua Google Drive (chia sẻ "Bất kỳ ai có đường liên kết"), rồi điền liên kết và sha256 từng file trên portal. Sau khi nộp không xóa hay thay file [NỘP 8].
- `code.zip` (tối đa 1 GB) có ở gốc: `submission.json`, mã harness, `Dockerfile`, `requirements.txt` hoặc `pyproject.toml`, `README.md` (cách dựng image), `bao_cao_ky_thuat.pdf` [NỘP 2].
- `submission.json`: `{"agent_import_path": "harness.agent:VnptAgent"}` (giá trị của đội) [NỘP 3].
- Báo cáo kỹ thuật tối đa 5 trang: thông tin đội (email đăng ký, tên đội, thành viên), tổng quan harness, thành phần bên ngoài (tên, phiên bản, giấy phép), điểm vòng public, cam kết [NỘP 4].
- `image.tar.gz` tối đa 2 GB, đúng 1 image, `linux/amd64`, Python 3.12, `harbor==0.27.0`, có `WORKDIR`, không dùng `VOLUME`, tên không bắt đầu bằng `btc-` hay `doi/`; uid 65534 phải đọc được mã [NỘP 5].
- Mọi file trong thư mục gói harness phải giống hệt nhau giữa ZIP và image [NỘP 2].
- Không để key hay `.env.team` lọt vào ZIP hoặc image [NỘP 2].
- Lệnh tự kiểm image với đúng giới hạn vòng 2: [NỘP 7].

## Cách chấm

_(chưa có tài liệu chính thức về công thức Stability và Token Efficiency)_
