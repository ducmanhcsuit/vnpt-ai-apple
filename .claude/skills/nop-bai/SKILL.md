---
name: nop-bai
description: Chuẩn bị và kiểm tra trước khi nộp – leaderboard vòng 1 hoặc Private Test – rồi ghi lượt nộp.
disable-model-invocation: true
---

# Nộp bài

Lượt nộp có hạn và người dùng là người bấm nộp. Skill này dừng lại xin xác nhận trước khi nộp.

Hỏi người dùng nộp loại nào nếu chưa rõ: **leaderboard** (vòng 1, đến 30/12) hay **Private Test** (31/12).

## Leaderboard

1. **Kiểm điều kiện**, dừng và báo nếu một điều không đạt:
   - Không có thay đổi chưa commit.
   - [docs/bang-diem.md](../../../docs/bang-diem.md) có run `tu-viet` và `bien-the` cho đúng commit này.
   - Số lượt đã nộp hôm nay (bảng "Lượt nộp") dưới 5.

2. **Trình người dùng**: commit; thay đổi chính kể từ lượt nộp trước; điểm local `tu-viet`/`bien-the`; số lượt còn lại hôm nay. Hỏi: "Nộp commit `<hash>` lên leaderboard?"

3. **Sau khi được đồng ý**: nộp bằng lệnh CLI BTC trong mục "Lệnh" của `CLAUDE.md`, hoặc để người dùng tự nộp nếu mục đó trống. Thêm dòng vào bảng "Lượt nộp", để trống điểm leaderboard.

4. **Khi có điểm leaderboard**: điền điểm và độ lệch local – leaderboard. Lệch quá 10 điểm phần trăm thì báo người dùng: eval local cần sửa trước khi tin tiếp.

   Xong khi dòng nộp có đủ điểm leaderboard và độ lệch.

## Private Test

1. Kiểm commit đóng băng theo từng mục trong [dong-goi.md](dong-goi.md); ghi đạt/không đạt kèm bằng chứng (lệnh đã chạy, output).
2. Trình người dùng toàn bộ checklist, số lượt Private đã dùng (tối đa 3) và giờ hiện tại so với kế hoạch (lượt 1 trước 12:00, chốt trước 18:00). Hỏi xác nhận.
3. Sau khi nộp, ghi dòng vào bảng "Lượt nộp" với vòng `private`.

   Xong khi mọi mục trong `dong-goi.md` đều đạt và lượt nộp đã được ghi.
