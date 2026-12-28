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

### QD-004 · 25/12 · Bài GUI nhiều đối tượng: ép xử lý từng đối tượng ngay khi kết luận được
- **Trạng thái**: đã thử, bỏ
- **Bối cảnh**: E7, `b0003`: agent xét xong mọi đơn mới bấm nút đầu tiên rồi hết giờ
- **Quyết định / Kết quả**: Thêm quy tắc vào prompt GUI và lời nhắc nửa giờ. A/B trên một bài `dev`, mỗi bên 4 lượt: 0/4 và 0/4 (`20261225-0922-congno-goc`, `20261225-0922-congno-sua2`). Số đơn đã xử lý tăng từ 2 lên 5 trên 12, nhưng hai lượt hỏng `answer.json` (trước: không lượt nào)
- **Lý do**: không thêm lượt đúng. Nút thắt là request treo, khoảng 6 lần mỗi lượt. Bản nhẹ hơn "làm trọn từng đối tượng" cũng không được model làm theo (`20261225-0807-d6gui-hetgio`)

### QD-005 · 25/12 · Bản nộp: 0.3.0 = 0.2.8 + đọc theo stream + hai bản sửa cho vòng 2
- **Trạng thái**: tạm chọn, chờ đo đủ 100 task trên leaderboard
- **Bối cảnh**: vòng 2 chạy task không có mạng và không chạy lại khi gateway lỗi ([luật chơi](luat-choi-ky-thuat.md))
- **Quyết định / Kết quả**: Khi nhận câu trả lời, harness đọc theo stream và chỉ cắt khi im lặng 12 giây hoặc quá 45 giây. Khi chuẩn bị môi trường, harness cài thư viện từ gói mang theo. Khi gateway hỏng sau khi đã làm được một phần, harness giữ phần đó và kết thúc êm. Chưa đưa vào: phần 0.2.9, nhắc giờ (E7), chống gửi trùng khi script hỏng
- **Lý do**: A/B xen kẽ trên dev, stream 14/20 và 0.2.8 8/20 (p = 0,11). `bien-the` 9/12 và 10/12. Thêm 0.2.9 thì gộp hai tập 15/24, thấp hơn 18/24 của stream. Cái giá: token tăng 16 đến 24% trên dev

### QD-010 · 25/12 · Gateway lặng thì gửi request dự phòng, chưa bỏ request cũ (0.3.1)
- **Trạng thái**: tạm chọn, chờ batch 100 task
- **Bối cảnh**: E7, `20261225-2257-gui-vong2-h030`: 11 lần cắt ở giây 12, hết giờ khi còn một đơn. Đo 26 request không cắt lúc 23:15: 14 cái bị gateway giữ 10-12 giây rồi vẫn trả lời, 9 cái trả lời sau 1-3 giây, 3 cái 429, không cái nào treo
- **Quyết định / Kết quả**: Khi gateway im lặng quá 12 giây, harness gửi thêm một request dự phòng, giữ request cũ và dùng cái có mẩu đầu trước; cả hai lặng thêm 12 giây nữa mới coi là treo và đổi model. Điều kiện Vòng 2: 1/2 (0.3.0) → 5/5 (0.3.1)
- **Lý do**: cắt ở giây 12 bỏ đúng những câu trả lời sắp về. Request treo hẳn vẫn được thay ở giây 12 như trước. Cái giá: token của request bị bỏ không nằm trong số harness báo. Mẫu nhỏ, chưa A/B cùng giờ, nên chưa tách được phần do gateway đỡ chậm

### QD-008 · 26/12 · Bản 0.3.3 (chụp sẵn màn hình đầu, điền form trong một lần gọi, gửi hai request cùng lúc): chưa giữ
- **Trạng thái**: chưa kết luận, cần đo lại lúc gateway chậm
- **Bối cảnh**: E7 ở các bài GUI. A/B xen kẽ 0.3.3 và 0.3.1 trên 6 bài GUI của dev, 13:11-14:14 ngày 26/12
- **Quyết định / Kết quả**: Hai bản cùng đúng 6/6, không lượt nào hết giờ; 0.3.3 mất 435 giây và 31,5 bước, 0.3.1 mất 427 giây và 31,7 bước. Không đạt tiêu chí đặt trước (ít hết giờ hơn hoặc nhanh hơn rõ), nên bản nộp vẫn là 0.3.1
- **Lý do**: Hai thay đổi về bước không làm giảm số bước. Phần gửi hai request chỉ bật khi gateway hay giữ request, mà lúc đo mẩu đầu tới sau 2-3 giây (`b0004`: khoảng 10 giây), nên chưa được thử. Bản vá nằm ở nhánh `harness-0.3.3`, chưa commit

