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
| 25/12/2026 06:50 | `20261225-0650-bien-the-h029` | `67a7238`-dirty (harness 0.2.9) | bien-the (4 task) | 3 | 9 / 12 | 75 | 2/4 | 462k | 511 | 5 lượt chưa gọi finish | Sửa E3 qua `curl` và E2 (viết không dấu). Đơn hàng 1/3 lên 3/3; hồi quy: nhật ký 3/3 xuống 1/3, bảo hành 3/3 xuống 2/3 (E9, E10, E1) |
| 25/12/2026 07:51 | `20261225-0751-vi-du-h029` | `67a7238`-dirty (harness 0.2.9) | 6 task ví dụ BTC | 1 | 6 / 6 | 100 | – | 178k | 228 | 0 | Không hồi quy so với 0.2.3; token giảm từ 325k |
| 25/12/2026 08:07 | `20261225-0807-d6gui-hetgio` | `67a7238`-dirty (0.2.8 + sửa E7, nhánh `harness-d6-het-gio`) | 2 bài GUI d6 của dev | 3 | 4 / 6 | 67 | 1/2 | 474k mỗi lượt | 531 | 3 lượt chưa gọi finish | Không có bộ chấm, so với đáp án đội tự lập. Nghỉ phép 3/3, công nợ 1/3 (E7). Chưa có mốc 0.2.8 gốc để so |
| 25/12/2026 08:39 | `20261225-0839-dev5gui-hetgio` | như dòng trên | 5 bài GUI của dev | 2 | 10 / 10 | 100 | – | 420k mỗi lượt | 432 | 0 | Không có bộ chấm, so với đáp án đội tự lập. Ba bài chưa gọi finish ở `b0003` nay đều xong; chưa có mốc 0.2.8 gốc để so |
| 25/12/2026 09:22 | `20261225-0922-congno-goc` | `67a7238` (harness 0.2.8) | d6.han-muc-cong-no.s0100 của dev | 4 | 0 / 4 | 0 | 0/1 | 373k mỗi lượt | 565 | 2 lượt chưa gọi finish | Mốc A/B, chạy cùng lúc với dòng dưới. So với đáp án đội tự lập |
| 25/12/2026 09:22 | `20261225-0922-congno-sua2` | nhánh `harness-d6-het-gio`, bản sửa 2 | như dòng trên | 4 | 0 / 4 | 0 | 0/1 | 411k mỗi lượt | 560 | 4 lượt chưa gọi finish | Không hơn bản gốc, bỏ quy tắc xử lý từng đối tượng. Hai job chạy song song không chung điều nhịp nên 429 nhiều |
| 25/12/2026 10:05 | `20261225-1005-dev3d5-hetgio` | nhánh `harness-d6-het-gio`, bản rút gọn | 3 bài d5 của dev | 2 | 2 / 6 | 33 | 0/3 | 405k mỗi lượt | 563 | chưa thống kê | Không có bộ chấm, so với đáp án đội tự lập. 3 lượt sai vì hết giờ (E7), 1 lượt ghi sai mã hồ sơ. Chưa có mốc 0.2.8 gốc để so |
| 25/12/2026 10:45 | `20261225-1045-dev4kho-base` và `20261225-1128-dev4kho-base` | `67a7238` (harness 0.2.8) | 4 bài dev hay hết giờ | 2 | 2 / 8 | 25 | – | 437k mỗi lượt | 541 | chưa thống kê | Mốc A/B, chạy xen kẽ với dòng dưới. So với đáp án đội tự lập |
| 25/12/2026 11:05 | `20261225-1105-dev4kho-stream` và `20261225-1149-dev4kho-stream` | `67a7238`-dirty, nhánh `harness-stream` | như dòng trên | 2 | 5 / 8 | 63 | – | 542k mỗi lượt | 544 | chưa thống kê | Đọc theo stream để không cắt oan câu trả lời dài. Hơn 3 lượt, không bài nào giảm, token tăng 24%; mẫu còn nhỏ |
| 25/12/2026 12:16 | `20261225-1216-bien-the-stream` | `67a7238`-dirty, nhánh `harness-stream` | bien-the (4 task) | 3 | 9 / 12 | 75 | 2/4 | 515k | 513 | 2 lượt chưa gọi finish | Không hơn 0.2.8 (10/12), token tăng 20%. Sai: E7 ×1, E2 ×1, E3 ×1 (script hỏng sau khi POST rồi chạy lại, gửi trùng thư) |
| 25/12/2026 13:18 | `20261225-1318-dev6kho-stream` và `20261225-1420-dev6kho-stream` | `67a7238`-dirty, nhánh `harness-stream` | 6 bài dev (4 bài trên và 2 bài GUI) | 2 | 9 / 12 | 75 | – | 470k mỗi lượt | 521 | 4 lượt chưa gọi finish | Vòng 2 của A/B. Gộp hai vòng: stream 14/20, gốc 8/20 (p = 0,11) |
| 25/12/2026 13:49 | `20261225-1349-dev6kho-base` và `20261225-1449-dev6kho-base` | `67a7238` (harness 0.2.8) | như dòng trên | 2 | 6 / 12 | 50 | – | 404k mỗi lượt | 544 | 5 lượt chưa gọi finish | Mốc A/B, chạy xen kẽ với dòng trên |
| 25/12/2026 20:21 | `20261225-2021-bien-the-h0210` | `67a7238`-dirty, nhánh `harness-0.2.10` (0.2.9 + stream) | bien-the (4 task) | 3 | 8 / 12 | 67 | 1/4 | 452k | 536 | 3 lượt chưa gọi finish | Thấp hơn 0.2.8 (10/12), 0.2.9 (9/12) và stream (9/12). 2 lượt chấm lại bằng `harbor job regrade` vì mất file bộ chấm |
| 25/12/2026 21:45 | `20261225-2145-dev6kho-h0210` | `67a7238`-dirty, nhánh `harness-0.2.10` | 6 bài dev (như A/B vòng 2) | 2 | 7 / 12 | 58 | – | 420k mỗi lượt | 540 | 5 lượt chưa gọi finish | So với đáp án đội tự lập. Stream trên cùng bài 9/12. Gộp `bien-the`: stream 18/24, bản này 15/24, nên chọn stream làm gốc cho 0.3.0 |
| 25/12/2026 22:53 | `20261225-2253-web-vong2-h030` và `20261225-2257-gui-vong2-h030` | `27b5521` (harness 0.3.0) | 1 bài web và 1 bài GUI d6 của dev, điều kiện Vòng 2 | 1 | 1 / 2 | 50 | – | 239k mỗi lượt | 342 | 0 | Web đạt (reward 1.0). GUI không đạt vì hết giờ (E7): 11 lần gọi model bị treo, còn 1 đơn chưa xử lý. Cùng bài ở điều kiện thường các bản trước đúng 6/6 |
| 26/12/2026 02:15 | `20261226-vi-du-h025` | `bc64b26` (harness 0.3.0) | 6 task ví dụ BTC | 1 | 5 / 6 | 83 | – | 148k | 322 | 0 | Chạy trên Windows. d1 sai q4 (E1): bỏ sót chiều "phiếu hoàn lập sau khóa sổ trừ vào tháng lập phiếu" |
| 26/12/2026 03:30 | `20261226-d1-h031` và `20261226-vi-du-h031` | `bc64b26`-dirty (harness 0.3.1) | 6 task ví dụ BTC, d1 lặp 3 | 3 (d1), 1 (5 task còn lại) | d1 2 / 3; 5 / 5 | – | – | d1 307k | d1 529 | 0 | Sửa E1 (quy tắc chuyển kỳ có hai chiều). Cả 3 lượt d1 đều nhận ra khoản chuyển kỳ; lượt sai do sát giờ (E7). 5 task còn lại không giảm |
| 26/12/2026 04:40 | `20261226-bien-the-h031` | `8124bd0` (harness 0.3.1) | bien-the (4 task) | 1 | 4 / 4 | 100 | – | 638k | 520 | 0 | Cả 4 vẫn mất 480–556 s trên 600 s |
| 26/12/2026 05:40 | `20261226-do-h032` | `8124bd0`-dirty (harness 0.3.2) | 6 bài dev hết giờ ở `b0003` (máy đội, 0.3.1) | 1 | GUI 1 / 2 (trước 0 / 2) | – | – | – | 470 | 2 bài chưa gọi finish (trước 5) | Chờ mẩu đầu 20 s: request bị cắt 74 → 17, có file kết quả 6/6 (trước 4/6). Nút thắt mới: hạn mức 53.300 token/phút của V Pro ở vòng 1, chờ nhịp 113–300 s mỗi bài (QD-007) |

