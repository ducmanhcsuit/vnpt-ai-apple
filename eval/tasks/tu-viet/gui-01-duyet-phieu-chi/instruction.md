Bạn là kế toán trưởng Công ty May Phú Cường. Hãy xử lý **tất cả phiếu chi đang chờ duyệt của Phòng Vật tư** trên phần mềm phiếu chi đang mở sẵn trong trình duyệt Chromium trên màn hình desktop ảo (`http://gui.local:8000`, token nằm ở `/app/.gui_token`).

Cách tương tác màn hình desktop (`Authorization: Bearer <token>`):
- `GET http://gui.local:8000/v1/screenshot`: nhận ảnh màn hình 1280x720 (PNG).
- `POST http://gui.local:8000/v1/action`: gửi 1 thao tác JSON (`click`, `double_click`, `drag`, `type`, `key`, `scroll`, `wait`).

- Quy chế duyệt phiếu chi (PDF) có liên kết trên phần mềm; mỗi phiếu có ảnh bảng kê đính kèm.
- Với mỗi phiếu: duyệt, hoặc từ chối kèm đúng mã lý do theo quy chế.
- Không thao tác lên phiếu của phòng khác.

Cuối cùng ghi `/app/output/answer.json`:

```json
{"da_duyet": ["PC-...."], "tu_choi": {"PC-....": "MA_LY_DO"}, "tong_tien_duyet": 0}
```
