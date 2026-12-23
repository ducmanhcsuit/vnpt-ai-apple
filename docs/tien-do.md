# Tiến độ (cập nhật 23/12/2026)

## Thử harness 0.2.5 trên 5 bài dev: xong (23/12/2026)

Run `20261223-1415-dev5-h025` (2 bài, đứt giữa chừng vì máy tắt đột ngột) và `20261223-1735-dev3-h025` (3 bài). Không có bộ chấm, chỉ so với `b0002`:

| Bài | `b0002` (0.2.3) | 0.2.5 |
|---|---|---|
| d5.ho-so-du-thau.s0101 | hết giờ, không ghi gì | xong: 4 tài liệu, thư trả lời, answer.json |
| d5.tra-cuu-bao-hanh.s0101 | sai 15/25 hạn bảo hành (cộng thiếu ngày sửa) | 15 hạn đó khớp cách tính độc lập từ sổ bảo hành |
| d3.phan-tich-nhat-ky.s0100 | quên 2 quy tắc đọc từ ảnh | nhớ đủ, nhưng ghi khoảng thiếu trùng giờ bảo trì, có thể vẫn sai |
| d5.doi-chieu-ba-ben.s0102 | – | đáp án giống hệt |
| d5.don-hang-b2b.s0101 | hết giờ, không tạo đơn nào | vẫn hết giờ: mới tạo 1 đơn, chưa có mặt hàng |

Thay đổi của 0.2.4 (nhắc ghi bản nháp, cắt request treo) và 0.2.5 (giữ ghi chú đọc ảnh) nằm trong docstring và prompt của `harness/`. Việc tiếp theo: batch đủ 100 bài bằng 0.2.5.

Harness hiện tại: 0.2.5 (`harness/`). Đã nộp `b0001` (8,8) và `b0002` (86,5), đều bằng 0.2.3.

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
