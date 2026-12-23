---
name: chay-eval
description: Chạy eval harness trên một tập task, tóm tắt kết quả, so với lần trước và ghi bảng điểm. Dùng khi cần đo điểm, kiểm tra một thay đổi, hoặc đo Stability (chạy lặp 3 lần).
---

# Chạy eval

## Các bước

1. **Chốt đầu vào**: tập (`tu-viet`, `dev`, `holdout`, `bien-the`, danh sách task cụ thể, hoặc kết hợp), số lần lặp (1, hoặc 3 để đo 3/3), và commit hiện tại. Có thay đổi chưa commit thì ghi commit là `<hash>-dirty`.

2. **Chạy** bằng lệnh Eval ở mục "Lệnh" của `CLAUDE.md`, với run ID `<YYYYMMDD-HHMM>-<tap>-<ghi-chu>`. Mục đó còn trống thì dừng và báo người dùng. Chạy nền khi tập lớn.

3. **Viết `summary.md`** trong `eval/runs/<run-id>/`, lấy số liệu từ `jobs/<run-id>/` (thư mục này để nguyên, không ghi thêm gì):
   - Đúng / tổng và %, tổng và theo nhóm task.
   - 3/3 nếu lặp 3 lần, kèm danh sách task dao động (đúng 1–2/3).
   - Token trung bình mỗi task đúng, thời gian trung bình, số timeout, số lỗi API.
   - Danh sách task fail (với `holdout`: chỉ ghi số lượng).

4. **So sánh** với dòng gần nhất cùng tập trong [docs/bang-diem.md](../../../docs/bang-diem.md): chênh lệch từng chỉ số, task mới đạt, và **mọi task trước đạt nay fail** (gọi là hồi quy, liệt kê từng ID).

5. **Ghi bảng điểm**: thêm một dòng vào bảng "Eval cục bộ".

   Xong khi dòng đã có trong bảng điểm và mọi hồi quy đã được nêu tên. Báo người dùng: điểm, chênh lệch, hồi quy; nếu có task fail trong tập được phép phân tích, gợi ý chạy `phan-tich-loi`.
