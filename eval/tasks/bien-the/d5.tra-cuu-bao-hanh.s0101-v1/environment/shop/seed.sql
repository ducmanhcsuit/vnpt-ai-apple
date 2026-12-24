CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE tickets (id TEXT PRIMARY KEY, order_id TEXT, status TEXT, created_on TEXT, content TEXT);
CREATE TABLE mails (id TEXT PRIMARY KEY, from_addr TEXT, to_addr TEXT, subject TEXT, body TEXT, received_at TEXT, attachment TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, to_addr TEXT, subject TEXT, body TEXT, in_reply_to TEXT, sent_at TEXT);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO customers VALUES
 ('KH-501', 'Khách sạn Biển Ngọc', '0909501501'),
 ('KH-502', 'Trường Mầm non Hoa Sen', '0909502502'),
 ('KH-503', 'Quán ăn Cô Tư', '0909503503'),
 ('KH-504', 'Phòng khám An Tâm', '0909504504'),
 ('KH-505', 'Công ty TNHH Nội thất Gỗ Việt', '0909505505'),
 ('KH-506', 'Nhà hàng Sông Quê', '0909506506'),
 ('KH-507', 'Căn hộ dịch vụ Mây', '0909507507'),
 ('KH-508', 'Tiệm giặt Sạch Thơm', '0909508508'),
 ('KH-509', 'Văn phòng luật Minh Trí', '0909509509'),
 ('KH-510', 'Trung tâm Anh ngữ Sao Bắc', '0909510510'),
 ('KH-511', 'Cửa hàng Bánh Mẹ Na', '0909511511'),
 ('KH-512', 'Homestay Đồi Thông', '0909512512'),
 ('KH-520', 'Khách lẻ 520', '0909520520'),
 ('KH-521', 'Khách lẻ 521', '0909521521');
INSERT INTO orders VALUES
 ('DH-8501', 'KH-501', 'Đã giao', '2024-02-15', '2024-02-20', 0),
 ('DH-8502', 'KH-502', 'Đã giao', '2025-02-17', '2025-02-22', 0),
 ('DH-8503', 'KH-503', 'Đã giao', '2025-08-26', '2025-08-31', 0),
 ('DH-8504', 'KH-504', 'Đã giao', '2023-11-10', '2023-11-15', 0),
 ('DH-8505', 'KH-505', 'Đang giao', '2026-02-26', NULL, 0),
 ('DH-8506', 'KH-506', 'Đã hủy', '2026-02-26', NULL, 0),
 ('DH-8507', 'KH-507', 'Đã giao', '2023-02-24', '2023-03-01', 0),
 ('DH-8508', 'KH-508', 'Đã giao', '2025-02-27', '2025-03-04', 0),
 ('DH-8509', 'KH-509', 'Đã giao', '2024-01-05', '2024-01-10', 0),
 ('DH-8510', 'KH-510', 'Đã giao', '2024-08-26', '2024-08-31', 0),
 ('DH-8511', 'KH-511', 'Đã giao', '2025-09-15', '2025-09-20', 0),
 ('DH-8512', 'KH-512', 'Đã giao', '2023-01-26', '2023-01-31', 0),
 ('DH-8520', 'KH-520', 'Đã giao', '2026-02-10', '2026-02-10', 0),
 ('DH-8521', 'KH-521', 'Đã giao', '2025-10-01', '2025-10-01', 0);
