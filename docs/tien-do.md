# Tiến độ (cập nhật 29/12/2026)

## Harness 0.3.15: đổi model khi 429 kéo dài, sửa tọa độ của model dự phòng, CHƯA commit (29/12/2026)

Xem QD-020, QD-021, QD-022 trong [quyet-dinh.md](quyet-dinh.md). V Pro bị 429 từ khoảng 14:55 ngày 29/12. Việc tiếp theo khi V Pro chạy lại: ba bài GUI dev bằng 0.3.15, rồi batch `b0007` đủ 100 bài với `-n 1`.

`nop-bai/dong-goi.sh` đã chạy hết trên Linux (trước đó báo hỏng oan do thứ tự `sort`), gói thử dựng từ 0.3.13. Còn thiếu cho 31/12: `bao_cao_ky_thuat.pdf` với thông tin đội, đóng gói lại từ bản chốt.

## Harness 0.3.13: soát chữ không dấu trong cả script trước lần ghi đầu, test offline đạt, CHƯA đo trên gateway (29/12/2026)

Xem QD-019 trong [quyet-dinh.md](quyet-dinh.md). Các việc đo còn nợ của 0.3.12 dưới đây nay làm trên bản này.

## Harness 0.3.12: sửa các lỗi tìm được khi review 0.3.9–0.3.11, test offline đạt, CHƯA đo trên gateway (29/12/2026)

Xem QD-018 trong [quyet-dinh.md](quyet-dinh.md). Việc tiếp theo: phát lại ca `mcDXdUa` trên máy có job cũ, rồi đo xen kẽ trên `dev` với `HARNESS_GUI_STICK=2` và với `HARNESS_ACT_FIRST=0` để tách hai thay đổi của QD-017, sau đó mới đo `holdout`.

## Harness 0.3.11: hai sửa đổi cho E7, test offline đạt, CHƯA đo trên gateway (28/12/2026)

Xem QD-017 trong [quyet-dinh.md](quyet-dinh.md). Việc tiếp theo: đo xen kẽ từng thay đổi với bản trước trên các bài GUI của `dev`, mỗi bên ít nhất 3 lượt, rồi `dev` và `holdout`.
## Harness 0.3.17: đã đo, đề nghị dùng cho `b0007` (29/12/2026)

Nhánh `harness-0.3.16`: `1ca8963` là bản 0.3.16 (ghép `harness-0.3.15` của máy Linux), `e01471e` là bản 0.3.17 (thêm ba phần của QD-025). Chưa push. Từ đây không thêm tính năng.

| Run | Kết quả |
|---|---|
| Ba bài GUI, 0.3.16, V Pro | 2/3 |
| 20 task tổng hợp, 0.3.16 | 17/20 |
| 20 task tổng hợp, 0.3.17 | 16/20 |

Việc tiếp theo:
1. Người dùng chọn bản cho `b0007`. V Pro hôm nay đã dùng khoảng 19,8 triệu token (mọi run ngày 29/12, chủ yếu key thứ hai), phần còn lại của 40 triệu không đủ cho một batch khoảng 26 triệu, nên mở khi hạn mức ngày được cấp lại.
2. Lỗi còn lại nhiều nhất là E7 ở bài GUI (5/6 lượt GUI trên task tổng hợp hết giờ), chờ nhịp 255–358 giây mỗi lượt.
3. Gộp tài liệu: `docs/` ở cây chính (nhánh `harness-0.2.7`, chưa commit) có QD-023, QD-024; `docs/` trên nhánh `harness-0.3.16` có QD-018 đến QD-022.

Từ 29/12 không còn tập `holdout`, xem QD-023.

## Harness 0.3.8: 0.3.2 cộng ba quy tắc ngắn, đo xen kẽ `bien-the` 10/12 so với 11/12 của 0.3.2, chưa chốt (27/12/2026)

Nhánh `harness-0.3.8`, tách từ `main`; thư mục `harness/` và `tests/` lấy lại từ 0.3.4 (0.3.2 cộng hai quy tắc), thêm quy tắc không tạo bản ghi thử. Xem QD-014 trong [quyet-dinh.md](quyet-dinh.md). Phân tích: `eval/runs/20261227-1258-bien-the-ab-h038-h032/phan-tich.md`. Việc tiếp theo: đo xen kẽ với 0.3.2 trên các bài web của `dev`, rồi `holdout`.

