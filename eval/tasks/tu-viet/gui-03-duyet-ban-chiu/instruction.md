Bạn kiểm soát công nợ của Công ty Vật tư Nông nghiệp Đồng Xanh. Hãy xét **tất cả đơn đang ở tình trạng "Chờ duyệt công nợ"** trên phần mềm bán hàng đang mở sẵn trong trình duyệt Chromium trên màn hình desktop ảo (`http://gui.local:8000`, token nằm ở `/app/.gui_token`).

Cách tương tác màn hình desktop (`Authorization: Bearer <token>`):
- `GET http://gui.local:8000/v1/screenshot`: nhận ảnh màn hình 1280x720 (PNG).
- `POST http://gui.local:8000/v1/action`: gửi 1 thao tác JSON (`click`, `double_click`, `drag`, `type`, `key`, `scroll`, `wait`).

- Quy chế duyệt đơn bán chịu (PDF) có liên kết trên phần mềm. Đối chiếu hạn mức, dư nợ, hóa đơn và khoản thu của từng khách.
- Với mỗi đơn: duyệt, hoặc từ chối kèm đúng mã lý do theo quy chế.
- Không thao tác lên đơn khác, không hủy đơn, không sửa thông tin khách hàng.

Cuối cùng ghi `/app/output/answer.json`:

```json
{"da_duyet": ["DH-...."], "tu_choi": {"DH-....": "MA_LY_DO"}}
```

Hôm nay là ngày 09/12/2026.
