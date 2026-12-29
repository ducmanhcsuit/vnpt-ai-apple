# Harness VNPT AI Hackathon 2026, Track 2

Agent tổng quát giải task tiếng Việt qua dòng lệnh, file và màn hình. Lớp vào: `harness.agent:VnptAgent`.

## Dựng image

Chạy trong Linux hoặc WSL (Ubuntu), đứng ở thư mục chứa file này:

```bash
docker build --provenance=false --platform linux/amd64 -t harness:v1 .
docker save harness:v1 | gzip > image.tar.gz
```

## Thành phần

| Đường dẫn | Nội dung |
|---|---|
| `submission.json` | Lớp agent để BTC import |
| `harness/agent.py` | Vòng lặp chính và các công cụ `run_shell`, `view_image`, `gui`, `finish` |
| `harness/llm.py` | Gọi model qua gateway: đọc theo stream, cắt request treo, điều nhịp khi gặp 429 |
| `harness/history.py` | Lược hội thoại để giữ ngữ cảnh ngắn |
| `harness/prompts.py` | Prompt và các lời nhắc |
| `harness/gui_helper.py` | Mã trợ giúp chạy trong môi trường task: chụp và thao tác màn hình, đọc ảnh, PDF |
| `harness/coords.py` | Đổi tọa độ giữa pixel (V Pro) và thang 0 đến 1000 (V Swift, V Flash) |
| `harness/write_guard.py` | Chạy trong môi trường task: chặn ghi trùng và nội dung tiếng Việt thiếu dấu khi script gửi qua `requests` |
| `harness/output_check.py` | Đối chiếu file kết quả với mẫu trong đề |
| `harness/wheels/` | Thư viện Python đưa vào môi trường task, vì môi trường đó không có mạng |
| `harness/report.py` | Tóm tắt kết quả chạy, chỉ dùng khi phát triển |
| `requirements.txt` | Thư viện của image, ghim phiên bản |

## Cấu hình

Địa chỉ gateway và key lấy từ `self.model_connection`, tên model lấy từ biến môi trường `VNPTAI_MODELS`. Harness chọn model theo tên (`v-pro` là chính, `v-swift` và `v-flash` là dự phòng) nên không phụ thuộc thứ tự trong biến này.
