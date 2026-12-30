---
name: bat-dau-ngay
description: Họp đầu ngày – tóm tắt điểm, nhóm lỗi lớn nhất, lượt nộp còn lại và đề xuất việc hôm nay.
disable-model-invocation: true
---

# Bắt đầu ngày

1. **Đọc trạng thái**:
   - [docs/bang-viec.md](../../../docs/bang-viec.md): việc `dang-lam`, `cho`, tồn đọng.
   - [docs/bang-diem.md](../../../docs/bang-diem.md): các dòng của 2 ngày gần nhất ở cả hai bảng.
   - `phan-tich.md` của run `dev` mới nhất trong `eval/runs/`, nếu có.
   - Mục 2 của [docs/ke-hoach-thi-dau.md](../../../docs/ke-hoach-thi-dau.md): hôm nay thuộc giai đoạn nào, mốc gần nhất là gì.

   Xong khi đã đọc đủ bốn nguồn (nguồn nào chưa có thì ghi "chưa có").

2. **Báo cáo cho người dùng**, đúng năm mục, mỗi mục tối đa 3 dòng:
   1. Giai đoạn hiện tại và số ngày tới mốc gần nhất.
   2. Điểm mới nhất: `tu-viet`, `bien-the`, `dev`, 3/3, leaderboard; tăng hay giảm so với hôm trước.
   3. Ba nhóm mã lỗi nhiều task nhất (mã, số task, một câu mô tả).
   4. Lượt nộp còn lại hôm nay.
   5. Tối đa 3 việc ưu tiên cho hôm nay, mỗi việc có người (theo vai) và điều kiện "xong khi". Việc đang `cho` thì nêu cái gì đang chặn.

3. **Ghi bảng việc** sau khi người dùng đồng ý hoặc sửa: đổi tiêu đề mục "Hôm nay" sang ngày và giai đoạn hiện tại, chuyển việc `xong` hôm trước xuống "Xong gần đây", xoá mục "Xong gần đây" cũ hơn 2 ngày, thêm việc mới.

   Xong khi mục "Hôm nay" mang ngày hôm nay và mọi việc trong đó có người và điều kiện "xong khi".
