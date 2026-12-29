Phòng Đào tạo của Vĩnh Phú chốt danh sách lớp tháng 12. Thư đăng ký nằm trong hộp thư http://shop.local:8080/mail; lịch lớp ở `/app/files/lich_lop.png`, danh sách nhân viên ở `/app/files/nhan_vien.xlsx`, quy tắc ở `/app/files/quy_tac_xep_lop.txt`.

Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.

1. Xếp lớp theo đúng quy tắc và trả lời thư cho từng người đúng mẫu. Không gửi thư nào khác.
2. Ghi `/app/output/xep_lop.json`, người ghi bằng mã nhân viên:

```json
{"lop": {"EX-1": ["NV-..."], "EX-2": [], "TT-1": [], "PL-1": []}, "tu_choi": {"NV-...": "<mã lý do>"}}
```
