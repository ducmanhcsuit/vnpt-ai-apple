Áp dụng phiếu thay đổi `/app/files/phieu_thay_doi.txt` vào bộ cấu hình trong `/app/cau_hinh/` (có cả tệp ẩn).

- Sửa trực tiếp trên các tệp cấu hình. Chỉ đổi đúng giá trị cần đổi; mọi dòng khác, chú thích, khoảng trắng và thứ tự giữ nguyên như cũ. Không để lại tệp phụ trong `/app/cau_hinh/`.
- Giá trị mới dùng đúng đơn vị và cách viết mà tệp đang dùng.
- Không sửa phiếu thay đổi.

Ghi danh sách thay đổi đã thực hiện vào `/app/output/thay_doi.csv` (UTF-8, dấu phẩy, có tiêu đề) gồm các cột `tep,khoa,gia_tri_cu,gia_tri_moi`:

- `tep` là tên tệp, ví dụ `ung_dung.ini`.
- `khoa`: tệp INI ghi `<phần>.<khóa>`; tệp env ghi tên biến; tệp YAML ghi đường dẫn nối bằng dấu chấm, phần tử trong `tuyen` gọi theo `ten`, ví dụ `tuyen.dat-lich.gioi_han`.
- Giá trị ghi như trong tệp, bỏ dấu nháy. Mỗi thông số một dòng, theo giá trị cuối cùng.
