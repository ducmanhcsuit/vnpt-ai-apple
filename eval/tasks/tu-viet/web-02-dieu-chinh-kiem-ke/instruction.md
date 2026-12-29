Kho A của Vật liệu Minh Tâm đã kiểm kê cuối tháng 11, biên bản scan ở `/app/files/bien_ban_kiem_ke.pdf`. Hôm nay là 08/12/2026, bạn xử lý chênh lệch trên trang quản trị http://shop.local:8080/admin/kho theo `/app/files/quy_che_kiem_ke.pdf`.

Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

- Mỗi mã hàng phải điều chỉnh lập đúng một phiếu, đúng số lượng có dấu.
- Không thao tác gì khác trên phần mềm, không sửa tệp trong `/app/files/`.

Ghi `/app/output/kiem_ke.json`:

```json
{"dieu_chinh": [{"ma_hang": "<mã hàng>", "so_luong": 0}], "kiem_lai": ["<mã hàng>"]}
```

`so_luong` dương là thừa, âm là thiếu. Danh sách rỗng ghi `[]`.
