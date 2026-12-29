Bạn là trưởng **Khoa Nội** của Bệnh viện Tâm Phúc. Hãy xử lý **tất cả đơn nghỉ đang chờ duyệt của Khoa Nội** trên phần mềm nhân sự đang mở sẵn trong trình duyệt Chromium trên màn hình desktop ảo (`http://gui.local:8000`, token nằm ở `/app/.gui_token`).

Cách tương tác màn hình desktop (`Authorization: Bearer <token>`):
- `GET http://gui.local:8000/v1/screenshot`: nhận ảnh màn hình 1280x720 (PNG).
- `POST http://gui.local:8000/v1/action`: gửi 1 thao tác JSON (`click`, `double_click`, `drag`, `type`, `key`, `scroll`, `wait`).

- Quy chế nghỉ phép (PDF) có liên kết trên phần mềm. Mở từng đơn, đối chiếu quỹ phép và giấy tờ đính kèm.
- Với mỗi đơn: duyệt, hoặc từ chối kèm đúng mã lý do theo quy chế.
- Không thao tác lên đơn của khoa khác.

Cuối cùng ghi `/app/output/answer.json`:

```json
{"da_duyet": ["NP-..."], "tu_choi": {"NP-...": "MA_LY_DO"}}
```

Hôm nay là ngày 14/12/2026.
