---
name: sua-loi
description: Sửa một nhóm lỗi của harness và kiểm chứng bằng eval trên task có bộ chấm (tu-viet, bien-the) trước khi giữ lại. Dùng khi đã chọn được mã lỗi hoặc hướng sửa cần làm.
---

# Sửa lỗi

## Các bước

1. **Nêu giả thuyết**: mã lỗi, quy tắc chung "Khi <tình huống>, harness sẽ <hành vi>", và danh sách task dự kiến được cứu (lấy từ `phan-tich.md`). Quy tắc chỉ nói được bằng tên, đường dẫn hay dữ liệu của một task cụ thể thì quay lại `phan-tich-loi` tìm nguyên nhân sâu hơn.

2. **Sửa nhỏ nhất có thể** trong đúng thành phần đã chọn. Logic xác định được (parser, tool, verifier, budget) thì viết unit test trước, thấy test đỏ rồi mới sửa cho xanh.

3. **Đo nhanh**: dùng `chay-eval` trên các task dự kiến được cứu. Không task nào chuyển sang đạt thì quay lại bước 1.

4. **Đo đầy đủ**: dùng `chay-eval` trên `tu-viet` và `bien-the`, so với bản đang giữ. Giữ thay đổi khi cả hai đúng:
   - nhóm lỗi cần sửa giảm so với dòng gần nhất trong [docs/bang-diem.md](../../../docs/bang-diem.md);
   - tổng số lượt đúng của `tu-viet` + `bien-the` không giảm.

   Lượt nào chờ nhịp gateway quá nửa thời gian thì ghi chú lại và không dùng để kết luận.

   Token hoặc thời gian trung bình tăng quá 20% thì báo người dùng quyết định.

5. **Chốt kết quả**:
   - **Giữ**: commit theo quy ước trong `CLAUDE.md`; cập nhật [docs/bang-viec.md](../../../docs/bang-viec.md); nếu đây là lựa chọn thiết kế, thêm mục vào [docs/quyet-dinh.md](../../../docs/quyet-dinh.md).
   - **Bỏ**: hoàn tác code; thêm mục "đã thử, bỏ" vào `docs/quyet-dinh.md` với điểm trước/sau và lý do.

   Xong khi bảng điểm có dòng cho run sau khi sửa và kết quả giữ/bỏ đã được ghi. Báo người dùng: quy tắc đã áp dụng, điểm trước → sau, giữ hay bỏ.
