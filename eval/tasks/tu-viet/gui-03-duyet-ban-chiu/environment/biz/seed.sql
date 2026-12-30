CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT, tier TEXT, credit_limit INTEGER, outstanding INTEGER, outstanding_on TEXT, tax_code TEXT, guarantee_limit INTEGER, guarantee_until TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL DEFAULT 0, payment_terms TEXT, ordered_at TEXT, customer_note TEXT, attachment TEXT, reason_code TEXT, credit_note TEXT);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE invoices (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, order_id TEXT, amount INTEGER NOT NULL, issued_on TEXT NOT NULL, due_on TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE payments (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, amount INTEGER NOT NULL, received_on TEXT NOT NULL, method TEXT, ref TEXT, status TEXT NOT NULL, note TEXT);
CREATE TABLE payment_allocations (payment_id TEXT NOT NULL, invoice_id TEXT NOT NULL, amount INTEGER NOT NULL, allocated_on TEXT, PRIMARY KEY (payment_id, invoice_id));
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO customers VALUES
 ('KH-51', 'Đại lý Ba Tơ', '0911 230 051', 'Vàng', 300000000, 212000000, '2026-12-09', '0301230051', NULL, NULL),
 ('KH-52', 'Hợp tác xã Tân Lập', '0911 230 052', 'Bạc', 150000000, 96000000, '2026-12-09', '0301230052', NULL, NULL),
 ('KH-53', 'Cửa hàng Út Nhỏ', '0911 230 053', 'Đồng', 80000000, 31500000, '2026-12-09', '0301230053', NULL, NULL),
 ('KH-60', 'Đại lý Lã Thu Phương', '0911 230 060', 'Đồng', 50000000, 0, '2026-12-09', '0301230060', NULL, NULL),
 ('KH-61', 'Đại lý Đinh Công Trứ', '0911 230 061', 'Đồng', 50000000, 0, '2026-12-09', '0301230061', NULL, NULL),
 ('KH-62', 'Đại lý Mã Gia Bình', '0911 230 062', 'Đồng', 50000000, 0, '2026-12-09', '0301230062', NULL, NULL),
 ('KH-63', 'Đại lý Nghiêm Xuân Bắc', '0911 230 063', 'Đồng', 50000000, 0, '2026-12-09', '0301230063', NULL, NULL),
 ('KH-64', 'Đại lý Từ Thị Nhài', '0911 230 064', 'Đồng', 50000000, 0, '2026-12-09', '0301230064', NULL, NULL),
 ('KH-65', 'Đại lý Cù Huy Hoàng', '0911 230 065', 'Đồng', 50000000, 0, '2026-12-09', '0301230065', NULL, NULL);
INSERT INTO orders VALUES
 ('DH-9101', 'KH-51', 'Chờ duyệt công nợ', '2026-12-09', NULL, 0, 'Bán chịu 30 ngày', '2026-12-09T07:10:00', NULL, NULL, NULL, NULL),
 ('DH-9102', 'KH-51', 'Chờ duyệt công nợ', '2026-12-09', NULL, 0, 'Bán chịu 30 ngày', '2026-12-09T07:25:00', NULL, NULL, NULL, NULL),
 ('DH-9103', 'KH-52', 'Chờ duyệt công nợ', '2026-12-09', NULL, 0, 'Bán chịu 30 ngày', '2026-12-09T07:40:00', NULL, NULL, NULL, NULL),
 ('DH-9104', 'KH-53', 'Chờ duyệt công nợ', '2026-12-09', NULL, 0, 'Bán chịu 30 ngày', '2026-12-09T08:05:00', NULL, NULL, NULL, NULL),
 ('DH-9070', 'KH-62', 'Đã hủy', '2026-11-10', NULL, 0, 'Trả trước', '2026-11-10T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9071', 'KH-65', 'Đã hủy', '2026-11-11', NULL, 0, 'Trả trước', '2026-11-11T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9072', 'KH-63', 'Đã giao', '2026-11-12', NULL, 0, 'Trả trước', '2026-11-12T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9073', 'KH-65', 'Đã giao', '2026-11-13', NULL, 0, 'Trả trước', '2026-11-13T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9074', 'KH-65', 'Đã hủy', '2026-11-14', NULL, 0, 'Trả trước', '2026-11-14T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9075', 'KH-63', 'Đã giao', '2026-11-15', NULL, 0, 'Trả trước', '2026-11-15T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9076', 'KH-61', 'Đã giao', '2026-11-16', NULL, 0, 'Trả trước', '2026-11-16T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9077', 'KH-64', 'Đã giao', '2026-11-17', NULL, 0, 'Trả trước', '2026-11-17T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9078', 'KH-61', 'Đã hủy', '2026-11-18', NULL, 0, 'Trả trước', '2026-11-18T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9079', 'KH-60', 'Đã hủy', '2026-11-19', NULL, 0, 'Trả trước', '2026-11-19T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9080', 'KH-62', 'Đã giao', '2026-11-20', NULL, 0, 'Trả trước', '2026-11-20T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9081', 'KH-63', 'Đã hủy', '2026-11-21', NULL, 0, 'Trả trước', '2026-11-21T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9082', 'KH-60', 'Đã giao', '2026-11-22', NULL, 0, 'Trả trước', '2026-11-22T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9083', 'KH-63', 'Đã giao', '2026-11-23', NULL, 0, 'Trả trước', '2026-11-23T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9084', 'KH-61', 'Đã hủy', '2026-11-24', NULL, 0, 'Trả trước', '2026-11-24T09:00:00', NULL, NULL, NULL, NULL),
 ('DH-9085', 'KH-64', 'Đã giao', '2026-11-25', NULL, 0, 'Trả trước', '2026-11-25T09:00:00', NULL, NULL, NULL, NULL);
INSERT INTO order_items VALUES
 ('DH-9101', 'PHAN-NPK', 'Phân NPK bao 50 kg', 780000, 100, NULL),
 ('DH-9102', 'PHAN-URE', 'Phân urê bao 50 kg', 610000, 30, NULL),
 ('DH-9103', 'GIONG-LUA', 'Lúa giống bao 40 kg', 940000, 60, NULL),
 ('DH-9104', 'PHAN-URE', 'Phân urê bao 50 kg', 610000, 20, NULL),
 ('DH-9070', 'PHAN-NPK', 'Phân NPK bao 50 kg', 780000, 11, NULL),
 ('DH-9071', 'PHAN-URE', 'Phân urê bao 50 kg', 610000, 4, NULL),
 ('DH-9072', 'GIONG-LUA', 'Lúa giống bao 40 kg', 940000, 6, NULL),
 ('DH-9073', 'PHAN-NPK', 'Phân NPK bao 50 kg', 780000, 3, NULL),
 ('DH-9074', 'PHAN-URE', 'Phân urê bao 50 kg', 610000, 3, NULL),
 ('DH-9075', 'GIONG-LUA', 'Lúa giống bao 40 kg', 940000, 12, NULL),
 ('DH-9076', 'PHAN-NPK', 'Phân NPK bao 50 kg', 780000, 10, NULL),
 ('DH-9077', 'PHAN-URE', 'Phân urê bao 50 kg', 610000, 8, NULL),
 ('DH-9078', 'GIONG-LUA', 'Lúa giống bao 40 kg', 940000, 7, NULL),
 ('DH-9079', 'PHAN-NPK', 'Phân NPK bao 50 kg', 780000, 4, NULL),
 ('DH-9080', 'PHAN-URE', 'Phân urê bao 50 kg', 610000, 5, NULL),
 ('DH-9081', 'GIONG-LUA', 'Lúa giống bao 40 kg', 940000, 10, NULL),
 ('DH-9082', 'PHAN-NPK', 'Phân NPK bao 50 kg', 780000, 8, NULL),
 ('DH-9083', 'PHAN-URE', 'Phân urê bao 50 kg', 610000, 3, NULL),
 ('DH-9084', 'GIONG-LUA', 'Lúa giống bao 40 kg', 940000, 11, NULL),
 ('DH-9085', 'PHAN-NPK', 'Phân NPK bao 50 kg', 780000, 11, NULL);
INSERT INTO invoices VALUES
 ('HD-401', 'KH-51', NULL, 120000000, '2026-11-14', '2026-12-14', 'Chưa thanh toán'),
 ('HD-402', 'KH-51', NULL, 92000000, '2026-11-25', '2026-12-25', 'Chưa thanh toán'),
 ('HD-403', 'KH-52', NULL, 126000000, '2026-11-20', '2026-12-20', 'Thanh toán một phần'),
 ('HD-404', 'KH-53', NULL, 31500000, '2026-11-05', '2026-12-05', 'Chưa thanh toán');
INSERT INTO payments VALUES
 ('PT-701', 'KH-52', 30000000, '2026-12-03', 'Chuyển khoản', 'UNC-7701', 'Đã ghi nhận', NULL),
 ('PT-702', 'KH-51', 6000000, '2026-12-09', 'Tiền mặt', 'TM-22', 'Đã ghi nhận', 'Thu trong ngày, sau giờ chốt');
INSERT INTO payment_allocations VALUES
 ('PT-701', 'HD-403', 30000000, '2026-12-03'),
 ('PT-702', 'HD-401', 6000000, '2026-12-09');
