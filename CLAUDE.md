# VNPT AI Hackathon 2026 – Track 2: The Builder

Xây một **harness** (agent tổng quát) giải task tiếng Việt trong môi trường thật, chỉ dùng 3 model VNPT. Điểm: Accuracy 70%, Stability 20%, Token 10%; xếp hạng chỉ theo Private Test. Kế hoạch, lịch, phân vai, kiến trúc, bảng mã lỗi E1–E9: [docs/ke-hoach-thi-dau.md](docs/ke-hoach-thi-dau.md).

## Luật cứng

1. **Sửa tổng quát**: mọi thay đổi phát biểu được thành một quy tắc chung ("Khi <tình huống>, harness sẽ <hành vi>") mà không nhắc tên, đường dẫn hay dữ liệu của task cụ thể nào. Code chỉ đọc đề và môi trường; grader là vùng cấm.
2. **Không sửa để lấy điểm public**: được đọc và phân tích lỗi trên mọi tập, nhưng lỗi ở task public chỉ dùng để tìm ra quy tắc chung. Thay đổi phải có lợi trên `tu-viet` và `bien-the`, là các task không trùng dữ liệu với bộ public.
3. **Đo trước khi tin**: thay đổi được giữ lại khi eval cho thấy nhóm lỗi cần sửa giảm và tổng điểm `tu-viet` + `bien-the` không giảm. Mọi lần eval ghi vào [docs/bang-diem.md](docs/bang-diem.md).
4. **Image nộp chỉ gọi 3 model VNPT qua gateway BTC**; khoá/endpoint lấy từ biến môi trường. Khi dev được dùng model khác qua config của `ModelClient`.
5. **Nộp bài là việc của người**: Claude chuẩn bị và kiểm tra, người dùng bấm nộp (5 lượt/ngày vòng 1, 3 lượt Private Test).
6. **Kết quả nằm trong môi trường**: task chỉ tính là xong khi file/trạng thái thật đạt yêu cầu.

## Bản đồ thư mục

Gốc repo cũng là gốc kit BTC (bản `public-100`): mọi lệnh `track2` chạy từ đây. File của BTC giữ nguyên từng byte: `track2` đối chiếu checksum, lượt chạy trên task bị sửa sẽ 0 điểm. Lỡ sửa thì chép lại từ kit gốc `docs/vnptai-track2-kit-public-100.zip`.

| Đường dẫn | Chứa gì | Của ai |
|---|---|---|
| `track2.json`, `RELEASE`, `CHECKSUMS.json`, `IMAGES.txt`, `pyproject.toml`, `track2/`, `README.md` | Cấu hình chuẩn, lệnh `track2`, hướng dẫn kit | BTC, không sửa |
| `tasks/public/`, `tasks/examples/` | 100 task public (không có bộ chấm); 6 task ví dụ có bộ chấm và lời giải mẫu | BTC, không sửa |
| `harness/` | Harness, lớp vào là `harness.agent:VnptAgent`. `agent.py`: vòng lặp và công cụ; `llm.py`: gọi model, điều nhịp; `history.py`: lược hội thoại; `prompts.py`: prompt; `gui_helper.py`: thao tác màn hình; `write_guard.py`: chặn ghi trùng và thư không dấu, chạy trong container; `output_check.py`: đối chiếu file kết quả với đề; `report.py`: tóm tắt job | Đội |
| `tests/` | Test offline cho harness | Đội |
| `nop-bai/` | Dockerfile, `submission.json`, README, báo cáo kỹ thuật và script đóng gói vòng 2 | Đội |
| `eval/` | Script đánh giá: `check_gui.py`, `timing.py`, `show_steps.py`, `rerun_gui.sh` | Đội |
| `eval/tasks/` | Task của đội, theo định dạng kit BTC: `tu-viet/`, `bien-the/` | Đội |
| `eval/runs/<run-id>/` | Ghi chú của đội về mỗi run (không commit) | Đội |
| `jobs/<run-id>/` | Kết quả thô do `track2` ghi (không commit) | Không sửa sau khi chạy |
| `docs/` | Kế hoạch, bảng việc, bảng điểm, quyết định, luật chơi, tiến độ; tài liệu API và kit gốc của BTC | Đội |

