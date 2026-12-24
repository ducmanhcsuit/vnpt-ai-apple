CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE products (sku TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE mails (id TEXT PRIMARY KEY, from_addr TEXT, to_addr TEXT, subject TEXT, body TEXT, received_at TEXT, attachment TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, to_addr TEXT, subject TEXT, body TEXT, in_reply_to TEXT, sent_at TEXT);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO customers VALUES
 ('KH-301', 'Công ty TNHH Phú Gia Office', '0283830177'),
 ('KH-302', 'Công ty CP Xây lắp Trường Hải', '0283830277'),
 ('KH-303', 'Trung tâm Dạy nghề Quận 8', '0283830377'),
 ('KH-304', 'Công ty TNHH Du lịch Cánh Buồm', '0283830477'),
 ('KH-305', 'Phòng khám Nhi Ánh Dương', '0283830577'),
 ('KH-306', 'Văn phòng Công chứng Lê Hà', '0283830677');
INSERT INTO products VALUES
 ('BAN-120', 'Bàn làm việc 1m2', 'cái'),
 ('GHE-XOAY', 'Ghế xoay lưng lưới', 'cái'),
 ('DEN-LED', 'Đèn bàn LED', 'cái'),
 ('KE-5T', 'Kệ sắt 5 tầng', 'bộ'),
 ('TU-HS', 'Tủ hồ sơ 3 ngăn', 'cái'),
 ('MUC-BR', 'Hộp mực Brother TN-2385', 'hộp'),
 ('MAY-HUY', 'Máy hủy giấy 10 tờ', 'cái'),
 ('TAI-NGHE', 'Tai nghe tổng đài', 'cái');
INSERT INTO orders VALUES
 ('DH-4410', 'KH-304', 'Đã giao', '2026-10-02', '2026-10-06', 0),
 ('DH-4411', 'KH-301', 'Đã giao', '2026-10-20', '2026-10-25', 0);
INSERT INTO order_items VALUES
 ('DH-4410', 'DEN-LED', 'Đèn bàn LED', 298000, 4, ''),
 ('DH-4411', 'KE-5T', 'Kệ sắt 5 tầng', 860000, 2, '');
INSERT INTO mails VALUES
 ('M-201', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Điều chỉnh nhóm giá', 'Gửi bộ phận bán hàng bảng điều chỉnh nhóm giá áp dụng từ hôm nay.', '2026-11-12 07:40', 'nhom_gia.png'),
 ('M-202', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá BAN-120', 'Phiếu giá mặt hàng BAN-120, có 2 trang.', '2026-11-12 07:42', 'gia_01.pdf'),
 ('M-203', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá GHE-XOAY', 'Phiếu giá mặt hàng GHE-XOAY, có 2 trang.', '2026-11-12 07:43', 'gia_02.pdf'),
 ('M-204', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá DEN-LED', 'Phiếu giá mặt hàng DEN-LED, có 2 trang.', '2026-11-12 07:44', 'gia_03.pdf'),
 ('M-205', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá KE-5T', 'Phiếu giá mặt hàng KE-5T, có 2 trang.', '2026-11-12 07:45', 'gia_04.pdf'),
 ('M-206', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá TU-HS', 'Phiếu giá mặt hàng TU-HS, có 2 trang.', '2026-11-12 07:46', 'gia_05.pdf'),
 ('M-207', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá MUC-BR', 'Phiếu giá mặt hàng MUC-BR, có 2 trang.', '2026-11-12 07:47', 'gia_06.pdf'),
 ('M-208', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá MAY-HUY', 'Phiếu giá mặt hàng MAY-HUY, có 2 trang.', '2026-11-12 07:48', 'gia_07.pdf'),
 ('M-209', 'kinhdoanh@anphat.vn', 'banhang@anphat.vn', '[Nội bộ] Phiếu giá TAI-NGHE', 'Phiếu giá mặt hàng TAI-NGHE, có 2 trang.', '2026-11-12 07:49', 'gia_08.pdf'),
 ('M-210', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng BAN-120', 'Kho báo tình trạng mặt hàng BAN-120, có 2 trang.', '2026-11-12 07:51', 'kho_01.pdf'),
 ('M-211', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng GHE-XOAY', 'Kho báo tình trạng mặt hàng GHE-XOAY, có 2 trang.', '2026-11-12 07:52', 'kho_02.pdf'),
 ('M-212', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng DEN-LED', 'Kho báo tình trạng mặt hàng DEN-LED, có 2 trang.', '2026-11-12 07:53', 'kho_03.pdf'),
 ('M-213', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng KE-5T', 'Kho báo tình trạng mặt hàng KE-5T, có 2 trang.', '2026-11-12 07:54', 'kho_04.pdf'),
 ('M-214', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng TU-HS', 'Kho báo tình trạng mặt hàng TU-HS, có 2 trang.', '2026-11-12 07:55', 'kho_05.pdf'),
 ('M-215', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng MUC-BR', 'Kho báo tình trạng mặt hàng MUC-BR, có 2 trang.', '2026-11-12 07:56', 'kho_06.pdf'),
 ('M-216', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng MAY-HUY', 'Kho báo tình trạng mặt hàng MAY-HUY, có 2 trang.', '2026-11-12 07:57', 'kho_07.pdf'),
 ('M-217', 'kho@anphat.vn', 'banhang@anphat.vn', '[Kho] Tình trạng hàng TAI-NGHE', 'Kho báo tình trạng mặt hàng TAI-NGHE, có 2 trang.', '2026-11-12 07:58', 'kho_08.pdf'),
 ('M-218', 'vattu@xltruonghai.vn', 'banhang@anphat.vn', 'Đặt hàng văn phòng công trường', 'Chào An Phát,

Bên mình đặt:
- 10 cái Ghế xoay lưng lưới
- 25 cái Đèn bàn LED

Gửi lại tổng tiền giúp mình.', '2026-11-12 08:15', NULL),
 ('M-219', 'ketoan@dnq8.edu.vn', 'banhang@anphat.vn', 'Đặt hàng cho phòng học mới', 'Kính gửi phòng bán hàng,

Trung tâm đặt các mặt hàng sau theo giá hiện hành:
- Máy hủy giấy 10 tờ: 3 cái
- Bàn làm việc 1m2: 20 cái
- Hộp mực Brother TN-2385: 40 hộp

Mặt hàng nào không có thì bỏ qua, giao các mặt hàng còn lại.', '2026-11-12 08:32', NULL),
 ('M-220', 'letan@nhianhduong.vn', 'banhang@anphat.vn', 'Đặt đèn bàn', 'Phòng khám đặt 6 đèn bàn LED và 2 kệ sắt 5 tầng nhé.', '2026-11-12 08:40', NULL),
 ('M-221', 'muahang@phugiaoffice.vn', 'banhang@anphat.vn', 'Đơn đặt hàng DDH-88', 'Gửi An Phát đơn đặt hàng DDH-88 trong tệp đính kèm.', '2026-11-12 08:55', 'DDH-88.pdf'),
 ('M-222', 'hanhchinh@ccleha.vn', 'banhang@anphat.vn', 'Đơn đặt hàng DDH-17', 'Văn phòng gửi đơn đặt hàng bản scan, nhờ báo lại tổng tiền.', '2026-11-12 09:10', 'DDH-17.pdf'),
 ('M-223', 'office@canhbuomtravel.vn', 'banhang@anphat.vn', 'Hỏi giá ghế xoay', 'Cho mình hỏi giá 30 ghế xoay và 30 bàn 1m2, mình đang so giá nên chưa đặt.', '2026-11-12 09:25', NULL),
 ('M-224', 'muahang@phugiaoffice.vn', 'banhang@anphat.vn', 'Phụ lục DDH-88', 'Nhờ An Phát lập một đơn cho phần còn giao của DDH-88 theo phụ lục đính kèm và sổ giao hàng, rồi báo tổng tiền vào thư này.', '2026-11-12 10:05', 'PL-88.csv'),
 ('M-225', 'vattu@xltruonghai.vn', 'banhang@anphat.vn', 'Thay thế đơn sáng nay', 'Mình gửi lại đơn, thay thế hoàn toàn thư lúc 8 giờ 15:
- 22 cái Ghế xoay lưng lưới
- 25 cái Đèn bàn LED
- 5 cái Tủ hồ sơ 3 ngăn

Báo lại tổng tiền giúp mình.', '2026-11-12 10:30', NULL),
 ('M-226', 'letan@nhianhduong.vn', 'banhang@anphat.vn', 'Hủy đặt đèn bàn', 'Phòng khám xin hủy toàn bộ đơn đặt sáng nay, chưa cần giao và không cần trả lời thư này.', '2026-11-12 10:48', NULL);
