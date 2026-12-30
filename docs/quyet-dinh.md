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

### QD-015 · 28/12 · Bản 0.3.9: chặn ghi trùng, thư không dấu và file kết quả sai mẫu bằng code
- **Trạng thái**: đã sửa trên 0.3.2, test offline đạt, đã đo trên bien-the, chưa chốt
- **Bối cảnh**: E1 và E2. Prompt 0.3.8 cấm tạo bản ghi thử mà `mcDXdUa` vẫn tạo đơn trùng; các lượt E2 của `bien-the` đều là thư viết không dấu, mà thư đã gửi thì không rút lại được
- **Quyết định / Kết quả**: Khi script gửi lại đúng một POST đã ghi thành công ở lệnh trước, harness trả kết quả cũ và báo cho model, không ghi lần hai. Khi nội dung sắp gửi là tiếng Việt không dấu, harness dừng trước khi gửi. Khi model gọi finish, harness so file kết quả với đề (thiếu file, thiếu khóa, sai kiểu) và trả lại nhiều nhất hai lần. Muốn cố ý gửi lại thì kèm header `X-Gui-Lai`
- **Kiểm offline**: phát lại lệnh của `mcDXdUa` và `Tzf8MKr` trên web app thật: 5 đơn, trong đó một đơn trùng → 4 đơn đúng. Kiểm ngược 573 lượt cũ (không gồm holdout): không lượt nào đạt 1.0 bị báo sai file; 10 lượt bị báo đều thật sự thiếu file và đều dừng khi chưa gọi finish, nên phần kiểm file chỉ là bảo hiểm, chưa có lượt cũ nào chứng tỏ nó cứu được điểm
- **Đo 28/12 trên bien-the, A/B xen kẽ**: 0.3.9 11/12, 0.3.2 7/12, chờ nhịp ngang nhau (345 và 348 giây). Chặn thư không dấu kích hoạt 1 lượt và lượt đó đúng; chặn ghi trùng và kiểm file chưa kích hoạt. 5 lượt sai của 0.3.2 là E7 ×2, E10 ×2, E1 ×1, không lượt nào thuộc loại lỗi bản này chặn. Kết luận: không thấy gây hại, chưa chứng tỏ được tăng điểm nhiều
- **Giới hạn**: chỉ thấy lần ghi qua thư viện `requests`; không thấy `curl`, `urllib` và thao tác trên màn hình. Đổi trạng thái A → B → A bằng cùng một nội dung thì lần thứ ba bị coi là trùng, model phải kèm `X-Gui-Lai`

### QD-019 · 29/12 · Bản 0.3.13: soát chữ không dấu trong cả script trước lần ghi đầu tiên
- **Trạng thái**: đã sửa trên 0.3.12, test offline đạt, CHƯA đo trên gateway
- **Bối cảnh**: E2, tái hiện offline, chưa thấy ở lượt chạy nào. Script ghi xong một ghi chú ngắn không dấu (dưới 8 từ nên không bị chặn) rồi mới bị chặn ở thư dài; ghi chú đó không sửa được nữa, gửi lại đủ dấu thì thành hai bản ghi
- **Quyết định / Kết quả**: Khi trong mã của script có câu tiếng Việt không dấu, harness dừng trước lần ghi đầu tiên của script đó. Mỗi câu chỉ dừng một lần: chạy lại nguyên script thì đi tiếp, vì câu đó có thể chỉ là dữ liệu đối chiếu; nếu nó thật sự được gửi thì vẫn bị chặn ở lần gửi đó. Bỏ qua chú thích, docstring, `print` và thông báo lỗi
- **Sửa thêm trong cùng bản**: lời nhắc `UNACCENTED` không còn hứa phần đã ghi sẽ không bị ghi trùng, mà dặn giữ nguyên chữ hoặc bỏ khỏi script. `HARNESS_ACT_FIRST=0` dùng lại nguyên văn hai lời nhắc trước 0.3.11 (trước đó câu bị cụt nên nhánh đối chứng bị lệch)
- **Giới hạn**: script chỉ có câu ngắn vẫn lọt; nội dung đọc từ file ngoài hoặc từ module tự viết thì chỉ được kiểm ở từng lần gửi; `curl` và thao tác trên màn hình không được kiểm

