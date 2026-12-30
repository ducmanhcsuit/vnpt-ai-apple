Phòng Pháp chế cần bảng tình trạng các hợp đồng dịch vụ, chốt đến ngày **30/11/2026**.

- Hợp đồng gốc ở `/app/files/hop_dong/`, phụ lục ở `/app/files/phu_luc/`. Tên tệp phụ lục không cho biết thuộc hợp đồng nào; một số phụ lục là bản scan.
- Cách áp dụng phụ lục xem `/app/files/ghi_chu.txt`. Không sửa các tệp gốc.

Ghi `/app/output/hop_dong.csv` (UTF-8, dấu phẩy, có tiêu đề), mỗi hợp đồng một dòng, gồm các cột:

- `so_hop_dong`: ví dụ `HĐ-201`
- `ben_b`: tên công ty bên B
- `nguoi_dai_dien`: họ tên người đại diện bên B hiện tại, không ghi Ông/Bà
- `gia_tri`: giá trị hiện tại, số nguyên đồng
- `ngay_het_han`: ngày hết hạn hiện tại, dạng `YYYY-MM-DD`
- `so_phu_luc`: số phụ lục hiệu lực
