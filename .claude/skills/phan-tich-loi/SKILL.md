---
name: phan-tich-loi
description: Phân tích các task fail của một run – gán mã lỗi E1–E9 có bằng chứng, gom nhóm, đề xuất hướng sửa tổng quát. Dùng sau khi chạy eval, hoặc khi hỏi vì sao một task bị sai.
---

# Phân tích lỗi

Bảng mã lỗi E1–E9 nằm ở mục 2.1 của [docs/ke-hoach-thi-dau.md](../../../docs/ke-hoach-thi-dau.md). Phân tích được mọi tập (`dev`, `tu-viet`, `bien-the`); task public không có bộ chấm thì so kết quả giữa các run và đối chiếu với tài liệu gốc của đề.

## Các bước

1. **Chọn run**: run người dùng chỉ định, mặc định là run `dev` mới nhất trong `jobs/`.

2. **Gán mã cho từng task fail**: đọc `instruction.md` của task, rồi `agent/trajectory.json` và output của checker trong `verifier/` của lượt đó ở `jobs/<run-id>/`. Tìm **bước sai đầu tiên** – nơi agent rẽ sai, không phải nơi triệu chứng lộ ra. Gán đúng một mã chính:
   - Một mã E1–E9 phù hợp; hoặc
   - `CHECKER` nếu agent đúng mà checker chấm sai (chỉ với `tu-viet`, `bien-the`); hoặc
   - Mã mới `E10+`: thêm vào bảng trong kế hoạch trước, rồi dùng.

   Mỗi task kèm bằng chứng: số bước và trích nguyên văn ngắn từ trajectory.

3. **Viết `phan-tich.md`** trong `eval/runs/<run-id>/`:

   | Task | Mã | Bước sai đầu tiên | Bằng chứng |
   |---|---|---|---|

   Nếu run lặp 3 lần, thêm mục "Task dao động" với nguyên nhân khả dĩ (nhiệt độ, thời gian tải trang, thứ tự tool...).

4. **Gom nhóm**: đếm theo mã, sắp giảm dần. Với 2–3 nhóm lớn nhất, viết hướng sửa dưới dạng quy tắc chung "Khi <tình huống>, harness sẽ <hành vi>", thành phần cần sửa (analyzer, loop, tool, verifier, budget, prompt, router), và các task dự kiến được cứu. Kiểm [docs/quyet-dinh.md](../../../docs/quyet-dinh.md) xem hướng đó đã thử và bị bỏ chưa.

   Xong khi mọi task fail trong phạm vi đều có đúng một mã và bằng chứng. Báo người dùng: bảng đếm theo mã và các hướng sửa đề xuất, để chọn nhóm đưa vào `sua-loi`.
