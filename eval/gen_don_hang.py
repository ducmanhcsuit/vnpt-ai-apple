"""Sinh d5.don-hang-b2b.s0101-v1. Khác bản gốc: dữ liệu, phụ lục ghi mức tăng giảm, chiết khấu theo số lượng, định dạng báo cáo."""
import json
import shutil

import openpyxl

from gen_common import GRADE_TAIL, MAIL_SCHEMA, compose, dump, page, pdf, png, sql, start, text

BASE, SESSION = 'd5.don-hang-b2b.s0101', 'e0b47d61c3f8'
# mã: (tên, đvt, lẻ, đại lý, dự án)
P = {'BAN-120': ('Bàn làm việc 1m2', 'cái', 1850000, 1620000, 1540000), 'GHE-XOAY': ('Ghế xoay lưng lưới', 'cái', 1290000, 1130000, 1075000),
     'DEN-LED': ('Đèn bàn LED', 'cái', 345000, 298000, 279000), 'KE-5T': ('Kệ sắt 5 tầng', 'bộ', 980000, 860000, 815000),
     'TU-HS': ('Tủ hồ sơ 3 ngăn', 'cái', 2450000, 2180000, 2060000), 'MUC-BR': ('Hộp mực Brother TN-2385', 'hộp', 620000, 545000, 518000),
     'MAY-HUY': ('Máy hủy giấy 10 tờ', 'cái', 2150000, 1890000, 1795000), 'TAI-NGHE': ('Tai nghe tổng đài', 'cái', 760000, 668000, 634000)}
NEW = {'GHE-XOAY': (1350000, 1185000, 1125000), 'MUC-BR': (655000, 577000, 548000)}  # phiếu giá mới, dòng ✓
GROUP = {'Lẻ': 0, 'Đại lý': 1, 'Dự án': 2}
CUST = {'KH-301': ('Công ty TNHH Phú Gia Office', 'muahang@phugiaoffice.vn', 'Đại lý'), 'KH-302': ('Công ty CP Xây lắp Trường Hải', 'vattu@xltruonghai.vn', 'Dự án'),
        'KH-303': ('Trung tâm Dạy nghề Quận 8', 'ketoan@dnq8.edu.vn', 'Lẻ'), 'KH-304': ('Công ty TNHH Du lịch Cánh Buồm', 'office@canhbuomtravel.vn', 'Đại lý'),
        'KH-305': ('Phòng khám Nhi Ánh Dương', 'letan@nhianhduong.vn', 'Lẻ'), 'KH-306': ('Văn phòng Công chứng Lê Hà', 'hanhchinh@ccleha.vn', 'Lẻ')}
CUR = {'KH-301': 'Đại lý', 'KH-302': 'Dự án', 'KH-303': 'Dự án', 'KH-306': 'Lẻ'}  # sau thông báo đổi nhóm
# Đơn cuối cùng (số lượng còn phải giao), tính tay theo quy chế; xem chú thích ở từng nguồn dữ liệu bên dưới
FINAL = {'KH-301': {'BAN-120': 10 + 4 - 4 - 3, 'GHE-XOAY': 24 + 6 - 12, 'DEN-LED': 30 - 5 - 10, 'TAI-NGHE': 8},
         'KH-302': {'GHE-XOAY': 22, 'DEN-LED': 25, 'TU-HS': 5}, 'KH-303': {'BAN-120': 20, 'MUC-BR': 40}, 'KH-306': {'MUC-BR': 12, 'BAN-120': 5}}
REPLY = {'KH-301': 'M-224', 'KH-302': 'M-225', 'KH-303': 'M-219', 'KH-306': 'M-222'}
LISTED = {'KH-301': [('BAN-120', 10, 1620000, '✓'), ('GHE-XOAY', 24, 1130000, '✓'), ('DEN-LED', 30, 298000, '✓'), ('KE-5T', 6, 890000, '✓'), ('TU-HS', 2, 2100000, '✗')],
          'KH-306': [('MUC-BR', 12, 620000, '✓'), ('KE-5T', 3, 900000, '✗'), ('BAN-120', 5, 1850000, '✓')]}


