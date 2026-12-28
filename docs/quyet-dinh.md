# Nhật ký quyết định

Ghi mỗi lựa chọn thiết kế đã chốt **và** mỗi hướng đã thử mà không hiệu quả, để không ai thử lại lần hai. Mục mới thêm ở cuối, đánh số tăng dần.

## Mẫu

```markdown
### QD-NNN · dd/mm · <tiêu đề ngắn>
- **Trạng thái**: chốt | đã thử, bỏ | thay bởi QD-MMM
- **Bối cảnh**: vấn đề gì, mã lỗi nào, run nào
- **Quyết định / Kết quả**: làm gì; điểm trước → sau (Run ID)
- **Lý do**: vì sao chọn hoặc vì sao bỏ
```

## Các quyết định

### QD-001 · 24/12 · Điều nhịp gọi gateway: hồi nhanh sau mỗi đợt 429
- **Trạng thái**: tạm giữ, chờ đo trên gateway thật
- **Bối cảnh**: E7/E8, `b0003`: mỗi bài dev chờ nhịp 148 giây, 90% do harness tự hãm ([phân tích](../eval/runs/b0003/phan-tich.md))
- **Quyết định / Kết quả**: `Pace` hạ nhịp một lần mỗi đợt nghẽn, nới một nấc mỗi 45 giây (trước là 180), nghỉ tối thiểu 6 giây và gấp đôi khi bị từ chối liên tiếp. Mô phỏng gateway lúc rảnh lúc bận: 4,2 → 5,4 request/phút, chờ 16 → 10 giây mỗi lần gọi. Hạn mức ổn định: vẫn 9/phút, nhưng tỉ lệ bị từ chối tăng từ 4% lên 12%
- **Lý do**: một lần 429 chỉ mất vài giây, còn nhịp đặt thấp thì mọi lần gọi sau đều phải chờ
- **Đã thử, bỏ**: nới 30 giây (bị từ chối 17%); "hồi nhanh tới mức cũ, dò chậm lên cao hơn" (phức tạp hơn mà không nhanh hơn)

### QD-002 · 24/12 · Tệp tạm chỉ ở `/tmp`; gửi form không đi theo chuyển hướng
- **Trạng thái**: chốt
- **Bối cảnh**: E1 và E3, run `20261224-0332-bien-the-h026`: tệp tạm để lại trong thư mục tài liệu nguồn; gửi trùng thư do `requests` báo 401 sau khi đã ghi xong
- **Quyết định / Kết quả**: Khi cần tệp trung gian, harness chỉ ghi vào `/tmp` và nhắc dọn tệp mới ngoài `/app/output`. Khi gửi form ghi dữ liệu, harness không đi theo chuyển hướng; gặp 401 sau khi ghi thì xem lại trạng thái thật trước khi gửi lại. `bien-the` 7/12 → 9/12, 3/3 1/4 → 2/4 (`20261224-1745-bien-the-h027`)
- **Lý do**: hai lỗi không còn xuất hiện, không task nào giảm. Người dùng chốt giữ dù chưa đo được `dev`/`holdout` (task public không có bộ chấm). Mẫu nhỏ, và hai lời nhắc tự động chưa kích hoạt lần nào trong eval

### QD-003 · 25/12 · Số tính từ nhiều dòng phải do script tính; nhắc khi file kết quả có giá trị rỗng
- **Trạng thái**: chốt
- **Bối cảnh**: E10, run `20261224-1745-bien-the-h027`: script đọc nhật ký lấy nhầm trường nên mã lỗi rỗng; số lượng tính nhẩm rồi gõ sẵn vào script bị sai
- **Quyết định / Kết quả**: Khi một con số đến từ cộng, trừ hay đếm nhiều dòng, harness yêu cầu script tính từ dữ liệu gốc và in dòng được tính, dòng bị loại. Khi file JSON kết quả có giá trị rỗng mà đề không nhắc tới giá trị rỗng, harness nhắc ngay sau lệnh vừa ghi. `bien-the` 9/12 → 10/12, 3/3 2/4 → 3/4 (`20261224-1911-bien-the-h028`)
- **Lý do**: không còn lượt nào fail vì E10, không task nào giảm. Mẫu nhỏ, chưa đo `dev`/`holdout`; lời nhắc mới kích hoạt một lần, ở một bản nháp để trống mã

