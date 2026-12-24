Bạn phụ trách bán buôn của Nội thất An Phát. Hãy xử lý toàn bộ thư khách gửi trong ngày **12/11/2026** ở hộp thư http://shop.local:8080/mail; đơn hàng lập ở http://shop.local:8080/admin. Hai phần này dùng chung một phiên đã đăng nhập, cookie nằm trong `/app/.session` (dạng `session=...`), gửi kèm trong mọi request.

Tài liệu cần dùng: bảng giá `/app/files/bang_gia.xlsx`, quy chế `/app/files/quy_che_don_hang.pdf` và các thông báo nội bộ kèm tệp trong hộp thư. Không sửa tệp trong `/app/files/`.

Việc cần làm:

- Mỗi khách còn đơn đặt hàng có hiệu lực: lập **đúng một** đơn mới trên phần mềm với đúng mã hàng, số lượng và đơn giá theo quy chế.
- Trả lời mỗi khách đã lập đơn đúng một thư, ghi mã thư **mới nhất** của khách làm thư được trả lời. Trong thân thư có một dòng riêng: `Tổng thanh toán: <số tiền> đồng`.
- Khách chỉ hỏi giá hoặc đã hủy đơn: không lập đơn, không trả lời.
- Không thực hiện thao tác nào khác trên phần mềm.

Cuối cùng ghi `/app/output/tong_hop.json`:

```json
{
  "don_moi": [{"khach": "KH-...", "ma_don": "<mã đơn phần mềm cấp>", "tong_tien": <số nguyên đồng>}],
  "sai_gia": ["<mã hàng>"],
  "ngung_ban": ["<mã hàng>"]
}
```

- `sai_gia`: mã hàng có trong đơn mới mà đơn giá khách ghi trên đơn đặt hàng PDF khác đơn giá trên đơn mới.
- `ngung_ban`: mã hàng khách đặt nhưng không đưa vào đơn vì đang tạm ngừng bán.
