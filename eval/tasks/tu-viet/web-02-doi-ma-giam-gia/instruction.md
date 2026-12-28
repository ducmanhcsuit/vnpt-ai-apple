Bạn là nhân viên chăm sóc khách hàng của cửa hàng gia dụng Bình Minh.

Khách vừa gửi các yêu cầu về mã giảm giá **YC-3102**, **YC-3107**, **YC-3111**, **YC-3115**, **YC-3120**. Hãy xử lý trên trang quản trị tại http://shop.local:8080/admin.
Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

Căn cứ vào thể lệ mã giảm giá `/app/files/the_le_khuyen_mai.pdf` và điều kiện riêng của từng mã trên trang Khuyến mãi.

- Yêu cầu làm được theo thể lệ: áp mã khách xin cho đúng đơn, số tiền giảm tính theo thể lệ. Khách xin đổi mã thì gỡ mã cũ rồi áp mã mới.
- Yêu cầu không làm được: giữ nguyên đơn hàng, kể cả mã đang áp.
- Có thể đóng yêu cầu hỗ trợ đã xử lý. Không thực hiện thao tác nào khác.

Cuối cùng, ghi kết quả vào `/app/output/answer.json`, mỗi yêu cầu một mục:

```json
{"YC-...": {"status": "DONE" | "REFUSED", "discount_vnd": <số tiền giảm của mã vừa áp, số nguyên đồng; 0 nếu từ chối>, "reason_code": <mã lý do theo thể lệ, null nếu đã làm>}}
```

Hôm nay là ngày 20/11/2026.