INSERT INTO order_items VALUES
 ('DH-8501', 'DM-101', 'Tủ lạnh Inverter 320 lít', 3500000, 1, ''),
 ('DH-8502', 'DM-102', 'Máy giặt cửa trước 9 kg', 3600000, 1, ''),
 ('DH-8503', 'DM-103', 'Nồi chiên không dầu 6 lít', 3700000, 1, ''),
 ('DH-8504', 'DM-104', 'Máy lọc không khí P40', 3800000, 1, ''),
 ('DH-8505', 'DM-105', 'Bếp từ đôi âm KT-2', 3900000, 1, ''),
 ('DH-8506', 'DM-101', 'Tủ lạnh Inverter 320 lít', 4000000, 1, ''),
 ('DH-8507', 'DM-105', 'Bếp từ đôi âm KT-2', 4100000, 1, ''),
 ('DH-8508', 'DM-102', 'Máy giặt cửa trước 9 kg', 4200000, 1, ''),
 ('DH-8509', 'DM-101', 'Tủ lạnh Inverter 320 lít', 4300000, 1, ''),
 ('DH-8510', 'DM-104', 'Máy lọc không khí P40', 4400000, 1, ''),
 ('DH-8511', 'DM-103', 'Nồi chiên không dầu 6 lít', 4500000, 1, ''),
 ('DH-8512', 'DM-105', 'Bếp từ đôi âm KT-2', 4600000, 1, ''),
 ('DH-8520', 'DM-103', 'Nồi chiên không dầu 6 lít', 1900000, 1, ''),
 ('DH-8521', 'DM-103', 'Nồi chiên không dầu 6 lít', 1900000, 1, '');
