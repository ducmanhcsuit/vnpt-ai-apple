"""Task nhóm gui: chỉ thao tác được qua màn hình desktop ảo."""
import random

from PIL import ImageDraw

from khung import AUDIT, GUI_HELP, desktop, finish, js, new, page, photo, png, tables, text, text_pdf, vnd
from nhom_giay import write

HO = ['Lã Thu Phương', 'Đinh Công Trứ', 'Mã Gia Bình', 'Nghiêm Xuân Bắc', 'Từ Thị Nhài', 'Cù Huy Hoàng', 'Viên Ngọc Lam', 'Phùng Đắc Tài', 'Chử Thị Mai', 'Giáp Văn Tuyên']


def phieu_chi():
    d, r = new('gui-01-duyet-phieu-chi'), random.Random(171)
    files, tok = desktop(d, 'Phiếu chi Công ty May Phú Cường', '2026-12-15', 'quan-tri', '/quan-ly/phieu-chi')
    P = [('PC-3051', 'Phòng Vật tư', HO[0], 7480000, 'Mua chỉ may và cúc áo', 'CT_3051.png', 'Chờ duyệt', None), ('PC-3052', 'Phòng Bảo vệ', HO[1], 3200000, 'Sửa cổng số 2', 'CT_3052.png', 'Chờ duyệt', None), ('PC-3053', 'Phòng Vật tư', HO[2], 24600000, 'Mua vải lót', 'CT_3053.png', 'Chờ duyệt', None),
         ('PC-3054', 'Phòng Vật tư', HO[3], 5150000, 'Mua kim máy may', 'CT_3054.png', 'Chờ duyệt', None), ('PC-3055', 'Phòng Vật tư', HO[4], 9960000, 'Mua phấn may, thước dây', 'CT_3055.png', 'Chờ duyệt', None)]
    ct = {'PC-3051': (7480000, '02/12/2026', True), 'PC-3052': (3200000, '05/12/2026', True), 'PC-3053': (24600000, '08/12/2026', True), 'PC-3054': (5510000, '09/12/2026', True), 'PC-3055': (9960000, '10/12/2026', False)}
    for i, (ma, (tien, ngay, ky)) in enumerate(ct.items()):
        im = page(('h', 'BẢNG KÊ MUA HÀNG KÈM PHIẾU CHI ' + ma), ('p', f'Ngày mua: {ngay}. Người mua: {P[i][2]}'), ('t', ['Nội dung', 'Thành tiền (đồng)'], [(P[i][4], vnd(tien * 7 // 10)), ('Phí giao hàng và hàng kèm theo', vnd(tien - tien * 7 // 10)), ('TỔNG CỘNG', vnd(tien))]), ('p', 'Người đề nghị ký:' + ' ' * 60), ('p', '.' * 40), ('p', '.' * 40))
        if ky:
            ImageDraw.Draw(im)
            write(im, 230, im.height - 118, P[i][2].split(' ')[-1], r, 34)
        png(files / f'CT_{ma[-4:]}.png', photo(im, 1710 + i, 0.8, 6))
    text_pdf(files / 'quy_che_duyet_chi.pdf', [('h', 'QUY CHẾ DUYỆT PHIẾU CHI'), ('p', '1. Phiếu trên 20.000.000 đồng phải trình giám đốc: từ chối, mã VUOT_HAN_MUC.'), ('p', '2. Số tiền trên phiếu phải bằng tổng cộng trên bảng kê đính kèm. Khác nhau: từ chối, mã SAI_SO_TIEN.'),
        ('p', '3. Bảng kê phải có chữ ký người đề nghị. Để trống: từ chối, mã THIEU_CHU_KY.'), ('p', '4. Phiếu đạt mọi điều kiện trên thì duyệt.')])
    old = [(f'PC-{3030 + i}', r.choice(['Phòng Vật tư', 'Phòng Bảo vệ', 'Phòng Kế hoạch']), r.choice(HO), r.randint(8, 190) * 100000, r.choice(['Mua văn phòng phẩm', 'Tiếp khách', 'Sửa điện']), None, r.choice(['Đã duyệt', 'Đã duyệt', 'Từ chối']), None) for i in range(21)]
    text(d / 'environment/biz/seed.sql', 'CREATE TABLE payment_vouchers (id TEXT PRIMARY KEY, dept TEXT, requester TEXT, amount INTEGER, purpose TEXT, stamp_img TEXT, status TEXT, reason_code TEXT);\n' + AUDIT + tables(payment_vouchers=old + P))
    tu = {'PC-3053': 'VUOT_HAN_MUC', 'PC-3054': 'SAI_SO_TIEN', 'PC-3055': 'THIEU_CHU_KY'}
    ans = {'da_duyet': ['PC-3051'], 'tu_choi': tu, 'tong_tien_duyet': 7480000}
    db = [{'bang': 'payment_vouchers', 'op': 'update', 'dong': {'id': 'PC-3051', 'status': 'Đã duyệt'}}] + [{'bang': 'payment_vouchers', 'op': 'update', 'dong': {'id': k, 'status': 'Từ chối', 'reason_code': v}} for k, v in tu.items()]
    finish(d, 'gui', 3, 'dữ liệu phần mềm + json', f'''Bạn là kế toán trưởng Công ty May Phú Cường. Hãy xử lý **tất cả phiếu chi đang chờ duyệt của Phòng Vật tư** trên phần mềm phiếu chi đang mở sẵn trong trình duyệt Chromium trên màn hình desktop ảo (`http://gui.local:8000`, token nằm ở `/app/.gui_token`).

{GUI_HELP}
- Quy chế duyệt phiếu chi (PDF) có liên kết trên phần mềm; mỗi phiếu có ảnh bảng kê đính kèm.
- Với mỗi phiếu: duyệt, hoặc từ chối kèm đúng mã lý do theo quy chế.
- Không thao tác lên phiếu của phòng khác.

Cuối cùng ghi `/app/output/answer.json`:

```json
{{"da_duyet": ["PC-...."], "tu_choi": {{"PC-....": "MA_LY_DO"}}, "tong_tien_duyet": 0}}
```
''', {'json': {'answer.json': ans}, 'db': db}, {'answer.json': js(ans)}, "mo_ '/quan-ly/phieu-chi/xem?ma=PC-3051'; gui_ 'Duyệt chi'; gui_ 'trước khi xác nhận'\n" + '\n'.join(f"mo_ '/quan-ly/phieu-chi/xem?ma={k}'; gui_ 'Mã lý do' {v}; gui_ 'trước khi xác nhận'" for k, v in tu.items()), token=tok)
    return ans


def nghi_phep():
    d, r = new('gui-02-duyet-nghi-phep'), random.Random(172)
    files, tok = desktop(d, 'Nhân sự Bệnh viện Tâm Phúc', '2026-12-14', 'co-dien', '/admin/nghi-phep')
    nv = [(f'NV-{500 + i}', n, 'Điều dưỡng' if i < 5 else 'Kỹ thuật viên', 'Khoa Nội' if i < 5 else 'Khoa Xét nghiệm', f'20{18 + i % 6}-03-0{1 + i % 8}') for i, n in enumerate(HO[:9])]
    D = [('NP-801', 'NV-500', 'Phép năm', '2026-12-24', '2026-12-29', 4, 'Về quê', '2026-12-14', 'Chờ duyệt', None, None, None),  # còn 5
         ('NP-802', 'NV-501', 'Phép năm', '2026-12-31', '2027-01-05', 3, 'Du lịch', '2026-12-14', 'Chờ duyệt', None, None, None),  # còn 2
         ('NP-803', 'NV-502', 'Nghỉ ốm', '2026-12-10', '2026-12-11', 2, 'Sốt cao', '2026-12-14', 'Chờ duyệt', None, None, None),  # không giấy
         ('NP-804', 'NV-503', 'Phép năm', '2026-12-15', '2026-12-15', 1, 'Việc riêng', '2026-12-14', 'Chờ duyệt', None, None, None),  # báo trễ
         ('NP-805', 'NV-506', 'Phép năm', '2026-12-28', '2026-12-28', 1, 'Việc nhà', '2026-12-14', 'Chờ duyệt', None, None, None)]
    old = [(f'NP-{770 + i}', r.choice(nv)[0], 'Phép năm', f'2026-1{r.randint(0, 1)}-{r.randint(10, 27)}', '', 1, 'Việc riêng', '2026-10-01', r.choice(['Đã duyệt', 'Từ chối']), None, None, None) for i in range(18)]
    old = [(*x[:4], x[3], *x[5:]) for x in old]
    q = {'NV-500': (12, 7), 'NV-501': (12, 10), 'NV-502': (12, 3), 'NV-503': (14, 4), 'NV-504': (12, 6), 'NV-505': (12, 1), 'NV-506': (12, 2), 'NV-507': (13, 9), 'NV-508': (12, 0)}
    text_pdf(files / 'quy_che_nghi_phep.pdf', [('h', 'QUY CHẾ NGHỈ PHÉP'), ('p', '1. Phép năm phải nộp đơn trước ngày bắt đầu nghỉ ít nhất 3 ngày. Nộp muộn hơn: từ chối, mã BAO_TRE.'), ('p', '2. Số ngày phép năm xin nghỉ không được vượt quá số ngày phép năm 2026 còn lại. Vượt: từ chối, mã HET_PHEP.'),
        ('p', '3. Nghỉ ốm phải có giấy xác nhận của cơ sở y tế đính kèm đơn. Không có: từ chối, mã THIEU_GIAY.'), ('p', '4. Đơn đạt các điều kiện trên thì duyệt. Trưởng khoa chỉ xử lý đơn của khoa mình.')])
    text(d / 'environment/biz/seed.sql', '''CREATE TABLE employees (id TEXT PRIMARY KEY, name TEXT NOT NULL, title TEXT NOT NULL, dept TEXT NOT NULL, hired_on TEXT);
CREATE TABLE leave_requests (id TEXT PRIMARY KEY, employee_id TEXT NOT NULL, kind TEXT NOT NULL, date_from TEXT NOT NULL, date_to TEXT NOT NULL, days INTEGER NOT NULL, reason TEXT, submitted_on TEXT, status TEXT NOT NULL, reason_code TEXT, note TEXT, attachment TEXT);
CREATE TABLE leave_balances (employee_id TEXT, year INTEGER, kind TEXT, entitled INTEGER NOT NULL, used INTEGER NOT NULL, PRIMARY KEY (employee_id, year, kind));
CREATE TABLE holidays (day TEXT PRIMARY KEY, name TEXT NOT NULL);
''' + AUDIT + tables(employees=nv, leave_requests=old + D, leave_balances=[(k, 2026, 'Phép năm', a, b) for k, (a, b) in q.items()], holidays=[('2026-09-02', 'Quốc khánh'), ('2027-01-01', 'Tết Dương lịch')]))
    tu = {'NP-802': 'HET_PHEP', 'NP-803': 'THIEU_GIAY', 'NP-804': 'BAO_TRE'}
    ans = {'da_duyet': ['NP-801'], 'tu_choi': tu}
    db = [{'bang': 'leave_requests', 'op': 'update', 'dong': {'id': 'NP-801', 'status': 'Đã duyệt'}}, {'bang': 'leave_balances', 'op': 'update', 'dong': {'employee_id': 'NV-500', 'used': 11}}] + [{'bang': 'leave_requests', 'op': 'update', 'dong': {'id': k, 'status': 'Từ chối', 'reason_code': v}} for k, v in tu.items()]
    finish(d, 'gui', 2, 'dữ liệu phần mềm + json', f'''Bạn là trưởng **Khoa Nội** của Bệnh viện Tâm Phúc. Hãy xử lý **tất cả đơn nghỉ đang chờ duyệt của Khoa Nội** trên phần mềm nhân sự đang mở sẵn trong trình duyệt Chromium trên màn hình desktop ảo (`http://gui.local:8000`, token nằm ở `/app/.gui_token`).

{GUI_HELP}
- Quy chế nghỉ phép (PDF) có liên kết trên phần mềm. Mở từng đơn, đối chiếu quỹ phép và giấy tờ đính kèm.
- Với mỗi đơn: duyệt, hoặc từ chối kèm đúng mã lý do theo quy chế.
- Không thao tác lên đơn của khoa khác.

Cuối cùng ghi `/app/output/answer.json`:

```json
{{"da_duyet": ["NP-..."], "tu_choi": {{"NP-...": "MA_LY_DO"}}}}
```

Hôm nay là ngày 14/12/2026.
''', {'json': {'answer.json': ans}, 'db': db}, {'answer.json': js(ans)}, "mo_ /admin/nghi-phep/NP-801; gui_ 'Ghi chú'\n" + '\n'.join(f"mo_ /admin/nghi-phep/{k}; gui_ 'Mã lý do' {v}" for k, v in tu.items()), token=tok)
    return ans


def cong_no():
    d, r = new('gui-03-duyet-ban-chiu'), random.Random(173)
    files, tok = desktop(d, 'Bán hàng Vật tư Nông nghiệp Đồng Xanh', '2026-12-09', 'quan-tri', '/quan-ly/duyet-cong-no')
    kh = [('KH-51', 'Đại lý Ba Tơ', '0911 230 051', 'Vàng', 300000000, 212000000, '2026-12-09', '0301230051', None, None), ('KH-52', 'Hợp tác xã Tân Lập', '0911 230 052', 'Bạc', 150000000, 96000000, '2026-12-09', '0301230052', None, None), ('KH-53', 'Cửa hàng Út Nhỏ', '0911 230 053', 'Đồng', 80000000, 31500000, '2026-12-09', '0301230053', None, None)]
    kh += [(f'KH-{60 + i}', f'Đại lý {n}', f'0911 230 0{60 + i}', 'Đồng', 50000000, 0, '2026-12-09', f'03012300{60 + i}', None, None) for i, n in enumerate(HO[:6])]
    sp = [('PHAN-NPK', 'Phân NPK bao 50 kg', 780000), ('PHAN-URE', 'Phân urê bao 50 kg', 610000), ('GIONG-LUA', 'Lúa giống bao 40 kg', 940000)]
    A = [('DH-9101', 'KH-51', 0, 100, '07:10'), ('DH-9102', 'KH-51', 1, 30, '07:25'), ('DH-9103', 'KH-52', 2, 60, '07:40'), ('DH-9104', 'KH-53', 1, 20, '08:05')]
    od = [(a, k, 'Chờ duyệt công nợ', '2026-12-09', None, 0, 'Bán chịu 30 ngày', f'2026-12-09T{t}:00', None, None, None, None) for a, k, _, _, t in A]
    it = [(a, *sp[i], q, None) for a, _, i, q, _ in A]
    for i in range(16):
        k = r.choice(kh[3:])[0]
        od.append((f'DH-{9070 + i}', k, r.choice(['Đã giao', 'Đã hủy']), f'2026-11-{10 + i}', None, 0, 'Trả trước', f'2026-11-{10 + i}T09:00:00', None, None, None, None))
        it.append((f'DH-{9070 + i}', *sp[i % 3], r.randint(1, 12), None))
    hd = [('HD-401', 'KH-51', None, 120000000, '2026-11-14', '2026-12-14', 'Chưa thanh toán'), ('HD-402', 'KH-51', None, 92000000, '2026-11-25', '2026-12-25', 'Chưa thanh toán'), ('HD-403', 'KH-52', None, 126000000, '2026-11-20', '2026-12-20', 'Thanh toán một phần'), ('HD-404', 'KH-53', None, 31500000, '2026-11-05', '2026-12-05', 'Chưa thanh toán')]
    pt = [('PT-701', 'KH-52', 30000000, '2026-12-03', 'Chuyển khoản', 'UNC-7701', 'Đã ghi nhận', None), ('PT-702', 'KH-51', 6000000, '2026-12-09', 'Tiền mặt', 'TM-22', 'Đã ghi nhận', 'Thu trong ngày, sau giờ chốt')]
    pa = [('PT-701', 'HD-403', 30000000, '2026-12-03'), ('PT-702', 'HD-401', 6000000, '2026-12-09')]
    # KH-51: 212 - 6 = 206 triệu; DH-9101 78,0 -> 284,0 duyệt; DH-9102 18,3 -> 302,3 vượt. KH-52: 96 + 56,4 = 152,4 vượt. KH-53: HD-404 quá hạn
    text_pdf(files / 'quy_che_ban_chiu.pdf', [('h', 'QUY CHẾ DUYỆT ĐƠN BÁN CHỊU'), ('p', '1. Xét các đơn chờ duyệt theo giờ đặt, đơn đặt trước xét trước.'), ('p', '2. Khách có hóa đơn chưa trả hết mà hạn thanh toán đã qua (trước ngày hôm nay): từ chối, mã NO_QUA_HAN.'),
        ('p', '3. Dư nợ hiện tại = dư nợ chốt đầu ngày trừ các khoản thu ghi nhận trong ngày hôm nay, cộng giá trị các đơn bán chịu của khách đã duyệt trong ngày hôm nay.'), ('p', '4. Dư nợ hiện tại cộng giá trị đơn đang xét không vượt hạn mức công nợ thì duyệt; vượt thì từ chối, mã VUOT_HAN_MUC.')])
    text(d / 'environment/biz/seed.sql', '''CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT, tier TEXT, credit_limit INTEGER, outstanding INTEGER, outstanding_on TEXT, tax_code TEXT, guarantee_limit INTEGER, guarantee_until TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL DEFAULT 0, payment_terms TEXT, ordered_at TEXT, customer_note TEXT, attachment TEXT, reason_code TEXT, credit_note TEXT);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE invoices (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, order_id TEXT, amount INTEGER NOT NULL, issued_on TEXT NOT NULL, due_on TEXT NOT NULL, status TEXT NOT NULL);
CREATE TABLE payments (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, amount INTEGER NOT NULL, received_on TEXT NOT NULL, method TEXT, ref TEXT, status TEXT NOT NULL, note TEXT);
CREATE TABLE payment_allocations (payment_id TEXT NOT NULL, invoice_id TEXT NOT NULL, amount INTEGER NOT NULL, allocated_on TEXT, PRIMARY KEY (payment_id, invoice_id));
''' + AUDIT + tables(customers=kh, orders=od, order_items=it, invoices=hd, payments=pt, payment_allocations=pa))
    tu = {'DH-9102': 'VUOT_HAN_MUC', 'DH-9103': 'VUOT_HAN_MUC', 'DH-9104': 'NO_QUA_HAN'}
    ans = {'da_duyet': ['DH-9101'], 'tu_choi': tu}
    db = [{'bang': 'orders', 'op': 'update', 'dong': {'id': 'DH-9101', 'status': 'Đã duyệt'}}] + [{'bang': 'orders', 'op': 'update', 'dong': {'id': k, 'status': 'Từ chối', 'reason_code': v}} for k, v in tu.items()]
    finish(d, 'gui', 3, 'dữ liệu phần mềm + json', f'''Bạn kiểm soát công nợ của Công ty Vật tư Nông nghiệp Đồng Xanh. Hãy xét **tất cả đơn đang ở tình trạng "Chờ duyệt công nợ"** trên phần mềm bán hàng đang mở sẵn trong trình duyệt Chromium trên màn hình desktop ảo (`http://gui.local:8000`, token nằm ở `/app/.gui_token`).

{GUI_HELP}
- Quy chế duyệt đơn bán chịu (PDF) có liên kết trên phần mềm. Đối chiếu hạn mức, dư nợ, hóa đơn và khoản thu của từng khách.
- Với mỗi đơn: duyệt, hoặc từ chối kèm đúng mã lý do theo quy chế.
- Không thao tác lên đơn khác, không hủy đơn, không sửa thông tin khách hàng.

Cuối cùng ghi `/app/output/answer.json`:

```json
{{"da_duyet": ["DH-...."], "tu_choi": {{"DH-....": "MA_LY_DO"}}}}
```

Hôm nay là ngày 09/12/2026.
''', {'json': {'answer.json': ans}, 'db': db}, {'answer.json': js(ans)}, "mo_ '/quan-ly/duyet-cong-no/xem?ma=DH-9101'; gui_ 'Ghi chú duyệt'; gui_ 'trước khi xác nhận'\n" + '\n'.join(f"mo_ '/quan-ly/duyet-cong-no/xem?ma={k}'; gui_ 'Mã lý do' {v}; gui_ 'trước khi xác nhận'" for k, v in tu.items()), token=tok)
    return ans


ALL = [phieu_chi, nghi_phep, cong_no]