### QD-018 · 29/12 · Bản 0.3.12: sửa các lỗi tìm được khi review 0.3.9–0.3.11
- **Trạng thái**: đã sửa trên 0.3.11, test offline đạt, CHƯA đo trên gateway
- **Bối cảnh**: review code 0.3.9–0.3.11, tái hiện offline, chưa thấy ở lượt chạy nào. Hai bản ghi chỉ khác dấu ("Hòa" và "Hoa") bị coi là trùng nên lần sau không được ghi; thư đủ dấu dạng NFD có thể bị chặn và khóa JSON dạng NFD bị báo sai; khối JSON ví dụ gọi API bị lấy làm mẫu file kết quả
- **Quyết định / Kết quả**: Khi so trùng, harness chỉ bỏ qua khác biệt về hoa thường, khoảng trắng và dạng Unicode; khác dấu thì gửi thật. Khi kiểm chữ và khóa tiếng Việt, harness chuẩn hóa NFC trước. Khi đề có đúng một khối JSON, harness chỉ coi đó là mẫu nếu dòng chữ ngay trước khối nêu file `.json` trong `/app/output`
- **Sửa thêm trong cùng bản**:
  - Khi script đăng nhập lại bằng đúng nội dung cũ, harness coi là cùng một người dù cookie đổi. Lần ghi mà phản hồi có đặt cookie cũng được nhớ, trừ khi đó là lần đăng nhập
  - Khi thư có tệp đính kèm, harness kiểm chữ không dấu ở các trường chữ của form. Thêm 13 âm tiết để nhận ra nhiều câu không dấu hơn
  - Khi lệnh nhắc địa chỉ ngoài đề, `git clone`, `pip install`, `require("http")` và `__import__("requests")` cũng tính là kết nối mạng; `mysql://` trong file cấu hình thì không
  - Lần kiểm đầu của `finish` cũng tính vào hai lần trả lại
  - Khi câu trả lời bị cắt vì quá dài hai lần, bài GUI cũng đổi model (khoảng 105 giây, bản 0.3.11 là 225)
  - `HARNESS_GUI_STICK=2` và `HARNESS_ACT_FIRST=0` tắt từng thay đổi của QD-017 để đo riêng
- **Giữ lại dù QD-015 không nêu**: báo thừa khóa, kiểm chữ không dấu trong file JSON kết quả, và lời nhắc liệt kê những lần vừa ghi
- **Kiểm offline**: chữ không dấu: 0/736 dòng tiếng Việt đủ dấu và 0/9.485 đoạn tiếng Anh bị báo nhầm; bỏ dấu 736 dòng đó thì bắt được 437. 40 đề từng đọc được mẫu (trong `dev`, task ví dụ và task của đội) vẫn đọc được đủ 40
- **Giới hạn**: chuỗi ngắn không dấu không bị chặn trước khi gửi; nếu model gửi rồi sửa cho đủ dấu và gửi lại thì nay thành hai bản ghi. API trả 200 cho lần ghi thì không được nhớ, vì không phân biệt được với lệnh tìm kiếm; đăng nhập lấy token mới, form có mã CSRF, hoặc trang đổi cookie sau mỗi lần ghi thì lần gửi lại vẫn có thể lọt. Cùng tài khoản đổi chi nhánh rồi gửi đúng nội dung cũ thì bị coi là trùng, phải kèm `X-Gui-Lai`. Chưa phát lại được ca `mcDXdUa` vì máy này không có job cũ

