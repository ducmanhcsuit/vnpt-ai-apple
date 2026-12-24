Em là nhân viên bảo hành của Điện máy Phương Nam. Hôm nay là **05/03/2026**, em xử lý giúp chị hết các **yêu cầu bảo hành còn mở** trên phần mềm http://shop.local:8080/admin nhé (hộp thư ở http://shop.local:8080/mail). Yêu cầu đã đóng hoặc không phải bảo hành thì để nguyên.

Phần mềm đã đăng nhập sẵn: cookie nằm trong `/app/.session` (dạng `session=...`), gửi kèm trong mọi request.

Với từng yêu cầu:

1. Mở thư của khách để lấy **số serial**. Có khách ghi trong thư, có khách gửi ảnh chụp tem đính kèm; trên tem chỉ lấy dòng có dấu tích `✓`, dòng dấu chéo `✗` là tem cũ đã bỏ.
2. Xem đơn hàng để biết trạng thái đơn, mã sản phẩm và ngày giao.
3. Tính hạn bảo hành theo `/app/files/so_bao_hanh.xlsx` và `/app/files/quy_dinh_bao_hanh.pdf`. Không sửa hai tệp này.
4. Kết luận:
   - Đơn chưa giao hoặc đã hủy: `KHONG_DU_DIEU_KIEN`, không có hạn bảo hành và **không đóng** yêu cầu.
   - Đơn đã giao: hạn bảo hành từ hôm nay trở đi là `CON_HAN`, trước hôm nay là `HET_HAN`; cả hai trường hợp đều **đóng** yêu cầu trên phần mềm.
5. Trả lời khách đúng **một thư** (gửi về địa chỉ của khách, ghi mã thư của khách làm thư được trả lời), trong thân thư có hai dòng riêng:
   - `Kết quả: <CON_HAN, HET_HAN hoặc KHONG_DU_DIEU_KIEN>`
   - `Bảo hành đến: <dd/mm/yyyy, hoặc Không áp dụng>`

Xong thì lập bảng `/app/output/ket_qua.csv` (UTF-8, phân cách bằng dấu phẩy), mỗi yêu cầu em đã xử lý một dòng, có dòng tiêu đề:

```
ma_yeu_cau,serial,ket_qua,han_bao_hanh,da_dong
```

`han_bao_hanh` ghi dạng `dd/mm/yyyy`, không có hạn thì để trống; `da_dong` ghi `co` hoặc `khong`.