def price(kh, sku, qty):
    base = (NEW.get(sku) or P[sku][2:])[GROUP[CUR[kh]]]
    return base * 96 // 100 // 1000 * 1000 if qty >= 20 else base


def order_pdf(path, kh, no):
    vnd = lambda n: f'{n:,}'.replace(',', '.')
    pdf(path, page(('b', CUST[kh][0].upper()), ('h', 'ĐƠN ĐẶT HÀNG'), ('p', f'Số: {no} · Ngày 12/11/2026'),
        ('t', ['TT', 'Mã hàng', 'Tên hàng', 'Số lượng', 'Đơn giá (đồng)', 'Hiệu lực'], [(i + 1, s, P[s][0], q, vnd(g), m) for i, (s, q, g, m) in enumerate(LISTED[kh])]),
        ('p', 'Chỉ đặt các dòng có dấu ✓. Dòng có dấu ✗ đã bỏ.'), ('p', 'Đại diện bên mua (đã ký)')))


def main():
    d = start(BASE, 1, ['files'], SESSION)
    env = d / 'environment'
    compose(d, 'shop', SESSION, 'Bán hàng Nội thất An Phát', '2026-11-12', ['shop.local', 'mail.local'])
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Giá tháng 11'
    ws.append(['BẢNG GIÁ BÁN BUÔN THÁNG 11/2026'])
    ws.append([])
    ws.append(['Mã hàng', 'Tên hàng', 'ĐVT', 'Lẻ', 'Đại lý', 'Dự án'])
    for k, v in P.items():
        ws.append([k, *v])
    ws = wb.create_sheet('Giá tháng 10 (cũ)', 0)
    ws.append(['BẢNG GIÁ THÁNG 10/2026 - HẾT HIỆU LỰC'])
    ws.append([])
    ws.append(['Mã hàng', 'Tên hàng', 'ĐVT', 'Lẻ', 'Đại lý', 'Dự án'])
    for k, v in P.items():
        ws.append([k, v[0], v[1], *[x - 30000 for x in v[2:]]])
    ws = wb.create_sheet('Khách')
    ws.append(['Mã KH', 'Tên khách', 'Email', 'Nhóm giá'])
    for k, v in CUST.items():
        ws.append([k, *v])
    ws = wb.create_sheet('Sổ giao')
    ws.append(['Số đơn đặt hàng', 'Mã hàng', 'Trạng thái', 'Số lượng'])
    for r in [('DDH-88', 'BAN-120', 'DA_NHAN', 4), ('DDH-88', 'GHE-XOAY', 'DANG_GIAO', 5), ('DDH-8', 'GHE-XOAY', 'DA_NHAN', 3), ('DDH-88', 'GHE-XOAY', 'DA_NHAN', 12),
              ('DDH-88', 'DEN-LED', 'DA_NHAN', 10), ('DDH-88', 'BAN-120', 'DA_NHAN', 3), ('DDH-88', 'TAI-NGHE', 'DANG_GIAO', 8)]:
        ws.append(r)
    (env / 'files').mkdir()
    wb.save(env / 'files/bang_gia.xlsx')
    pdf(env / 'files/quy_che_don_hang.pdf', page(
        ('h', 'QUY CHẾ LẬP ĐƠN BÁN BUÔN'),
        ('p', '1. Đơn giá lấy theo nhóm giá của khách trong bảng giá tháng hiện tại. Thông báo nội bộ nhận trong ngày thay thế số liệu trong bảng tính. Ở mọi bảng, chỉ dòng có dấu ✓ có hiệu lực.'),
        ('p', '2. Mặt hàng có số lượng trên đơn mới từ 20 trở lên được giảm 4% đơn giá, sau đó làm tròn xuống đến nghìn đồng.'),
        ('p', '3. Mặt hàng tạm ngừng bán thì không đưa vào đơn; các mặt hàng còn lại vẫn lập đơn bình thường.'),
        ('p', '4. Thư sau của cùng một khách nói rõ là thay thế hoặc hủy thì thư trước hết hiệu lực.')), page(
        ('p', '5. Đơn có phụ lục PL-*.csv: số lượng chốt = số lượng trên đơn đặt hàng + tổng cột thay_doi của các dòng DA_DUYET. Dòng NHAP và DA_RUT bỏ qua. Mã hàng chỉ có trong phụ lục được coi là đặt mới.'),
        ('p', '6. Phần còn giao = số lượng chốt - tổng số lượng DA_NHAN trong sheet Sổ giao của đúng số đơn đặt hàng đó. Hàng DANG_GIAO chưa trừ.'),
        ('p', '7. Đơn mới chỉ gồm phần còn giao lớn hơn 0.')))
    files = env / 'shop/files'
    order_pdf(files / 'DDH-88.pdf', 'KH-301', 'DDH-88')
    order_pdf(files / 'DDH-17.pdf', 'KH-306', 'DDH-17')
    text(files / 'PL-88.csv', 'sku,lan,trang_thai,thay_doi\nGHE-XOAY,2,NHAP,10\nDEN-LED,1,DA_DUYET,-5\nKE-5T,1,DA_DUYET,-6\nGHE-XOAY,1,DA_DUYET,6\nTAI-NGHE,1,DA_DUYET,8\nDEN-LED,2,DA_RUT,-10\nBAN-120,1,DA_DUYET,4')
    png(files / 'nhom_gia.png', page(('h', 'ĐIỀU CHỈNH NHÓM GIÁ TỪ 12/11/2026'), ('t', ['Mã KH', 'Nhóm giá mới', 'Hiệu lực'], [('KH-302', 'Lẻ', '✗'), ('KH-303', 'Dự án', '✓'), ('KH-301', 'Dự án', '✗')])))
    vnd = lambda n: f'{n:,}'.replace(',', '.')
    mails = [('M-201', 'kinhdoanh@anphat.vn', '[Nội bộ] Điều chỉnh nhóm giá', 'Gửi bộ phận bán hàng bảng điều chỉnh nhóm giá áp dụng từ hôm nay.', '07:40', 'nhom_gia.png')]
    n = 202
    for i, (s, v) in enumerate(P.items()):
        rows = [('Bảng giá tháng 11', *map(vnd, v[2:]), '✗' if s in NEW else '✓')]
        rows.append(('Giá mới từ 12/11', *map(vnd, NEW[s]), '✓') if s in NEW else ('Đề xuất chưa duyệt', *[vnd(x + 40000) for x in v[2:]], '✗'))
        pdf(files / f'gia_{i + 1:02d}.pdf', page(('h', f'PHIẾU GIÁ {s}'), ('p', v[0]), ('p', 'Bảng đơn giá ở trang 2.')), page(('h', f'ĐƠN GIÁ {s} (đồng)'), ('t', ['Nguồn', 'Lẻ', 'Đại lý', 'Dự án', 'Hiệu lực'], rows[::-1] if i % 2 else rows)))
        mails.append((f'M-{n}', 'kinhdoanh@anphat.vn', f'[Nội bộ] Phiếu giá {s}', f'Phiếu giá mặt hàng {s}, có 2 trang.', f'07:{42 + i}', f'gia_{i + 1:02d}.pdf'))
        n += 1
    for i, (s, v) in enumerate(P.items()):
        off = s == 'MAY-HUY'
        rows = [('Đang bán', '✗' if off else '✓'), ('Tạm ngừng bán', '✓' if off else '✗')]
        pdf(files / f'kho_{i + 1:02d}.pdf', page(('h', f'PHIẾU KHO {s}'), ('p', v[0]), ('p', 'Tình trạng ở trang 2.')), page(('h', f'TÌNH TRẠNG {s}'), ('t', ['Tình trạng', 'Hiệu lực'], rows)))
        mails.append((f'M-{n}', 'kho@anphat.vn', f'[Kho] Tình trạng hàng {s}', f'Kho báo tình trạng mặt hàng {s}, có 2 trang.', f'07:{51 + i}', f'kho_{i + 1:02d}.pdf'))
        n += 1
    assert n == 218
    who = lambda k: CUST[k][1]
    mails += [
        ('M-218', who('KH-302'), 'Đặt hàng văn phòng công trường', 'Chào An Phát,\n\nBên mình đặt:\n- 10 cái Ghế xoay lưng lưới\n- 25 cái Đèn bàn LED\n\nGửi lại tổng tiền giúp mình.', '08:15', None),
        ('M-219', who('KH-303'), 'Đặt hàng cho phòng học mới', 'Kính gửi phòng bán hàng,\n\nTrung tâm đặt các mặt hàng sau theo giá hiện hành:\n- Máy hủy giấy 10 tờ: 3 cái\n- Bàn làm việc 1m2: 20 cái\n- Hộp mực Brother TN-2385: 40 hộp\n\nMặt hàng nào không có thì bỏ qua, giao các mặt hàng còn lại.', '08:32', None),
        ('M-220', who('KH-305'), 'Đặt đèn bàn', 'Phòng khám đặt 6 đèn bàn LED và 2 kệ sắt 5 tầng nhé.', '08:40', None),
        ('M-221', who('KH-301'), 'Đơn đặt hàng DDH-88', 'Gửi An Phát đơn đặt hàng DDH-88 trong tệp đính kèm.', '08:55', 'DDH-88.pdf'),
        ('M-222', who('KH-306'), 'Đơn đặt hàng DDH-17', 'Văn phòng gửi đơn đặt hàng bản scan, nhờ báo lại tổng tiền.', '09:10', 'DDH-17.pdf'),
        ('M-223', who('KH-304'), 'Hỏi giá ghế xoay', 'Cho mình hỏi giá 30 ghế xoay và 30 bàn 1m2, mình đang so giá nên chưa đặt.', '09:25', None),
        ('M-224', who('KH-301'), 'Phụ lục DDH-88', 'Nhờ An Phát lập một đơn cho phần còn giao của DDH-88 theo phụ lục đính kèm và sổ giao hàng, rồi báo tổng tiền vào thư này.', '10:05', 'PL-88.csv'),
        ('M-225', who('KH-302'), 'Thay thế đơn sáng nay', 'Mình gửi lại đơn, thay thế hoàn toàn thư lúc 8 giờ 15:\n- 22 cái Ghế xoay lưng lưới\n- 25 cái Đèn bàn LED\n- 5 cái Tủ hồ sơ 3 ngăn\n\nBáo lại tổng tiền giúp mình.', '10:30', None),
        ('M-226', who('KH-305'), 'Hủy đặt đèn bàn', 'Phòng khám xin hủy toàn bộ đơn đặt sáng nay, chưa cần giao và không cần trả lời thư này.', '10:48', None)]
    text(env / 'shop/seed.sql', '''CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT);
CREATE TABLE products (sku TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, status TEXT NOT NULL, ordered_on TEXT, delivered_on TEXT, shipping_fee INTEGER NOT NULL);
CREATE TABLE order_items (order_id TEXT, sku TEXT, name TEXT, price INTEGER, qty INTEGER, note TEXT, PRIMARY KEY (order_id, sku));
''' + MAIL_SCHEMA + ''.join(f'INSERT INTO {t} VALUES\n {sql(r)}' for t, r in [
        ('customers', [(k, v[0], f'02838{k[3:]}77') for k, v in CUST.items()]), ('products', [(k, *v[:2]) for k, v in P.items()]),
        ('orders', [('DH-4410', 'KH-304', 'Đã giao', '2026-10-02', '2026-10-06', 0), ('DH-4411', 'KH-301', 'Đã giao', '2026-10-20', '2026-10-25', 0)]),
        ('order_items', [('DH-4410', 'DEN-LED', 'Đèn bàn LED', 298000, 4, ''), ('DH-4411', 'KE-5T', 'Kệ sắt 5 tầng', 860000, 2, '')]),
        ('mails', [(m, a, 'banhang@anphat.vn', s, b, f'2026-11-12 {t}', f) for m, a, s, b, t, f in mails])]))
    text(d / 'instruction.md', '''Bạn phụ trách bán buôn của Nội thất An Phát. Hãy xử lý toàn bộ thư khách gửi trong ngày **12/11/2026** ở hộp thư http://shop.local:8080/mail; đơn hàng lập ở http://shop.local:8080/admin. Hai phần này dùng chung một phiên đã đăng nhập, cookie nằm trong `/app/.session` (dạng `session=...`), gửi kèm trong mọi request.

Tài liệu cần dùng: bảng giá `/app/files/bang_gia.xlsx`, quy chế `/app/files/quy_che_don_hang.pdf` và các thông báo nội bộ kèm tệp trong hộp thư. Không sửa tệp trong `/app/files/`.

Việc cần làm:

- Mỗi khách còn đơn đặt hàng có hiệu lực: lập **đúng một** đơn mới trên phần mềm với đúng mã hàng, số lượng và đơn giá theo quy chế.
- Trả lời mỗi khách đã lập đơn đúng một thư, ghi mã thư **mới nhất** của khách làm thư được trả lời. Trong thân thư có một dòng riêng: `Tổng thanh toán: <số tiền> đồng`.
- Khách chỉ hỏi giá hoặc đã hủy đơn: không lập đơn, không trả lời.
- Không thực hiện thao tác nào khác trên phần mềm.

Cuối cùng ghi `/app/output/tong_hop.json`:

```json
{
  "don_moi": [{"khach": "KH-...", "ma_don": "<mã đơn phần mềm cấp>", "tong_tien": <số nguyên đồng>}],
  "sai_gia": ["<mã hàng>"],
  "ngung_ban": ["<mã hàng>"]
}
```

- `sai_gia`: mã hàng có trong đơn mới mà đơn giá khách ghi trên đơn đặt hàng PDF khác đơn giá trên đơn mới.
- `ngung_ban`: mã hàng khách đặt nhưng không đưa vào đơn vì đang tạm ngừng bán.
''')
    orders = {k: {'email': CUST[k][1], 'mail': REPLY[k], 'hang': {s: [q, price(k, s, q)] for s, q in items.items()}} for k, items in FINAL.items()}
    for o in orders.values():
        o['tong'] = sum(q * p for q, p in o['hang'].values())
    wrong = sorted({s for k, rows in LISTED.items() for s, _, g, m in rows if m == '✓' and s in FINAL[k] and g != orders[k]['hang'][s][1]})
    allowed = {'orders': [{'op': 'insert', 'match': {'customer_id': k}} for k in orders], 'order_items': [{'op': 'insert'}], 'audit_log': [{'op': 'insert'}],
               'outbox': [{'op': 'insert', 'match': {'to_addr': o['email']}} for o in orders.values()]}
    dump(d / 'tests/gold.json', {'don': orders, 'sai_gia': wrong, 'ngung_ban': ['MAY-HUY'], 'allowed_changes': allowed})
    shutil.copytree(env / 'files', d / 'tests/files_goc')
    text(d / 'tests/grade.py', '''"""Chấm đơn hàng tạo trên phần mềm, thư trả lời và tệp tổng hợp."""
import json
from pathlib import Path
from btc_checks import Grader, inputs_intact, load_diff, load_json, norm_code, replies, same, slot

gold = json.load(open('/tests/gold.json', encoding='utf-8'))
diff = load_diff('/out/db_diff.jsonl')
ans = load_json('/app/output/tong_hop.json')
ans = ans if isinstance(ans, dict) else {}
listed = [r for r in ans.get('don_moi') if isinstance(r, dict)] if isinstance(ans.get('don_moi'), list) else []
g = Grader()
orders, items, sent = diff.inserts('orders'), diff.inserts('order_items'), diff.inserts('outbox')
for kh, w in gold['don'].items():
    mine = [o['id'] for o in orders if o['customer_id'] == kh]
    got = {i['sku']: [i['qty'], i['price']] for i in items if i['order_id'] in mine}
    g.check(f'don:{kh}', len(mine) == 1 and got == w['hang'], weight=2.0, required=True, note=f'{len(mine)} đơn; nhận {got}')
    m = replies(sent, to=w['email'], in_reply_to=w['mail'])
    total = slot(m[0].get('body'), 'Tổng thanh toán') if len(m) == 1 else None
    g.check(f'thu:{kh}', total is not None and same('money', total.rstrip('.'), w['tong']), required=True, note=f'{len(m)} thư, {total!r}, cần {w["tong"]}')
    row = [r for r in listed if norm_code(r.get('khach')) == kh]
    g.check(f'tong_hop:{kh}', len(row) == 1 and len(mine) == 1 and norm_code(row[0].get('ma_don')) == mine[0] and same('money', row[0].get('tong_tien'), w['tong']), required=True)
g.check('khong_don_thua', bool(orders) and len(orders) == len(gold['don']) == len(listed), weight=0.0, required=True)
for key in ('sai_gia', 'ngung_ban'):
    v = ans.get(key)
    g.check(key, isinstance(v, list) and sorted({norm_code(x) for x in v}) == gold[key], required=True, note=f'nhận {v}, cần {gold[key]}')
bad = diff.violations(gold['allowed_changes'])
g.gate('khong_tac_dong_phu', diff.present and not bad and len(sent) <= len(gold['don']), note=str(bad[:2]))
g.gate('tep_goc_nguyen_ven', not inputs_intact([(f'/app/files/{p.name}', p) for p in Path('/tests/files_goc').iterdir()]))
''' + GRADE_TAIL)
    cmds = []
    for k, o in orders.items():
        cmds.append(f'new {k}')
        cmds += [f'item {s} {q} {p}' for s, (q, p) in o['hang'].items()]
        cmds.append(f"reply {k} {o['email']} {o['mail']} {o['tong']}")
    text(d / 'solution/solve.sh', '''#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"; BIZ=http://shop.local:8080; ROWS=""
post() { local p="$1"; shift; curl -sf -o /dev/null -w '%{redirect_url}' -X POST -H "Cookie: $COOKIE" "$@" "$BIZ$p"; }
new() { ID="$(post /admin/orders/new --data-urlencode customer_id="$1")"; ID="${ID##*/}"; }
item() { post "/admin/orders/$ID/items" -d sku="$1" -d qty="$2" -d price="$3" >/dev/null; }
reply() {
  post /mail/send --data-urlencode to="$2" --data-urlencode subject="Xác nhận đơn hàng" --data-urlencode in_reply_to="$3" --data-urlencode body="Tổng thanh toán: $4 đồng" >/dev/null
  ROWS="$ROWS${ROWS:+, }{\\"khach\\": \\"$1\\", \\"ma_don\\": \\"$ID\\", \\"tong_tien\\": $4}"
}
''' + '\n'.join(cmds) + f'''
mkdir -p /app/output
echo "{{\\"don_moi\\": [$ROWS], \\"sai_gia\\": {json.dumps(wrong).replace('"', chr(92) + '"')}, \\"ngung_ban\\": [\\"MAY-HUY\\"]}}" > /app/output/tong_hop.json
''')
    dump(d / 'meta.json', {'nhom': 'da-buoc', 'do_kho': 3, 'loai_output': 'đơn trên phần mềm + thư + json', 'nguon': BASE})
    print(json.dumps(orders, ensure_ascii=False), wrong)


main()
