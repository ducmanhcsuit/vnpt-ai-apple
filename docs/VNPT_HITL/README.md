# VNPT Track 2 · Con người đánh giá sau lượt dev

**Quyết định cần ra** — Có nên giữ một thay đổi trong hướng dẫn GUI trước khi đóng gói hay giữ bản đang chạy ổn định? Khoanh vùng trong ba bài dev có tác động thật lên ứng dụng. Công cụ dùng Python chuẩn, chạy cục bộ và không gọi mô hình.

## 1. Xem thử trong một phút

Thư mục này nằm ở `docs/VNPT_HITL/`. Đứng ở gốc repo khi chạy lệnh. Có thể dùng `.venv/bin/python` thay cho `python3`.

```bash
python3 docs/VNPT_HITL/eval/review_dev.py --demo
python3 docs/VNPT_HITL/tests/test_review.py
```

Demo lấy tình huống từ mô tả bài 3 trong b0004. JSON khớp nhưng diff mô phỏng không có thư mới. Đây là dữ liệu minh họa. Khi thực tế thiếu bằng chứng, dùng `?` cho đến khi xác minh được.

## 2. Bạn làm gì với các lượt đã chạy?

Chạy từng lệnh trên máy có job tương ứng. Nếu hai job cùng nằm trên một máy có thể truyền cả hai đường dẫn vào một lệnh.

```bash
python3 docs/VNPT_HITL/eval/review_dev.py jobs/b0004 --review
python3 docs/VNPT_HITL/eval/review_dev.py jobs/b0006 --review
```

Script lấy đúng tên task từ `result.json`, đối chiếu với `eval/split.json` và chỉ mở trajectory cùng artifact của ba bài dev trong danh sách. Bỏ qua tên không xác định. Nếu không có job thật, chỉ chạy demo. Không dùng script cho Private. Mỗi lần review tạo một file JSONL mới dưới `eval/runs/hitl/`, không chỉnh sửa job. Bỏ cờ `--review` để chỉ xem.

| Bài dev | Điều người review cần kiểm tra |
|---|---|
| Phiếu chi · d1.duyet-phieu-chi-gui.s0104 | Hai phiếu đúng trạng thái và lý do, đúng tổng, không tác động phòng khác. |
| Công nợ · d6.han-muc-cong-no.s0100 | Đối chiếu từng mã đơn trong báo cáo với trạng thái đã lưu. Có đủ ba quyết định và không đổi đơn ngoài phạm vi. |
| Nhà cung cấp · d5.chon-nha-cung-cap.s0101 | Đúng một thư thêm vào outbox, đúng người, luồng, tiêu đề, ba nhãn và số tiền đúng như JSON. |

**Mỗi lượt trả lời ba câu.** File đúng đủ chưa? Phần mềm đã lưu đúng hết chưa? Có chắc không gửi trùng hoặc thay đổi ngoài phạm vi? Nhập `y`, `n` hoặc `?`. Ghi bước đầu tiên cần đổi, hành động thay thế và bằng chứng ngắn. Để tra sâu hơn trên lượt dev, dùng ví dụ sau.

```bash
.venv/bin/python eval/show_steps.py jobs/b0004 d5.chon-nha-cung-cap.s0101
```

Đối chiếu với `artifacts/**/action_log.jsonl` và `artifacts/**/db_diff.jsonl` của đúng lượt. Log thao tác cho biết đã bấm gì. Diff cho biết ứng dụng đổi gì. Nếu chưa có file diff hoặc thu thập lỗi, đừng coi đó là bằng chứng chắc chắn chưa gửi. Chỉ đánh PASS khi xác nhận đủ ba điều và có ghi chú bằng chứng.

Công cụ chỉ đưa tín hiệu. So sánh JSON theo kỳ vọng của đội ở đúng ba bài dev. Kiểm nhãn thư chặt theo câu chữ, khác cách viết có thể tạo cảnh báo. Người review kiểm ngữ nghĩa từng trạng thái, thay đổi thừa và nội dung, chịu trách nhiệm về nhãn cuối. Không lưu key, nội dung thư hoặc dữ liệu cá nhân vào ghi chú. Không công khai file review.

## 3. Biến nhận xét của người thành một quy tắc

**Ví dụ từ báo cáo b0004, bài 3.** Bước 22 vừa sửa dấu. Ở bước 23, nếu đã thấy đủ mọi trường đúng trên ảnh và biết chắc chưa gửi, hành động kế tiếp là bấm gửi một lần và kiểm hộp thư đã gửi. Khi ảnh chưa đủ thì chỉ kiểm trường còn thiếu. Khi đã bấm nhưng bị treo, phải xem lại trạng thái trước. Không học một quy tắc kiểu “luôn bấm ở bước 23”.

| Ghi nhận | Quy tắc dùng chung | Trường hợp phản chứng cần thử |
|---|---|---|
| Form đúng, chỉ xem lại cho đến hết giờ | Đủ điều kiện và chưa thực hiện thì thực hiện một lần, xác nhận sau thao tác. | Form thiếu mã thư gốc thì phải bổ sung trước. |
| Đã bấm nhưng mạng bị treo | Xem trạng thái thực. Chỉ thử lại nếu xác nhận chưa ghi. | Thư đã có trong hộp gửi, tuyệt đối không gửi lại. |
| Báo cáo đủ mục, phần mềm thiếu thay đổi | Đối chiếu từng mục cần ghi với kết quả trên ứng dụng. | Có đơn đã xử lý, không lặp lại cả nhóm. |

