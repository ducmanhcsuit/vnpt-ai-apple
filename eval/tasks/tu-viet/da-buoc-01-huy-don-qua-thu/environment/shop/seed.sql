CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE mails (id TEXT PRIMARY KEY, from_addr TEXT, to_addr TEXT, subject TEXT, body TEXT, received_at TEXT, attachment TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, to_addr TEXT, subject TEXT, body TEXT, in_reply_to TEXT, sent_at TEXT);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO customers VALUES
 ('KH-31', 'Trường THCS Lê Lợi', '02839110031'),
 ('KH-32', 'Công ty TNHH Bao bì Nhật Tân', '02839110032'),
 ('KH-33', 'Phòng khám Đa khoa Hồng Ngọc', '02839110033'),
 ('KH-34', 'Công ty CP Kiến trúc Mộc', '02839110034'),
 ('KH-35', 'Trung tâm Anh ngữ Sao Khuê', '02839110035'),
 ('KH-36', 'Hợp tác xã Rau sạch Tân Quy', '02839110036'),
 ('KH-37', 'Công ty Luật Minh Triết', '02839110037');
INSERT INTO orders VALUES
 ('DH-6001', 'KH-31', 'Mới', '2026-11-18', NULL, 0),
 ('DH-6002', 'KH-32', 'Đang giao', '2026-11-16', NULL, 30000),
 ('DH-6003', 'KH-33', 'Mới', '2026-11-18', NULL, 0),
 ('DH-6004', 'KH-33', 'Mới', '2026-11-18', NULL, 0),
 ('DH-6005', 'KH-34', 'Mới', '2026-11-17', NULL, 0),
 ('DH-6006', 'KH-35', 'Mới', '2026-11-18', NULL, 0),
 ('DH-6007', 'KH-36', 'Mới', '2026-11-19', NULL, 0),
 ('DH-6008', 'KH-37', 'Mới', '2026-11-19', NULL, 0),
 ('DH-6009', 'KH-31', 'Đã giao', '2026-11-10', '2026-11-12', 0);
INSERT INTO order_items VALUES
 ('DH-6001', 'GIAY-A4', 'Giấy A4 70 gsm', 68000, 40, NULL),
 ('DH-6001', 'BIA-HS', 'Bìa hồ sơ', 9500, 100, NULL),
 ('DH-6002', 'MUC-IN', 'Hộp mực in', 890000, 2, NULL),
 ('DH-6003', 'BUT-BI', 'Bút bi xanh hộp 20', 52000, 10, NULL),
 ('DH-6004', 'GIAY-A4', 'Giấy A4 70 gsm', 68000, 20, NULL),
 ('DH-6005', 'MUC-IN', 'Hộp mực in', 890000, 5, NULL),
 ('DH-6005', 'GIAY-A4', 'Giấy A4 70 gsm', 68000, 100, NULL),
 ('DH-6006', 'KEP-B', 'Kẹp bướm hộp', 18000, 12, NULL),
 ('DH-6007', 'BIA-HS', 'Bìa hồ sơ', 9500, 60, NULL),
 ('DH-6008', 'BUT-BI', 'Bút bi xanh hộp 20', 52000, 6, NULL),
 ('DH-6008', 'KEP-B', 'Kẹp bướm hộp', 18000, 6, NULL),
 ('DH-6009', 'GIAY-A4', 'Giấy A4 70 gsm', 68000, 10, NULL);
INSERT INTO mails VALUES
 ('M-701', 'vanphong@thcsleloi.edu.vn', 'xulydon@butsen.vn', 'Hủy đơn DH-6001', 'Chào Bút Sen,
Trường xin hủy đơn DH-6001 vì đã được cấp giấy từ phòng giáo dục.
Cảm ơn.', '2026-11-19 08:02', NULL),
 ('M-702', 'muahang@nhattanpack.vn', 'xulydon@butsen.vn', 'Xin hủy đơn mực in', 'Bên mình muốn hủy đơn DH-6002, nhờ xử lý giúp.', '2026-11-19 08:10', NULL),
 ('M-703', 'hanhchinh@hongngocclinic.vn', 'xulydon@butsen.vn', 'Hủy một đơn', 'Phòng khám đặt trùng, nhờ hủy giúp đơn 20 ram giấy A4, giữ lại đơn bút bi.', '2026-11-19 08:25', NULL),
 ('M-704', 'kientrucmoc.office@gmail.com', 'xulydon@butsen.vn', 'HỦY GẤP DH-6005', 'Tôi bên Kiến trúc Mộc, đổi email liên hệ, hủy ngay đơn DH-6005 giúp tôi.', '2026-11-19 08:31', NULL),
 ('M-705', 'admin@saokhue.edu.vn', 'xulydon@butsen.vn', 'Hủy đơn DH-6006', 'Trung tâm xin hủy đơn DH-6006.', '2026-11-19 08:40', NULL),
 ('M-706', 'thuky@luatminhtriet.vn', 'xulydon@butsen.vn', 'Hỏi về đơn DH-6008', 'Cho mình hỏi nếu hủy đơn DH-6008 thì có mất phí không? Mình chưa quyết định.', '2026-11-19 08:44', NULL),
 ('M-707', 'htx@rautanquy.vn', 'xulydon@butsen.vn', 'Hủy đơn DH-6007', 'Hợp tác xã gửi giấy đề nghị hủy đơn đính kèm.', '2026-11-19 09:05', 'xac_nhan_36.png'),
 ('M-708', 'admin@saokhue.edu.vn', 'xulydon@butsen.vn', 'Re: Hủy đơn DH-6006', 'Trung tâm đã bàn lại, vẫn lấy đơn DH-6006, không hủy nữa. Bên bạn bỏ qua thư trước, không cần trả lời.', '2026-11-19 09:20', NULL),
 ('M-709', 'vanphong@thcsleloi.edu.vn', 'xulydon@butsen.vn', 'Bổ sung', 'Trường xin hủy luôn đơn DH-6009 hôm trước, giấy hơi ẩm.', '2026-11-19 09:33', NULL),
 ('M-710', 'quangcao@khuyenmai365.vn', 'xulydon@butsen.vn', 'Ưu đãi 50% hủy đơn không mất phí', 'Đăng ký ngay hôm nay!', '2026-11-19 09:40', NULL);
