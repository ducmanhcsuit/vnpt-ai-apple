# Phân tích b0004 (harness 0.3.1, leaderboard 89,6)

Cập nhật 28/12: đọc lại trajectory và tài liệu gốc của 8 bài `dev` sai hoặc nghi sai. **Cả 8 bài đều sai.**

Cổng BTC không cho biết bài nào sai, và task public không có bộ chấm, nên "sai" ở đây là so với tài liệu gốc của đề. 62 bài `dev` còn lại chỉ được so kết quả giữa các run, chưa kiểm với tài liệu gốc; bài mà mọi run cùng sai giống nhau có thể còn sót (d5.don-hang-b2b.s0101 là một ví dụ). `holdout` không xem.

## Đếm theo mã

| Mã | Số bài | Task |
|---|---|---|
| E7 hết giờ | 4 | d1.duyet-phieu-chi-gui.s0104, d6.han-muc-cong-no.s0100, d5.chon-nha-cung-cap.s0101, d5.tra-cuu-bao-hanh.s0101 |
| E10 tính sai, script lỗi | 2 | d3.ra-soat-du-lieu-ca-nhan.s0106, d5.don-hang-b2b.s0101 |
| E9 đọc nhầm chữ | 2 | d4.trich-cong-van.s0101, d5.ho-so-du-thau.s0101 |

## Từng bài

| Task | Mã | Bước sai đầu tiên | Bằng chứng |
|---|---|---|---|
| d1.duyet-phieu-chi-gui.s0104 | E7 | Bước 9–17 (giây 126–438): đi hết 3 trang danh sách, nhiều lần bấm trượt link trang; giây 466 mới mở phiếu đầu tiên | Bước 20 gõ đúng mã `VUOT_HAN_MUC` nhưng chỉ chụp màn hình, ghi "chưa bấm nút". Bước 21 V Swift làm thay, gõ địa chỉ phiếu kế tiếp đè vào ô mã lý do. Không có `answer.json`, dữ liệu phần mềm không đổi |
| d6.han-muc-cong-no.s0100 | E7 | Bước 17 (giây 448): đã kết luận xong 2 trên 3 đơn nhưng không bấm nút, đi xem khách tiếp theo | Bước 22: "ideally I should have performed the actions in the app. But time is exhausted". `answer.json` đúng, 0 thao tác. Đơn thứ ba được duyệt trong `answer.json` khi chưa xem hóa đơn quá hạn, tức là đoán trúng |
| d5.chon-nha-cung-cap.s0101 | E7 | Bước 21 (giây 469): gõ tiêu đề thư không dấu, "đang gõ tạm không dấu để kiểm tra bộ gõ", nên bước 22 phải gõ lại cả thư | `answer.json` đúng từ giây 378. Bước 23, 24 chỉ chụp lại form đã điền, không bấm Gửi. Không có thư nào được gửi |
| d5.tra-cuu-bao-hanh.s0101 | E7 | Bước 3 (lượt gọi model đầu tiên): trả lời như đang làm dở, "Hãy thử GET /erp/tickets/?status=open&page=2", rồi dò địa chỉ không tồn tại tới giây 157 | Bước 24 ghi đúng cả ba quy tắc. Bước 25 (giây 553) chủ động bỏ phần chưa đọc kịp: "for unknown serials, no extension", rồi gửi 25 thư và đóng 25 yêu cầu. 18/25 phiếu lệch hạn, 8 phiếu lệch trạng thái |
| d3.ra-soat-du-lieu-ca-nhan.s0106 | E10 | Bước 21 (giây 380): script cắt đường dẫn thừa một ký tự, ra "ai_chinh/..." | Bước 22: "This is a bug in my script" nhưng không sửa. Bước 26 có đủ danh sách đúng 19 + 19 tệp nhưng lặp lại lỗi cắt chuỗi, và `assert` đứng trước lệnh ghi file nên không ghi được gì. File nộp là bản nháp, thiếu 6 tệp |
| d5.don-hang-b2b.s0101 | E10 | Bước 22 (giây 607): tính nhẩm lại số LOA-MS thành 23, bỏ sót dòng chốt lần 1 là 14 | Đúng là 25: trụ sở 14 trừ 1 đã nhận, cộng kho Nam 12. Bước 17 và 19 đã tính đúng 25 và 92.774.000 trong phần suy luận, nhưng phần này không được giữ sang lượt sau. Bản ghi: 23 và 87.474.000 |
| d4.trich-cong-van.s0101 | E9 | Bước 5: đọc "Diễm" thành "Diễn"; bước 6 phóng to vẫn đọc sai | Ảnh trang 5 ghi "Phan Diễm Vân". Tự kiểm ở bước 10–11 chỉ xem lại trang 1 |
| d5.ho-so-du-thau.s0101 | E9 | Bước 9: vừa xem thư mời thầu (bước 8) đã chép mã `HDTT` thành `HĐTT` | Cột "Mã loại" trong `thu_moi_thau_101.pdf` và công văn `lam_ro_101.pdf` đều ghi `HDTT`. Bước 19 phóng to đúng bảng đó để xác nhận, bước 20 vẫn viết "Codes confirmed: … HĐTT" |

