Bạn là kế toán thanh toán của Công ty Cổ phần Xây lắp Trường Sơn.

Phòng Thi công đang có một số đề nghị thanh toán công tác phí chờ duyệt. Hãy xử lý hết các đề nghị đó trên phần mềm quản trị chứng từ tại http://erp.local:8080/erp.
Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

- Đối chiếu từng đề nghị, giấy đề nghị đính kèm (file PDF mở từ trang chi tiết) và hồ sơ nhân sự trên phần mềm với quy chế `/app/files/quy_che_cong_tac_phi.pdf` và danh sách quyết định `/app/files/danh_sach_quyet_dinh_cu_di.pdf`.
- Đủ điều kiện: duyệt với đúng số tiền được thanh toán theo quy chế (số nguyên đồng). Không đủ điều kiện: từ chối với đúng mã lý do.
- Không đụng tới đề nghị của phòng khác hay đề nghị đã xử lý.

Xong thì ghi báo cáo vào `/app/output/answer.json`:

```json
{"duyet": {"<số đề nghị>": <số tiền duyệt>}, "tu_choi": {"<số đề nghị>": "<mã lý do>"}, "tong_duyet": <tổng số tiền đã duyệt>}
```

Hôm nay là ngày 20/05/2026.
