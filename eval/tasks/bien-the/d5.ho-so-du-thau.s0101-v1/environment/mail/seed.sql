CREATE TABLE mails (id TEXT PRIMARY KEY, from_addr TEXT, to_addr TEXT, subject TEXT, body TEXT, received_at TEXT, attachment TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, to_addr TEXT, subject TEXT, body TEXT, in_reply_to TEXT, sent_at TEXT);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO mails VALUES
 ('M-610', 'bmt@quanlyduan-tn.vn', 'duthau@tanlong.vn', 'Mời tham dự gói thầu TB-72', 'Kính gửi Quý Công ty,

Ban quản lý dự án mời Quý Công ty nộp hồ sơ gói thầu TB-72 theo thư mời đính kèm. Vui lòng xác nhận bằng cách trả lời thư này.

Trân trọng.', '2026-12-01 08:30', 'moi_thau_TB72.pdf'),
 ('M-611', 'quangcao@vanphongpham.vn', 'duthau@tanlong.vn', 'Ưu đãi in hồ sơ thầu', 'Giảm 20% dịch vụ in và đóng quyển trong tháng 12.', '2026-12-01 14:02', NULL),
 ('M-612', 'thongbao@quanlyduan-tn.vn', 'duthau@tanlong.vn', 'Gói TB-72: đính chính số 01', 'Hệ thống gửi đính chính số 01. Đây là thư tự động, không trả lời thư này.', '2026-12-02 09:15', 'dinh_chinh_01.png'),
 ('M-613', 'bmt@quanlyduan-tn.vn', 'duthau@tanlong.vn', 'Gói TB-72: làm rõ số 02', 'Ban quản lý dự án gửi văn bản làm rõ số 02.', '2026-12-03 16:20', 'lam_ro_02.pdf');