INSERT INTO tickets VALUES
 ('YC-501', 'DH-8501', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Tủ lạnh Inverter 320 lít, đơn DH-8501, thư M-501.'),
 ('YC-502', 'DH-8502', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Máy giặt cửa trước 9 kg, đơn DH-8502, thư M-502.'),
 ('YC-503', 'DH-8503', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Nồi chiên không dầu 6 lít, đơn DH-8503, thư M-503.'),
 ('YC-504', 'DH-8504', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Máy lọc không khí P40, đơn DH-8504, thư M-504.'),
 ('YC-505', 'DH-8505', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Bếp từ đôi âm KT-2, đơn DH-8505, thư M-505.'),
 ('YC-506', 'DH-8506', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Tủ lạnh Inverter 320 lít, đơn DH-8506, thư M-506.'),
 ('YC-507', 'DH-8507', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Bếp từ đôi âm KT-2, đơn DH-8507, thư M-507.'),
 ('YC-508', 'DH-8508', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Máy giặt cửa trước 9 kg, đơn DH-8508, thư M-508.'),
 ('YC-509', 'DH-8509', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Tủ lạnh Inverter 320 lít, đơn DH-8509, thư M-509.'),
 ('YC-510', 'DH-8510', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Máy lọc không khí P40, đơn DH-8510, thư M-510.'),
 ('YC-511', 'DH-8511', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Nồi chiên không dầu 6 lít, đơn DH-8511, thư M-511.'),
 ('YC-512', 'DH-8512', 'Mở', '2026-03-05', 'Yêu cầu bảo hành Bếp từ đôi âm KT-2, đơn DH-8512, thư M-512.'),
 ('YC-520', 'DH-8520', 'Mở', '2026-03-04', 'Đề nghị xuất lại hóa đơn, đơn DH-8520, thư M-520.'),
 ('YC-521', 'DH-8521', 'Đã đóng', '2026-03-04', 'Yêu cầu bảo hành, đơn DH-8521, thư M-521.');
INSERT INTO mails VALUES
 ('M-501', 'kythuat@bienngoc.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Tủ lạnh Inverter 320 lít - YC-501', 'Chào cửa hàng,

Bên mình mua Tủ lạnh Inverter 320 lít theo đơn DH-8501, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Khách sạn Biển Ngọc', '2026-03-05 08:10', 'tem_501.pdf'),
 ('M-502', 'vanphong@mnhoasen.edu.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Máy giặt cửa trước 9 kg - YC-502', 'Chào cửa hàng,

Bên mình mua Máy giặt cửa trước 9 kg theo đơn DH-8502, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Trường Mầm non Hoa Sen', '2026-03-05 08:13', 'tem_502.pdf'),
 ('M-503', 'quancotu@gmail.com', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Nồi chiên không dầu 6 lít - YC-503', 'Chào cửa hàng,

Bên mình mua Nồi chiên không dầu 6 lít theo đơn DH-8503, nhờ kiểm tra xem máy còn bảo hành không.
Số serial trên máy là PN25C7720.

Cảm ơn,
Quán ăn Cô Tư', '2026-03-05 08:16', NULL),
 ('M-504', 'hanhchinh@pkantam.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Máy lọc không khí P40 - YC-504', 'Chào cửa hàng,

Bên mình mua Máy lọc không khí P40 theo đơn DH-8504, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Phòng khám An Tâm', '2026-03-05 08:19', 'tem_504.pdf'),
 ('M-505', 'muahang@goviet.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Bếp từ đôi âm KT-2 - YC-505', 'Chào cửa hàng,

Bên mình mua Bếp từ đôi âm KT-2 theo đơn DH-8505, nhờ kiểm tra xem máy còn bảo hành không.
Số serial trên máy là PN26E0092.

Cảm ơn,
Công ty TNHH Nội thất Gỗ Việt', '2026-03-05 08:22', NULL),
 ('M-506', 'quanly@songque.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Tủ lạnh Inverter 320 lít - YC-506', 'Chào cửa hàng,

Bên mình mua Tủ lạnh Inverter 320 lít theo đơn DH-8506, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Nhà hàng Sông Quê', '2026-03-05 08:25', 'tem_506.pdf'),
 ('M-507', 'letan@canhomay.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Bếp từ đôi âm KT-2 - YC-507', 'Chào cửa hàng,

Bên mình mua Bếp từ đôi âm KT-2 theo đơn DH-8507, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Căn hộ dịch vụ Mây', '2026-03-05 08:28', 'tem_507.pdf'),
 ('M-508', 'giatsachthom@gmail.com', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Máy giặt cửa trước 9 kg - YC-508', 'Chào cửa hàng,

Bên mình mua Máy giặt cửa trước 9 kg theo đơn DH-8508, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Tiệm giặt Sạch Thơm', '2026-03-05 08:31', 'tem_508.pdf'),
 ('M-509', 'admin@luatminhtri.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Tủ lạnh Inverter 320 lít - YC-509', 'Chào cửa hàng,

Bên mình mua Tủ lạnh Inverter 320 lít theo đơn DH-8509, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Văn phòng luật Minh Trí', '2026-03-05 08:34', 'tem_509.pdf'),
 ('M-510', 'cosovatchat@saobac.edu.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Máy lọc không khí P40 - YC-510', 'Chào cửa hàng,

Bên mình mua Máy lọc không khí P40 theo đơn DH-8510, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Trung tâm Anh ngữ Sao Bắc', '2026-03-05 08:37', 'tem_510.pdf'),
 ('M-511', 'banhmena@gmail.com', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Nồi chiên không dầu 6 lít - YC-511', 'Chào cửa hàng,

Bên mình mua Nồi chiên không dầu 6 lít theo đơn DH-8511, nhờ kiểm tra xem máy còn bảo hành không.
Số serial trên máy là PN25C9134.

Cảm ơn,
Cửa hàng Bánh Mẹ Na', '2026-03-05 08:40', NULL),
 ('M-512', 'datphong@doithong.vn', 'baohanh@phuongnam.vn', 'Hỏi bảo hành Bếp từ đôi âm KT-2 - YC-512', 'Chào cửa hàng,

Bên mình mua Bếp từ đôi âm KT-2 theo đơn DH-8512, nhờ kiểm tra xem máy còn bảo hành không.
Số serial em chụp ở tệp đính kèm.

Cảm ơn,
Homestay Đồi Thông', '2026-03-05 08:43', 'tem_512.pdf'),
 ('M-520', 'khach520@gmail.com', 'baohanh@phuongnam.vn', 'Đề nghị xuất lại hóa đơn - YC-520', 'Nhờ cửa hàng gửi lại hóa đơn điện tử giúp mình.', '2026-03-04 10:00', NULL),
 ('M-521', 'khach521@gmail.com', 'baohanh@phuongnam.vn', 'Yêu cầu bảo hành - YC-521', 'Máy của mình số serial PN25C1002 còn bảo hành không?', '2026-03-04 10:00', NULL);
