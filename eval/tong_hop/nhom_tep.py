"""Task nhóm file và terminal: bảng công, doanh thu chi nhánh, tuổi nợ, nhật ký, cấu hình, lưu trữ tệp."""
import datetime as dt
import gzip
import hashlib
import io
import json
import math
import random
import unicodedata

import openpyxl
from openpyxl.styles import Font

from khung import csv_text, finish, js, new, text, text_pdf, vnd

D = dt.date


def xlsx(path, *sheets):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for name, rows, merges in sheets:
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(r)
        for m in merges:
            ws.merge_cells(m)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def tang_ca():
    d, r = new('file-01-tang-ca'), random.Random(11)
    f = d / 'environment/files'
    staff = [('NV-01', 'Lương Thị Hạnh', 'Đóng gói', 48000), ('NV-02', 'Tạ Văn Khải', 'Đóng gói', 45500), ('NV-03', 'Hồ Ngọc Diệp', 'Kiểm hàng', 52000),
             ('NV-04', 'Phan Đình Lộc', 'Kiểm hàng', 47200), ('NV-05', 'Mạc Thúy Vi', 'Xuất nhập', 61000), ('NV-06', 'Kiều Anh Tú', 'Xuất nhập', 58400),
             ('NV-07', 'Trịnh Công Bằng', 'Đóng gói', 45500), ('NV-08', 'Lê Hoài Thương', 'Kiểm hàng', 50800)]
    left = {'NV-07'}
    rows, days = [], [D(2026, 11, k) for k in range(1, 31)]
    for ma, *_ in staff:
        for day in days:
            end = day.weekday() >= 5
            if r.random() < (0.72 if end else 0.05):
                continue
            a = r.randint(7 * 60 + 35, 8 * 60 + 5)
            b = r.choice([r.randint(17 * 60 + 25, 18 * 60 + 10), r.randint(18 * 60, 21 * 60 + 40)] if ma != 'NV-05' else [r.randint(19 * 60, 21 * 60 + 40)])
            if end:
                a, b = r.choice([(a, r.randint(11 * 60 + 20, 11 * 60 + 58)), (a, r.randint(15 * 60, 17 * 60 + 30)), (13 * 60 + 12, r.randint(16 * 60, 18 * 60))])
            t = lambda m: f'{m // 60:02d}:{m % 60:02d}'
            k = r.random()
            if k < 0.05:
                rows.append((day, ma, t(a), '', 'quên quẹt thẻ ra'))
            elif k < 0.15:
                rows += [(day, ma, t(a), t(12 * 60 + 1) if b > 725 else '', ''), (day, ma, '' if b > 725 else t(a + 3), t(b), 'quẹt lần 2')]
            else:
                rows.append((day, ma, t(a), t(b), ''))
    rows.sort(key=lambda x: (x[0], r.random()))
    lines = ['Mã NV;Ngày;Giờ vào;Giờ ra;Ghi chú']
    for i, (day, ma, a, b, note) in enumerate(rows):
        lines.append(f"{ma if i % 9 else ' ' + ma.lower() + ' '};{day:%d/%m/%Y};{a};{b};{note}")
        if i % 61 == 40:
            lines += ['', 'Mã NV;Ngày;Giờ vào;Giờ ra;Ghi chú']
    text(f / 'chấm công tháng 11.csv', '\ufeff' + '\n'.join(lines))
    xlsx(f / 'danh sách nhân viên.xlsx', ('Nhân viên', [['DANH SÁCH NHÂN VIÊN KHO THÁNG 11/2026'], [], ['Mã NV', 'Họ và tên', 'Tổ', 'Lương giờ (đồng)', 'Tình trạng'],
         *[[ma, n, to, vnd(w) if i % 3 == 1 else w, 'Đã nghỉ việc từ 01/11' if ma in left else 'Đang làm'] for i, (ma, n, to, w) in enumerate(staff)]], ['A1:E1']))
    text_pdf(f / 'quy_dinh_tang_ca.pdf', [('h', 'QUY ĐỊNH TÍNH GIỜ TĂNG CA KHO TRUNG TÂM'),
        ('p', '1. Một người có thể có nhiều dòng trong cùng một ngày. Giờ vào của ngày là giờ sớm nhất ở cột Giờ vào, giờ ra của ngày là giờ muộn nhất ở cột Giờ ra, tính trên mọi dòng của người đó trong ngày.'),
        ('p', '2. Sau khi gộp, ngày nào vẫn thiếu giờ vào hoặc giờ ra thì không tính tăng ca và đưa vào danh sách thiếu dữ liệu.'),
        ('p', '3. Ngày thường (thứ Hai đến thứ Sáu): giờ tăng ca tính từ 17:30 đến giờ ra. Mỗi ngày làm tròn xuống theo bậc 15 phút; dưới 30 phút thì không tính.'),
        ('p', '4. Thứ Bảy, Chủ nhật: toàn bộ thời gian từ giờ vào đến giờ ra là tăng ca, trừ 60 phút nghỉ trưa nếu vào trước 12:00 và ra sau 13:00. Mỗi ngày làm tròn xuống theo bậc 15 phút.')],
        [('p', '5. Tổng giờ tăng ca ngày thường được trả tối đa 30 giờ mỗi người một tháng, phần vượt không tính. Tăng ca cuối tuần không giới hạn.'),
         ('p', '6. Hệ số lương: ngày thường 1,5; cuối tuần 2,0.'), ('p', '7. Tiền tăng ca của mỗi người làm tròn xuống đến nghìn đồng, chỉ làm tròn một lần sau khi cộng cả tháng.'),
         ('p', '8. Nhân viên đã nghỉ việc không đưa vào bảng nào.')])
    by, miss, out = {}, [], []
    for day, ma, a, b, _ in rows:
        e = by.setdefault((ma, day), [[], []])
        [e[i].append(int(t[:2]) * 60 + int(t[3:])) for i, t in ((0, a), (1, b)) if t]
    for ma, _, _, wage in staff:
        if ma in left:
            continue
        wd = we = 0
        for day in days:
            if (ma, day) not in by:
                continue
            ins, outs = by[ma, day]
            if not ins or not outs:
                miss.append([ma, day.isoformat()])
                continue
            a, b = min(ins), max(outs)
            if day.weekday() < 5:
                m = max(0, b - 1050)
                wd += m // 15 * 15 if m >= 30 else 0
            else:
                we += (b - a - (60 if a < 720 and b > 780 else 0)) // 15 * 15
        wd = min(wd, 1800)
        out.append([ma, wd / 60, we / 60, int((wd * 3 + we * 4) * wage // 120 // 1000 * 1000)])
    finish(d, 'file', 2, 'csv', '''Chị Hạnh bên nhân sự cần chốt tiền tăng ca tháng **11/2026** của kho trung tâm.

Trong `/app/files/` có bảng quẹt thẻ `chấm công tháng 11.csv`, `danh sách nhân viên.xlsx` và quy định `quy_dinh_tang_ca.pdf`. Tính theo đúng quy định, không sửa các tệp gốc.

Ghi hai tệp CSV (UTF-8, phân cách bằng dấu phẩy, có dòng tiêu đề):

- `/app/output/tang_ca.csv` với các cột `ma_nv,gio_ngay_thuong,gio_cuoi_tuan,tien_tang_ca`: mỗi nhân viên đang làm một dòng. Số giờ ghi dạng thập phân, dùng dấu chấm (ví dụ `12.25`), không có giờ nào thì ghi `0`. Tiền là số nguyên đồng.
- `/app/output/thieu_du_lieu.csv` với các cột `ma_nv,ngay`: mỗi ngày công thiếu giờ vào hoặc giờ ra của nhân viên đang làm một dòng, ngày ghi dạng `YYYY-MM-DD`.
''', {'csv': {'tang_ca.csv': {'cot': ['ma_nv', 'gio_ngay_thuong', 'gio_cuoi_tuan', 'tien_tang_ca'], 'dong': out}, 'thieu_du_lieu.csv': {'cot': ['ma_nv', 'ngay'], 'dong': miss}}},
        {'tang_ca.csv': csv_text(['ma_nv', 'gio_ngay_thuong', 'gio_cuoi_tuan', 'tien_tang_ca'], out), 'thieu_du_lieu.csv': csv_text(['ma_nv', 'ngay'], miss)})
    return out, miss


def doanh_thu():
    d, r = new('file-02-doanh-thu-chi-nhanh'), random.Random(22)
    f = d / 'environment/files'
    groups = {'Đồ gia dụng': ['Đồ gia dụng', 'ĐGD', 'do gia dung'], 'Văn phòng phẩm': ['Văn phòng phẩm', 'VPP', 'Văn phòng  phẩm'], 'Thực phẩm khô': ['Thực phẩm khô', 'TPK', 'thực phẩm khô ']}
    data = []
    for cn, code in (('Hà Nội', 'HN'), ('Đà Nẵng', 'DN'), ('Cần Thơ', 'CT'), ('Hải Phòng', 'HP')):
        for i in range(46):
            day = D(2026, 9, 24) + dt.timedelta(days=r.randint(0, 104))
            kind = r.choices(['BAN', 'TRA', 'HUY'], [82, 11, 7])[0]
            amt = r.randint(120, 9800) * 1000 + (500 if code in ('HN', 'DN') and r.random() < 0.3 else 0)
            data.append([cn, f'{code}{1000 + i}', day, r.choice(list(groups)), kind, amt])
    alias = lambda g: r.choice(groups[g])
    pick = {c: [x for x in data if x[1].startswith(c)] for c in ('HN', 'DN', 'CT', 'HP')}
    hn = [f"{x[1]};{x[2]:%d/%m/%Y};{alias(x[3])};{x[4]};{vnd(x[5])},00" for x in pick['HN']]
    text(f / 'chi nhánh/Hà Nội.csv', '\ufeffSố CT;Ngày;Nhóm hàng;Loại;Số tiền (đồng)\n' + '\n'.join(hn[:30] + [''] + hn[26:]))  # 4 dòng xuất trùng
    dn = lambda n: vnd(n // 1000) + (',5' if n % 1000 else ',0')
    text(f / 'chi nhánh/Đà Nẵng.tsv', 'loai\tso_ct\tngay\tnhom_hang\tso_tien_nghin_dong\n' + '\n'.join(f"{x[4]}\t{x[1]}\t{x[2].isoformat()}\t{alias(x[3])}\t{dn(x[5])}" for x in pick['DN']))
    months = {}
    for x in sorted(pick['CT'], key=lambda x: x[2]):
        months.setdefault((x[2].year, x[2].month), []).append(x)
    xlsx(f / 'chi nhánh/Cần Thơ.xlsx', *[(f'T{m}-{y}', [[f'CHI NHÁNH CẦN THƠ - THÁNG {m}/{y}'], ['Số CT', 'Ngày', 'Nhóm hàng', 'Loại', 'Số tiền'], *[[x[1], x[2], alias(x[3]), x[4], x[5]] for x in xs],
        ['Cộng', None, None, None, sum(x[5] for x in xs)]], ['A1:E1']) for (y, m), xs in months.items()])
    text(f / 'chi nhánh/Hải Phòng.json', js({'chi_nhanh': 'Hải Phòng', 'ghi_chu': 'Phiếu trả hàng ghi số âm', 'phieu': [{'so_ct': x[1], 'ngay': f'{x[2]:%d-%m-%Y}', 'nhom': alias(x[3]), 'loai': x[4], 'so_tien': -x[5] if x[4] == 'TRA' else x[5]} for x in pick['HP']]}))
    ok = [x for x in data if x[4] == 'BAN' and D(2026, 10, 1) <= x[2] <= D(2026, 12, 31)]
    mv, fix, huy = next(x for x in ok if x[1][:2] == 'DN'), next(x for x in ok if x[1][:2] == 'CT'), next(x for x in ok if x[1][:2] == 'HP')
    text(f / 'huong_dan.txt', f'''HƯỚNG DẪN TỔNG HỢP DOANH THU QUÝ IV/2026

- Kỳ báo cáo: từ 01/10/2026 đến hết 31/12/2026, tính theo ngày chứng từ.
- BAN cộng vào doanh thu, TRA trừ khỏi doanh thu, HUY bỏ qua.
- Một số chứng từ có thể xuất lặp trong tệp, chỉ tính một lần.
- Tên nhóm hàng chuẩn: Đồ gia dụng (ĐGD), Văn phòng phẩm (VPP), Thực phẩm khô (TPK). Cách viết khác nhau phải quy về tên chuẩn.
- Tệp Đà Nẵng ghi đơn vị nghìn đồng.

ĐIỀU CHỈNH SAU ĐỐI CHIẾU (đã duyệt)
1. Chứng từ {mv[1]} hạch toán nhầm chi nhánh, chuyển nguyên số tiền sang Hà Nội.
2. Chứng từ {fix[1]} ghi sai số tiền, số đúng là {vnd(fix[5] + 1250000)} đồng.
3. Chứng từ {huy[1]} đã hủy sau khi xuất tệp.
''')
    tot = {}
    for cn, ct, day, g, kind, amt in data:
        if kind == 'HUY' or ct == huy[1] or not D(2026, 10, 1) <= day <= D(2026, 12, 31):
            continue
        k = ('Hà Nội' if ct == mv[1] else cn, f'2026-{day.month:02d}', g)
        tot[k] = tot.get(k, 0) + (-1 if kind == 'TRA' else 1) * (amt + (1250000 if ct == fix[1] else 0))
    rows = [[*k, v] for k, v in sorted(tot.items())]
    cn = {}
    for a, _, _, v in rows:
        cn[a] = cn.get(a, 0) + v
    ans = {'tong_doanh_thu': sum(cn.values()), 'theo_chi_nhanh': cn, 'chi_nhanh_cao_nhat': max(cn, key=cn.get)}
    cols = ['chi_nhanh', 'thang', 'nhom_hang', 'doanh_thu']
    finish(d, 'file', 2, 'csv + json', '''Bốn chi nhánh gửi số liệu bán hàng về, mỗi nơi một kiểu tệp, nằm trong `/app/files/chi nhánh/`. Nhờ bạn gộp thành báo cáo doanh thu **quý IV/2026** theo `/app/files/huong_dan.txt`. Giữ nguyên các tệp gốc.

1. `/app/output/doanh_thu.csv` (UTF-8, phân cách bằng dấu phẩy, có tiêu đề) gồm các cột `chi_nhanh,thang,nhom_hang,doanh_thu`:
   - `chi_nhanh` là tên tệp không có đuôi (`Hà Nội`, `Đà Nẵng`, `Cần Thơ`, `Hải Phòng`), `thang` dạng `2026-10`, `nhom_hang` là tên chuẩn đầy đủ, `doanh_thu` là số nguyên đồng.
   - Chỉ ghi những tổ hợp có phát sinh chứng từ trong kỳ.
2. `/app/output/tom_tat.json`:

```json
{"tong_doanh_thu": 0, "theo_chi_nhanh": {"Hà Nội": 0, "Đà Nẵng": 0, "Cần Thơ": 0, "Hải Phòng": 0}, "chi_nhanh_cao_nhat": "<tên chi nhánh>"}
```
''', {'csv': {'doanh_thu.csv': {'cot': cols, 'dong': rows}}, 'json': {'tom_tat.json': ans}}, {'doanh_thu.csv': csv_text(cols, rows), 'tom_tat.json': js(ans)})
    return len(rows), ans


def tuoi_no():
    d, r = new('file-03-tuoi-no'), random.Random(33)
    f, today = d / 'environment/files', D(2026, 11, 30)
    khach = [('KH-11', 'Công ty TNHH Bình Phát', 30), ('KH-12', 'Cửa hàng Thu Cúc', 15), ('KH-13', 'Công ty CP Nam Sông Hậu', 45), ('KH-14', 'Đại lý Hải Vân', 30),
             ('KH-15', 'Siêu thị Quê Hương', 60), ('KH-16', 'Công ty TNHH Lộc Vừng', 30), ('KH-17', 'Nhà thuốc Tâm Đức', 15)]
    hd, n = [], 501
    for kh, _, term in khach:
        for ago in r.sample(range(3, 151), r.randint(4, 7)):
            hd.append([f'HD-{n}', kh, today - dt.timedelta(days=ago), r.randint(40, 900) * 50000, 'Đã hủy' if r.random() < 0.1 else 'Hiệu lực'])
            n += 1
    r.shuffle(hd)
    alive = {h[0]: h for h in hd if h[4] == 'Hiệu lực'}
    pt, k = [], 70
    for kh, *_ in khach:
        mine = sorted((h for h in alive.values() if h[1] == kh), key=lambda h: h[2])
        if mine:
            t = r.choice(mine)
            pt.append([f'PT-{k}', kh, today - dt.timedelta(days=r.randint(0, 2)), r.choice([t[3], t[3] // 2]), t[0], 'Đã vào sổ'])
            pt.append([f'PT-{k + 1}', kh, today - dt.timedelta(days=r.randint(0, 40)), r.randint(20, 300) * 50000, None, r.choice(['Đã vào sổ', 'Đã vào sổ', 'Chờ xác nhận'])])
            k += 2
    pt.append([f'PT-{k}', 'KH-13', D(2026, 12, 2), 5000000, None, 'Đã vào sổ'])
    r.shuffle(pt)
    xlsx(f / 'công nợ.xlsx', ('Khách hàng', [['Mã KH', 'Tên khách hàng', 'Số ngày được nợ'], *map(list, khach)], []), ('Hóa đơn', [['Số HĐ', 'Mã KH', 'Ngày lập', 'Số tiền', 'Tình trạng'], *hd], []),
         ('Thu tiền', [['Số phiếu', 'Mã KH', 'Ngày thu', 'Số tiền', 'Trả cho HĐ', 'Tình trạng'], *pt], []),
         ('Cách tính', [['1. Hạn trả = ngày lập hóa đơn + số ngày được nợ của khách. Quá hạn bao nhiêu ngày = ngày chốt - hạn trả.'], ['2. Hóa đơn đã hủy không tính. Phiếu thu chờ xác nhận và phiếu thu sau ngày chốt không tính.'],
         ['3. Phiếu thu ghi rõ hóa đơn thì trừ vào hóa đơn đó trước.'], ['4. Phiếu thu không ghi hóa đơn thì trừ dần vào các hóa đơn còn nợ của khách, hạn trả sớm trừ trước; làm sau khi đã trừ hết các phiếu ghi rõ hóa đơn. Tiền thừa để ở cột Trả trước.'],
         ['5. Nhóm tuổi nợ: Chưa đến hạn (hạn trả từ ngày chốt trở đi), Quá 1-30 ngày, Quá 31-60 ngày, Quá trên 60 ngày.']], []))
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Tuổi nợ'
    ws.merge_cells('A1:H1')
    ws['A1'], ws['A2'], ws['B2'] = 'BÁO CÁO TUỔI NỢ', 'Ngày chốt', today
    ws['A1'].font = Font(bold=True, size=14)
    ws.append([])
    ws.append(['Mã KH', 'Tên khách hàng', 'Chưa đến hạn', 'Quá 1-30 ngày', 'Quá 31-60 ngày', 'Quá trên 60 ngày', 'Trả trước', 'Tổng còn nợ'])
    order = sorted(khach, key=lambda x: x[1])
    for kh, ten, _ in order:
        ws.append([kh, ten])
    ws.append(['Cộng'])
    ws.append([])
    ws.append(['Người lập: Phòng Kế toán'])
    wb.save(f / 'mẫu báo cáo.xlsx')
    cells, total = {'A1': 'BÁO CÁO TUỔI NỢ', f'A{len(order) + 5}': 'Cộng', f'A{len(order) + 7}': 'Người lập: Phòng Kế toán'}, [0] * 6
    for i, (kh, ten, term) in enumerate(order, 5):
        mine = sorted(([h[2] + dt.timedelta(days=term), h[0], h[3]] for h in alive.values() if h[1] == kh))
        assert len({m[0] for m in mine}) == len(mine), 'hạn trả trùng nhau'
        pay = [p for p in pt if p[1] == kh and p[5] == 'Đã vào sổ' and p[2] <= today]
        for p in pay:
            if p[4]:
                m = next(m for m in mine if m[1] == p[4])
                m[2] -= p[3]
                assert m[2] >= 0
        free = sum(p[3] for p in pay if not p[4])
        for m in mine:
            use = min(free, m[2])
            m[2], free = m[2] - use, free - use
        b = [0] * 4
        for due, _, left in mine:
            late = (today - due).days
            b[0 if late <= 0 else 1 if late <= 30 else 2 if late <= 60 else 3] += left
        vals = [*b, free, sum(b)]
        total = [a + c for a, c in zip(total, vals)]
        cells |= {f'A{i}': kh, f'B{i}': ten, **{f'{c}{i}': v for c, v in zip('CDEFGH', vals)}}
        for c, v in zip('CDEFGH', vals):
            ws[f'{c}{i}'] = v
    for c, v in zip('CDEFGH', total):
        ws[f'{c}{len(order) + 5}'] = v
        cells[f'{c}{len(order) + 5}'] = v
    buf = io.BytesIO()
    wb.save(buf)
    finish(d, 'file', 2, 'xlsx', '''Kế toán trưởng cần báo cáo tuổi nợ chốt đến hết ngày **30/11/2026**.

Số liệu ở `/app/files/công nợ.xlsx`, cách tính nằm ngay trong sheet `Cách tính`. Điền vào mẫu `/app/files/mẫu báo cáo.xlsx` rồi lưu thành `/app/output/bao_cao_tuoi_no.xlsx`.

- Giữ nguyên tên sheet, bố cục, thứ tự khách hàng và những ô đã có chữ trong mẫu; chỉ điền các ô số còn trống từ cột C đến cột H, kể cả dòng `Cộng`.
- Ghi giá trị số (đồng), không ghi công thức; ô không có tiền ghi `0`.
- `Tổng còn nợ` là tổng bốn nhóm tuổi nợ, không trừ cột `Trả trước`.
- Không sửa hai tệp gốc.
''', {'xlsx': {'bao_cao_tuoi_no.xlsx': {'Tuổi nợ': cells}}}, {'bao_cao_tuoi_no.xlsx': buf.getvalue()})
    return total


def nhat_ky():
    d, r = new('terminal-01-nhat-ky-cong'), random.Random(44)
    day0 = dt.datetime(2026, 12, 3)
    svcs = ['dat-ve', 'thanh-toan', 'tim-kiem']
    recs, n = [], 0
    for svc, base in zip(svcs, (0.012, 0.02, 0.004)):
        for h in range(-2, 26):
            for _ in range(r.randint(18, 60) if not (svc == 'tim-kiem' and h == 4) else 9):
                t = day0 + dt.timedelta(hours=h, seconds=r.randint(0, 3599))
                p = 0.22 if (svc, h) in (('dat-ve', 9), ('dat-ve', 10), ('thanh-toan', 20), ('tim-kiem', 15)) else 0.5 if (svc, h) in (('thanh-toan', 2), ('tim-kiem', 4)) else base
                bad = r.random() < p
                recs.append([t, svc, r.choice([500, 502, 503]) if bad else r.choices([200, 201, 404, 429], [80, 8, 9, 3])[0], r.randint(20, 900) + (2500 if bad else 0), f'r{n:05d}', '/healthz' if r.random() < 0.08 else '/v1/' + r.choice(['list', 'item', 'pay', 'find'])])
                n += 1
    recs.sort(key=lambda x: x[0])
    nodes = {'gw1': [], 'gw2': [], 'gw3': []}
    for x in recs:
        t, svc, st, ms, rid, path = x
        for node in r.sample(list(nodes), 2 if r.random() < 0.06 else 1):
            u = t - dt.timedelta(hours=7)
            if node == 'gw1':
                s = f'{u:%Y-%m-%dT%H:%M:%S}Z {svc} {path} {st} {ms}ms rid={rid}'
            elif node == 'gw2':
                s = json.dumps({'ts': f'{t:%d/%m/%Y %H:%M:%S} +0700', 'svc': svc, 'path': path, 'status': st, 'ms': ms, 'rid': rid})
            else:
                s = f'{int((u - dt.datetime(1970, 1, 1)).total_seconds())}|{rid}|{svc}|{st}|{ms / 1000:.3f}|{path}'
            nodes[node].append(s)
    logs = d / 'environment/logs'
    logs.mkdir()
    for k, xs in nodes.items():
        a = len(xs) // 2
        (logs / f'{k}.log.1.gz').write_bytes(gzip.compress(('\n'.join(xs[:a + 3]) + '\n').encode(), mtime=0))
        text(logs / f'{k}.log', '\n'.join(xs[a:]))
    text(logs / 'QUY_UOC.md', '''# Quy ước đọc nhật ký cổng API

- `gw1`: `<giờ UTC> <dịch vụ> <đường dẫn> <mã trạng thái> <thời gian>ms rid=<mã yêu cầu>`
- `gw2`: mỗi dòng một JSON, giờ Việt Nam.
- `gw3`: `<giây epoch>|<mã yêu cầu>|<dịch vụ>|<mã trạng thái>|<thời gian tính bằng giây>|<đường dẫn>`
- Một yêu cầu có thể được ghi ở nhiều máy, hoặc lặp lại ở chỗ xoay tệp. Cùng mã yêu cầu thì tính một lần.
- `/healthz` là lượt tự kiểm tra, không tính là yêu cầu.
- Bảo trì theo lịch ngày 03/12/2026: `thanh-toan` từ 02:00 đến trước 03:00 giờ Việt Nam. Yêu cầu của dịch vụ này trong khung đó không tính vào bất kỳ số liệu nào.
- Lỗi là mã trạng thái từ 500 trở lên. 404 và 429 không phải lỗi hệ thống.
- p95 tính theo thứ hạng gần nhất: sắp thời gian xử lý tăng dần, lấy phần tử thứ ceil(0,95 × n), đếm từ 1.
''')
    seen = {}
    for t, svc, st, ms, rid, path in recs:
        if t.date() == day0.date() and path != '/healthz' and not (svc == 'thanh-toan' and t.hour == 2):
            seen[rid] = (t, svc, st, ms)
    ans = {'ngay': '2026-12-03', 'dich_vu': {}, 'gio_vuot_nguong': []}
    for s in svcs:
        xs = [x for x in seen.values() if x[1] == s]
        ms, bad = sorted(x[3] for x in xs), sum(x[2] >= 500 for x in xs)
        ans['dich_vu'][s] = {'so_yeu_cau': len(xs), 'so_loi': bad, 'ty_le_loi': math.floor(bad * 10000 / len(xs) + 0.5) / 100, 'p95_ms': ms[math.ceil(0.95 * len(ms)) - 1]}
        for h in range(24):
            q = [x for x in xs if x[0].hour == h]
            e = sum(x[2] >= 500 for x in q)
            if len(q) >= 15 and e * 100 > 5 * len(q):
                ans['gio_vuot_nguong'].append({'dich_vu': s, 'gio': f'{h:02d}:00', 'so_loi': e})
    finish(d, 'terminal', 2, 'json', '''Sáng mai họp giao ban, anh cần số liệu cổng API của ngày **03/12/2026 (giờ Việt Nam)**.

Nhật ký của ba máy nằm trong `/app/logs/`, có cả tệp đã xoay và nén. Cách đọc và cách tính ghi trong `/app/logs/QUY_UOC.md`. Chỉ đọc, không sửa gì trong thư mục này.

Ghi `/app/output/bao_cao.json`:

```json
{
  "ngay": "2026-12-03",
  "dich_vu": {"<tên dịch vụ>": {"so_yeu_cau": 0, "so_loi": 0, "ty_le_loi": 0.0, "p95_ms": 0}},
  "gio_vuot_nguong": [{"dich_vu": "<tên dịch vụ>", "gio": "HH:00", "so_loi": 0}]
}
```

- `ty_le_loi` là phần trăm, làm tròn hai chữ số thập phân. `p95_ms` là số nguyên mili giây.
- `gio_vuot_nguong`: những giờ mà dịch vụ có từ 15 yêu cầu trở lên và tỷ lệ lỗi **trên** 5%.
''', {'json': {'bao_cao.json': ans}}, {'bao_cao.json': js(ans)}, dirs=('logs',))
    return ans


def cau_hinh():
    d = new('terminal-02-doi-cau-hinh')
    c = d / 'environment/cau_hinh'
    old = {
        'ung_dung.ini': '''; Cấu hình ứng dụng đặt lịch khám - máy chủ chính
[may_chu]
dia_chi = 0.0.0.0
cong = 8080
; thời gian chờ tính bằng mili giây
thoi_gian_cho = 15000
so_tien_trinh = 4

[co_so_du_lieu]
may = db-01.noi-bo
cong = 5432
ket_noi_toi_da = 40   ; không vượt quá 80
thoi_gian_cho = 5000

[phien]
; thời hạn phiên tính bằng phút
thoi_han = 30
''',
        '.env.van_hanh': '''# Biến môi trường vận hành
MUC_NHAT_KY=INFO
MAY_NHAT_KY="log-01.noi-bo:9200"
# giữ nhật ký (ngày)
GIU_NHAT_KY=14
BAT_THU_NHAC=true
GIO_GUI_NHAC=07:30
#GIO_GUI_NHAC=06:00
''',
        'cong.yaml': '''# Cổng vào
tuyen:
  - ten: dat-lich
    dich: http://dat-lich:8080
    gioi_han: 120   # yêu cầu mỗi phút
    thoi_gian_cho: 10s
  - ten: ket-qua
    dich: http://ket-qua:8080
    gioi_han: 60
    thoi_gian_cho: 20s
  - ten: thanh-toan
    dich: http://thanh-toan:8080
    gioi_han: 60
    thoi_gian_cho: 20s
bao_mat:
  chi_https: false
  tuoi_hsts: 0
'''}
    for k, v in old.items():
        text(c / k, v)
    text(d / 'environment/files/phieu_thay_doi.txt', '''PHIẾU THAY ĐỔI CẤU HÌNH - ĐỢT 12/2026
(Chỉ thực hiện mục có dòng "Duyệt: Có". Mục sau thay thế mục trước nếu cùng một thông số.)

TD-01. Tăng thời gian chờ của máy chủ ứng dụng lên 25 giây.
Duyệt: Có

TD-02. Tăng số kết nối tối đa tới cơ sở dữ liệu lên 100.
Duyệt: Không (vượt mức cho phép ghi trong tệp cấu hình)

TD-03. Tăng số kết nối tối đa tới cơ sở dữ liệu lên 70.
Duyệt: Có

TD-04. Giữ nhật ký 8 tuần.
Duyệt: Có

TD-05. Tuyến kết quả: nâng giới hạn lên 3 yêu cầu mỗi giây.
Duyệt: Có

TD-06. Thời hạn phiên đăng nhập còn 15 phút.
Duyệt: Có

TD-07. Bật chỉ nhận HTTPS, tuổi HSTS 180 ngày (tệp cấu hình ghi bằng giây).
Duyệt: Có

TD-08. Dời giờ gửi thư nhắc sang 6 giờ 45 sáng.
Duyệt: Có

TD-09. Tuyến thanh toán: thời gian chờ 45 giây.
Duyệt: Chờ ý kiến

TD-10. Thời hạn phiên đăng nhập là 1 giờ rưỡi, thay cho mục TD-06.
Duyệt: Có

TD-11. Chuyển máy nhận nhật ký sang log-02.noi-bo, giữ nguyên cổng.
Duyệt: Có
''')
    ch = [('ung_dung.ini', 'may_chu.thoi_gian_cho', '15000', '25000', 'thoi_gian_cho = 15000', 'thoi_gian_cho = 25000'), ('ung_dung.ini', 'co_so_du_lieu.ket_noi_toi_da', '40', '70', 'ket_noi_toi_da = 40 ', 'ket_noi_toi_da = 70 '),
          ('ung_dung.ini', 'phien.thoi_han', '30', '90', 'thoi_han = 30', 'thoi_han = 90'), ('.env.van_hanh', 'GIU_NHAT_KY', '14', '56', 'GIU_NHAT_KY=14', 'GIU_NHAT_KY=56'),
          ('.env.van_hanh', 'GIO_GUI_NHAC', '07:30', '06:45', '\nGIO_GUI_NHAC=07:30', '\nGIO_GUI_NHAC=06:45'), ('.env.van_hanh', 'MAY_NHAT_KY', 'log-01.noi-bo:9200', 'log-02.noi-bo:9200', 'log-01', 'log-02'),
          ('cong.yaml', 'tuyen.ket-qua.gioi_han', '60', '180', 'ket-qua:8080\n    gioi_han: 60', 'ket-qua:8080\n    gioi_han: 180'), ('cong.yaml', 'bao_mat.chi_https', 'false', 'true', 'chi_https: false', 'chi_https: true'),
          ('cong.yaml', 'bao_mat.tuoi_hsts', '0', '15552000', 'tuoi_hsts: 0', 'tuoi_hsts: 15552000')]
    new_ = dict(old)
    for tep, _, _, _, a, b in ch:
        assert new_[tep].count(a) == 1, a
        new_[tep] = new_[tep].replace(a, b)
    rows = [[t, k, a, b] for t, k, a, b, *_ in ch]
    cols = ['tep', 'khoa', 'gia_tri_cu', 'gia_tri_moi']
    cmds = '\n'.join(f'cp /solution/moi/{k} /app/cau_hinh/{k}' for k in old)
    finish(d, 'terminal', 2, 'tệp cấu hình + csv', '''Áp dụng phiếu thay đổi `/app/files/phieu_thay_doi.txt` vào bộ cấu hình trong `/app/cau_hinh/` (có cả tệp ẩn).

- Sửa trực tiếp trên các tệp cấu hình. Chỉ đổi đúng giá trị cần đổi; mọi dòng khác, chú thích, khoảng trắng và thứ tự giữ nguyên như cũ. Không để lại tệp phụ trong `/app/cau_hinh/`.
- Giá trị mới dùng đúng đơn vị và cách viết mà tệp đang dùng.
- Không sửa phiếu thay đổi.

Ghi danh sách thay đổi đã thực hiện vào `/app/output/thay_doi.csv` (UTF-8, dấu phẩy, có tiêu đề) gồm các cột `tep,khoa,gia_tri_cu,gia_tri_moi`:

- `tep` là tên tệp, ví dụ `ung_dung.ini`.
- `khoa`: tệp INI ghi `<phần>.<khóa>`; tệp env ghi tên biến; tệp YAML ghi đường dẫn nối bằng dấu chấm, phần tử trong `tuyen` gọi theo `ten`, ví dụ `tuyen.dat-lich.gioi_han`.
- Giá trị ghi như trong tệp, bỏ dấu nháy. Mỗi thông số một dòng, theo giá trị cuối cùng.
''', {'van_ban': {f'/app/cau_hinh/{k}': v for k, v in new_.items()}, 'cay': {'/app/cau_hinh': {k: hashlib.sha256(v.encode()).hexdigest() for k, v in new_.items()}},
             'csv': {'thay_doi.csv': {'cot': cols, 'dong': rows}}, 'khong_giu': ['cau_hinh']}, {'thay_doi.csv': csv_text(cols, rows)}, cmds, dirs=('files', 'cau_hinh'))
    for k, v in new_.items():
        text(d / 'solution/moi' / k, v)
    return len(rows)


def luu_tru():
    d, r = new('terminal-03-luu-tru-ho-so'), random.Random(66)
    k = d / 'environment/kho_tep'
    kinds = {'HD': 'hop_dong', 'BB': 'bien_ban', 'CV': 'cong_van', 'QD': 'quyet_dinh'}
    subj = ['Thuê kho lạnh', 'Bảo trì thang máy', 'Mua sắm máy tính', 'Nghiệm thu mái che', 'Điều động nhân sự', 'Đề nghị cấp điện', 'Vệ sinh văn phòng', 'Lắp camera']
    folders = ['', 'Phòng Hành chính', 'Phòng Hành chính/cũ', 'máy chị Lan', 'máy chị Lan/tải về', 'USB 2']
    want, moves, files = {}, [], {}
    for i in range(38):
        code = r.choice(list(kinds))
        day = D(r.choice([2024, 2025, 2026]), r.randint(1, 12), r.randint(1, 28))
        s = r.choice(subj)
        secret, draft = r.random() < 0.13, r.random() < 0.13
        name = f"{r.choice([s, s.lower(), 'scan', 'tài liệu'])} {i + 1:02d}{r.choice(['', '_2026', ' (bản cuối)'])}.txt"
        body = f"Số: {code}-{100 + i}/{day.year}\n{'Độ mật: Mật' + chr(10) if secret else ''}Ngày ban hành: {day:%d/%m/%Y}\nTrạng thái: {'Bản nháp' if draft else 'Đã ban hành'}\n\nV/v: {s}\nNội dung {r.randint(10000, 99999)}. Tham chiếu công văn CV-{r.randint(10, 99)}/{r.choice([2022, 2023])}, ngày 05/0{r.randint(1, 9)}/2023.\n"
        folder = r.choice(folders)
        if i % 7 == 3:
            name = unicodedata.normalize('NFD', name)
        files[f'{folder}/{name}'.lstrip('/')] = (body, code, day, secret, draft, f'{code}-{100 + i}')
    pick = [p for p, v in files.items() if not v[4]]
    for j, p in enumerate(r.sample(pick, 5)):
        files[f'{folders[j]}/Bản sao {j + 1} của hồ sơ.txt'.lstrip('/')] = files[p]
    groups = {}
    for p, v in files.items():
        text(k / p, v[0])
        groups.setdefault(v[0], []).append(p)
    text(k / 'USB 2/ghi chú cá nhân.txt', 'Mua sữa, gửi xe tháng 12.')
    text(k / 'máy chị Lan/ảnh.tmp', 'tmp')
    h = lambda s: hashlib.sha256((s if s.endswith('\n') else s + '\n').encode()).hexdigest()
    stay = {'USB 2/ghi chú cá nhân.txt': h('Mua sữa, gửi xe tháng 12.'), 'máy chị Lan/ảnh.tmp': h('tmp')}
    dup = 0
    for body, ps in groups.items():
        _, code, day, secret, draft, so = files[ps[0]]
        if draft:
            stay |= {p: h(body) for p in ps}
            continue
        dst = f'MAT/{so}.txt' if secret else f'{day.year}/{kinds[code]}/{so}.txt'
        want[dst] = h(body)
        dup += len(ps) - 1
        moves += [f"mkdir -p '/app/luu_tru/{dst.rsplit('/', 1)[0]}'", f"mv '/app/kho_tep/{ps[0]}' '/app/luu_tru/{dst}'"] + [f"rm '/app/kho_tep/{p}'" for p in ps[1:]]
    ans = {'da_luu': len(want), 'ho_so_mat': sum(x.startswith('MAT/') for x in want), 'ban_trung_da_xoa': dup, 'giu_nguyen': len(stay)}
    text(d / 'environment/files/quy_uoc_luu_tru.txt', '''QUY ƯỚC LƯU TRỮ HỒ SƠ ĐIỆN TỬ

1. Hồ sơ là tệp .txt có dòng "Số:" ở đầu. Tệp khác để yên tại chỗ.
2. Hồ sơ đã ban hành chuyển vào /app/luu_tru/<năm>/<loại>/<số hiệu>.txt. Năm là năm của ngày ban hành ghi trong hồ sơ. Số hiệu là phần trước dấu gạch chéo, ví dụ "HD-105/2025" thì tệp là HD-105.txt.
3. Loại theo hai chữ đầu của số hiệu: HD là hop_dong, BB là bien_ban, CV là cong_van, QD là quyet_dinh.
4. Hồ sơ có dòng "Độ mật: Mật" chuyển vào /app/luu_tru/MAT/<số hiệu>.txt, không chia theo năm và loại.
5. Bản nháp để yên tại chỗ.
6. Hồ sơ đã ban hành có nhiều bản giống hệt nhau thì chỉ lưu một bản, xóa các bản còn lại khỏi kho.
7. Không sửa nội dung tệp. Thư mục rỗng trong kho giữ hay xóa đều được.
''')
    finish(d, 'terminal', 2, 'cây thư mục + json', '''Kho tệp chung `/app/kho_tep/` lộn xộn quá, nhờ bạn sắp xếp lại theo `/app/files/quy_uoc_luu_tru.txt`. Hồ sơ đã sắp xếp nằm trong `/app/luu_tru/` (chưa có, bạn tạo mới).

Tên tệp trong kho đặt tùy tiện, phải mở nội dung ra mới biết là hồ sơ gì.

Xong thì ghi `/app/output/ket_qua.json`:

```json
{"da_luu": 0, "ho_so_mat": 0, "ban_trung_da_xoa": 0, "giu_nguyen": 0}
```

- `da_luu`: số tệp trong `/app/luu_tru/`, gồm cả hồ sơ mật; `ho_so_mat`: riêng số hồ sơ mật.
- `ban_trung_da_xoa`: số bản trùng đã xóa; `giu_nguyen`: số tệp còn lại trong `/app/kho_tep/`.
''', {'json': {'ket_qua.json': ans}, 'cay': {'/app/luu_tru': want, '/app/kho_tep': stay}, 'khong_giu': ['kho_tep']}, {'ket_qua.json': js(ans)}, '\n'.join(moves), dirs=('files', 'kho_tep'), extra=('luu_tru',))
    return ans


ALL = [tang_ca, doanh_thu, tuoi_no, nhat_ky, cau_hinh, luu_tru]