## Lượt nộp

Vòng 1: tối đa 5 lượt/ngày. Private Test: tối đa 3 lượt, ngày 31/12.

| Thời điểm | Vòng | Lượt trong ngày | Commit | Run ID (dev + holdout) | Điểm local | Điểm leaderboard | Lệch | Thay đổi chính |
|---|---|---|---|---|---|---|---|---|
| 22/12/2026 23:56 | 1 | 1 | `e1b1643`-dirty (harness 0.2.3) | `b0001` (dừng sớm, 9/100 task) | không có | 8,8 (hạng 39) | | Nộp thử để kiểm tra cổng; 91 task tính 0 |
| 23/12/2026 12:04 | 1 | 1 | `e1b1643`-dirty (harness 0.2.3) | `b0002` (100/100 task) | không có | 86,5 | | Batch đầy đủ đầu tiên; 37,2 triệu token, 6 task hết giờ khi chưa gọi finish |
| 24/12/2026 00:27 | 1 | 1 | `e1b1643`-dirty (harness 0.2.5) | `b0003` (100/100 task) | không có | 88,2 | | Giữ ghi chú đọc ảnh, nhắc ghi bản nháp, cắt request treo; 26,8 triệu token, 10 task không kết thúc bằng finish (gateway chờ lâu hơn) |