### QD-016 · 28/12 · Bản 0.3.10: địa chỉ lạ chỉ bị chặn khi lệnh có thể kết nối mạng
- **Trạng thái**: đã sửa trên 0.3.9, test offline đạt, đã chạy thử hai bài với model thật, chưa đo trên cả tập
- **Bối cảnh**: Harness từ chối mọi lệnh chứa địa chỉ nội bộ mà đề không nêu, kể cả lệnh chỉ sửa file cấu hình có sẵn địa chỉ đó. Model phải ghép chuỗi `"127" + "." + ...` để lách, tốn bước. Có ở mọi batch từ `b0002` tới `b0005`
- **Quyết định / Kết quả**: Khi lệnh nhắc tới địa chỉ ngoài đề, harness chỉ từ chối nếu trong lệnh có công cụ hoặc thư viện kết nối mạng (`CLIENT` trong `agent.py`)
- **Kiểm offline**: 51 lần từ chối vì địa chỉ trong 666 lượt cũ (không gồm holdout): 41 lần gọi `curl` tới địa chỉ lạ vẫn bị chặn, 10 lần chỉ sửa file cấu hình nay được chạy
- **Chạy thử 28/12**: d3.sua-cau-hinh.s0100 và s0102, mỗi bài một lượt: không còn lần từ chối nào, cả hai gọi finish, file kết quả giống `b0004` và `b0005`
- **Giới hạn**: lệnh vừa sửa file có địa chỉ lạ vừa gọi mạng tới địa chỉ hợp lệ vẫn bị từ chối. Chạy một script có sẵn với địa chỉ lạ làm tham số (`python3 a.py http://...`) thì không còn bị chặn; chưa thấy lượt cũ nào làm vậy
### QD-007 · 26/12 · Chờ mẩu trả lời đầu tiên tới 20 giây, tách khỏi ngưỡng im lặng 12 giây
- **Trạng thái**: chốt
- **Bối cảnh**: E7, batch `b0003` chạy trên máy đội (0.3.1): 25/100 bài không gọi finish. Thời gian tới mẩu đầu của 1.547 lần gọi thành công có hai cụm, 1–5 s và 10–12 s (trống 6–9 s); 823 lần gọi bị cắt ở 12 s rồi gửi lại từ đầu
- **Quyết định / Kết quả**: trước mẩu đầu chờ `FIRST` = 20 s; sau mẩu đầu vẫn cắt khi lặng quá `SILENCE` = 12 s. 6 bài dev hết giờ: request bị cắt 74 → 17, gọi finish 1/6 → 4/6, có file kết quả 4/6 → 6/6 (`20261226-do-h032`)
- **Lý do**: cắt sớm chỉ có lợi khi request treo hẳn; ở đây đa số lần cắt là oan. Lưu ý: lúc đo lại, gateway không còn cụm 10 s (mẩu đầu chậm nhất 6,4 s), nên một phần cải thiện có thể do gateway, không hẳn do bản sửa
- **Còn lại**: chờ nhịp 113–300 s mỗi bài. Nguyên nhân là hạn mức token của V Pro ở vòng 1: 53.300 token/phút, trong khi mỗi lần gọi gửi 20–40 nghìn token, nên V Pro chỉ nhận khoảng 2 lần gọi/phút cho cả đội ([API] mục 3.8, xem [luật chơi](luat-choi-ky-thuat.md)). Lúc bão hòa, lượng token đo được là 54–68 nghìn/phút, khớp với trần đó. Vòng 2 hạn mức tính riêng từng task (300.000 token/phút chung ba model) nên nút thắt này không còn. (Bản ghi trước kết luận nhầm là giới hạn theo số request, viết trước khi đọc tài liệu API v1.2.)

### QD-011 · 26/12 · Bản 0.3.5: gộp `main` với nhánh 0.3.x, hai lời nhắc mới
- **Trạng thái**: đã đo `bien-the`, thay bởi QD-014
- **Bối cảnh**: `main` và nhánh đo cùng mang tên 0.3.2 nhưng khác cách chờ gateway. `b0004` (89,6 điểm) có bài báo xong khi chưa thao tác trên phần mềm (E5, E7) và bài script bỏ quy tắc đã đọc (E1)
- **Quyết định / Kết quả**: Giữ request dự phòng (đã chạy đủ 100 bài ở `b0004`), không dùng cách chờ 20 giây (QD-007). Lấy từ `main` phần chống gửi trùng khi `curl -X POST -L`. Khi agent báo xong mà chưa ghi gì lên phần mềm hoặc web đề nêu, harness hỏi lại một lần. Trước khi chạy script ghi kết quả, harness yêu cầu đối chiếu script với danh sách quy tắc
- **Lý do**: bản này chứa lại hai phần của 0.2.9 mà QD-005 từng để ngoài, vì 0.2.9 + stream đo được 15/24, stream 18/24. Mẫu nhỏ nên chưa rõ có hại thật không: phải đo `bien-the` trước khi nộp. Bài hết giờ khi còn dưới 30 giây thì lời hỏi lại không cứu được

