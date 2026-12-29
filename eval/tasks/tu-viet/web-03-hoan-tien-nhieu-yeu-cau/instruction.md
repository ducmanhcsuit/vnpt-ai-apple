Bạn trực chăm sóc khách hàng của Cửa hàng Đồ da Bốn Mùa. Hãy giải quyết **mọi yêu cầu hỗ trợ gửi ngày 20/10/2026 còn ở tình trạng "Mới"** trên trang quản trị http://shop.local:8080/quan-ly, theo `/app/files/chinh_sach_doi_tra.pdf`.

Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

Lập phiếu hoàn tiền và đóng yêu cầu theo đúng chính sách. Không đụng tới yêu cầu gửi ngày khác, không sửa đơn hàng.

Cuối cùng ghi `/app/output/ket_qua.json`, mỗi yêu cầu một khóa:

```json
{"YC-..": {"ket_qua": "HOAN" | "TU_CHOI" | "CHO_BO_SUNG", "so_tien": <số nguyên đồng, 0 nếu không hoàn>, "ma_ly_do": <mã lý do theo chính sách, hoặc null nếu được hoàn>}}
```