### QD-007 · 26/12 · Quy tắc chuyển khoản sang kỳ khác phải áp dụng cả hai chiều
- **Trạng thái**: chốt
- **Bối cảnh**: E1, run `20261226-vi-du-h025`: quy ước có phiếu hoàn lập sau khóa sổ thì không trừ vào kỳ của đơn mà trừ vào tháng lập phiếu; agent làm chiều "bỏ khỏi kỳ cũ" nhưng chỉ lọc phiếu hoàn của các đơn thuộc kỳ đang hỏi, nên sót khoản từ kỳ trước chuyển vào
- **Quyết định / Kết quả**: Khi quy tắc chuyển một khoản sang kỳ hoặc nhóm khác, harness nhắc bỏ khoản đó khỏi nơi cũ VÀ tính vào nơi mới, lọc trên toàn bộ dữ liệu. d1 0/1 → 2/3 (`20261226-d1-h031`); 5 task ví dụ còn lại 5/5 (`20261226-vi-du-h031`)
- **Lý do**: cả 3 lượt đều nhận ra khoản chuyển kỳ; lượt sai còn lại do phát hiện khi chỉ còn khoảng 100 giây (E7). Mẫu nhỏ, chưa đo `bien-the`

### QD-015 · 28/12 · Bản 0.3.9: chặn ghi trùng, thư không dấu và file kết quả sai mẫu bằng code
- **Trạng thái**: đã sửa trên 0.3.2, test offline đạt, đã đo trên bien-the, chưa chốt
- **Bối cảnh**: E1 và E2. Prompt 0.3.8 cấm tạo bản ghi thử mà `mcDXdUa` vẫn tạo đơn trùng; các lượt E2 của `bien-the` đều là thư viết không dấu, mà thư đã gửi thì không rút lại được
- **Quyết định / Kết quả**: Khi script gửi lại đúng một POST đã ghi thành công ở lệnh trước, harness trả kết quả cũ và báo cho model, không ghi lần hai. Khi nội dung sắp gửi là tiếng Việt không dấu, harness dừng trước khi gửi. Khi model gọi finish, harness so file kết quả với đề (thiếu file, thiếu khóa, sai kiểu) và trả lại nhiều nhất hai lần. Muốn cố ý gửi lại thì kèm header `X-Gui-Lai`
- **Kiểm offline**: phát lại lệnh của `mcDXdUa` và `Tzf8MKr` trên web app thật: 5 đơn, trong đó một đơn trùng → 4 đơn đúng. Kiểm ngược 573 lượt cũ (không gồm holdout): không lượt nào đạt 1.0 bị báo sai file; 10 lượt bị báo đều thật sự thiếu file và đều dừng khi chưa gọi finish, nên phần kiểm file chỉ là bảo hiểm, chưa có lượt cũ nào chứng tỏ nó cứu được điểm
- **Đo 28/12 trên bien-the, A/B xen kẽ**: 0.3.9 11/12, 0.3.2 7/12, chờ nhịp ngang nhau (345 và 348 giây). Chặn thư không dấu kích hoạt 1 lượt và lượt đó đúng; chặn ghi trùng và kiểm file chưa kích hoạt. 5 lượt sai của 0.3.2 là E7 ×2, E10 ×2, E1 ×1, không lượt nào thuộc loại lỗi bản này chặn. Kết luận: không thấy gây hại, chưa chứng tỏ được tăng điểm nhiều
- **Giới hạn**: chỉ thấy lần ghi qua thư viện `requests`; không thấy `curl`, `urllib` và thao tác trên màn hình. Đổi trạng thái A → B → A bằng cùng một nội dung thì lần thứ ba bị coi là trùng, model phải kèm `X-Gui-Lai`

### QD-016 · 28/12 · Bản 0.3.10: địa chỉ lạ chỉ bị chặn khi lệnh có thể kết nối mạng
- **Trạng thái**: đã sửa trên 0.3.9, test offline đạt, đã chạy thử hai bài với model thật, chưa đo trên cả tập
- **Bối cảnh**: Harness từ chối mọi lệnh chứa địa chỉ nội bộ mà đề không nêu, kể cả lệnh chỉ sửa file cấu hình có sẵn địa chỉ đó. Model phải ghép chuỗi `"127" + "." + ...` để lách, tốn bước. Có ở mọi batch từ `b0002` tới `b0005`
- **Quyết định / Kết quả**: Khi lệnh nhắc tới địa chỉ ngoài đề, harness chỉ từ chối nếu trong lệnh có công cụ hoặc thư viện kết nối mạng (`CLIENT` trong `agent.py`)
- **Kiểm offline**: 51 lần từ chối vì địa chỉ trong 666 lượt cũ (không gồm holdout): 41 lần gọi `curl` tới địa chỉ lạ vẫn bị chặn, 10 lần chỉ sửa file cấu hình nay được chạy
- **Chạy thử 28/12**: d3.sua-cau-hinh.s0100 và s0102, mỗi bài một lượt: không còn lần từ chối nào, cả hai gọi finish, file kết quả giống `b0004` và `b0005`
- **Giới hạn**: lệnh vừa sửa file có địa chỉ lạ vừa gọi mạng tới địa chỉ hợp lệ vẫn bị từ chối. Chạy một script có sẵn với địa chỉ lạ làm tham số (`python3 a.py http://...`) thì không còn bị chặn; chưa thấy lượt cũ nào làm vậy
