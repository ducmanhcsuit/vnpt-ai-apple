Bạn xử lý đơn cho Văn phòng phẩm Bút Sen. Sáng 19/11/2026 hộp thư http://shop.local:8080/mail có một loạt thư về việc hủy đơn. Hãy xử lý hết theo `/app/files/quy_trinh_huy_don.pdf`; đơn hàng ở http://shop.local:8080/admin/orders, email đăng ký của khách ở `/app/files/danh_ba.xlsx`.

Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

- Hủy các đơn được phép hủy và trả lời thư đúng mẫu trong quy trình.
- Không thao tác gì khác trên phần mềm.

Cuối cùng ghi `/app/output/tong_hop.json`:

```json
{"da_huy": ["DH-...."], "tu_choi": {"DH-....": "<mã lý do>"}, "thu_khong_xu_ly": ["M-..."]}
```

`thu_khong_xu_ly`: các thư đến không cần hủy đơn và không cần trả lời.
