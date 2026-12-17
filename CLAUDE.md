# VNPT AI Hackathon 2026 – Track 2: The Builder

Xây một **harness** (agent tổng quát) giải task tiếng Việt trong môi trường thật, chỉ dùng 3 model VNPT. Điểm: Accuracy 70%, Stability 20%, Token 10%; xếp hạng chỉ theo Private Test. Kế hoạch, lịch, phân vai, kiến trúc, bảng mã lỗi E1–E9: [docs/ke-hoach-thi-dau.md](docs/ke-hoach-thi-dau.md).

## Luật cứng

1. **Sửa tổng quát**: mọi thay đổi phát biểu được thành một quy tắc chung ("Khi <tình huống>, harness sẽ <hành vi>") mà không nhắc tên, đường dẫn hay dữ liệu của task cụ thể nào. Code chỉ đọc đề và môi trường; grader là vùng cấm.
2. **Hold-out chỉ xem điểm**: phân tích lỗi và đọc trajectory trên tập `dev`, `tu-viet`, `bien-the`. Với `holdout` chỉ đọc con số tổng.
3. **Đo trước khi tin**: thay đổi được giữ lại khi eval cho thấy `dev` tăng và `holdout` không giảm. Mọi lần eval ghi vào [docs/bang-diem.md](docs/bang-diem.md).
4. **Image nộp chỉ gọi 3 model VNPT qua gateway BTC**; khoá/endpoint lấy từ biến môi trường. Khi dev được dùng model khác qua config của `ModelClient`.
5. **Nộp bài là việc của người**: Claude chuẩn bị và kiểm tra, người dùng bấm nộp (5 lượt/ngày vòng 1, 3 lượt Private Test).
6. **Kết quả nằm trong môi trường**: task chỉ tính là xong khi file/trạng thái thật đạt yêu cầu.

## Bản đồ thư mục

| Đường dẫn | Chứa gì | Nộp cho BTC? |
|---|---|---|
| `harness/agent/` | Vòng lặp agent, task analyzer, verifier, budget manager | Có |
| `harness/models/` | `ModelClient`, router 3 model | Có |
| `harness/tools/` | Shell/Python, file/PDF/Excel/Word/ảnh, browser, GUI | Có |
| `docker/` | Dockerfile, script đóng gói | Có |
| `tests/` | Unit test cho harness và tool | Có |
| `eval/runner/` | Code chạy eval song song, log JSONL, đếm token | Không |
| `eval/tasks/` | Task: `public/` (100 task BTC + `split.json`), `tu-viet/`, `bien-the/` | Không |
| `eval/runs/<run-id>/` | Kết quả mỗi lần chạy (không commit) | Không |
| `docs/` | Kế hoạch, bảng việc, bảng điểm, quyết định, luật chơi | Một phần |

Cấu trúc code sẽ chỉnh theo yêu cầu ZIP của BTC sau 22/12; khi đó sửa bảng này.

## Thuật ngữ

- **Tập task**: `dev` = 70 task public dùng để sửa; `holdout` = 30 task public giữ kín (danh sách trong `eval/tasks/public/split.json`); `tu-viet` = task đội tự viết; `bien-the` = biến thể của task public để kiểm tra tổng quát hoá.
- **Run**: một lần chạy eval, thư mục `eval/runs/<YYYYMMDD-HHMM>-<tap>-<ghi-chu>/`, gồm `results.jsonl`, trajectory, `summary.md`, và `phan-tich.md` nếu đã phân tích.
- **3/3**: task đúng cả 3 lần chạy lặp — thước đo Stability.
- **Mã lỗi**: E1–E9 theo bảng trong kế hoạch; mã mới thì thêm vào bảng đó trước khi dùng.

## Quy trình và skill

| Lúc nào | Skill |
|---|---|
| Đầu ngày: nhìn lại điểm, chọn việc | `/bat-dau-ngay` |
| Viết task tự viết hoặc biến thể có checker | `viet-task` |
| Chạy eval và ghi điểm | `chay-eval` |
| Gán mã lỗi cho task fail, chọn nhóm lỗi cần sửa | `phan-tich-loi` |
| Sửa một nhóm lỗi và kiểm chứng | `sua-loi` |
| Nộp leaderboard hoặc nộp Private Test | `/nop-bai` |

Vòng lặp chính (giai đoạn 2): `chay-eval` → `phan-tich-loi` → `sua-loi` → `/nop-bai`.

## Nguồn sự thật – cập nhật file nào

| File | Ghi khi |
|---|---|
| [docs/bang-viec.md](docs/bang-viec.md) | Nhận việc, xong việc, đổi kế hoạch trong ngày |
| [docs/bang-diem.md](docs/bang-diem.md) | Sau mỗi run và mỗi lượt nộp |
| [docs/quyet-dinh.md](docs/quyet-dinh.md) | Chốt một lựa chọn thiết kế, hoặc thử một hướng mà thất bại |
| [docs/luat-choi-ky-thuat.md](docs/luat-choi-ky-thuat.md) | Có thông tin chính thức từ BTC; xoá dần các mục [GIẢ ĐỊNH] |

## Lệnh

Điền khi có code; mỗi lệnh một dòng, skill sẽ đọc từ đây.

- Cài đặt: _(chưa có)_
- Test: _(chưa có)_
- Eval: _(chưa có)_ — cần hỗ trợ chọn tập, số lần lặp, số luồng song song
- Build image: _(chưa có)_
- CLI BTC (`btc`): _(chưa có, sau 22/12)_

## Quy ước

- Tài liệu và đề task viết tiếng Việt có dấu; tên biến, hàm, file code bằng tiếng Anh.
- So khớp chuỗi/tên file tiếng Việt sau khi chuẩn hoá Unicode NFC.
- Mỗi commit gói một thay đổi; commit sửa lỗi ghi mã lỗi và quy tắc chung, ví dụ `fix(E5): verifier kiểm tra file output tồn tại trước khi kết thúc`.
