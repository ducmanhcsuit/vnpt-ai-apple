# Bảng điểm

Thêm dòng mới ở cuối mỗi bảng; không sửa dòng cũ. Run ID trỏ tới `jobs/<run-id>/` (kết quả thô) và `eval/runs/<run-id>/` (ghi chú).

## Eval cục bộ

| Thời điểm | Run ID | Commit | Tập | Lặp | Đúng / Tổng | % | 3/3 | Token TB / task đúng | Thời gian TB (s) | Timeout | Ghi chú |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 22/12/2026 23:52 | `20261222-2353-vi-du-h023` | `e1b1643`-dirty (harness 0.2.3) | 6 task ví dụ BTC | 1 | 6 / 6 | 100 | – | 325k | 315 | 0 | Gateway chập chờn, d3 mất 546 s và d4 mất 512 s trên 600 s |
| 23/12/2026 17:55 | `20261223-1415-dev5-h025` (2 bài) và `20261223-1735-dev3-h025` (3 bài) | `e1b1643`-dirty (harness 0.2.5) | 5 bài dev hay sát giờ | 1 | không có bộ chấm | – | – | 713k mỗi task | 530 | 2 bài chưa gọi finish | So với `b0002`: 5/5 có file kết quả (trước 3/5), token gần như không đổi (725k) |

## Lượt nộp

Vòng 1: tối đa 5 lượt/ngày. Private Test: tối đa 3 lượt, ngày 31/12.

| Thời điểm | Vòng | Lượt trong ngày | Commit | Run ID (dev + holdout) | Điểm local | Điểm leaderboard | Lệch | Thay đổi chính |
|---|---|---|---|---|---|---|---|---|
| 22/12/2026 23:56 | 1 | 1 | `e1b1643`-dirty (harness 0.2.3) | `b0001` (dừng sớm, 9/100 task) | không có | 8,8 (hạng 39) | | Nộp thử để kiểm tra cổng; 91 task tính 0 |
| 23/12/2026 12:04 | 1 | 1 | `e1b1643`-dirty (harness 0.2.3) | `b0002` (100/100 task) | không có | 86,5 | | Batch đầy đủ đầu tiên; 37,2 triệu token, 6 task hết giờ khi chưa gọi finish |
