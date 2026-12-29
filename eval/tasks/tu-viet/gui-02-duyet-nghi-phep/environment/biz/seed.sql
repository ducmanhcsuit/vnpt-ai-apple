CREATE TABLE employees (id TEXT PRIMARY KEY, name TEXT NOT NULL, title TEXT NOT NULL, dept TEXT NOT NULL, hired_on TEXT);
CREATE TABLE leave_requests (id TEXT PRIMARY KEY, employee_id TEXT NOT NULL, kind TEXT NOT NULL, date_from TEXT NOT NULL, date_to TEXT NOT NULL, days INTEGER NOT NULL, reason TEXT, submitted_on TEXT, status TEXT NOT NULL, reason_code TEXT, note TEXT, attachment TEXT);
CREATE TABLE leave_balances (employee_id TEXT, year INTEGER, kind TEXT, entitled INTEGER NOT NULL, used INTEGER NOT NULL, PRIMARY KEY (employee_id, year, kind));
CREATE TABLE holidays (day TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO employees VALUES
 ('NV-500', 'Lã Thu Phương', 'Điều dưỡng', 'Khoa Nội', '2018-03-01'),
 ('NV-501', 'Đinh Công Trứ', 'Điều dưỡng', 'Khoa Nội', '2019-03-02'),
 ('NV-502', 'Mã Gia Bình', 'Điều dưỡng', 'Khoa Nội', '2020-03-03'),
 ('NV-503', 'Nghiêm Xuân Bắc', 'Điều dưỡng', 'Khoa Nội', '2021-03-04'),
 ('NV-504', 'Từ Thị Nhài', 'Điều dưỡng', 'Khoa Nội', '2022-03-05'),
 ('NV-505', 'Cù Huy Hoàng', 'Kỹ thuật viên', 'Khoa Xét nghiệm', '2023-03-06'),
 ('NV-506', 'Viên Ngọc Lam', 'Kỹ thuật viên', 'Khoa Xét nghiệm', '2018-03-07'),
 ('NV-507', 'Phùng Đắc Tài', 'Kỹ thuật viên', 'Khoa Xét nghiệm', '2019-03-08'),
 ('NV-508', 'Chử Thị Mai', 'Kỹ thuật viên', 'Khoa Xét nghiệm', '2020-03-01');
INSERT INTO leave_requests VALUES
 ('NP-770', 'NV-505', 'Phép năm', '2026-10-16', '2026-10-16', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-771', 'NV-505', 'Phép năm', '2026-10-22', '2026-10-22', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-772', 'NV-508', 'Phép năm', '2026-11-16', '2026-11-16', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-773', 'NV-507', 'Phép năm', '2026-11-13', '2026-11-13', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-774', 'NV-500', 'Phép năm', '2026-10-17', '2026-10-17', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-775', 'NV-504', 'Phép năm', '2026-11-20', '2026-11-20', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-776', 'NV-503', 'Phép năm', '2026-11-11', '2026-11-11', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-777', 'NV-506', 'Phép năm', '2026-11-25', '2026-11-25', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-778', 'NV-504', 'Phép năm', '2026-10-22', '2026-10-22', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-779', 'NV-506', 'Phép năm', '2026-11-24', '2026-11-24', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-780', 'NV-500', 'Phép năm', '2026-11-20', '2026-11-20', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-781', 'NV-507', 'Phép năm', '2026-11-23', '2026-11-23', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-782', 'NV-502', 'Phép năm', '2026-11-18', '2026-11-18', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-783', 'NV-507', 'Phép năm', '2026-11-16', '2026-11-16', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-784', 'NV-504', 'Phép năm', '2026-10-26', '2026-10-26', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-785', 'NV-508', 'Phép năm', '2026-11-17', '2026-11-17', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-786', 'NV-504', 'Phép năm', '2026-11-13', '2026-11-13', 1, 'Việc riêng', '2026-10-01', 'Từ chối', NULL, NULL, NULL),
 ('NP-787', 'NV-500', 'Phép năm', '2026-10-10', '2026-10-10', 1, 'Việc riêng', '2026-10-01', 'Đã duyệt', NULL, NULL, NULL),
 ('NP-801', 'NV-500', 'Phép năm', '2026-12-24', '2026-12-29', 4, 'Về quê', '2026-12-14', 'Chờ duyệt', NULL, NULL, NULL),
 ('NP-802', 'NV-501', 'Phép năm', '2026-12-31', '2027-01-05', 3, 'Du lịch', '2026-12-14', 'Chờ duyệt', NULL, NULL, NULL),
 ('NP-803', 'NV-502', 'Nghỉ ốm', '2026-12-10', '2026-12-11', 2, 'Sốt cao', '2026-12-14', 'Chờ duyệt', NULL, NULL, NULL),
 ('NP-804', 'NV-503', 'Phép năm', '2026-12-15', '2026-12-15', 1, 'Việc riêng', '2026-12-14', 'Chờ duyệt', NULL, NULL, NULL),
 ('NP-805', 'NV-506', 'Phép năm', '2026-12-28', '2026-12-28', 1, 'Việc nhà', '2026-12-14', 'Chờ duyệt', NULL, NULL, NULL);
INSERT INTO leave_balances VALUES
 ('NV-500', 2026, 'Phép năm', 12, 7),
 ('NV-501', 2026, 'Phép năm', 12, 10),
 ('NV-502', 2026, 'Phép năm', 12, 3),
 ('NV-503', 2026, 'Phép năm', 14, 4),
 ('NV-504', 2026, 'Phép năm', 12, 6),
 ('NV-505', 2026, 'Phép năm', 12, 1),
 ('NV-506', 2026, 'Phép năm', 12, 2),
 ('NV-507', 2026, 'Phép năm', 13, 9),
 ('NV-508', 2026, 'Phép năm', 12, 0);
INSERT INTO holidays VALUES
 ('2026-09-02', 'Quốc khánh'),
 ('2027-01-01', 'Tết Dương lịch');