## Harness 0.3.7: giữ trọn ghi chú đọc ảnh, đo xen kẽ `bien-the` 7/12 so với 9/12 của 0.3.2, không giữ (27/12/2026)

Nhánh `harness-0.3.7`, tách từ 0.3.6, xem QD-013 trong [quyet-dinh.md](quyet-dinh.md). Phân tích: `eval/runs/20261227-0243-bien-the-ab-h037-h032/phan-tich.md`.

## Harness 0.3.6: sửa đọc lệch ảnh và tạo bản ghi thử, đo `bien-the` 9/12, chưa giữ (26/12/2026)

Nhánh `harness-0.3.6`, tách từ 0.3.5, xem QD-012 trong [quyet-dinh.md](quyet-dinh.md). Nguồn lỗi: run `20261226-1815-bien-the-h035` (8/12). Dải tên tệp dưới ảnh đã chạy thử bằng ImageMagick thật trong image môi trường của BTC. Đo `bien-the`: 9/12 (0.3.2 được 9/12, 0.3.5 được 8/12), cả ba lượt sai đều hết giờ khi gateway nghẽn (`20261227-0113-bien-the-h036`).

## Harness 0.3.5: đã gộp `main` với 0.3.4, đo `bien-the` 8/12, chưa giữ (26/12/2026)

Nhánh `harness-0.3.5`, xem QD-011 trong [quyet-dinh.md](quyet-dinh.md). QD-006, QD-008, QD-009 đang nằm ở bản chưa commit của cây chính. Đo `bien-the`: 8/12 (0.3.2 được 9/12), ba lượt sai do đọc nhầm ảnh, một do tạo đơn thử (`20261226-1815-bien-the-h035`).

## Harness 0.3.4: đã thêm hai quy tắc, test offline đạt, CHƯA đo trên gateway (26/12/2026)

Nhánh `harness-0.3.4`, tách từ 0.3.2, chỉ đổi prompt. Hai quy tắc:
- E2: khi viết nội dung tiếng Việt gửi đi hoặc ghi ra, harness viết đủ dấu và chép nguyên văn dòng mẫu của đề. Lấy lại đúng một dòng từ 0.2.9, không lấy các thay đổi khác của bản đó.
- E10: khi dữ liệu có nhiều múi giờ, harness đổi thẳng sang múi giờ đề yêu cầu bằng độ lệch cố định, không dùng múi giờ của máy, và in giờ gốc cạnh giờ đã đổi để soát.

Nguồn lỗi: run `20261226-1212-bien-the-h032` (9/12). Việc tiếp theo: khi có hạn mức mới, đo `bien-the` 4 task × 3 lần so với 9/12, rồi `dev` và `holdout`, sau đó mới quyết định giữ hay bỏ. Số 0.3.3 thuộc bản thử GUI, chưa giữ, không nằm trong bản này.

## Harness 0.2.9: đã đo, CHƯA chốt giữ hay bỏ, chưa commit (25/12/2026)

Sửa E3 qua `curl -X POST -L` và E2 (viết thư không dấu). 6 task ví dụ BTC đúng 6/6 (`20261225-0751-vi-du-h029`). `bien-the` 10/12 → 9/12 (`20261225-0650-bien-the-h029`): đơn hàng B2B 1/3 → 3/3, nhưng nhật ký 3/3 → 1/3 và bảo hành 3/3 → 2/3. Ba lượt fail không có dấu hiệu do sửa đổi mới, nhưng mẫu nhỏ nên chưa loại trừ được. Việc tiếp theo: chạy lặp thêm hai task bị giảm rồi quyết định. Xem `eval/runs/20261225-0650-bien-the-h029/phan-tich.md`.

## Harness 0.2.8: đã đo trên biến thể, chốt giữ, QD-003 (24/12/2026)

