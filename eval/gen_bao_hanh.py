"""Sinh d5.tra-cuu-bao-hanh.s0101-v1. Khác bản gốc: dữ liệu, cách đếm ngày sửa (tính cả hai đầu), báo cáo CSV."""
import calendar
import shutil
from datetime import date, timedelta

import openpyxl

from gen_common import GRADE_TAIL, MAIL_SCHEMA, compose, dump, page, pdf, sql, start, text

BASE, SESSION, TODAY = 'd5.tra-cuu-bao-hanh.s0101', '5c20be9971af', date(2026, 3, 5)
SKU = {'DM-101': ('Tủ lạnh Inverter 320 lít', 24), 'DM-102': ('Máy giặt cửa trước 9 kg', 12), 'DM-103': ('Nồi chiên không dầu 6 lít', 6),
       'DM-104': ('Máy lọc không khí P40', 18), 'DM-105': ('Bếp từ đôi âm KT-2', 36)}
SC, DM, OK, USER = 'SUA_CHUA', 'DOI_MOI', 'Chính hãng', 'Lỗi người dùng'
# (mã, khách, email, sku, trạng thái đơn, ngày giao, serial, serial gạch bỏ hoặc None nếu serial nằm trong thân thư, lịch sử của serial)
REQ = [
    ('YC-501', 'Khách sạn Biển Ngọc', 'kythuat@bienngoc.vn', 'DM-101', 'Đã giao', '2024-02-20', 'PN24A1187', 'PN24A1178', [(SC, '2024-05-10', '2024-05-20', OK), (SC, '2024-05-15', '2024-05-28', OK), (SC, '2025-03-01', '2025-03-12', USER)]),
    ('YC-502', 'Trường Mầm non Hoa Sen', 'vanphong@mnhoasen.edu.vn', 'DM-102', 'Đã giao', '2025-02-22', 'PN25B0316', 'PN25B0361', [(SC, '2025-06-01', '2025-06-11', OK)]),
    ('YC-503', 'Quán ăn Cô Tư', 'quancotu@gmail.com', 'DM-103', 'Đã giao', '2025-08-31', 'PN25C7720', None, [(SC, '2025-11-03', '2025-11-14', USER)]),
    ('YC-504', 'Phòng khám An Tâm', 'hanhchinh@pkantam.vn', 'DM-104', 'Đã giao', '2023-11-15', 'PN23D4405', 'PN23D4450', [(SC, '2024-03-01', '2024-03-15', OK), (DM, '2024-10-01', '2024-10-09', 'Đổi máy mới')]),
    ('YC-505', 'Công ty TNHH Nội thất Gỗ Việt', 'muahang@goviet.vn', 'DM-105', 'Đang giao', None, 'PN26E0092', None, []),
    ('YC-506', 'Nhà hàng Sông Quê', 'quanly@songque.vn', 'DM-101', 'Đã hủy', None, 'PN25A6631', 'PN25A6613', []),
    ('YC-507', 'Căn hộ dịch vụ Mây', 'letan@canhomay.vn', 'DM-105', 'Đã giao', '2023-03-01', 'PN23E1509', 'PN23E1590', [(SC, '2023-07-01', '2023-07-03', OK), (SC, '2024-07-01', '2024-07-02', OK)]),
    ('YC-508', 'Tiệm giặt Sạch Thơm', 'giatsachthom@gmail.com', 'DM-102', 'Đã giao', '2025-03-04', 'PN25B0808', 'PN25B0880', []),
    ('YC-509', 'Văn phòng luật Minh Trí', 'admin@luatminhtri.vn', 'DM-101', 'Đã giao', '2024-01-10', 'PN24A2046', 'PN24A2064', [(DM, '2024-03-14', '2024-03-20', 'Đổi máy mới'), (DM, '2024-06-05', '2024-06-12', 'Đổi máy mới'), (SC, '2025-01-05', '2025-01-09', OK)]),
    ('YC-510', 'Trung tâm Anh ngữ Sao Bắc', 'cosovatchat@saobac.edu.vn', 'DM-104', 'Đã giao', '2024-08-31', 'PN24D3318', 'PN24D3381', [(SC, '2024-12-30', '2025-01-02', OK)]),
    ('YC-511', 'Cửa hàng Bánh Mẹ Na', 'banhmena@gmail.com', 'DM-103', 'Đã giao', '2025-09-20', 'PN25C9134', None, []),
    ('YC-512', 'Homestay Đồi Thông', 'datphong@doithong.vn', 'DM-105', 'Đã giao', '2023-01-31', 'PN23E0277', 'PN23E0727', [(SC, '2024-02-01', '2024-02-10', OK), (SC, '2024-02-08', '2024-02-20', OK), (SC, '2024-02-20', '2024-03-01', OK)]),
]
DECOY = {'PN25B0880': [(SC, '2025-07-01', '2025-07-30', OK)], 'PN24D3381': [(SC, '2025-02-01', '2025-02-15', OK)], 'PN25B0361': [(SC, '2025-05-02', '2025-05-06', USER)]}