Nếu ba bài đã đạt ổn định, không cần thay GUI chỉ vì b0004 từng sai. Chọn lỗi còn tái hiện trên bản dự định nộp. Ví dụ nếu liên tục gặp bài 4, ưu tiên test giữ lỗi xuất file chưa xử lý khi có bản nháp cũ. Nếu bài 5 lặp lại, kiểm việc đọc quy chế và lịch sử trước khi gửi hàng loạt. Chỉ đổi một nguyên nhân mỗi lần.

## 4. A/B nếu còn tái hiện lỗi thao tác

A là phiên bản dự định nộp, B là chính phiên bản ấy cộng `B-gui.patch`. Patch chỉ đổi một dòng hướng dẫn trong chuỗi GUI của `harness/prompts.py`. Không thêm model, không có dịch vụ ngoài, không có mã hay dữ liệu để giải riêng từng đề. Đây là hướng dẫn lời nhắc, không cưỡng chế bằng code. Giữ nguyên thời hạn, cấu hình, model, GUI_STICK và ACT_FIRST giữa A và B. Không dùng thêm patch HURRY cũ cho phép thử này.

Đảm bảo đang thử trên bản sao phát triển sạch và lưu lại mã commit gốc. Mỗi lần chạy tạo tên job riêng. Ví dụ dưới đây dùng gateway thật, mất thời gian và token. Chỉ phần này mới cần môi trường thi cục bộ sẵn sàng. Đảm bảo cùng bản kit, cùng key và cấu hình cho hai phía.

```bash
git rev-parse HEAD
git status --short -- harness/prompts.py
git apply --check docs/VNPT_HITL/B-gui.patch
.venv/bin/track2 run -p tasks/public -i '*d5.chon-nha-cung-cap.s0101' --agent-import-path harness.agent:VnptAgent --job-name hitl-a1 -n 1 -k 1
git apply docs/VNPT_HITL/B-gui.patch
git diff -- harness/prompts.py
.venv/bin/python tests/test_harness.py
.venv/bin/track2 run -p tasks/public -i '*d5.chon-nha-cung-cap.s0101' --agent-import-path harness.agent:VnptAgent --job-name hitl-b1 -n 1 -k 1
python3 docs/VNPT_HITL/eval/review_dev.py jobs/hitl-a1 jobs/hitl-b1 --review
```

Dừng nếu kiểm tra patch hoặc test thất bại. Để quay về A trên cùng mã nguồn, sau khi kiểm tra diff và không chỉnh thêm dòng đó, dùng hai lệnh dưới đây.

```bash
git apply -R --check docs/VNPT_HITL/B-gui.patch
git apply -R docs/VNPT_HITL/B-gui.patch
```

Lặp xen kẽ A1, B1, B2, A2, A3, B3. Mỗi lần đổi phía, áp dụng hoặc hoàn tác đúng một lần. Nếu có tín hiệu tốt mới mở rộng sang hai bài khác theo cùng cách. Tổng ba bài × hai bản × ba lần = 18 lượt, bao gồm 6 lượt đầu. Đánh giá ba bài chỉ là bước sàng lọc. Ghi số lượt PASS/FAIL/UNKNOWN, số bài PASS cả 3/3 lần, thao tác sai hoặc trùng, timeout và token. Đừng tính UNKNOWN thành PASS.

**Quyết định giữ B.** Chỉ cân nhắc khi lỗi mục tiêu giảm lặp lại, không làm sai hoặc gửi trùng và có bằng chứng không làm giảm chất lượng chung. Xem tổng hợp holdout theo quy ước đội. Nếu hòa, có thay đổi sai, thiếu dữ liệu hoặc không kịp kiểm chứng thì ưu tiên bản đã chạy ổn định. Không suy ra điểm Private từ ba bài.

## 5. Trước khi nộp

- Ghi quyết định giữ hoặc bỏ vào docs/quyet-dinh.md và số liệu vào docs/bang-diem.md. Không sửa jobs.
- Không import review_dev.py trong harness. Không đưa VNPT_HITL, bộ đáp án dev, file review, thông tin đăng nhập hay log vào image hoặc gói mã nộp. Script đóng gói của đội chọn thư mục harness. Đối chiếu lại nội dung gói.
- Dùng môi trường giống Private, chạy kiểm tra image theo mục 7 hướng dẫn BTC và xem lại thời hạn, model, giới hạn tài nguyên, báo cáo kỹ thuật cùng checksum. Không có bước chờ người duyệt lúc chấm.
- Theo tài liệu BTC vòng 2 mục 1, ngày nhận Docker là 31/12/2026, tối đa 3 lần, chỉ tính bản cuối.

## Giới hạn xác minh

Đã kiểm 11 test offline trên fixture và đọc thử ba lượt giả lập. Patch áp dụng và hoàn tác trên bản sao prompts.py của các commit 866a308, 3dbcdb6 và e8e7647. Chưa chạy gateway hoặc xử lý log thật của b0004 và b0006. Chưa đo điểm hay độ ổn định sau patch.