`bien-the`: 9/12 → 10/12 lượt đúng, 3/3 từ 2/4 → 3/4, token 5,04 → 5,18 triệu (`20261224-1911-bien-the-h028`). Đã sửa E10: tính bằng script từ dữ liệu gốc và in từng dòng để soát; nhắc khi file JSON kết quả có giá trị rỗng. Chưa đo `dev`/`holdout`. Lỗi còn lại: E3 qua `curl -X POST -L` và E2 (viết thư không dấu), xem `eval/runs/20261224-1911-bien-the-h028/phan-tich.md`.

## Harness 0.2.7: đã đo trên biến thể, chốt giữ (QD-002) (24/12/2026)

| `bien-the`, 4 task × 3 lần | 0.2.6 | 0.2.7 |
|---|---|---|
| Lượt đúng (cùng checker đã sửa) | 7/12 | 9/12 |
| Task đúng cả 3 lần | 1/4 | 2/4 |
| Token cả run | 6,33 triệu | 5,04 triệu |

Đã sửa: tệp tạm chỉ ghi vào `/tmp` và nhắc dọn tệp thừa (E1); gửi form không đi theo chuyển hướng, nhắc khi gặp 401 sau khi ghi (E3). Hai lời nhắc tự động chưa kích hoạt lần nào trong eval. Chưa đo `dev`/`holdout` vì task public không có bộ chấm. Lỗi còn lại: E10 (tính sai) và E7, xem `eval/runs/20261224-1745-bien-the-h027/phan-tich.md`.

## Đo harness 0.2.6 trên gateway thật (24/12/2026)

| Run | Kết quả |
|---|---|
| `20261224-0332-bien-the-h026`: 4 biến thể × 3 lần | 6/12 lượt đúng; sau khi sửa một checker chấm oan là 7/12, 3/3 = 1/4 |
| `20261224-0440-dev6-h026`: 6 bài dev lâu nhất ở `b0003` | finish 3/6 (trước 1/6), chờ nhịp 189 s (trước 192 s), token 561k mỗi bài (trước 406k) |

Mục tiêu giảm thời gian chờ nhịp của QD-001 chưa thấy trên 6 bài này. Đã tìm ra hai lỗi có cách sửa rõ: tệp tạm để trong thư mục gốc (E1) và gửi trùng thư do 401 giả (E3), xem `eval/runs/20261224-0332-bien-the-h026/phan-tich.md`. Việc tiếp theo: chọn nhóm lỗi rồi sửa bằng `sua-loi`. Bộ biến thể sinh từ `eval/gen_*.py` (chạy trên Windows).

## Harness 0.2.6: đã sửa, test offline đạt, chưa chạy với gateway thật (24/12/2026)

Sửa cách điều nhịp gọi gateway, xem QD-001 trong [quyet-dinh.md](quyet-dinh.md). Việc tiếp theo: chạy thử 6 bài dev sát giờ rồi so với `b0003`.

## Batch `b0003`, harness 0.2.5: 88,2 điểm (nộp 24/12/2026 0:27)

| | `b0002` (0.2.3) | `b0003` (0.2.5) |
|---|---|---|
| Bài xong / exception | 100 / 0 | 100 / 0 |
| Không kết thúc bằng finish | 6 | 10 |
| Có vào bước tự kiểm | 81 | 65 |
| Thời gian trung bình mỗi bài | 302 giây | 383 giây |
| Token | 37,2 triệu | 26,8 triệu |

Trên 8 bài đầu, thời gian chờ giới hạn gateway là 201 giây mỗi bài (`b0002`: 88 giây). Vì vậy điểm hai batch không so sánh thuần bản harness được.

## Thử harness 0.2.5 trên 5 bài dev: xong (23/12/2026)

Run `20261223-1415-dev5-h025` (2 bài, đứt giữa chừng vì máy tắt đột ngột) và `20261223-1735-dev3-h025` (3 bài). Không có bộ chấm, chỉ so với `b0002`:

| Bài | `b0002` (0.2.3) | 0.2.5 |
|---|---|---|
| d5.ho-so-du-thau.s0101 | hết giờ, không ghi gì | xong: 4 tài liệu, thư trả lời, answer.json |
| d5.tra-cuu-bao-hanh.s0101 | sai 15/25 hạn bảo hành (cộng thiếu ngày sửa) | 15 hạn đó khớp cách tính độc lập từ sổ bảo hành |
| d3.phan-tich-nhat-ky.s0100 | quên 2 quy tắc đọc từ ảnh | nhớ đủ, nhưng ghi khoảng thiếu trùng giờ bảo trì, có thể vẫn sai |
| d5.doi-chieu-ba-ben.s0102 | – | đáp án giống hệt |
| d5.don-hang-b2b.s0101 | hết giờ, không tạo đơn nào | vẫn hết giờ: mới tạo 1 đơn, chưa có mặt hàng |

Thay đổi của 0.2.4 (nhắc ghi bản nháp, cắt request treo) và 0.2.5 (giữ ghi chú đọc ảnh) nằm trong docstring và prompt của `harness/`. Batch đủ 100 bài bằng 0.2.5: `b0003`, xem trên.

Harness hiện tại: 0.2.8 (`harness/`). Đã nộp `b0001` (8,8) và `b0002` (86,5) bằng 0.2.3, `b0003` (88,2) bằng 0.2.5.

## 6 task ví dụ, bản 0.2.1, có bộ chấm (`jobs/ex-v2`)
d1 đến d6 đều 1.0. Bản 0.2.3 cũng 6/6 (`jobs/20261222-2353-vi-du-h023`).

## 9 nhóm GUI còn lại, bản 0.2.2 (`jobs/gui-v4`)
Không có bộ chấm của BTC. "Đúng" nghĩa là khớp đáp án tự lập từ dữ liệu gốc (`eval/check_gui.py`), không phải điểm.

| Task | Kết quả | Thời gian agent (giới hạn 600 giây) |
|---|---|---|
| d2.duyet-chi-quy.s0100 | đúng | 503 |
| d2.duyet-don-nghi-phep.s0100 | đúng | 250 |
| d4.doi-chieu-nhap-kho.s0100 | đúng | 92 |
| d4.xem-bao-cao.s0100 | đúng | 239 |
| d4.xem-tim-hoa-don.s0100 | đúng | 136 |
| d5.cap-nhat-thong-tin-khach.s0100 | đúng | 465 |
| d5.chon-nha-cung-cap.s0101 | đúng, sát giờ | 575 |
| d6.duyet-nghi-phep.s0100 | đúng | 466 |
| d6.han-muc-cong-no.s0100 | đúng, sát giờ; máy khởi động lại lúc đang thu kết quả nên không có `result.json` | khoảng 555 |

## 3 task dở: CHƯA chạy lại, tạm dừng theo yêu cầu (chỉ chạy khi được bảo)
Cả 3 đã đúng ở bản 0.2.2. Mục đích chạy lại bằng 0.2.3: xem các task sát giờ có nhanh hơn không. Lệnh (cần Docker đang chạy, khoảng 15 đến 20 phút):

    eval/rerun_gui.sh gui-v5
    .venv/bin/python eval/check_gui.py jobs/gui-v5
    .venv/bin/python eval/timing.py jobs/gui-v5

- d6.han-muc-cong-no.s0100
- d5.chon-nha-cung-cap.s0101
- d2.duyet-chi-quy.s0100

Log: `eval/log/gui-v5.log`. Nếu bị ngắt giữa chừng, chạy lại với tên job mới (gui-v6...).

## Thay đổi trong 0.2.3 so với 0.2.2
- Cắt request treo ở bước GUI sau 14 đến 25 giây theo tốc độ gateway.
- Nhắc giữa giờ: làm xong thao tác bắt buộc trước khi kiểm tra kỹ.
- Từ chối gọi thẳng máy chủ màn hình; chặn phím đóng tab và cửa sổ (agent từng lỡ tắt trình duyệt).
- Nhận tọa độ gộp `[x, y]`, cuộn thiếu tọa độ, JSON thiếu ngoặc kép.

## Script trong `eval/`
`check_gui.py` đối chiếu đáp án, `timing.py` xem thời gian mất vào đâu, `show_steps.py` xem từng bước, `rerun_gui.sh` chạy lại 3 task.
Đáp án trong `check_gui.py` chỉ để đánh giá, không đưa vào `harness/`.
