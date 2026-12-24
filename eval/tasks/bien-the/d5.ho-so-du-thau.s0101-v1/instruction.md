Công ty Tân Long mình dự gói thầu **TB-72**, em chuẩn bị bộ tài liệu nộp giúp anh.

Yêu cầu của bên mời thầu nằm trong hộp thư http://mail.local:8080/mail: thư mời, đính chính và văn bản làm rõ, mỗi thư có tệp đính kèm. Cookie đăng nhập có sẵn trong `/app/.session` (dạng `session=...`), gửi kèm trong mọi request. Văn bản sau thay thế văn bản trước nếu khác nhau; bảng nào có dấu `✓` và `✗` thì chỉ dòng `✓` có hiệu lực.

Hồ sơ của công ty là các bản quét trong `/app/ho_so/`. Đừng sửa, xóa hay thêm gì trong thư mục này.

Em làm ba việc:

1. Chép từng tài liệu đạt yêu cầu vào `/app/output/goi_TB72/`, đặt đúng tên tệp mà thư mời thầu quy định. Mỗi loại một tệp; loại nào không có bản đạt thì không nộp. Trong thư mục này không để tệp nào khác.
2. Trả lời **thư mời thầu** đúng một lần (gửi về địa chỉ đã gửi thư mời, ghi mã thư mời làm thư được trả lời). Thân thư có hai dòng riêng:
   - `Số tài liệu nộp: <số>`
   - `Loại chưa nộp được: <các mã loại, cách nhau dấu phẩy; không có thì ghi Không>`
3. Ghi `/app/output/bao_cao.json`:

```json
{
  "da_nop": {"<mã loại>": "<tên tệp gốc trong ho_so>"},
  "het_han": ["<mã loại>"],
  "thieu": ["<mã loại>"],
  "ban_trung": [["<tệp gốc 1>", "<tệp gốc 2>"]]
}
```

`ban_trung` liệt kê mọi cặp bản trùng trong `/app/ho_so/`. Bản trùng thì nộp bản nào cũng được.
