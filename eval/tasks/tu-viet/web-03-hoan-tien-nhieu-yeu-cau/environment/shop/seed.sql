CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE tickets (id TEXT PRIMARY KEY, order_id TEXT, status TEXT, created_on TEXT, content TEXT);
CREATE TABLE refunds (id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT, sku TEXT, amount INTEGER, reason TEXT, note TEXT, created_at TEXT);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO customers VALUES
 ('KH-900', 'Tăng Mỹ Linh', '0907 224 310'),
 ('KH-901', 'Cao Bá Quyền', '0917 224 311'),
 ('KH-902', 'Hứa Vĩ Văn', '0927 224 312'),
 ('KH-903', 'Đoàn Minh Châu', '0937 224 313'),
 ('KH-904', 'Vi Thị Sen', '0947 224 314'),
 ('KH-905', 'Lục Văn Thành', '0957 224 315'),
 ('KH-906', 'Quách Gia Hân', '0967 224 316'),
 ('KH-907', 'Âu Dương Phong', '0977 224 317'),
 ('KH-908', 'Giang Thu Trà', '0987 224 318');
INSERT INTO orders VALUES
 ('DH-7101', 'KH-900', 'Đã giao', '2026-10-08', '2026-10-11', 30000),
 ('DH-7102', 'KH-901', 'Đã giao', '2026-10-12', '2026-10-15', 0),
 ('DH-7103', 'KH-902', 'Đã giao', '2026-10-05', '2026-10-09', 30000),
 ('DH-7104', 'KH-903', 'Đã giao', '2026-10-14', '2026-10-17', 25000),
 ('DH-7105', 'KH-904', 'Đã giao', '2026-10-13', '2026-10-16', 0),
 ('DH-7106', 'KH-905', 'Đang giao', '2026-10-18', NULL, 30000),
 ('DH-7107', 'KH-906', 'Đã giao', '2026-10-09', '2026-10-12', 0),
 ('DH-7108', 'KH-907', 'Đã giao', '2026-10-07', '2026-10-10', 30000),
 ('DH-7109', 'KH-908', 'Đã giao', '2026-10-11', '2026-10-14', 0);
INSERT INTO order_items VALUES
 ('DH-7101', 'VI-NAM', 'Ví nam da bò', 420000, 3, NULL),
 ('DH-7101', 'THAT-L', 'Thắt lưng da', 380000, 1, NULL),
 ('DH-7102', 'TUI-XACH', 'Túi xách nữ', 1250000, 1, NULL),
 ('DH-7103', 'GIAY-41', 'Giày da nam cỡ 41', 1680000, 1, NULL),
 ('DH-7104', 'BALO-D', 'Ba lô da', 1890000, 1, NULL),
 ('DH-7104', 'MOC-KHOA', 'Móc khóa da', 0, 1, 'Quà tặng'),
 ('DH-7105', 'GANG-TAY', 'Găng tay da', 290000, 2, 'Xả kho'),
 ('DH-7106', 'VI-NU', 'Ví nữ dài', 560000, 1, NULL),
 ('DH-7107', 'DEP-DA', 'Dép da nữ', 450000, 1, NULL),
 ('DH-7107', 'BAO-THE', 'Bao đựng thẻ', 160000, 2, NULL),
 ('DH-7108', 'CAP-DA', 'Cặp da công sở', 2150000, 1, 'Xả kho'),
 ('DH-7109', 'VI-NU', 'Ví nữ dài', 560000, 1, NULL),
 ('DH-7109', 'THAT-L', 'Thắt lưng da', 380000, 2, NULL);
INSERT INTO tickets VALUES
 ('YC-49', 'DH-7104', 'Đã đóng', '2026-10-18', 'Hỏi về thời gian giao hàng.'),
 ('YC-50', 'DH-7109', 'Mới', '2026-10-19', 'Cho mình hỏi cách bảo quản ví da.'),
 ('YC-51', 'DH-7101', 'Mới', '2026-10-20', 'Em mua 3 ví nam, có 1 chiếc bị bung chỉ ngay lúc mở hộp, hai chiếc kia ổn. Shop hoàn tiền chiếc lỗi giúp em.'),
 ('YC-52', 'DH-7102', 'Mới', '2026-10-20', 'Chị mua túi về thấy màu không hợp, còn nguyên tem mác, chưa dùng lần nào. Chị muốn trả lại lấy tiền.'),
 ('YC-53', 'DH-7103', 'Mới', '2026-10-20', 'Giày hơi rộng, tôi đi thử trong nhà, còn mới. Tôi không muốn lấy nữa, cho tôi trả.'),
 ('YC-54', 'DH-7104', 'Mới', '2026-10-20', 'Cái móc khóa trong đơn bị gãy khóa, shop hoàn tiền cho mình nhé.'),
 ('YC-55', 'DH-7105', 'Mới', '2026-10-20', 'Mình đặt hai đôi găng nhưng nghĩ lại không cần nữa, hàng chưa bóc, cho mình trả cả hai.'),
 ('YC-56', 'DH-7106', 'Mới', '2026-10-20', 'Tôi không muốn mua ví nữa, hoàn tiền cho tôi.'),
 ('YC-57', 'DH-7107', 'Mới', '2026-10-20', 'Shop giao nhầm bao đựng thẻ màu đỏ, tôi đặt màu nâu cả hai cái. Tôi trả lại cả hai và lấy lại tiền. Dép thì đúng rồi.'),
 ('YC-58', 'DH-7108', 'Mới', '2026-10-20', 'Cặp bị rách lót bên trong, khóa kéo hỏng, mới nhận đã vậy. Đề nghị hoàn tiền.'),
 ('YC-59', 'DH-7109', 'Mới', '2026-10-20', 'Hàng của tôi bị lỗi, shop xem hoàn tiền sớm giúp.'),
 ('YC-60', 'DH-7101', 'Mới', '2026-10-20', 'Thắt lưng bong da ở khóa, tôi gửi yêu cầu lần nữa vì chưa thấy ai trả lời, xin hoàn tiền thắt lưng.');
INSERT INTO refunds VALUES
 (1, 'DH-7101', 'THAT-L', 380000, 'Hàng lỗi', 'YC-47', '2026-10-16T09:12:00');
