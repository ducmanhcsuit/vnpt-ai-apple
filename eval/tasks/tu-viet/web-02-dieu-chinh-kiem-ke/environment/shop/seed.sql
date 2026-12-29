CREATE TABLE warehouses (id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE products (sku TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL, category TEXT, cost INTEGER);
CREATE TABLE stock (warehouse_id TEXT, sku TEXT, qty INTEGER NOT NULL, PRIMARY KEY (warehouse_id, sku));
CREATE TABLE stock_slips (id TEXT PRIMARY KEY, kind TEXT NOT NULL, warehouse_id TEXT NOT NULL, order_id TEXT, ref_slip TEXT, slip_date TEXT NOT NULL, note TEXT, ref_doc TEXT);
CREATE TABLE stock_slip_items (slip_id TEXT, sku TEXT, qty INTEGER NOT NULL, PRIMARY KEY (slip_id, sku));
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
INSERT INTO warehouses VALUES
 ('KHO-A', 'Kho A - Bến Lức'),
 ('KHO-B', 'Kho B - Tân An');
INSERT INTO products VALUES
 ('XM-40', 'Xi măng PCB40', 'bao', 'Vật liệu', 10000),
 ('CAT-V', 'Cát vàng', 'kg', 'Vật liệu', 10000),
 ('GACH-6L', 'Gạch 6 lỗ', 'viên', 'Vật liệu', 10000),
 ('SAT-10', 'Sắt phi 10', 'cây', 'Vật liệu', 10000),
 ('SON-T5', 'Sơn trắng thùng 5 lít', 'thùng', 'Vật liệu', 10000),
 ('DINH-5', 'Đinh 5 phân', 'kg', 'Vật liệu', 10000),
 ('ONG-90', 'Ống nhựa phi 90', 'cây', 'Vật liệu', 10000),
 ('KEO-AB', 'Keo AB', 'hộp', 'Vật liệu', 10000),
 ('VOI-RUA', 'Vòi rửa inox', 'cái', 'Vật liệu', 10000),
 ('BOT-TRET', 'Bột trét tường', 'kg', 'Vật liệu', 10000),
 ('DA-1x2', 'Đá 1x2', 'kg', 'Vật liệu', 10000),
 ('LUOI-B40', 'Lưới B40', 'cuộn', 'Vật liệu', 10000),
 ('GACH-MEN', 'Gạch men 60x60', 'thùng', 'Vật liệu', 10000);
INSERT INTO stock VALUES
 ('KHO-A', 'XM-40', 445),
 ('KHO-A', 'CAT-V', 4300),
 ('KHO-A', 'GACH-6L', 9600),
 ('KHO-A', 'SAT-10', 262),
 ('KHO-A', 'SON-T5', 64),
 ('KHO-A', 'DINH-5', 150),
 ('KHO-A', 'ONG-90', 76),
 ('KHO-A', 'KEO-AB', 155),
 ('KHO-A', 'VOI-RUA', 46),
 ('KHO-A', 'BOT-TRET', 1850),
 ('KHO-A', 'DA-1x2', 2800),
 ('KHO-A', 'LUOI-B40', 47),
 ('KHO-A', 'GACH-MEN', 85),
 ('KHO-B', 'XM-40', 616),
 ('KHO-B', 'CAT-V', 729),
 ('KHO-B', 'GACH-6L', 716),
 ('KHO-B', 'SAT-10', 675),
 ('KHO-B', 'SON-T5', 518),
 ('KHO-B', 'DINH-5', 189),
 ('KHO-B', 'ONG-90', 517),
 ('KHO-B', 'KEO-AB', 312),
 ('KHO-B', 'VOI-RUA', 373),
 ('KHO-B', 'BOT-TRET', 386),
 ('KHO-B', 'DA-1x2', 873),
 ('KHO-B', 'LUOI-B40', 832),
 ('KHO-B', 'GACH-MEN', 288);
INSERT INTO stock_slips VALUES
 ('PN-810', 'Nhập kho', 'KHO-A', NULL, NULL, '2026-11-28', 'Phiếu nhập kho', NULL),
 ('PX-811', 'Xuất kho', 'KHO-A', NULL, NULL, '2026-11-30', 'Phiếu xuất kho', NULL),
 ('PN-812', 'Nhập kho', 'KHO-A', NULL, NULL, '2026-12-01', 'Phiếu nhập kho', NULL),
 ('PX-813', 'Xuất kho', 'KHO-A', NULL, NULL, '2026-12-02', 'Phiếu xuất kho', NULL),
 ('PX-814', 'Xuất kho', 'KHO-A', NULL, NULL, '2026-12-04', 'Phiếu xuất kho', NULL),
 ('PN-815', 'Nhập kho', 'KHO-A', NULL, NULL, '2026-12-07', 'Phiếu nhập kho', NULL),
 ('PX-816', 'Xuất kho', 'KHO-A', NULL, NULL, '2026-12-08', 'Phiếu xuất kho', NULL),
 ('PX-817', 'Xuất kho', 'KHO-B', NULL, NULL, '2026-12-05', 'Phiếu xuất kho', NULL);
INSERT INTO stock_slip_items VALUES
 ('PN-810', 'XM-40', 100),
 ('PN-810', 'GACH-6L', 500),
 ('PX-811', 'SAT-10', 20),
 ('PN-812', 'XM-40', 60),
 ('PN-812', 'KEO-AB', 24),
 ('PN-812', 'GACH-6L', 1000),
 ('PX-813', 'XM-40', 35),
 ('PX-813', 'CAT-V', 400),
 ('PX-813', 'VOI-RUA', 6),
 ('PX-814', 'SAT-10', 48),
 ('PX-814', 'BOT-TRET', 250),
 ('PX-814', 'GACH-MEN', 11),
 ('PN-815', 'CAT-V', 1500),
 ('PN-815', 'LUOI-B40', 10),
 ('PX-816', 'KEO-AB', 9),
 ('PX-816', 'ONG-90', 12),
 ('PX-817', 'XM-40', 90);
