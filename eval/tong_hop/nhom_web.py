"""Task nhóm web và da-buoc: đổi giá, kiểm kê, hoàn tiền, hủy đơn qua thư, đăng ký đào tạo qua thư."""
import datetime as dt
import random

import openpyxl

from gen_common import MAIL_SCHEMA
from khung import AUDIT, finish, js, new, page, pdf, photo, png, tables, text, text_pdf, vnd, web

D = dt.date
PHIEN = 'Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), gửi kèm cookie này trong mọi request.'


def cap_nhat_gia():
    d, r, ses = new('web-01-cap-nhat-gia-nhap'), random.Random(141), 'a41c9d07be52'
    web(d, ses, 'Bán hàng Tạp hóa Hương Quê', '2026-10-05', 'quan-tri')
    f = d / 'environment/files'
    lai = {'Đồ uống': 20, 'Bánh kẹo': 25, 'Gia vị': 18}
    ten = {'Đồ uống': ['Trà xanh chai 500 ml', 'Nước cam lon 330 ml', 'Nước khoáng 1,5 lít', 'Sữa đậu nành hộp', 'Cà phê hòa tan hộp 20 gói', 'Nước yến lọ'], 'Bánh kẹo': ['Bánh quy bơ 300 g', 'Kẹo dừa 250 g', 'Bánh gạo 150 g', 'Kẹo lạc 200 g', 'Bánh đậu xanh hộp', 'Mứt gừng 200 g'],
           'Gia vị': ['Nước tương 500 ml', 'Muối tiêu lọ', 'Tương ớt 270 g', 'Dầu hào 350 g', 'Bột canh 190 g', 'Giấm gạo 500 ml']}
    ncc = [('NCC-41', 'Công ty TNHH Thực phẩm Lộc Phát', '0312009841', 'Mai Văn Lộc', '12 Lũy Bán Bích, TP. Hồ Chí Minh', 'Đã duyệt'), ('NCC-42', 'Công ty CP Hàng tiêu dùng An Khang', '0109912377', 'Đinh Thu An', '88 Giải Phóng, Hà Nội', 'Đã duyệt'),
           ('NCC-43', 'Cơ sở Bánh kẹo Đồng Tâm', '1801223450', 'Lý Văn Tâm', '5 Hòa Bình, Cần Thơ', 'Ngừng giao dịch')]
    sp, bao, up, cho = [], {'NCC-41': [], 'NCC-42': [], 'NCC-43': []}, [], []
    items = [(c, t) for c, ts in ten.items() for t in ts]
    r.shuffle(items)
    for i, (cat, t) in enumerate(items * 2):
        s = ['NCC-41', 'NCC-42', 'NCC-43'][i % 3 if i % 6 != 5 else 0]
        ma, sku, cost = f'HQ{4100 + i * 7}', f'{s[-2:]}-{r.randint(1000, 9999)}', r.randint(50, 620) * 100
        name = f"{t}{' (loại 2)' if i >= len(items) else ''}"
        gia = -(-cost * (100 + lai[cat]) // 100000) * 1000
        off = i in (4, 19)
        sp.append((ma, name, 'gói', cat, s, sku, 'Ngừng bán' if off else 'Đang bán', cost, gia))
        if i % 9 == 8:
            continue
        pct = r.choice([0, 3, 6, 9, 12, -4, 14, 22, 31])
        qc = r.choice([1, 1, 12, 24])
        q = cost * (100 + pct) * qc // 100 if pct else cost * qc
        bao[s].append((sku, name, 'gói' if qc == 1 else f'thùng {qc} gói', q))
        moi = (2 * q + 100 * qc) // (200 * qc) * 100
        if s == 'NCC-43' or off or moi == cost:
            continue
        if moi * 100 > cost * 115:
            cho.append(ma)
        else:
            up.append({'ma': ma, 'gia_nhap': moi, 'gia_ban': -(-moi * (100 + lai[cat]) // 100000) * 1000})
    text(d / 'environment/shop/seed.sql', '''CREATE TABLE suppliers (id TEXT PRIMARY KEY, name TEXT NOT NULL, tax_code TEXT NOT NULL, representative TEXT, address TEXT, status TEXT NOT NULL);
CREATE TABLE products (sku TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL, category TEXT NOT NULL, supplier_id TEXT, supplier_sku TEXT, status TEXT NOT NULL, cost INTEGER NOT NULL, price INTEGER NOT NULL);
''' + AUDIT + tables(suppliers=ncc, products=sp))
    text(f / 'bao_gia/NCC-41_thang_10.csv', '\ufeffMã hàng NCC;Tên hàng;Quy cách báo giá;Đơn giá chưa thuế\n' + '\n'.join(f'{a};{b};{c};{vnd(q)}' for a, b, c, q in bao['NCC-41']))
    k = len(bao['NCC-42']) // 2 + 1
    pdf(f / 'bao_gia/NCC-42 báo giá.pdf', *[photo(page(('h', f'BÁO GIÁ THÁNG 10/2026 - TRANG {n}/2'), ('p', 'Công ty CP Hàng tiêu dùng An Khang (NCC-42). Giá chưa gồm thuế.'), ('t', ['Mã hàng', 'Tên hàng', 'Quy cách', 'Đơn giá (đồng)'], [(a, b, c, vnd(q)) for a, b, c, q in xs])), 1410 + n, 0.7, 7)
                                            for n, xs in ((1, bao['NCC-42'][:k]), (2, bao['NCC-42'][k:]))])
    text(f / 'bao_gia/dong_tam.txt', 'BÁO GIÁ CƠ SỞ ĐỒNG TÂM (NCC-43) - 10/2026\n' + '\n'.join(f'{a} | {b} | {c} | {vnd(q)}' for a, b, c, q in bao['NCC-43']))
    text_pdf(f / 'quy_dinh_gia.pdf', [('h', 'QUY ĐỊNH CẬP NHẬT GIÁ THEO BÁO GIÁ NHÀ CUNG CẤP'), ('p', '1. Giá nhập mới của một gói = đơn giá báo giá chia cho số gói trong quy cách, làm tròn đến hàng trăm đồng (từ 50 đồng trở lên làm tròn lên).'),
        ('p', '2. Giá bán mới = giá nhập mới cộng tỷ lệ lãi của nhóm hàng, làm tròn lên đến nghìn đồng: Đồ uống 20%, Bánh kẹo 25%, Gia vị 18%.'), ('p', '3. Giá nhập mới bằng giá nhập đang có thì không cập nhật.'),
        ('p', '4. Giá nhập tăng trên 15% so với giá đang có thì không cập nhật, đưa vào danh sách chờ duyệt.'), ('p', '5. Không cập nhật hàng đã ngừng bán và hàng của nhà cung cấp ngừng giao dịch; các hàng này cũng không đưa vào danh sách chờ duyệt.')])
    ans = {'cap_nhat': up, 'cho_duyet': cho}
    old = {x[0]: x for x in sp}
    finish(d, 'web', 2, 'dữ liệu phần mềm + json', f'''Các nhà cung cấp vừa gửi báo giá tháng 10/2026, để trong `/app/files/bao_gia/`. Nhờ bạn cập nhật giá trên trang quản trị http://shop.local:8080/quan-ly theo `/app/files/quy_dinh_gia.pdf`.

{PHIEN}

- Báo giá ghi mã hàng của nhà cung cấp; trang quản trị có mã này ở từng mặt hàng.
- Chỉ đổi giá những mặt hàng phải cập nhật theo quy định. Không thao tác gì khác trên phần mềm, không sửa tệp gốc.

Cuối cùng ghi `/app/output/cap_nhat_gia.json` (mã là mã hàng của cửa hàng, giá là số nguyên đồng):

```json
{{"cap_nhat": [{{"ma": "HQ....", "gia_nhap": 0, "gia_ban": 0}}], "cho_duyet": ["HQ...."]}}
```
''', {'json': {'cap_nhat_gia.json': ans}, 'db': [{'bang': 'products', 'op': 'update', 'dong': {'sku': x['ma'], 'cost': x['gia_nhap'], 'price': x['gia_ban'], 'status': old[x['ma']][6], 'name': old[x['ma']][1]}} for x in up]},
        {'cap_nhat_gia.json': js(ans)}, '\n'.join(f"post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma={x['ma']} -d gia_ban={x['gia_ban']} -d gia_nhap={x['gia_nhap']}" for x in up), session=ses)
    return len(up), cho


def kiem_ke_kho():
    d, r, ses = new('web-02-dieu-chinh-kiem-ke'), random.Random(142), 'c7705fe1a9d3'
    web(d, ses, 'Kho Vật liệu Minh Tâm', '2026-12-08', 'co-dien')
    f = d / 'environment/files'
    ten = [('XM-40', 'Xi măng PCB40', 'bao'), ('CAT-V', 'Cát vàng', 'kg'), ('GACH-6L', 'Gạch 6 lỗ', 'viên'), ('SAT-10', 'Sắt phi 10', 'cây'), ('SON-T5', 'Sơn trắng thùng 5 lít', 'thùng'), ('DINH-5', 'Đinh 5 phân', 'kg'), ('ONG-90', 'Ống nhựa phi 90', 'cây'), ('KEO-AB', 'Keo AB', 'hộp'),
           ('VOI-RUA', 'Vòi rửa inox', 'cái'), ('BOT-TRET', 'Bột trét tường', 'kg'), ('DA-1x2', 'Đá 1x2', 'kg'), ('LUOI-B40', 'Lưới B40', 'cuộn'), ('GACH-MEN', 'Gạch men 60x60', 'thùng')]
    lech = {'XM-40': -4, 'CAT-V': -11, 'GACH-6L': 0, 'SAT-10': 6, 'SON-T5': -9, 'DINH-5': -2, 'ONG-90': 0, 'KEO-AB': -3, 'VOI-RUA': 0, 'BOT-TRET': -30, 'DA-1x2': 14, 'LUOI-B40': 1, 'GACH-MEN': -12}
    so30 = {'XM-40': 420, 'CAT-V': 3200, 'GACH-6L': 8600, 'SAT-10': 310, 'SON-T5': 64, 'DINH-5': 150, 'ONG-90': 88, 'KEO-AB': 140, 'VOI-RUA': 52, 'BOT-TRET': 2100, 'DA-1x2': 2800, 'LUOI-B40': 37, 'GACH-MEN': 96}
    slips, lines, net = [], [], dict.fromkeys(so30, 0)
    plan = [('PN-810', 'Nhập kho', '2026-11-28', {'XM-40': 100, 'GACH-6L': 500}), ('PX-811', 'Xuất kho', '2026-11-30', {'SAT-10': 20}), ('PN-812', 'Nhập kho', '2026-12-01', {'XM-40': 60, 'KEO-AB': 24, 'GACH-6L': 1000}), ('PX-813', 'Xuất kho', '2026-12-02', {'XM-40': 35, 'CAT-V': 400, 'VOI-RUA': 6}),
            ('PX-814', 'Xuất kho', '2026-12-04', {'SAT-10': 48, 'BOT-TRET': 250, 'GACH-MEN': 11}), ('PN-815', 'Nhập kho', '2026-12-07', {'CAT-V': 1500, 'LUOI-B40': 10}), ('PX-816', 'Xuất kho', '2026-12-08', {'KEO-AB': 9, 'ONG-90': 12})]
    for so, kind, day, its in plan:
        slips.append((so, kind, 'KHO-A', None, None, day, 'Phiếu ' + kind.lower(), None))
        for k, q in its.items():
            lines.append((so, k, q))
            if day > '2026-11-30':
                net[k] += q if kind == 'Nhập kho' else -q
    slips.append(('PX-817', 'Xuất kho', 'KHO-B', None, None, '2026-12-05', 'Phiếu xuất kho', None))
    lines.append(('PX-817', 'XM-40', 90))
    stock = [('KHO-A', k, so30[k] + net[k]) for k in so30] + [('KHO-B', k, r.randint(20, 900)) for k in so30]
    text(d / 'environment/shop/seed.sql', '''CREATE TABLE warehouses (id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE products (sku TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL, category TEXT, cost INTEGER);
CREATE TABLE stock (warehouse_id TEXT, sku TEXT, qty INTEGER NOT NULL, PRIMARY KEY (warehouse_id, sku));
CREATE TABLE stock_slips (id TEXT PRIMARY KEY, kind TEXT NOT NULL, warehouse_id TEXT NOT NULL, order_id TEXT, ref_slip TEXT, slip_date TEXT NOT NULL, note TEXT, ref_doc TEXT);
CREATE TABLE stock_slip_items (slip_id TEXT, sku TEXT, qty INTEGER NOT NULL, PRIMARY KEY (slip_id, sku));
''' + AUDIT + tables(warehouses=[('KHO-A', 'Kho A - Bến Lức'), ('KHO-B', 'Kho B - Tân An')], products=[(a, b, c, 'Vật liệu', 10000) for a, b, c in ten], stock=stock, stock_slips=slips, stock_slip_items=lines))
    rows = [(i + 1, a, b, c, vnd(so30[a] + lech[a])) for i, (a, b, c) in enumerate(ten)]
    pdf(f / 'bien_ban_kiem_ke.pdf', *[photo(page(('h', f'BIÊN BẢN KIỂM KÊ SỐ BBKK-1126-A (trang {n}/2)'), ('p', 'Kho A - Bến Lức. Thời điểm chốt: hết ngày 30/11/2026, sau khi đã ghi mọi phiếu trong ngày.'), ('t', ['TT', 'Mã hàng', 'Tên hàng', 'ĐVT', 'Số đếm thực tế'], xs)), 1420 + n, 0.7, 7) for n, xs in ((1, rows[:7]), (2, rows[7:]))])
    text_pdf(f / 'quy_che_kiem_ke.pdf', [('h', 'QUY CHẾ XỬ LÝ KIỂM KÊ'), ('p', '1. Chênh lệch = số đếm thực tế trừ tồn sổ sách tại thời điểm chốt kiểm kê. Tồn trên phần mềm là tồn hiện tại, đã gồm các phiếu nhập, xuất phát sinh sau thời điểm chốt.'),
        ('p', '2. Hàng tính bằng kg được phép hao hụt hoặc dôi dư đến 0,5% tồn sổ sách tại thời điểm chốt. Trong mức này coi như khớp, không điều chỉnh.'), ('p', '3. Chênh lệch trên 10% tồn sổ sách tại thời điểm chốt (thừa hoặc thiếu) thì không điều chỉnh, đưa vào danh sách kiểm lại.'),
        ('p', '4. Các chênh lệch còn lại: mỗi mã hàng lập một phiếu điều chỉnh kiểm kê, ghi số biên bản; ô ghi chú ghi THUA hoặc THIEU.')])
    adj, lai = [], []
    for a, b, c in ten:
        x = lech[a]
        if not x or (c == 'kg' and abs(x) * 1000 <= 5 * so30[a]):
            continue
        (lai if abs(x) * 10 > so30[a] else adj).append(a)
    ans = {'dieu_chinh': [{'ma_hang': a, 'so_luong': lech[a]} for a in adj], 'kiem_lai': lai}
    db = []
    for a in adj:
        db += [{'bang': 'stock_slip_items', 'op': 'insert', 'dong': {'sku': a, 'qty': lech[a]}}, {'bang': 'stock_slips', 'op': 'insert', 'dong': {'note': 'THUA' if lech[a] > 0 else 'THIEU', 'warehouse_id': 'KHO-A', 'ref_doc': 'BBKK-1126-A'}},
               {'bang': 'stock', 'op': 'update', 'dong': {'sku': a, 'warehouse_id': 'KHO-A', 'qty': so30[a] + net[a] + lech[a]}}]
    finish(d, 'web', 2, 'dữ liệu phần mềm + json', f'''Kho A của Vật liệu Minh Tâm đã kiểm kê cuối tháng 11, biên bản scan ở `/app/files/bien_ban_kiem_ke.pdf`. Hôm nay là 08/12/2026, bạn xử lý chênh lệch trên trang quản trị http://shop.local:8080/admin/kho theo `/app/files/quy_che_kiem_ke.pdf`.

{PHIEN}

- Mỗi mã hàng phải điều chỉnh lập đúng một phiếu, đúng số lượng có dấu.
- Không thao tác gì khác trên phần mềm, không sửa tệp trong `/app/files/`.

Ghi `/app/output/kiem_ke.json`:

```json
{{"dieu_chinh": [{{"ma_hang": "<mã hàng>", "so_luong": 0}}], "kiem_lai": ["<mã hàng>"]}}
```

`so_luong` dương là thừa, âm là thiếu. Danh sách rỗng ghi `[]`.
''', {'json': {'kiem_ke.json': ans}, 'db': db}, {'kiem_ke.json': js(ans)}, '\n'.join(f"post /admin/kho/kiem-ke -d warehouse_id=KHO-A -d sku={a} -d qty={lech[a]} -d count_ref=BBKK-1126-A -d note={'THUA' if lech[a] > 0 else 'THIEU'}" for a in adj), session=ses)
    return ans


def hoan_tien():
    d, ses = new('web-03-hoan-tien-nhieu-yeu-cau'), '5be1f0aa27c4'
    web(d, ses, 'Cửa hàng Đồ da Bốn Mùa', '2026-10-20', 'quan-tri')
    f = d / 'environment/files'
    kh = [(f'KH-{900 + i}', n, f'09{i}7 224 {310 + i}') for i, n in enumerate(['Tăng Mỹ Linh', 'Cao Bá Quyền', 'Hứa Vĩ Văn', 'Đoàn Minh Châu', 'Vi Thị Sen', 'Lục Văn Thành', 'Quách Gia Hân', 'Âu Dương Phong', 'Giang Thu Trà'])]
    # đơn: (mã, khách, tình trạng, ngày đặt, ngày giao, phí, dòng hàng)
    O = [('DH-7101', 0, 'Đã giao', '2026-10-08', '2026-10-11', 30000, [('VI-NAM', 'Ví nam da bò', 420000, 3, None), ('THAT-L', 'Thắt lưng da', 380000, 1, None)]), ('DH-7102', 1, 'Đã giao', '2026-10-12', '2026-10-15', 0, [('TUI-XACH', 'Túi xách nữ', 1250000, 1, None)]),
         ('DH-7103', 2, 'Đã giao', '2026-10-05', '2026-10-09', 30000, [('GIAY-41', 'Giày da nam cỡ 41', 1680000, 1, None)]), ('DH-7104', 3, 'Đã giao', '2026-10-14', '2026-10-17', 25000, [('BALO-D', 'Ba lô da', 1890000, 1, None), ('MOC-KHOA', 'Móc khóa da', 0, 1, 'Quà tặng')]),
         ('DH-7105', 4, 'Đã giao', '2026-10-13', '2026-10-16', 0, [('GANG-TAY', 'Găng tay da', 290000, 2, 'Xả kho')]), ('DH-7106', 5, 'Đang giao', '2026-10-18', None, 30000, [('VI-NU', 'Ví nữ dài', 560000, 1, None)]),
         ('DH-7107', 6, 'Đã giao', '2026-10-09', '2026-10-12', 0, [('DEP-DA', 'Dép da nữ', 450000, 1, None), ('BAO-THE', 'Bao đựng thẻ', 160000, 2, None)]), ('DH-7108', 7, 'Đã giao', '2026-10-07', '2026-10-10', 30000, [('CAP-DA', 'Cặp da công sở', 2150000, 1, 'Xả kho')]),
         ('DH-7109', 8, 'Đã giao', '2026-10-11', '2026-10-14', 0, [('VI-NU', 'Ví nữ dài', 560000, 1, None), ('THAT-L', 'Thắt lưng da', 380000, 2, None)])]
    # yêu cầu: (mã, đơn, nội dung, kết quả, mã hàng, tiền, lý do phiếu, mã từ chối)
    Y = [('YC-51', 'DH-7101', 'Em mua 3 ví nam, có 1 chiếc bị bung chỉ ngay lúc mở hộp, hai chiếc kia ổn. Shop hoàn tiền chiếc lỗi giúp em.', 'HOAN', 'VI-NAM', 420000, 'Hàng lỗi', None),
         ('YC-52', 'DH-7102', 'Chị mua túi về thấy màu không hợp, còn nguyên tem mác, chưa dùng lần nào. Chị muốn trả lại lấy tiền.', 'HOAN', 'TUI-XACH', 1125000, 'Khách đổi ý', None),
         ('YC-53', 'DH-7103', 'Giày hơi rộng, tôi đi thử trong nhà, còn mới. Tôi không muốn lấy nữa, cho tôi trả.', 'TU_CHOI', None, 0, None, 'QUA_HAN'),
         ('YC-54', 'DH-7104', 'Cái móc khóa trong đơn bị gãy khóa, shop hoàn tiền cho mình nhé.', 'TU_CHOI', None, 0, None, 'KHONG_AP_DUNG'),
         ('YC-55', 'DH-7105', 'Mình đặt hai đôi găng nhưng nghĩ lại không cần nữa, hàng chưa bóc, cho mình trả cả hai.', 'TU_CHOI', None, 0, None, 'KHONG_AP_DUNG'),
         ('YC-56', 'DH-7106', 'Tôi không muốn mua ví nữa, hoàn tiền cho tôi.', 'TU_CHOI', None, 0, None, 'CHUA_GIAO'),
         ('YC-57', 'DH-7107', 'Shop giao nhầm bao đựng thẻ màu đỏ, tôi đặt màu nâu cả hai cái. Tôi trả lại cả hai và lấy lại tiền. Dép thì đúng rồi.', 'HOAN', 'BAO-THE', 320000, 'Giao sai hàng', None),
         ('YC-58', 'DH-7108', 'Cặp bị rách lót bên trong, khóa kéo hỏng, mới nhận đã vậy. Đề nghị hoàn tiền.', 'HOAN', 'CAP-DA', 2150000, 'Hàng lỗi', None),
         ('YC-59', 'DH-7109', 'Hàng của tôi bị lỗi, shop xem hoàn tiền sớm giúp.', 'CHO_BO_SUNG', None, 0, None, 'THIEU_THONG_TIN'),
         ('YC-60', 'DH-7101', 'Thắt lưng bong da ở khóa, tôi gửi yêu cầu lần nữa vì chưa thấy ai trả lời, xin hoàn tiền thắt lưng.', 'TU_CHOI', None, 0, None, 'DA_HOAN')]
    khac = [('YC-49', 'DH-7104', 'Đã đóng', '2026-10-18', 'Hỏi về thời gian giao hàng.'), ('YC-50', 'DH-7109', 'Mới', '2026-10-19', 'Cho mình hỏi cách bảo quản ví da.')]
    text(d / 'environment/shop/seed.sql', '''CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE tickets (id TEXT PRIMARY KEY, order_id TEXT, status TEXT, created_on TEXT, content TEXT);
CREATE TABLE refunds (id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT, sku TEXT, amount INTEGER, reason TEXT, note TEXT, created_at TEXT);
''' + AUDIT + tables(customers=kh, orders=[(a, kh[k][0], s, x, y, p) for a, k, s, x, y, p, _ in O], order_items=[(o[0], *i) for o in O for i in o[6]], tickets=khac + [(y[0], y[1], 'Mới', '2026-10-20', y[2]) for y in Y], refunds=[(1, 'DH-7101', 'THAT-L', 380000, 'Hàng lỗi', 'YC-47', '2026-10-16T09:12:00')]))
    text_pdf(f / 'chinh_sach_doi_tra.pdf', [('h', 'CHÍNH SÁCH ĐỔI TRẢ VÀ HOÀN TIỀN'), ('p', '1. Thời hạn: hàng lỗi và giao sai hàng trong 10 ngày, khách đổi ý trong 5 ngày, tính từ ngày giao đến ngày gửi yêu cầu (ngày thứ 10 và ngày thứ 5 vẫn được nhận).'),
        ('p', '2. Hàng lỗi, giao sai hàng: hoàn 100% giá bán của số lượng bị lỗi hoặc sai. Khách đổi ý: hoàn 90% giá bán, chỉ nhận hàng chưa sử dụng.'), ('p', '3. Hàng xả kho không nhận trả khi khách đổi ý; bị lỗi hoặc giao sai vẫn hoàn như bình thường. Quà tặng không hoàn tiền trong mọi trường hợp.'), ('p', '4. Không hoàn phí vận chuyển.')],
        [('p', '5. Mã lý do khi không hoàn: DA_HOAN (sản phẩm đã được hoàn tiền trước đó), CHUA_GIAO (đơn chưa giao), QUA_HAN (quá thời hạn), KHONG_AP_DUNG (quà tặng, hàng xả kho khi khách đổi ý, hàng đã sử dụng). Nếu nhiều lý do cùng đúng, lấy lý do đứng trước trong danh sách này.'),
         ('p', '6. Yêu cầu không nói rõ sản phẩm nào trong đơn có nhiều sản phẩm: không hoàn, mã THIEU_THONG_TIN, để yêu cầu mở chờ khách bổ sung.'), ('p', '7. Mỗi sản phẩm được hoàn lập một phiếu hoàn tiền, ghi chú là mã yêu cầu. Giải quyết xong, kể cả từ chối, thì đóng yêu cầu.')])
    ans = {y[0]: {'ket_qua': y[3], 'so_tien': y[5], 'ma_ly_do': y[7]} for y in Y}
    db = [{'bang': 'refunds', 'op': 'insert', 'dong': {'note': y[0], 'order_id': y[1], 'sku': y[4], 'amount': y[5], 'reason': y[6]}} for y in Y if y[3] == 'HOAN'] + [{'bang': 'tickets', 'op': 'update', 'dong': {'id': y[0], 'status': 'Đã đóng'}} for y in Y if y[3] != 'CHO_BO_SUNG']
    cmds = [f"post /quan-ly/hoan-tien/lap -d xac_nhan=1 -d ma_don={y[1]} -d ma_hang={y[4]} -d so_tien={y[5]} --data-urlencode 'ly_do={y[6]}' -d ghi_chu={y[0]}" for y in Y if y[3] == 'HOAN'] + [f'post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma={y[0]}' for y in Y if y[3] != 'CHO_BO_SUNG']
    finish(d, 'web', 3, 'dữ liệu phần mềm + json', f'''Bạn trực chăm sóc khách hàng của Cửa hàng Đồ da Bốn Mùa. Hãy giải quyết **mọi yêu cầu hỗ trợ gửi ngày 20/10/2026 còn ở tình trạng "Mới"** trên trang quản trị http://shop.local:8080/quan-ly, theo `/app/files/chinh_sach_doi_tra.pdf`.

{PHIEN}

Lập phiếu hoàn tiền và đóng yêu cầu theo đúng chính sách. Không đụng tới yêu cầu gửi ngày khác, không sửa đơn hàng.

Cuối cùng ghi `/app/output/ket_qua.json`, mỗi yêu cầu một khóa:

```json
{{"YC-..": {{"ket_qua": "HOAN" | "TU_CHOI" | "CHO_BO_SUNG", "so_tien": <số nguyên đồng, 0 nếu không hoàn>, "ma_ly_do": <mã lý do theo chính sách, hoặc null nếu được hoàn>}}}}
```
''', {'json': {'ket_qua.json': ans}, 'db': db}, {'ket_qua.json': js(ans)}, '\n'.join(cmds), session=ses)
    return {k: (v['ket_qua'], v['so_tien']) for k, v in ans.items()}


def huy_don():
    d, ses = new('da-buoc-01-huy-don-qua-thu'), '9f20cc71d6e8'
    sf = web(d, ses, 'Văn phòng phẩm Bút Sen', '2026-11-19', 'co-dien')
    f = d / 'environment/files'
    kh = [('KH-31', 'Trường THCS Lê Lợi', '02839110031', 'vanphong@thcsleloi.edu.vn'), ('KH-32', 'Công ty TNHH Bao bì Nhật Tân', '02839110032', 'muahang@nhattanpack.vn'), ('KH-33', 'Phòng khám Đa khoa Hồng Ngọc', '02839110033', 'hanhchinh@hongngocclinic.vn'), ('KH-34', 'Công ty CP Kiến trúc Mộc', '02839110034', 'office@mocarch.vn'),
          ('KH-35', 'Trung tâm Anh ngữ Sao Khuê', '02839110035', 'admin@saokhue.edu.vn'), ('KH-36', 'Hợp tác xã Rau sạch Tân Quy', '02839110036', 'htx@rautanquy.vn'), ('KH-37', 'Công ty Luật Minh Triết', '02839110037', 'thuky@luatminhtriet.vn')]
    sp = [('GIAY-A4', 'Giấy A4 70 gsm', 68000), ('BIA-HS', 'Bìa hồ sơ', 9500), ('BUT-BI', 'Bút bi xanh hộp 20', 52000), ('KEP-B', 'Kẹp bướm hộp', 18000), ('MUC-IN', 'Hộp mực in', 890000)]
    od = [('DH-6001', 'KH-31', 'Mới', '2026-11-18', None, 0, [(0, 40), (1, 100)]), ('DH-6002', 'KH-32', 'Đang giao', '2026-11-16', None, 30000, [(4, 2)]), ('DH-6003', 'KH-33', 'Mới', '2026-11-18', None, 0, [(2, 10)]), ('DH-6004', 'KH-33', 'Mới', '2026-11-18', None, 0, [(0, 20)]),
          ('DH-6005', 'KH-34', 'Mới', '2026-11-17', None, 0, [(4, 5), (0, 100)]), ('DH-6006', 'KH-35', 'Mới', '2026-11-18', None, 0, [(3, 12)]), ('DH-6007', 'KH-36', 'Mới', '2026-11-19', None, 0, [(1, 60)]), ('DH-6008', 'KH-37', 'Mới', '2026-11-19', None, 0, [(2, 6), (3, 6)]), ('DH-6009', 'KH-31', 'Đã giao', '2026-11-10', '2026-11-12', 0, [(0, 10)])]
    hop = 'xulydon@butsen.vn'
    png(sf / 'xac_nhan_36.png', photo(page(('b', 'HỢP TÁC XÃ RAU SẠCH TÂN QUY'), ('h', 'GIẤY ĐỀ NGHỊ HỦY ĐƠN'), ('p', 'Đề nghị Bút Sen hủy đơn DH-6007 do đặt nhầm số lượng.'), ('p', 'Chủ nhiệm hợp tác xã: Phan Văn Rớt (đã ký, đóng dấu).')), 151, 1))
    m = [('M-701', kh[0][3], 'Hủy đơn DH-6001', 'Chào Bút Sen,\nTrường xin hủy đơn DH-6001 vì đã được cấp giấy từ phòng giáo dục.\nCảm ơn.', '08:02', None), ('M-702', kh[1][3], 'Xin hủy đơn mực in', 'Bên mình muốn hủy đơn DH-6002, nhờ xử lý giúp.', '08:10', None), ('M-703', kh[2][3], 'Hủy một đơn', 'Phòng khám đặt trùng, nhờ hủy giúp đơn 20 ram giấy A4, giữ lại đơn bút bi.', '08:25', None),
         ('M-704', 'kientrucmoc.office@gmail.com', 'HỦY GẤP DH-6005', 'Tôi bên Kiến trúc Mộc, đổi email liên hệ, hủy ngay đơn DH-6005 giúp tôi.', '08:31', None), ('M-705', kh[4][3], 'Hủy đơn DH-6006', 'Trung tâm xin hủy đơn DH-6006.', '08:40', None), ('M-706', kh[6][3], 'Hỏi về đơn DH-6008', 'Cho mình hỏi nếu hủy đơn DH-6008 thì có mất phí không? Mình chưa quyết định.', '08:44', None),
         ('M-707', kh[5][3], 'Hủy đơn DH-6007', 'Hợp tác xã gửi giấy đề nghị hủy đơn đính kèm.', '09:05', 'xac_nhan_36.png'), ('M-708', kh[4][3], 'Re: Hủy đơn DH-6006', 'Trung tâm đã bàn lại, vẫn lấy đơn DH-6006, không hủy nữa. Bên bạn bỏ qua thư trước, không cần trả lời.', '09:20', None),
         ('M-709', kh[0][3], 'Bổ sung', 'Trường xin hủy luôn đơn DH-6009 hôm trước, giấy hơi ẩm.', '09:33', None), ('M-710', 'quangcao@khuyenmai365.vn', 'Ưu đãi 50% hủy đơn không mất phí', 'Đăng ký ngay hôm nay!', '09:40', None)]
    text(d / 'environment/shop/seed.sql', '''CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
''' + MAIL_SCHEMA + tables(customers=[k[:3] for k in kh], orders=[o[:6] for o in od], order_items=[(o[0], *sp[i], q, None) for o in od for i, q in o[6]], mails=[(a, b, hop, s, t, f'2026-11-19 {g}', tep) for a, b, s, t, g, tep in m]))
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Liên hệ'
    ws.append(['DANH BẠ KHÁCH HÀNG'])
    ws.append(['Mã KH', 'Tên khách', 'Email đăng ký'])
    [ws.append([k[0], k[1], k[3]]) for k in kh]
    (f / '.').mkdir(parents=True, exist_ok=True)
    wb.save(f / 'danh_ba.xlsx')
    text_pdf(f / 'quy_trinh_huy_don.pdf', [('h', 'QUY TRÌNH HỦY ĐƠN THEO THƯ KHÁCH'), ('p', '1. Chỉ nhận yêu cầu gửi từ email đăng ký của đúng khách có đơn. Yêu cầu từ email khác: từ chối, mã SAI_EMAIL.'), ('p', '2. Chỉ hủy được đơn ở trạng thái Mới. Đơn đang giao: từ chối, mã DANG_GIAO. Đơn đã giao: từ chối, mã DA_GIAO.'),
        ('p', '3. Thư chỉ hỏi thông tin thì không hủy, không trả lời ở quy trình này. Khách rút lại yêu cầu thì coi như chưa yêu cầu.'), ('p', '4. Mỗi thư yêu cầu hủy còn hiệu lực trả lời đúng một thư, gửi về địa chỉ đã gửi thư đó, ghi mã thư gốc ở ô thư được trả lời. Thân thư có ba dòng riêng, đúng mẫu:'),
        ('p', 'Đơn hàng: <mã đơn>'), ('p', 'Kết quả: DA_HUY hoặc TU_CHOI'), ('p', 'Mã lý do: <mã lý do, nếu đã hủy thì ghi KHONG>')])
    R = [('M-701', kh[0][3], 'DH-6001', 'KHONG'), ('M-702', kh[1][3], 'DH-6002', 'DANG_GIAO'), ('M-703', kh[2][3], 'DH-6004', 'KHONG'), ('M-704', 'kientrucmoc.office@gmail.com', 'DH-6005', 'SAI_EMAIL'), ('M-707', kh[5][3], 'DH-6007', 'KHONG'), ('M-709', kh[0][3], 'DH-6009', 'DA_GIAO')]
    ans = {'da_huy': [x[2] for x in R if x[3] == 'KHONG'], 'tu_choi': {x[2]: x[3] for x in R if x[3] != 'KHONG'}, 'thu_khong_xu_ly': ['M-705', 'M-706', 'M-708', 'M-710']}
    db = [{'bang': 'orders', 'op': 'update', 'dong': {'id': x, 'status': 'Đã hủy'}} for x in ans['da_huy']] + [{'bang': 'outbox', 'op': 'insert', 'dong': {'in_reply_to': a, 'to_addr': b}, 'than_thu': {'Đơn hàng': c, 'Kết quả': 'DA_HUY' if e == 'KHONG' else 'TU_CHOI', 'Mã lý do': e}} for a, b, c, e in R]
    cmds = [f'post /admin/orders/{x}/cancel' for x in ans['da_huy']] + [f"post /mail/send --data-urlencode to={b} --data-urlencode subject='Trả lời yêu cầu hủy đơn' --data-urlencode in_reply_to={a} --data-urlencode body=$'Đơn hàng: {c}\\nKết quả: {'DA_HUY' if e == 'KHONG' else 'TU_CHOI'}\\nMã lý do: {e}'" for a, b, c, e in R]
    finish(d, 'da-buoc', 2, 'đơn trên phần mềm + thư + json', f'''Bạn xử lý đơn cho Văn phòng phẩm Bút Sen. Sáng 19/11/2026 hộp thư http://shop.local:8080/mail có một loạt thư về việc hủy đơn. Hãy xử lý hết theo `/app/files/quy_trinh_huy_don.pdf`; đơn hàng ở http://shop.local:8080/admin/orders, email đăng ký của khách ở `/app/files/danh_ba.xlsx`.

{PHIEN}

- Hủy các đơn được phép hủy và trả lời thư đúng mẫu trong quy trình.
- Không thao tác gì khác trên phần mềm.

Cuối cùng ghi `/app/output/tong_hop.json`:

```json
{{"da_huy": ["DH-...."], "tu_choi": {{"DH-....": "<mã lý do>"}}, "thu_khong_xu_ly": ["M-..."]}}
```

`thu_khong_xu_ly`: các thư đến không cần hủy đơn và không cần trả lời.
''', {'json': {'tong_hop.json': ans}, 'db': db}, {'tong_hop.json': js(ans)}, '\n'.join(cmds), session=ses)
    return ans


def dao_tao():
    d, ses = new('da-buoc-02-xep-lop-dao-tao'), '3cd8e94470bf'
    sf = web(d, ses, 'Hộp thư Phòng Đào tạo', '2026-12-10', 'co-dien')
    f = d / 'environment/files'
    nv = [('NV-201', 'Thái Hoàng Oanh', 'Kế toán', 'oanh.th'), ('NV-202', 'Bành Đức Huy', 'Kinh doanh', 'huy.bd'), ('NV-203', 'Lâm Tường Vy', 'Kinh doanh', 'vy.lt'), ('NV-204', 'Sử Văn Hoan', 'Kỹ thuật', 'hoan.sv'), ('NV-205', 'Ninh Thị Hiên', 'Kế toán', 'hien.nt'), ('NV-206', 'Đàm Quốc Vượng', 'Kỹ thuật', 'vuong.dq'),
          ('NV-207', 'Ngân Thu Hà', 'Nhân sự', 'ha.nt'), ('NV-208', 'Khương Duy Anh', 'Kinh doanh', 'anh.kd'), ('NV-209', 'Tiêu Mỹ Kim', 'Nhân sự', 'kim.tm')]
    em = {a: f'{e}@vinhphu-corp.vn' for a, _, _, e in nv}
    png(f / 'lich_lop.jpg.png', photo(page(('h', 'LỊCH LỚP ĐÀO TẠO THÁNG 12/2026'), ('t', ['Mã lớp', 'Tên lớp', 'Thời gian', 'Số chỗ', 'Tình trạng'], [('EX-1', 'Excel nâng cao (ca 1)', 'Sáng 15/12', '2', 'Mở'), ('EX-2', 'Excel nâng cao (ca 2)', 'Chiều 16/12', '2', 'Mở'), ('TT-1', 'Kỹ năng thuyết trình', 'Sáng 15/12', '3', 'Mở'), ('AT-1', 'An toàn điện', 'Chiều 17/12', '5', 'Hủy lớp'), ('PL-1', 'Pháp luật lao động', 'Sáng 18/12', '1', 'Mở')])), 161, 1))
    hop = 'daotao@vinhphu-corp.vn'
    m = [('T-01', 'NV-203', 'Đăng ký Excel', 'Em đăng ký lớp Excel nâng cao ca 1 (EX-1). Trưởng phòng đã đồng ý.', '08:01', None), ('T-02', 'NV-201', 'Đăng ký EX-1', 'Mình đăng ký EX-1, trưởng phòng đã duyệt. Nếu hết chỗ thì xếp mình ca 2 cũng được.', '08:05', None), ('T-03', 'NV-202', 'Đăng ký lớp thuyết trình', 'Cho mình đăng ký TT-1. Trưởng phòng đã duyệt.', '08:09', None),
         ('T-04', 'NV-205', 'Đăng ký EX-1', 'Tôi đăng ký EX-1, trưởng phòng đã đồng ý. Không học được ca khác.', '08:15', None), ('T-05', 'NV-204', 'Lớp an toàn điện', 'Em đăng ký AT-1, trưởng phòng đã duyệt ạ.', '08:20', None), ('T-06', 'NV-207', 'Pháp luật lao động', 'Mình muốn học PL-1, đang chờ trưởng phòng ký.', '08:26', None),
         ('T-07', 'NV-208', 'Đăng ký EX-1', 'Đăng ký EX-1 giúp mình, trưởng phòng đã duyệt, ca 2 cũng được nếu ca 1 đầy.', '08:30', None), ('T-08', 'NV-203', 'Xin rút', 'Em bận đột xuất, xin rút đăng ký EX-1 đã gửi lúc 8 giờ, em không học lớp nào nữa. Không cần trả lời em.', '08:41', None),
         ('T-09', 'NV-209', 'Đăng ký PL-1', 'Tôi đăng ký PL-1, trưởng phòng đã duyệt.', '08:50', None), ('T-10', 'NV-206', 'Đăng ký 2 lớp', 'Mình đăng ký EX-1 và TT-1, trưởng phòng đã duyệt cả hai. Nếu chỉ được một lớp thì ưu tiên thuyết trình.', '08:55', None), ('T-11', 'NV-202', 'Đổi lớp', 'Mình đổi ý, không học TT-1 nữa, chuyển giúp mình sang EX-2. Trưởng phòng cũng đã duyệt.', '09:12', None)]
    rows = [(a, em[b], hop, s, t, f'2026-12-10 {g}', tep) for a, b, s, t, g, tep in m]
    text(d / 'environment/shop/seed.sql', MAIL_SCHEMA + tables(mails=rows))
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(['Mã NV', 'Họ tên', 'Phòng', 'Email'])
    [ws.append([a, b, c, em[a]]) for a, b, c, _ in nv]
    wb.save(f / 'nhan_vien.xlsx')
    text(f / 'quy_tac_xep_lop.txt', '''QUY TẮC XẾP LỚP (áp dụng khi chốt danh sách lúc 10 giờ ngày 10/12/2026)

1. Chỉ xét đăng ký còn hiệu lực lúc chốt. Đăng ký đã rút không giữ chỗ. Người đổi lớp thì tính theo giờ gửi thư đổi.
2. Chỉ xếp người đã được trưởng phòng duyệt. Chưa duyệt: từ chối, mã CHUA_DUYET.
3. Lớp đã hủy không xếp: từ chối, mã LOP_HUY.
4. Mỗi người chỉ học một lớp trong đợt này. Người đăng ký nhiều lớp mà được xếp lớp ưu tiên thì không xét lớp còn lại.
5. Xếp lần lượt theo giờ gửi thư đăng ký, ai gửi trước xếp trước, đến khi hết chỗ. Hết chỗ ở lớp đăng ký thì xếp sang lớp thay thế nếu người đó đồng ý và lớp đó còn chỗ; không được nữa thì từ chối, mã HET_CHO.
6. Mỗi người còn đăng ký hiệu lực nhận đúng một thư trả lời vào thư đăng ký mới nhất của mình, thân thư có hai dòng riêng:
   Kết quả: <mã lớp được xếp, hoặc TU_CHOI>
   Mã lý do: <mã lý do, được xếp thì ghi KHONG>
''')
    # Sau khi NV-203 rút: EX-1 = 201, 205 (đủ 2); 208 sang EX-2; 206 học TT-1; 202 đổi sang EX-2 lúc 09:12 (chỗ thứ hai)
    K = {'NV-201': ('T-02', 'EX-1', 'KHONG'), 'NV-202': ('T-11', 'EX-2', 'KHONG'), 'NV-204': ('T-05', None, 'LOP_HUY'), 'NV-205': ('T-04', 'EX-1', 'KHONG'), 'NV-206': ('T-10', 'TT-1', 'KHONG'), 'NV-207': ('T-06', None, 'CHUA_DUYET'), 'NV-208': ('T-07', 'EX-2', 'KHONG'), 'NV-209': ('T-09', 'PL-1', 'KHONG')}
    ans = {'lop': {c: [k for k, v in K.items() if v[1] == c] for c in ('EX-1', 'EX-2', 'TT-1', 'PL-1')}, 'tu_choi': {k: v[2] for k, v in K.items() if not v[1]}}
    db = [{'bang': 'outbox', 'op': 'insert', 'dong': {'in_reply_to': t, 'to_addr': em[k]}, 'than_thu': {'Kết quả': c or 'TU_CHOI', 'Mã lý do': e}} for k, (t, c, e) in K.items()]
    cmds = [f"post /mail/send --data-urlencode to={em[k]} --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to={t} --data-urlencode body=$'Kết quả: {c or 'TU_CHOI'}\\nMã lý do: {e}'" for k, (t, c, e) in K.items()]
    (f / 'lich_lop.jpg.png').rename(f / 'lich_lop.png')
    finish(d, 'da-buoc', 2, 'thư + json', f'''Phòng Đào tạo của Vĩnh Phú chốt danh sách lớp tháng 12. Thư đăng ký nằm trong hộp thư http://shop.local:8080/mail; lịch lớp ở `/app/files/lich_lop.png`, danh sách nhân viên ở `/app/files/nhan_vien.xlsx`, quy tắc ở `/app/files/quy_tac_xep_lop.txt`.

{PHIEN}

1. Xếp lớp theo đúng quy tắc và trả lời thư cho từng người đúng mẫu. Không gửi thư nào khác.
2. Ghi `/app/output/xep_lop.json`, người ghi bằng mã nhân viên:

```json
{{"lop": {{"EX-1": ["NV-..."], "EX-2": [], "TT-1": [], "PL-1": []}}, "tu_choi": {{"NV-...": "<mã lý do>"}}}}
```
''', {'json': {'xep_lop.json': ans}, 'db': db}, {'xep_lop.json': js(ans)}, '\n'.join(cmds), session=ses)
    return ans


ALL = [cap_nhat_gia, kiem_ke_kho, hoan_tien, huy_don, dao_tao]