### QD-009 · 26/12 · Không chuyển bài dễ sang V Swift
- **Trạng thái**: chốt cho vòng này
- **Bối cảnh**: 8 bài dev không có GUI, dưới 300 giây và cho kết quả giống nhau ở cả ba batch, chạy lại 2 lượt chỉ bằng V Swift. Ngưỡng đặt trước: ít nhất 15/16 lượt giống
- **Quyết định / Kết quả**: 14/16. Một bài sai cả hai lượt: V Swift bỏ qua phiếu ghi "Đề nghị hủy bị bác, chấp thuận sửa điểm" (E1). Giữ V Pro làm model chính cho mọi bài
- **Lý do**: Token không giảm (130k và 218k mỗi lượt, V Pro 114k ở `b0004`). Có vẻ nhanh hơn `b0004` nhưng khác giờ đo nên không so được. Bài ngắn vốn không hết giờ, nên đổi model chỉ thêm rủi ro sai

### QD-006 · 26/12 · Quy tắc chuyển khoản sang kỳ khác phải áp dụng cả hai chiều
- **Trạng thái**: chốt
- **Bối cảnh**: E1, run `20261226-vi-du-h025`: quy ước có phiếu hoàn lập sau khóa sổ thì không trừ vào kỳ của đơn mà trừ vào tháng lập phiếu; agent làm chiều "bỏ khỏi kỳ cũ" nhưng chỉ lọc phiếu hoàn của các đơn thuộc kỳ đang hỏi, nên sót khoản từ kỳ trước chuyển vào
- **Quyết định / Kết quả**: Khi quy tắc chuyển một khoản sang kỳ hoặc nhóm khác, harness nhắc bỏ khoản đó khỏi nơi cũ VÀ tính vào nơi mới, lọc trên toàn bộ dữ liệu. d1 0/1 → 2/3 (`20261226-d1-h031`); 5 task ví dụ còn lại 5/5 (`20261226-vi-du-h031`)
- **Lý do**: cả 3 lượt đều nhận ra khoản chuyển kỳ; lượt sai còn lại do phát hiện khi chỉ còn khoảng 100 giây (E7). Mẫu nhỏ, chưa đo `bien-the`

### QD-007 · 26/12 · Chờ mẩu trả lời đầu tiên tới 20 giây, tách khỏi ngưỡng im lặng 12 giây
- **Trạng thái**: chốt
- **Bối cảnh**: E7, batch `b0003` chạy trên máy đội (0.3.1): 25/100 bài không gọi finish. Thời gian tới mẩu đầu của 1.547 lần gọi thành công có hai cụm, 1–5 s và 10–12 s (trống 6–9 s); 823 lần gọi bị cắt ở 12 s rồi gửi lại từ đầu
- **Quyết định / Kết quả**: trước mẩu đầu chờ `FIRST` = 20 s; sau mẩu đầu vẫn cắt khi lặng quá `SILENCE` = 12 s. 6 bài dev hết giờ: request bị cắt 74 → 17, gọi finish 1/6 → 4/6, có file kết quả 4/6 → 6/6 (`20261226-do-h032`)
- **Lý do**: cắt sớm chỉ có lợi khi request treo hẳn; ở đây đa số lần cắt là oan. Lưu ý: lúc đo lại, gateway không còn cụm 10 s (mẩu đầu chậm nhất 6,4 s), nên một phần cải thiện có thể do gateway, không hẳn do bản sửa
- **Còn lại**: chờ nhịp 113–300 s mỗi bài. Nguyên nhân là hạn mức token của V Pro ở vòng 1: 53.300 token/phút, trong khi mỗi lần gọi gửi 20–40 nghìn token, nên V Pro chỉ nhận khoảng 2 lần gọi/phút cho cả đội ([API] mục 3.8, xem [luật chơi](luat-choi-ky-thuat.md)). Lúc bão hòa, lượng token đo được là 54–68 nghìn/phút, khớp với trần đó. Vòng 2 hạn mức tính riêng từng task (300.000 token/phút chung ba model) nên nút thắt này không còn. (Bản ghi trước kết luận nhầm là giới hạn theo số request, viết trước khi đọc tài liệu API v1.2.)
