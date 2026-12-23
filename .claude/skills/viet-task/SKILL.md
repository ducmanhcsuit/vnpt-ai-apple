---
name: viet-task
description: Viết task eval có checker tự động. Dùng khi tạo task tự viết cho dev set, hoặc tạo biến thể của một task public để kiểm tra tổng quát hoá.
---

# Viết task eval

Một task tốt mô phỏng đề BTC: đề tiếng Việt tự nhiên, đầu vào thật, và một checker chấm **trạng thái môi trường**, không chấm câu trả lời của agent.

## Định dạng

Theo định dạng kit BTC, vì `track2` chỉ chạy được định dạng này. Chép một task cùng loại trong `tasks/examples/` ra làm khung rồi thay nội dung:

```
eval/tasks/tu-viet/<nhom>-<NN>-<slug>/     # hoặc eval/tasks/bien-the/<public-id>-v<N>/
├── task.toml          # đổi `name`; giữ giới hạn thời gian và mạng như bản gốc
├── instruction.md     # đề, đúng như agent sẽ nhận
├── environment/       # Dockerfile và file đầu vào; có web app thì thêm docker-compose.yaml
├── tests/             # Dockerfile, test.sh, checker, đáp án; ghi điểm ra /logs/verifier/reward.json
├── solution/solve.sh  # lời giải mẫu – agent không bao giờ thấy
└── meta.json          # {"nhom", "do_kho": 1-3, "loai_output", "nguon": "tu-viet" | "<public-id>"}
```

`nhom` là một trong 7 nhóm: `file`, `pdf`, `web`, `gui`, `anh`, `terminal`, `da-buoc`.

## Các bước

1. **Chọn nhóm**: đếm task hiện có theo `meta.json`, chọn nhóm đang ít nhất (trừ khi người dùng chỉ định). Với biến thể: đọc task public gốc trong `dev` (task `holdout` không dùng làm gốc).

2. **Viết đề** (`instruction.md`): giọng người dùng thật, có dấu, nêu rõ output ở đâu và dạng gì như đề BTC thường làm. Với biến thể, đổi ít nhất hai trong ba thứ: dữ liệu, cách diễn đạt, định dạng output, sao cho lời giải cứng cho bản gốc sẽ sai ở bản mới.

3. **Tạo đầu vào** (`environment/`): dữ liệu có chi tiết dễ bẫy – tên file tiếng Việt có dấu, dòng trống, số kiểu `1.234,5`, ô gộp – vừa đủ để task không tầm thường.

4. **Viết checker** (`tests/`): đọc file/trạng thái thật; kiểm tra đúng những gì đề yêu cầu, chấp nhận mọi biến thể đề không ràng buộc (thứ tự cột, khoảng trắng, hoa thường nếu đề không nói); so chuỗi sau khi chuẩn hoá NFC.

5. **Tự kiểm checker** bằng ba lần `.venv/bin/track2 run -p <task> -a <agent>`:
   - `oracle` (chạy lời giải mẫu) → điểm 1.0.
   - `nop` (không làm gì, tức là thiếu file) → 0 điểm.
   - `oracle` sau khi tạm sửa lời giải mẫu cho sai một giá trị → 0 điểm; xong thì trả lời giải mẫu về như cũ.

   Xong khi cả ba lần chạy cho đúng kết quả mong đợi. Báo người dùng: đường dẫn task, nhóm, độ khó, và các output sai đã thử.
