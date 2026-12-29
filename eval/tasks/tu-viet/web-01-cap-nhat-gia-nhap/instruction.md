Các nhà cung cấp vừa gửi báo giá tháng 10/2026, để trong `/app/files/bao_gia/`. Nhờ bạn cập nhật giá trên trang quản trị http://shop.local:8080/quan-ly theo `/app/files/quy_dinh_gia.pdf`.

Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

- Báo giá ghi mã hàng của nhà cung cấp; trang quản trị có mã này ở từng mặt hàng.
- Chỉ đổi giá những mặt hàng phải cập nhật theo quy định. Không thao tác gì khác trên phần mềm, không sửa tệp gốc.

Cuối cùng ghi `/app/output/cap_nhat_gia.json` (mã là mã hàng của cửa hàng, giá là số nguyên đồng):

```json
{"cap_nhat": [{"ma": "HQ....", "gia_nhap": 0, "gia_ban": 0}], "cho_duyet": ["HQ...."]}
```
