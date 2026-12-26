# Bảng điểm

Thêm dòng mới ở cuối mỗi bảng; không sửa dòng cũ. Run ID trỏ tới `jobs/<run-id>/` (kết quả thô) và `eval/runs/<run-id>/` (ghi chú).

## Eval cục bộ

| Thời điểm | Run ID | Commit | Tập | Lặp | Đúng / Tổng | % | 3/3 | Token TB / task đúng | Thời gian TB (s) | Timeout | Ghi chú |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 22/12/2026 23:52 | `20261222-2353-vi-du-h023` | `e1b1643`-dirty (harness 0.2.3) | 6 task ví dụ BTC | 1 | 6 / 6 | 100 | – | 325k | 315 | 0 | Gateway chập chờn, d3 mất 546 s và d4 mất 512 s trên 600 s |
| 23/12/2026 17:55 | `20261223-1415-dev5-h025` (2 bài) và `20261223-1735-dev3-h025` (3 bài) | `e1b1643`-dirty (harness 0.2.5) | 5 bài dev hay sát giờ | 1 | không có bộ chấm | – | – | 713k mỗi task | 530 | 2 bài chưa gọi finish | So với `b0002`: 5/5 có file kết quả (trước 3/5), token gần như không đổi (725k) |
| 24/12/2026 03:32 | `20261224-0332-bien-the-h026` | `4413867`-dirty (harness 0.2.6) | bien-the (4 task) | 3 | 6 / 12 | 50 | 0/4 | 557k | 540 | 3 lượt chưa gọi finish | Mốc đầu tiên của tập. Checker chấm oan 1 lượt bảo hành, đã sửa; tính lại là 7/12 và 3/3 = 1/4 |
| 24/12/2026 04:40 | `20261224-0440-dev6-h026` | `4413867`-dirty (harness 0.2.6) | 6 bài dev lâu nhất ở `b0003` | 1 | không có bộ chấm | – | – | 561k mỗi task | 563 | 3 bài chưa gọi finish | So với `b0003`: finish 1/6 lên 3/6, chờ nhịp gần như không đổi (192 s và 189 s), token tăng 38% (406k) |
| 24/12/2026 17:45 | `20261224-1745-bien-the-h027` | `4413867`-dirty (harness 0.2.7) | bien-the (4 task) | 3 | 9 / 12 | 75 | 2/4 | 430k | 499 | 3 lượt chưa gọi finish | Sửa E1 (tệp tạm) và E3 (401 giả). Cùng checker đã sửa, 0.2.6 là 7/12 và 1/4. Không task nào giảm; còn E10 ×2, E7 ×1 |
| 24/12/2026 19:11 | `20261224-1911-bien-the-h028` | `b686340`-dirty (harness 0.2.8) | bien-the (4 task) | 3 | 10 / 12 | 83 | 3/4 | 432k | 500 | 3 lượt chưa gọi finish | Sửa E10 (tính bằng script, nhắc giá trị rỗng). Không task nào giảm; còn E3 ×1, E2 ×1, đều ở đơn hàng B2B |
| 26/12/2026 02:15 | `20261226-vi-du-h025` | `bc64b26` (harness 0.3.0) | 6 task ví dụ BTC | 1 | 5 / 6 | 83 | – | 148k | 322 | 0 | Chạy trên Windows. d1 sai q4 (E1): bỏ sót chiều "phiếu hoàn lập sau khóa sổ trừ vào tháng lập phiếu" |
| 26/12/2026 03:30 | `20261226-d1-h031` và `20261226-vi-du-h031` | `bc64b26`-dirty (harness 0.3.1) | 6 task ví dụ BTC, d1 lặp 3 | 3 (d1), 1 (5 task còn lại) | d1 2 / 3; 5 / 5 | – | – | d1 307k | d1 529 | 0 | Sửa E1 (quy tắc chuyển kỳ có hai chiều). Cả 3 lượt d1 đều nhận ra khoản chuyển kỳ; lượt sai do sát giờ (E7). 5 task còn lại không giảm |
| 26/12/2026 04:40 | `20261226-bien-the-h031` | `8124bd0` (harness 0.3.1) | bien-the (4 task) | 1 | 4 / 4 | 100 | – | 638k | 520 | 0 | Cả 4 vẫn mất 480–556 s trên 600 s |
| 26/12/2026 05:40 | `20261226-do-h032` | `8124bd0`-dirty (harness 0.3.2) | 6 bài dev hết giờ ở `b0003` (máy đội, 0.3.1) | 1 | GUI 1 / 2 (trước 0 / 2) | – | – | – | 470 | 2 bài chưa gọi finish (trước 5) | Chờ mẩu đầu 20 s: request bị cắt 74 → 17, có file kết quả 6/6 (trước 4/6). Nút thắt mới: key chỉ nhận 3–5 request/phút, chờ nhịp 113–300 s mỗi bài |

## Lượt nộp

Vòng 1: tối đa 5 lượt/ngày. Private Test: tối đa 3 lượt, ngày 31/12.

| Thời điểm | Vòng | Lượt trong ngày | Commit | Run ID (dev + holdout) | Điểm local | Điểm leaderboard | Lệch | Thay đổi chính |
|---|---|---|---|---|---|---|---|---|
| 22/12/2026 23:56 | 1 | 1 | `e1b1643`-dirty (harness 0.2.3) | `b0001` (dừng sớm, 9/100 task) | không có | 8,8 (hạng 39) | | Nộp thử để kiểm tra cổng; 91 task tính 0 |
| 23/12/2026 12:04 | 1 | 1 | `e1b1643`-dirty (harness 0.2.3) | `b0002` (100/100 task) | không có | 86,5 | | Batch đầy đủ đầu tiên; 37,2 triệu token, 6 task hết giờ khi chưa gọi finish |
| 24/12/2026 00:27 | 1 | 1 | `e1b1643`-dirty (harness 0.2.5) | `b0003` (100/100 task) | không có | 88,2 | | Giữ ghi chú đọc ảnh, nhắc ghi bản nháp, cắt request treo; 26,8 triệu token, 10 task không kết thúc bằng finish (gateway chờ lâu hơn) |