### QD-012 · 26/12 · Bản 0.3.6: gắn tên tệp lên ảnh, bắt ghi lại điều đã đọc, không tạo bản ghi thử
- **Trạng thái**: đã đo `bien-the`, thay bởi QD-014
- **Bối cảnh**: run `20261226-1815-bien-the-h035`, E9 3 lượt và E1 1 lượt. Có lượt xem 5 ảnh cùng lúc rồi chép nội dung lệch đi một tệp, và ghi kết quả cho tệp chưa hề xem. Có lượt tạo bản ghi trống để dò form rồi tạo lại, lỗi này gặp lần thứ hai
- **Quyết định / Kết quả**: Khi model xem từ hai ảnh trong một lượt, harness in tên tệp ở dải vàng dưới mỗi ảnh, liệt kê tệp vừa xem và tệp chưa xem được, và yêu cầu ghi mỗi tệp một dòng dữ kiện trước khi tính. Khi cần biết form, harness yêu cầu chỉ mở trang để đọc; đã tạo bản ghi thì làm tiếp trên chính nó
- **Lý do**: dải nằm dưới ảnh để tọa độ phóng to không đổi; xem một ảnh thì không gắn. Quy tắc về form chỉ là lời nhắc trong prompt, harness không chặn được. Đọc nhầm nội dung của một ảnh đúng tên thì bản này không sửa

### QD-013 · 27/12 · Bản 0.3.7: giữ trọn ghi chú đọc ảnh khi lược hội thoại
- **Trạng thái**: đã đo `bien-the`, thay bởi QD-014
- **Bối cảnh**: run `20261227-0113-bien-the-h036` (9/12). Một lượt đã tính đúng mức giảm giá trong ghi chú đọc ảnh, nhưng harness cắt ghi chú còn 1.500 ký tự và bỏ khúc giữa, nên lần tính sau quên mức giảm. Dòng báo "đã được lược bớt" đặt ở chỗ ảnh cũ còn làm model tưởng ghi chú cũng mất và tốn một lượt dựng lại quy tắc
- **Quyết định / Kết quả**: Khi lược ảnh cũ, harness giữ ghi chú đọc ảnh tới 6.000 ký tự và nói rõ ghi chú vẫn còn ở phía trên. Khi vượt ngữ cảnh phải bỏ các bước cũ, harness gom ghi chú của model lại thay vì bỏ hết
- **Lý do**: trong 36 lượt `bien-the`, 38 trên 216 ghi chú dài hơn 1.500 ký tự, chỉ 2 dài hơn 6.000. Mỗi lượt thêm trung bình khoảng 2.300 ký tự vào hội thoại. Bản này không giúp lượt hết giờ do gateway nghẽn

### QD-014 · 27/12 · Bản 0.3.8: quay về 0.3.2, chỉ thêm ba quy tắc ngắn trong prompt
- **Trạng thái**: chưa chốt; đo xen kẽ `bien-the` 10/12, 0.3.2 được 11/12 (`20261227-1258-bien-the-ab-h038-h032`)
- **Bối cảnh**: đo xen kẽ `bien-the` (`20261227-0243-bien-the-ab-h037-h032`): 0.3.7 được 7/12, 0.3.2 được 9/12. Hai lượt của 0.3.2 viết thư không dấu (E2), một trong đó còn tạo bản ghi thử (E1); 0.3.7 không gặp lỗi nào trong hai lỗi này
- **Quyết định / Kết quả**: Khi viết nội dung tiếng Việt, harness viết đủ dấu và chép nguyên văn mẫu câu của đề. Khi dữ liệu có nhiều múi giờ, harness đổi bằng độ lệch cố định. Khi cần biết form, harness chỉ mở trang để đọc, không tạo bản ghi thử. Bỏ khỏi bản này các phần khác của 0.3.5, 0.3.6, 0.3.7: lời hỏi lại khi chưa thao tác, yêu cầu đối chiếu script với quy tắc, chống gửi trùng khi `curl -X POST -L`, dải tên tệp dưới ảnh, ghi chú đọc ảnh dài
- **Lý do**: chênh 2 lượt trên 12 chưa đủ kết luận 0.3.7 kém hơn, nhưng không có dấu hiệu tốt hơn, trong khi model viết nhiều hơn 19%. Phần đã bỏ chỉ thêm lại khi đo riêng thấy có lợi