## Thuật ngữ

- **Tập task**: `dev` = cả 100 task public (danh sách trong `eval/split.json`; các bảng điểm trước 29/12/2026 còn chia 70 `dev` / 30 `holdout`, tập `holdout` đã bỏ theo QD-023); `tu-viet` = 20 task tổng hợp đội tự viết, có bộ chấm, sinh bằng `eval/gen_tong_hop.py`, dùng để đo tổng quát hoá; `bien-the` = biến thể của task public để kiểm tra tổng quát hoá.
- **Run**: một lần chạy eval, run ID `<YYYYMMDD-HHMM>-<tap>-<ghi-chu>`. Kết quả thô ở `jobs/<run-id>/`, mỗi lượt có `result.json`, `agent/trajectory.json`, `verifier/`. Ghi chú của đội ở `eval/runs/<run-id>/`: `summary.md`, và `phan-tich.md` nếu đã phân tích. Không ghi gì vào `jobs/`, vì thể lệ cấm sửa thư mục job sau khi chạy.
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
| [docs/tien-do.md](docs/tien-do.md) | Đổi bản harness, hoặc dừng giữa chừng và cần bàn giao việc dở |
| [docs/quyet-dinh.md](docs/quyet-dinh.md) | Chốt một lựa chọn thiết kế, hoặc thử một hướng mà thất bại |
| [docs/luat-choi-ky-thuat.md](docs/luat-choi-ky-thuat.md) | Có thông tin chính thức từ BTC; xoá dần các mục [GIẢ ĐỊNH] |

## Lệnh

Mỗi lệnh một dòng, skill đọc từ đây. Chạy trong Linux hoặc WSL (Ubuntu 24.04), đứng ở gốc repo, Docker đang bật, key nằm trong `.env.team`.

- Cài đặt trên Linux: `python3 -m venv .venv && .venv/bin/pip install .`
- Cài đặt trong WSL: `python3 -m venv ~/.venvs/track2 && ln -s ~/.venvs/track2 .venv && .venv/bin/pip install .` (venv phải nằm trong ổ Linux, vì WSL đọc file nhỏ trên ổ C chậm hơn vài trăm lần)
- Kiểm máy: `.venv/bin/track2 doctor`
- Test: `.venv/bin/python tests/test_harness.py` (offline, không cần key hay Docker)
- Eval: `.venv/bin/track2 run -p <task hoặc thư mục task> --agent-import-path harness.agent:VnptAgent --job-name <run-id> -n <số lượt song song> -k <số lần lặp>`; chọn task bằng `-i '*<tên task>'`
- Xem một run: `.venv/bin/python -m harness.report jobs/<run-id>`; từng bước: `.venv/bin/python eval/show_steps.py jobs/<run-id> <đầu tên task>`; thời gian: `.venv/bin/python eval/timing.py jobs/<run-id>`
- Batch chính thức (đủ 100 task public): `.venv/bin/track2 batch run --batch-id <mã> --agent-import-path harness.agent:VnptAgent -n 2`; bị đứt thì `.venv/bin/track2 batch resume <mã>`
- Đóng gói: `.venv/bin/track2 submit pack <mã>` tạo `batch_<mã>.zip` để người dùng tải lên cổng nộp bài
- Đóng gói vòng 2: `bash nop-bai/dong-goi.sh` (chạy bash trong WSL) tạo `code.zip`, `image.tar.gz` và `sha256.txt` trong `build/nop-bai/`

## Quy ước

- Tài liệu và đề task viết tiếng Việt có dấu; tên biến, hàm, file code bằng tiếng Anh.
- So khớp chuỗi/tên file tiếng Việt sau khi chuẩn hoá Unicode NFC.
- Mỗi commit gói một thay đổi; commit sửa lỗi ghi mã lỗi và quy tắc chung, ví dụ `fix(E5): verifier kiểm tra file output tồn tại trước khi kết thúc`.