### Hai bài từng chưa kết luận

- **d5.ho-so-du-thau.s0101: sai.** Mã đúng là `HDTT`. Chỉ tiêu đề và thân thư trong hộp thư viết `HĐTT`, đó là chữ viết tắt trong câu văn. Các phần khác của bài đều hợp lý. Kết luận này giả định bộ chấm so mã nguyên văn. Câu trong `summary.md` rằng đáp án tự lập có thể sai là không đúng.
- **d5.don-hang-b2b.s0101: `khong_nhan` rỗng là đúng, nhưng bài vẫn sai** vì số lượng LOA-MS. CAP-HDMI3 có dấu ✗ trong đơn DDH-201, và đơn ghi "bỏ qua dòng có dấu chéo", nên khách không hề đặt mặt hàng này.

### Đính chính so với bản trước

- d5.tra-cuu-bao-hanh.s0101: E1 → E7. Model hiểu đúng quy tắc, chỉ không còn giờ đọc số serial.
- d3.ra-soat-du-lieu-ca-nhan.s0106: E7, E10 → E10. Bước 26 vẫn kịp chạy; ghi file trước `assert` và cắt đúng đường dẫn thì đã đúng.
- d6.han-muc-cong-no.s0100: E7, E5 → E7. Bước 22 nói thật là hết giờ.

## Không gọi finish

10 bài, 9 thuộc `dev`. Trong 9 bài đó, 4 bài sai: d1.duyet-phieu-chi-gui.s0104, d5.chon-nha-cung-cap.s0101, d3.ra-soat-du-lieu-ca-nhan.s0106, d5.don-hang-b2b.s0101. 5 bài còn lại khớp các run khác hoặc chỉ khác câu chữ.

## So với b0005 (harness 0.3.2, 81,2 điểm)

Không so thẳng điểm được, vì giờ bị mất ở hai chỗ khác nhau (trung bình mỗi bài, 70 bài `dev`):

| | b0004 | b0005 |
|---|---|---|
| Chờ nhịp gọi gateway | 70 giây | 344 giây |
| Chờ model trả lời | 286 giây | 81 giây |
| Bước do model dự phòng làm | 51 | 0 |
| Bài không gọi finish | 9 | 15 |

| Task | b0005 | Ghi chú |
|---|---|---|
| d1.duyet-phieu-chi-gui.s0104 | **Đúng** | Duyệt và từ chối đủ 2 phiếu, xong ở giây 596 |
| d6.han-muc-cong-no.s0100 | Sai như cũ | `answer.json` đúng, 0 thao tác |
| d5.chon-nha-cung-cap.s0101 | Sai như cũ | Giây 567 mới ghi `answer.json`, không gửi thư |
| d5.tra-cuu-bao-hanh.s0101 | Sai, khác chỗ | Tính đúng hạn cả 25 phiếu, nhưng script gửi thư lỗi `KeyError`, 0 thao tác |
| d3.ra-soat-du-lieu-ca-nhan.s0106 | Sai, khác chỗ | Hết giờ, 6 tệp có dữ liệu cá nhân bị xếp vào `khong_chuyen` |
| d5.don-hang-b2b.s0101 | Sai nặng hơn | Vẫn ra 23; tạo 3 đơn rỗng, không gửi thư. `b0003` cũng ra 23 |
| d4.trich-cong-van.s0101 | Sai như cũ | Vẫn "Diễn", giống `b0002`. `b0003` đúng: cắt riêng vùng chữ ký, phóng lên 1600×400 |
| d5.ho-so-du-thau.s0101 | Sai, khác chỗ | Mã `HDTT` đúng, nhưng đoán hạn hiệu lực trước khi đọc nên phân loại ngược BCTC và CKBH |

Lỗi E9 và E10 lặp lại ở các run khác nhau, nên không phải do gateway. Lỗi E7 đổi theo gateway.

## Đối chiếu bản sửa đã có