### QD-017 · 28/12 · Bản 0.3.11: sắp hết giờ thì thao tác trước, bài GUI gọi lại V Pro lâu hơn mới đổi model
- **Trạng thái**: đã sửa trên `main` (0.3.10 cộng ba quy tắc của 0.3.8), test offline đạt, CHƯA đo trên gateway
- **Bối cảnh**: E7, `b0004`: ba bài hết giờ khi đã biết đáp án đủ hoặc gần đủ nhưng chưa bấm nút hay gửi thư, trong khi lời nhắc cuối giờ chỉ bảo ghi file. V Swift làm thay ở bài GUI bấm trượt và gõ nhầm ô
- **Quyết định / Kết quả**: (1) Khi sắp hết giờ mà đề yêu cầu thao tác, harness nhắc thao tác trước, rồi ghi file, rồi finish (`prompts.py`). (2) Khi bài làm qua màn hình, harness gọi lại V Pro và chỉ đổi model sau 4 lần lỗi liên tiếp, trước là 2 (`GUI_STICK`). Phải đo riêng từng thay đổi
- **Lý do**: không gán model theo tên bài vì Private Test có bài mới, và trái luật cứng 1. Không bỏ hẳn dự phòng vì vòng 2 BTC không chạy lại lượt hỏng do gateway. Đổi model không phải nguyên nhân chính của hết giờ: trên `dev`, `b0005` không đổi lần nào mà 15 bài không gọi finish, `b0004` có 51 bước đổi và 9 bài
- **Giới hạn**: nếu V Pro treo thật thì bài GUI mất thêm khoảng 25 giây trước khi có model dự phòng

### QD-020 · 29/12 · Chưa áp dụng `docs/VNPT_HITL/B-gui.patch`
- **Trạng thái**: chưa áp dụng, chỉ xem lại nếu lỗi còn tái hiện trên bản dự định nộp
- **Bối cảnh**: patch nhắm lỗi "form đã đúng mà chỉ xem lại tới hết giờ". Soát 12 lượt của ba bài GUI dev (`b0002` đến `b0005`): 4 đúng, 8 sai, không lượt nào ghi trùng; chỉ 1/8 lượt sai khớp rõ lỗi này (`eval/runs/hitl/review-b0002-b0005.md`, nhãn do Claude đề xuất, chờ người xác nhận)
- **Lý do**: 0.3.11 đã có lời nhắc "form đã điền đúng thì bấm gửi luôn" mà chưa được đo; thêm một câu cùng ý sẽ không tách được tác dụng
- **Sửa kèm**: `review_dev.py` báo "CHƯA RÕ" với mọi log thật vì không hiểu dòng kết thúc `_end` của `db_diff.jsonl`

### QD-021 · 29/12 · Bản 0.3.14: một model bị 429 kéo dài thì tạm chuyển sang model khác
- **Trạng thái**: test offline đạt, cơ chế đổi model đã chạy trên gateway thật, CHƯA đo khi V Pro hoạt động
- **Bối cảnh**: E7. Ngày 29/12 V Pro trả 429 liên tục cả với một câu "hi", V Swift và V Flash vẫn trả lời; 0.3.13 chờ V Pro mãi, 7 phút không có bước nào (`hitl-a1`, đã dừng). Tài liệu API mục 3.8 chia hạn mức theo từng model
- **Quyết định / Kết quả**: Khi một model bị 429 từ 3 lần liên tiếp trong ít nhất 40 giây, harness cho model đó nghỉ 120 giây và dùng model kế tiếp, hết hạn thì thử lại. `hitl-a2-h0314`: 37 đến 39 bước mỗi bài thay vì 0, nhưng 0/3 bài GUI đúng (xem QD-022)
- **Giới hạn**: nếu cả ba model chung một hạn mức thì đổi model không giúp gì, chỉ tốn vài request

### QD-022 · 29/12 · Bản 0.3.15: V Swift và V Flash dùng tọa độ thang 0 đến 1000
- **Trạng thái**: test offline đạt, đã thử trên ảnh tự tạo, CHƯA đo trên task
- **Bối cảnh**: hai model dự phòng luôn bấm trượt ở bài GUI. Thử trên ảnh có nút ở vị trí biết trước: hiểu là pixel trúng 0/11, hiểu là thang 0 đến 1000 trúng 11/11. Nếu hội thoại có sẵn tọa độ pixel thì hai model lẫn hai thang
- **Quyết định / Kết quả**: Khi gửi cho model dùng thang 0 đến 1000, harness đổi tọa độ trong hội thoại và mô tả công cụ sang thang đó, rồi đổi câu trả lời về pixel (`harness/coords.py`). Trúng 11/12 khi hội thoại có sẵn tọa độ. V Pro không bị ảnh hưởng
- **Giới hạn**: ảnh nhỏ trong `view_image` chưa từng xem toàn cảnh thì không đổi được vì chưa biết cỡ ảnh
