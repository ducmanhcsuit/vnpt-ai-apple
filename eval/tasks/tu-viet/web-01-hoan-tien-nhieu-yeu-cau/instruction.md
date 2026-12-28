Bạn là nhân viên chăm sóc khách hàng của cửa hàng đồ bếp Mộc Lan.

Hãy xử lý các yêu cầu hoàn tiền **YC-2411**, **YC-2418**, **YC-2423**, **YC-2427**, **YC-2430** trên trang quản trị tại http://shop.local:8080/quan-ly.
Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

Chính sách hoàn tiền của cửa hàng nằm ở `/app/files/chinh_sach_hoan_tien.pdf`. Xét từng sản phẩm khách xin hoàn:

- Được hoàn theo chính sách: lập phiếu hoàn tiền trên trang quản trị cho đúng sản phẩm, đúng số tiền, đúng lý do; ghi chú là mã yêu cầu hỗ trợ. Mỗi sản phẩm một phiếu.
- Không được hoàn: không lập phiếu.
- Có thể đóng yêu cầu hỗ trợ đã xử lý. Không thực hiện thao tác nào khác.

Cuối cùng, ghi kết quả vào `/app/output/answer.json`, mỗi yêu cầu một mục:

```json
{"YC-...": {"status": "DONE" | "PARTIAL" | "REFUSED", "refund_vnd": <tổng tiền đã hoàn của yêu cầu, số nguyên đồng, 0 nếu không hoàn>, "reason_code": <mã lý do theo chính sách, hoặc null>}}
```

`DONE`: hoàn mọi sản phẩm khách xin, `reason_code` là `null`.
`PARTIAL`: chỉ hoàn được một phần, `reason_code` là mã lý do của phần không được hoàn.
`REFUSED`: không hoàn sản phẩm nào.

Hôm nay là ngày 09/09/2026.