| Bản | Nhắm vào | Tác dụng với 8 bài này |
|---|---|---|
| 0.3.2 | Quy tắc chuyển kỳ hai chiều | Không bài nào |
| 0.3.9, 0.3.10 | Chặn ghi trùng, chặn thư không dấu, kiểm mẫu file khi finish, bớt chặn nhầm địa chỉ | Không bài nào. Phần chặn ghi trùng ngăn được lỗi của `b0003` ở d5.tra-cuu-bao-hanh.s0101 (mỗi yêu cầu 2 thư) |
| 0.3.11 (QD-017, **chưa đo trên gateway**) | Còn 110 giây thì thao tác trước, form đúng thì bấm gửi luôn; bài GUI đổi model sau 4 lần lỗi thay vì 2 | d5.chon-nha-cung-cap.s0101: khả năng cao. d1.duyet-phieu-chi-gui.s0104, d6.han-muc-cong-no.s0100: một phần, vì lời nhắc đến khi chỉ còn khoảng 4 bước. d5.tra-cuu-bao-hanh.s0101: không |

Còn nguyên, chưa bản nào xử lý: 2 bài E10, 2 bài E9 và d5.tra-cuu-bao-hanh.s0101.

## Hướng sửa đề xuất

Số bài cứu được là ước lượng từ việc đọc trajectory, chưa đo.

### 1. E7: thao tác sớm hơn khi sắp hết giờ (3 bài: 1 khả năng cao, 2 có thể)

- **Quy tắc**: Khi đề yêu cầu thao tác trên phần mềm và thời gian còn lại chỉ đủ cho vài bước, tính theo tốc độ thật của chính lượt chạy, harness sẽ yêu cầu thực hiện ngay các thao tác đã đủ dữ kiện, rồi mới ghi file và kết thúc.
- **Thành phần**: prompt và budget. Đo 0.3.11 nguyên bản trước. Nếu lời nhắc vẫn đến quá muộn thì thay mốc cố định 110 giây bằng mốc theo số bước.
- **Dự kiến cứu**: d5.chon-nha-cung-cap.s0101; có thể d1.duyet-phieu-chi-gui.s0104, d6.han-muc-cong-no.s0100.
- **Đã thử gần giống**: QD-004 ép bấm nút ngay sau từng đối tượng, 0/4 so 0/4, đã bỏ. Hướng này chỉ nhắc ở cuối giờ.
- **Giới hạn**: không cứu được khi gateway nghẽn như `b0005`, lúc đáp án có ở giây 561–567.

### 2. E10: không để mất kết quả đã tính (2 bài)

- **Quy tắc a**: Khi một lượt tính ra con số trong phần suy luận mà không viết ra ngoài, harness sẽ giữ đoạn kết luận ngắn đó cho các lượt sau. Hiện `history.py` chỉ giữ cho lượt ngay sau khi xem ảnh.
- **Quy tắc b**: Khi script ghi file kết quả, harness yêu cầu ghi trước rồi mới kiểm tra; script dừng vì lỗi mà file chưa đổi thì nhắc ngay là bản trên đĩa vẫn là bản cũ.
- **Thành phần**: loop (lược hội thoại), prompt, tool chạy lệnh.
- **Dự kiến cứu**: d5.don-hang-b2b.s0101 (a), d3.ra-soat-du-lieu-ca-nhan.s0106 (b, nếu lỗi cắt đường dẫn cũng được sửa).
- **Đã thử gần giống**: QD-003 yêu cầu số phải do script tính, đang có trong prompt nhưng model không theo khi gấp. QD-013 giữ ghi chú đọc ảnh tới 6.000 ký tự, đã bỏ (7/12 so 9/12, mẫu nhỏ). Vì vậy nên giữ đoạn ngắn và đo riêng a, b.

### 3. E9: đọc lại độc lập các chuỗi ngắn lấy từ ảnh (2 bài)

- **Quy tắc**: Khi họ tên hoặc mã lấy từ ảnh sắp được ghi vào kết quả, harness sẽ cắt riêng vùng đó, phóng lớn, và hỏi lại bằng một lượt gọi không kèm đáp án cũ, đọc từng ký tự và dấu. Hai lần đọc khác nhau thì phải xem lại.
- **Thành phần**: tool xem ảnh, verifier.
- **Dự kiến cứu**: d4.trich-cong-van.s0101, d5.ho-so-du-thau.s0101. Ở cả hai bài, model đã phóng to nhưng vẫn đọc theo điều đã tin, nên chỉ nhắc "phóng to để kiểm tra" là không đủ.
- **Đã thử gần giống**: QD-012 in tên tệp dưới ảnh, nhắm lỗi nhầm tệp chứ không phải nhầm chữ. Chưa ai thử đọc lại độc lập.
- **Giá phải trả**: thêm lượt gọi có ảnh, tốn token và giờ. Nên thử trước trên chính hai ảnh này ngoài vòng lặp, xem model có đọc đúng khi không biết đáp án cũ không.