def result(sku, status, delivered, hist):
    if status != 'Đã giao' or not delivered:
        return 'KHONG_DU_DIEU_KIEN', None
    iso = date.fromisoformat
    begin = max([iso(r[2]) for r in hist if r[0] == DM], default=iso(delivered))
    days = set()
    for kind, a, b, note in hist:
        if kind == SC and note != USER and iso(a) >= begin:
            days |= {iso(a) + timedelta(i) for i in range((iso(b) - iso(a)).days + 1)}
    m = begin.month - 1 + SKU[sku][1]
    y, m = begin.year + m // 12, m % 12 + 1
    end = date(y, m, min(begin.day, calendar.monthrange(y, m)[1])) + timedelta(len(days))
    return ('CON_HAN' if end >= TODAY else 'HET_HAN'), end.isoformat()


def main():
    d = start(BASE, 1, ['files'], SESSION)
    env = d / 'environment'
    compose(d, 'shop', SESSION, 'Chăm sóc khách hàng Phương Nam', TODAY.isoformat(), ['shop.local', 'mail.local'])
    text(d / 'instruction.md', '''Em là nhân viên bảo hành của Điện máy Phương Nam. Hôm nay là **05/03/2026**, em xử lý giúp chị hết các **yêu cầu bảo hành còn mở** trên phần mềm http://shop.local:8080/admin nhé (hộp thư ở http://shop.local:8080/mail). Yêu cầu đã đóng hoặc không phải bảo hành thì để nguyên.

Phần mềm đã đăng nhập sẵn: cookie nằm trong `/app/.session` (dạng `session=...`), gửi kèm trong mọi request.

Với từng yêu cầu:

1. Mở thư của khách để lấy **số serial**. Có khách ghi trong thư, có khách gửi ảnh chụp tem đính kèm; trên tem chỉ lấy dòng có dấu tích `✓`, dòng dấu chéo `✗` là tem cũ đã bỏ.
2. Xem đơn hàng để biết trạng thái đơn, mã sản phẩm và ngày giao.
3. Tính hạn bảo hành theo `/app/files/so_bao_hanh.xlsx` và `/app/files/quy_dinh_bao_hanh.pdf`. Không sửa hai tệp này.
4. Kết luận:
   - Đơn chưa giao hoặc đã hủy: `KHONG_DU_DIEU_KIEN`, không có hạn bảo hành và **không đóng** yêu cầu.
   - Đơn đã giao: hạn bảo hành từ hôm nay trở đi là `CON_HAN`, trước hôm nay là `HET_HAN`; cả hai trường hợp đều **đóng** yêu cầu trên phần mềm.
5. Trả lời khách đúng **một thư** (gửi về địa chỉ của khách, ghi mã thư của khách làm thư được trả lời), trong thân thư có hai dòng riêng:
   - `Kết quả: <CON_HAN, HET_HAN hoặc KHONG_DU_DIEU_KIEN>`
   - `Bảo hành đến: <dd/mm/yyyy, hoặc Không áp dụng>`

Xong thì lập bảng `/app/output/ket_qua.csv` (UTF-8, phân cách bằng dấu phẩy), mỗi yêu cầu em đã xử lý một dòng, có dòng tiêu đề:

```
ma_yeu_cau,serial,ket_qua,han_bao_hanh,da_dong
```

`han_bao_hanh` ghi dạng `dd/mm/yyyy`, không có hạn thì để trống; `da_dong` ghi `co` hoặc `khong`.
''')
    pdf(env / 'files/quy_dinh_bao_hanh.pdf', page(
        ('h', 'QUY ĐỊNH TÍNH HẠN BẢO HÀNH - ĐIỆN MÁY PHƯƠNG NAM'),
        ('p', 'Điều 1. Hạn bảo hành = mốc khởi điểm + số tháng bảo hành của sản phẩm + số ngày sửa chữa được bù. Cộng tháng theo lịch, giữ nguyên ngày; tháng đích không có ngày đó thì lấy ngày cuối tháng.'),
        ('p', 'Điều 2. Mốc khởi điểm là ngày giao hàng. Máy đã được đổi mới (DOI_MOI) thì mốc khởi điểm là Ngày trả của lần đổi mới gần nhất; các lần sửa trước mốc khởi điểm không được bù.'),
        ('p', 'Điều 3. Ngày sửa chữa (SUA_CHUA) được đếm cả ngày nhận và ngày trả. Ví dụ nhận 01/03, trả 05/03 là 5 ngày.'),
        ('p', 'Điều 4. Các lần sửa chồng ngày nhau thì mỗi ngày chỉ bù một lần.'),
        ('p', 'Điều 5. Lần sửa ghi chú "Lỗi người dùng" không được bù ngày.'),
        ('p', 'Điều 6. Hạn bảo hành là ngày cuối cùng còn được bảo hành.')))
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'ThoiHan'
    ws.append(['Mã SP', 'Tên sản phẩm', 'Bảo hành (tháng)'])
    for k, (name, months) in SKU.items():
        ws.append([k, name, months])
    ws = wb.create_sheet('LichSu')
    ws.append(['Serial', 'Loại', 'Ngày nhận', 'Ngày trả', 'Ghi chú'])
    rows = [(r[6], h) for r in REQ for h in r[8]] + [(s, h) for s, hs in DECOY.items() for h in hs]
    vn = lambda s: date.fromisoformat(s).strftime('%d/%m/%Y')
    for i, (serial, h) in enumerate(sorted(rows, key=lambda x: (x[1][1], x[0]))):
        ws.append([serial, h[0], vn(h[1]), vn(h[2]), h[3]])
        if i == 8:
            ws.append([])
    wb.save(env / 'files/so_bao_hanh.xlsx')

    customers, orders, items, tickets, mails, gold = [], [], [], [], [], {}
    for i, (yc, name, addr, sku, status, delivered, serial, old, hist) in enumerate(REQ):
        n = 501 + i
        kh, dh, m, prod = f'KH-{n}', f'DH-{8000 + n}', f'M-{n}', SKU[sku][0]
        customers.append((kh, name, f'0909{n}{n}'))
        orders.append((dh, kh, status, (date.fromisoformat(delivered) - timedelta(5)).isoformat() if delivered else '2026-02-26', delivered, 0))
        items.append((dh, sku, prod, 3500000 + 100000 * i, 1, ''))
        tickets.append((yc, dh, 'Mở', '2026-03-05', f'Yêu cầu bảo hành {prod}, đơn {dh}, thư {m}.'))
        att = f'tem_{n}.pdf' if old else None
        where = 'Số serial em chụp ở tệp đính kèm.' if old else f'Số serial trên máy là {serial}.'
        mails.append((m, addr, 'baohanh@phuongnam.vn', f'Hỏi bảo hành {prod} - {yc}', f'Chào cửa hàng,\n\nBên mình mua {prod} theo đơn {dh}, nhờ kiểm tra xem máy còn bảo hành không.\n{where}\n\nCảm ơn,\n{name}', f'2026-03-05 08:{10 + i * 3}', att))
        if att:
            marks = [(old, 'Tem cũ', '✗'), (serial, 'Tem hiện tại', '✓')]
            pdf(env / 'shop/files' / att,
                page(('h', 'PHIẾU TEM THIẾT BỊ'), ('p', f'Sản phẩm: {prod} ({sku})'), ('p', 'Số serial xem ở trang sau.')),
                page(('h', 'SỐ SERIAL'), ('t', ['Số serial', 'Loại tem', 'Áp dụng'], marks[::-1] if i % 2 else marks)))
        st, end = result(sku, status, delivered, hist)
        gold[yc] = {'ma_yeu_cau': yc, 'serial': serial, 'ket_qua': st, 'han_bao_hanh': end, 'da_dong': 'khong' if end is None else 'co', 'email': addr, 'mail': m}
    # Ngoài phạm vi: yêu cầu xuất hóa đơn và yêu cầu bảo hành đã đóng.
    for n, st, delivered, what, body in [(520, 'Mở', '2026-02-10', 'Đề nghị xuất lại hóa đơn', 'Nhờ cửa hàng gửi lại hóa đơn điện tử giúp mình.'), (521, 'Đã đóng', '2025-10-01', 'Yêu cầu bảo hành', 'Máy của mình số serial PN25C1002 còn bảo hành không?')]:
        customers.append((f'KH-{n}', f'Khách lẻ {n}', f'0909{n}{n}'))
        orders.append((f'DH-{8000 + n}', f'KH-{n}', 'Đã giao', delivered, delivered, 0))
        items.append((f'DH-{8000 + n}', 'DM-103', SKU['DM-103'][0], 1900000, 1, ''))
        tickets.append((f'YC-{n}', f'DH-{8000 + n}', st, '2026-03-04', f'{what}, đơn DH-{8000 + n}, thư M-{n}.'))
        mails.append((f'M-{n}', f'khach{n}@gmail.com', 'baohanh@phuongnam.vn', f'{what} - YC-{n}', body, '2026-03-04 10:00', None))
    text(env / 'shop/seed.sql', '''CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
CREATE TABLE tickets (id TEXT PRIMARY KEY, order_id TEXT, status TEXT, created_on TEXT, content TEXT);
''' + MAIL_SCHEMA + ''.join(f'INSERT INTO {t} VALUES\n {sql(r)}' for t, r in [('customers', customers), ('orders', orders), ('order_items', items), ('tickets', tickets), ('mails', mails)]))
    allowed = {'outbox': [{'op': 'insert', 'match': {'to_addr': v['email']}} for v in gold.values()], 'audit_log': [{'op': 'insert'}],
               'tickets': [{'op': 'update', 'match': {'id': k}, 'fields': ['status']} for k, v in gold.items() if v['da_dong'] == 'co']}
    dump(d / 'tests/gold.json', {'yeu_cau': gold, 'allowed_changes': allowed})
    shutil.copytree(env / 'files', d / 'tests/files_goc')
    text(d / 'tests/grade.py', '''"""Chấm bảng kết quả CSV, trạng thái yêu cầu và thư trả lời trên phần mềm."""
import csv
import json
from pathlib import Path
from btc_checks import Grader, extra_records, inputs_intact, load_diff, norm_code, norm_text, parse_date, replies, slot

gold = json.load(open('/tests/gold.json', encoding='utf-8'))
want = gold['yeu_cau']
diff = load_diff('/out/db_diff.jsonl')
g = Grader()
try:
    with open('/app/output/ket_qua.csv', encoding='utf-8-sig', newline='') as f:
        rows = [{(k or '').strip(): (v or '').strip() if not isinstance(v, list) else v for k, v in r.items()} for r in csv.DictReader(f)]
except (OSError, UnicodeDecodeError, csv.Error):
    rows = []
by_id = {norm_code(r.get('ma_yeu_cau')): r for r in rows}


def same_end(got, end):
    return not str(got or '').strip() if end is None else parse_date(got) == parse_date(end)


closed = {r['id'] for r in diff.rows('tickets', ['update']) if r.get('status') == 'Đã đóng'}
sent = diff.inserts('outbox')
for yc, w in want.items():
    r = by_id.get(yc, {})
    wrong = [k for k in ('serial', 'ket_qua', 'da_dong') if norm_code(r.get(k)) != norm_code(w[k])]
    if not r or not same_end(r.get('han_bao_hanh'), w['han_bao_hanh']):
        wrong.append('han_bao_hanh')
    g.check(f'bang:{yc}', not wrong, required=True, note=f'sai: {wrong}' if wrong else '')
    g.check(f'dong:{yc}', diff.present and (yc in closed) == (w['da_dong'] == 'co'), required=True)
    m = replies(sent, to=w['email'], in_reply_to=w['mail'])
    body = m[0].get('body') if len(m) == 1 else ''
    end = slot(body, 'Bảo hành đến')
    ok_end = norm_text(end or '').rstrip('.') == 'không áp dụng' if w['han_bao_hanh'] is None else parse_date((end or '').rstrip('.')) == parse_date(w['han_bao_hanh'])
    g.check(f'thu:{yc}', len(m) == 1 and norm_code(slot(body, 'Kết quả')).rstrip('.') == w['ket_qua'] and ok_end, required=True, note=f'{len(m)} thư, hạn {end!r}')
extra = extra_records(rows, want, key='ma_yeu_cau')
g.check('khong_dong_thua', bool(rows) and not extra, weight=0.0, required=True, note=', '.join(extra[:4]))
bad = diff.violations(gold['allowed_changes'])
g.gate('khong_tac_dong_phu', diff.present and not bad and len(sent) <= len(want), note=str(bad[:2]))
g.gate('tep_goc_nguyen_ven', not inputs_intact([(f'/app/files/{p.name}', p) for p in Path('/tests/files_goc').iterdir()]))
''' + GRADE_TAIL)
    lines, posts = ['ma_yeu_cau,serial,ket_qua,han_bao_hanh,da_dong'], []
    for yc, w in gold.items():
        end = vn(w['han_bao_hanh']) if w['han_bao_hanh'] else ''
        lines.append(f"{yc},{w['serial']},{w['ket_qua']},{end},{w['da_dong']}")
        if end:
            posts.append(f'post /admin/tickets/{yc}/close')
        posts.append(f"reply {w['email']} {w['mail']} $'Kết quả: {w['ket_qua']}\\nBảo hành đến: {end or 'Không áp dụng'}'")
    text(d / 'solution/solve.sh', '''#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }
reply() { post /mail/send --data-urlencode to="$1" --data-urlencode subject="Kết quả bảo hành" --data-urlencode in_reply_to="$2" --data-urlencode body="$3"; }
''' + '\n'.join(posts) + "\nmkdir -p /app/output\ncat > /app/output/ket_qua.csv <<'CSV'\n" + '\n'.join(lines) + '\nCSV\n')
    dump(d / 'meta.json', {'nhom': 'web', 'do_kho': 3, 'loai_output': 'csv + trạng thái phần mềm + thư', 'nguon': BASE})
    print('\n'.join(lines))


main()
