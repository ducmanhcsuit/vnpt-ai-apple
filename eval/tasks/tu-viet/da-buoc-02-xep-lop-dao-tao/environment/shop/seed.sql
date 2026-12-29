CREATE TABLE mails (id TEXT PRIMARY KEY, from_addr TEXT, to_addr TEXT, subject TEXT, body TEXT, received_at TEXT, attachment TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, to_addr TEXT, subject TEXT, body TEXT, in_reply_to TEXT, sent_at TEXT);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO mails VALUES
 ('T-01', 'vy.lt@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đăng ký Excel', 'Em đăng ký lớp Excel nâng cao ca 1 (EX-1). Trưởng phòng đã đồng ý.', '2026-12-10 08:01', NULL),
 ('T-02', 'oanh.th@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đăng ký EX-1', 'Mình đăng ký EX-1, trưởng phòng đã duyệt. Nếu hết chỗ thì xếp mình ca 2 cũng được.', '2026-12-10 08:05', NULL),
 ('T-03', 'huy.bd@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đăng ký lớp thuyết trình', 'Cho mình đăng ký TT-1. Trưởng phòng đã duyệt.', '2026-12-10 08:09', NULL),
 ('T-04', 'hien.nt@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đăng ký EX-1', 'Tôi đăng ký EX-1, trưởng phòng đã đồng ý. Không học được ca khác.', '2026-12-10 08:15', NULL),
 ('T-05', 'hoan.sv@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Lớp an toàn điện', 'Em đăng ký AT-1, trưởng phòng đã duyệt ạ.', '2026-12-10 08:20', NULL),
 ('T-06', 'ha.nt@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Pháp luật lao động', 'Mình muốn học PL-1, đang chờ trưởng phòng ký.', '2026-12-10 08:26', NULL),
 ('T-07', 'anh.kd@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đăng ký EX-1', 'Đăng ký EX-1 giúp mình, trưởng phòng đã duyệt, ca 2 cũng được nếu ca 1 đầy.', '2026-12-10 08:30', NULL),
 ('T-08', 'vy.lt@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Xin rút', 'Em bận đột xuất, xin rút đăng ký EX-1 đã gửi lúc 8 giờ, em không học lớp nào nữa. Không cần trả lời em.', '2026-12-10 08:41', NULL),
 ('T-09', 'kim.tm@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đăng ký PL-1', 'Tôi đăng ký PL-1, trưởng phòng đã duyệt.', '2026-12-10 08:50', NULL),
 ('T-10', 'vuong.dq@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đăng ký 2 lớp', 'Mình đăng ký EX-1 và TT-1, trưởng phòng đã duyệt cả hai. Nếu chỉ được một lớp thì ưu tiên thuyết trình.', '2026-12-10 08:55', NULL),
 ('T-11', 'huy.bd@vinhphu-corp.vn', 'daotao@vinhphu-corp.vn', 'Đổi lớp', 'Mình đổi ý, không học TT-1 nữa, chuyển giúp mình sang EX-2. Trưởng phòng cũng đã duyệt.', '2026-12-10 09:12', NULL);
