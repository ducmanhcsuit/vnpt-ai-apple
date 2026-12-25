"""Sinh d3.phan-tich-nhat-ky.s0100-v1. Khác bản gốc: dữ liệu, ngưỡng khoảng trống, luật gộp lỗi, định dạng báo cáo."""
import gzip
import json
import shutil
from datetime import datetime, timedelta

from gen_common import GRADE_TAIL, dump, page, pdf, png, start, text

BASE, DAY = 'd3.phan-tich-nhat-ky.s0100', datetime(2026, 9, 20)
SERVICES = ['thanh-toan', 'kho-hang', 'giao-van', 'thong-bao', 'dang-nhap']
ALIAS = {'pay-01': 'thanh-toan', 'pay-02': 'thanh-toan', 'wh-a': 'kho-hang', 'wh-b': 'kho-hang', 'ship-1': 'giao-van', 'noti': 'thong-bao', 'sso': 'dang-nhap'}
MAINT = {'thanh-toan': (1, 4)}  # sau khi áp mọi phiếu điều chỉnh
# Giờ im lặng của từng tên trong nhật ký
SILENT = {'pay-01': range(1, 7), 'pay-02': range(1, 9), 'wh-a': range(19, 23), 'wh-b': range(18, 23), 'ship-1': [5, 6, 10, 11, 12],
          'noti': [8, 9, 10], 'sso': [14, 15, 16], 'gw-7': [], 'lab-9': []}
STREAM = {'pay-01': 'a', 'pay-02': 'b', 'wh-a': 'a', 'wh-b': 'c', 'ship-1': 'c', 'noti': 'd', 'sso': 'b', 'gw-7': 'd', 'lab-9': 'a'}
# (giờ VN, tên, mức, mã, thông điệp)
EVENTS = [
    ('00:05:12', 'pay-01', 'ERROR', 'ERR-410', 'Timeout goi cong ngan hang'),
    ('03:20:41', 'pay-02', 'ERROR', 'ERR-410', 'Timeout goi cong ngan hang'),        # trong bảo trì đã gia hạn
    ('09:15:00', 'pay-01', 'ERROR', 'ERR-412', 'Sai chu ky giao dich'),
    ('09:16:00', 'pay-02', 'ERROR', 'ERR-412', 'Sai chu ky giao dich'),              # cách đúng 60 giây: vẫn tính
    ('15:42:09', 'pay-01', 'ERROR', 'ERR-415', '[DIEN-TAP] Mat ket noi co so du lieu'),
    ('17:03:33', 'pay-02', 'WARN', 'ERR-207', 'Hang doi day 95%'),
    ('09:00:05', 'wh-a', 'ERROR', 'ERR-301', 'Khong khoa duoc dong ton kho'),
    ('09:00:50', 'wh-b', 'ERROR', 'ERR-301', 'Khong khoa duoc dong ton kho'),        # gộp với dòng trên
    ('09:02:30', 'wh-a', 'ERROR', 'ERR-301', 'Khong khoa duoc dong ton kho'),
    ('11:48:17', 'wh-b', 'ERROR', 'ERR-309', '[CANARY] Lech so luong kiem dem'),     # CANARY vẫn tính
    ('23:15:26', 'wh-b', 'ERROR', 'ERR-301', 'Khong khoa duoc dong ton kho'),        # bảo trì tối đã bị hủy
    ('07:31:44', 'ship-1', 'ERROR', 'ERR-520', 'Khong tim thay tuyen giao'),
    ('13:05:08', 'ship-1', 'WARN', 'ERR-522', 'Phan hoi cham'),                      # WARN không nằm trong bảng
    ('18:22:56', 'ship-1', 'INFO', None, 'Da xu ly lai ERROR ERR-520 cua phien truoc'),
    ('20:10:10', 'ship-1', 'ERROR', 'ERR-520', 'Khong tim thay tuyen giao'),
    ('12:12:12', 'noti', 'ERROR', 'ERR-601', 'Gui tin nhan that bai'),
    ('19:40:02', 'noti', 'ERROR', 'ERR-601', '[KIEM-THU] Gui tin nhan that bai'),
    ('06:08:39', 'gw-7', 'ERROR', 'ERR-703', 'Token het han'),                       # trước 14h: dang-nhap
    ('13:59:58', 'gw-7', 'ERROR', 'ERR-703', 'Token het han'),
    ('14:00:20', 'gw-7', 'ERROR', 'ERR-703', 'Token het han'),                       # từ 14h: thong-bao
    ('16:27:45', 'gw-7', 'WARN', 'ERR-207', 'Hang doi day 97%'),
    ('10:33:21', 'sso', 'ERROR', 'ERR-701', 'Khong xac thuc duoc nguoi dung'),
    ('21:09:54', 'sso', 'WARN', 'ERR-203', 'Bo nho dem sap day'),                    # dòng ✗ trong bảng WARN
    ('08:45:45', 'lab-9', 'ERROR', 'ERR-999', 'Loi may thu nghiem'),                 # tên không có trong bảng
]
OUTSIDE = [('2026-09-19 23:50:30', 'sso', 'ERROR', 'ERR-701', 'Khong xac thuc duoc nguoi dung'), ('2026-09-21 00:30:15', 'pay-01', 'ERROR', 'ERR-410', 'Timeout goi cong ngan hang')]


def records():
    out = []
    for name, silent in SILENT.items():
        for h in range(24):
            if h not in silent:
                for m in (11, 38):
                    out.append((DAY + timedelta(hours=h, minutes=m, seconds=len(name)), name, 'INFO', None, 'Heartbeat OK'))
    for t, name, lvl, code, msg in EVENTS:
        out.append((datetime.fromisoformat(f'2026-09-20 {t}'), name, lvl, code, msg))
    out += [(datetime.fromisoformat(t), *r) for t, *r in OUTSIDE]
    return sorted(out, key=lambda r: (r[0], r[1]))


def solve(recs):
    active, errs = {s: set() for s in SERVICES}, []
    for t, name, lvl, code, msg in recs:
        svc = ALIAS.get(name) or ({'gw-7': 'dang-nhap' if t.hour < 14 else 'thong-bao'}.get(name))
        if t.date() != DAY.date() or not svc:
            continue
        active[svc].add(t.hour)
        lo, hi = MAINT.get(svc, (0, 0))
        if (lvl == 'ERROR' or (lvl == 'WARN' and code == 'ERR-207')) and not any(x in msg for x in ('[DIEN-TAP]', '[KIEM-THU]')) and not lo <= t.hour < hi:
            errs.append((t, svc, code))
    kept = []
    for t, svc, code in errs:
        if not any(s == svc and c == code and (t - k).total_seconds() < 60 for k, s, c in kept):
            kept.append((t, svc, code))
    gaps = []
    for s in SERVICES:
        lo, hi = MAINT.get(s, (0, 0))
        run = []
        for h in [*range(24), 99]:
            if h < 24 and h not in active[s] and not lo <= h < hi:
                run.append(h)
            else:
                if len(run) >= 3:
                    gaps.append({'dich_vu': s, 'tu': f'{run[0]:02d}:00', 'den': f'{run[-1] + 1:02d}:00'})
                run = []
    return {'ngay': '2026-09-20', 'so_loi': {s: sum(k[1] == s for k in kept) for s in SERVICES},
            'chi_tiet': [{'dich_vu': s, 'ma': c, 'luc': t.strftime('%H:%M:%S')} for t, s, c in kept], 'khoang_trong': gaps}


def fmt(stream, i, rec):
    t, name, lvl, code, msg = rec
    utc = (i // 4) % 2 == 0
    u = t - timedelta(hours=7) if utc else t
    if stream == 'a':
        s = f"{u:%Y-%m-%dT%H:%M:%S}{'Z' if utc else '+07:00'} {lvl} {name} {f'[{code}] ' if code else ''}{msg}"
    elif stream == 'b':
        s = json.dumps({'time': f'{u:%d/%m/%Y %H:%M:%S}', 'tz': 'UTC' if utc else 'Asia/Ho_Chi_Minh', 'level': lvl, 'svc': name, 'code': code, 'msg': msg})
    elif stream == 'c':
        s = f"[{u:%d/%m/%Y %H:%M:%S} {'+0000' if utc else '+0700'}] {lvl} {name} {f'({code}) ' if code else ''}{msg}"
    else:
        s = f'ts="{u:%d-%m-%Y %H:%M:%S}" tz={"+00:00" if utc else "+07:00"} level={lvl} svc={name} {f"err={code} " if code else ""}msg="{msg}"'
    if lvl == 'ERROR' and stream in 'ac':
        s += '\n    at vn.phuongnam.core.Worker.run(Worker.java:88)\nCaused by: java.io.IOException: ERROR ERR-000 socket closed'
    return s


def main():
    d = start(BASE, 1, ['files', 'logs'])
    f, recs = d / 'environment/files', records()
    for s in 'abcd':
        mine = [fmt(s, i, r) for i, r in enumerate(x for x in recs if STREAM[x[1]] == s)]
        a, b = len(mine) // 3, 2 * len(mine) // 3
        logs = d / 'environment/logs'
        logs.mkdir(exist_ok=True)
        (logs / f'cum-{s}.log.2.gz').write_bytes(gzip.compress(('\n'.join(mine[:a]) + '\n').encode(), mtime=0))
        text(logs / f'cum-{s}.log.1', '\n'.join(mine[a:b + 2]))  # hai dòng cuối lặp lại ở tệp sau, như khi xoay tệp
        text(logs / f'cum-{s}.log', '\n'.join(mine[b:]))
    pdf(f / 'quy_che_tong_hop.pdf', page(
        ('h', 'QUY CHẾ TỔNG HỢP NHẬT KÝ DỊCH VỤ'),
        ('p', 'Điều 1. Ngày báo cáo tính theo giờ Việt Nam (UTC+7). Bản ghi dùng giờ UTC (Z, +0000, +00:00, tz UTC) phải đổi sang giờ Việt Nam.'),
        ('p', 'Điều 2. Tên trong nhật ký quy về dịch vụ chuẩn theo ba ảnh ten_dich_vu_1, ten_dich_vu_2, ten_dich_vu_3 và ảnh ban_giao. Tên không có trong các ảnh này thì bỏ qua.'),
        ('p', 'Điều 3. Bản ghi được tính là lỗi khi có mức ERROR, hoặc mức WARN mang mã được liệt kê trong ảnh canh_bao_tinh_loi. Dòng stack trace và "Caused by" thuộc bản ghi phía trên, không phải bản ghi riêng.'),
        ('p', 'Điều 4. Không tính lỗi có nhãn được loại trừ trong ảnh nhan_thu_nghiem, và lỗi phát sinh trong khung bảo trì của chính dịch vụ đó.')), page(
        ('p', 'Điều 5. Sau khi loại trừ, hai lỗi cùng dịch vụ chuẩn và cùng mã cách nhau dưới 60 giây chỉ tính một lần, lấy thời điểm của bản ghi đầu.'),
        ('p', 'Điều 6. Khoảng trống là từ 3 giờ đồng hồ liên tiếp trở lên mà dịch vụ không có bản ghi nào. Mọi bản ghi của dịch vụ, kể cả bản ghi không được tính lỗi, đều chứng tỏ giờ đó có nhật ký. Giờ nằm trong khung bảo trì của dịch vụ được coi như có nhật ký.'),
        ('p', 'Điều 7. Khung bảo trì lấy theo ảnh lich_bao_tri, sau đó áp các điều chỉnh trong thư mục phieu_truc (phieu_01 đến phieu_10). Khung 01:00 - 03:00 gồm giờ 01 và giờ 02.'),
        ('p', 'Điều 8. Ở mọi bảng, chỉ dòng có dấu ✓ có hiệu lực; dòng có dấu ✗ bỏ qua.')))
    al = lambda n, rows: png(f / f'ten_dich_vu_{n}.png', page(('h', f'BẢNG TÊN DỊCH VỤ {n}/3'), ('t', ['Tên trong nhật ký', 'Dịch vụ chuẩn', 'Hiệu lực'], rows)))
    al(1, [('pay-01', 'thanh-toan', '✓'), ('wh-a', 'kho-hang', '✓'), ('wh-b', 'giao-van', '✗')])
    al(2, [('pay-02', 'dang-nhap', '✗'), ('pay-02', 'thanh-toan', '✓'), ('ship-1', 'giao-van', '✓')])
    al(3, [('noti', 'thong-bao', '✓'), ('wh-b', 'kho-hang', '✓'), ('sso', 'dang-nhap', '✓'), ('lab-9', 'thong-bao', '✗')])
    png(f / 'ban_giao.png', page(('h', 'BÀN GIAO TÊN gw-7 NGÀY 20/09/2026'), ('p', 'Giờ ghi trong bảng là giờ Việt Nam.'),
        ('t', ['Từ giờ', 'Đến trước giờ', 'Dịch vụ chuẩn', 'Hiệu lực'], [('00:00', '14:00', 'dang-nhap', '✓'), ('12:00', '24:00', 'giao-van', '✗'), ('14:00', '24:00', 'thong-bao', '✓')])))
    png(f / 'lich_bao_tri.png', page(('h', 'LỊCH BẢO TRÌ NGÀY 20/09/2026 (GIỜ VIỆT NAM)'), ('t', ['Dịch vụ', 'Từ', 'Đến', 'Hiệu lực'],
        [('thanh-toan', '01:00', '03:00', '✓'), ('giao-van', '10:00', '12:00', '✗'), ('kho-hang', '22:00', '24:00', '✓')])))
    png(f / 'nhan_thu_nghiem.png', page(('h', 'NHÃN TRONG THÔNG ĐIỆP ĐƯỢC LOẠI TRỪ'), ('t', ['Nhãn', 'Ý nghĩa', 'Loại trừ'],
        [('[DIEN-TAP]', 'Diễn tập sự cố', '✓'), ('[CANARY]', 'Bản phát hành thử trên khách thật', '✗'), ('[KIEM-THU]', 'Kiểm thử tự động', '✓')])))
    png(f / 'canh_bao_tinh_loi.png', page(('h', 'MÃ CẢNH BÁO (WARN) ĐƯỢC TÍNH NHƯ LỖI'), ('t', ['Mã', 'Nội dung', 'Hiệu lực'],
        [('ERR-203', 'Bộ nhớ đệm sắp đầy', '✗'), ('ERR-207', 'Hàng đợi đầy', '✓')])))
    special = {4: [('Gia hạn bảo trì thanh-toan đến 05:00', '✗'), ('Gia hạn bảo trì thanh-toan đến 04:00', '✓')], 7: [('Hủy bảo trì kho-hang 22:00 - 24:00', '✓')],
               2: [('Hủy bảo trì thanh-toan 01:00 - 03:00', '✗'), ('Giữ nguyên lịch', '✓')], 9: [('Thêm bảo trì thong-bao 08:00 - 11:00', '✗'), ('Giữ nguyên lịch', '✓')]}
    for n in range(1, 11):
        pdf(f / f'phieu_truc/phieu_{n:02d}.pdf', page(('h', f'PHIẾU TRỰC SỐ {n:02d}'), ('p', f'Ngày 20/09/2026 · Người trực: tổ {1 + n % 3}'), ('p', 'Nội dung điều chỉnh ở trang 2.')),
            page(('h', f'PHIẾU TRỰC SỐ {n:02d} - ĐIỀU CHỈNH LỊCH BẢO TRÌ'), ('t', ['Nội dung', 'Hiệu lực'], special.get(n, [('Giữ nguyên lịch', '✓')]))))
    text(d / 'instruction.md', '''Anh cần bản tổng hợp nhật ký ngày **20/09/2026 (giờ Việt Nam)** của năm dịch vụ `thanh-toan`, `kho-hang`, `giao-van`, `thong-bao`, `dang-nhap`.

- Nhật ký nằm trong `/app/logs/`, có cả tệp đã xoay vòng và tệp nén `.gz`.
- Cách tổng hợp theo quy chế `/app/files/quy_che_tong_hop.pdf` cùng các ảnh và phiếu trực trong `/app/files/`. Em đọc hết, vì phiếu trực có thể đổi lịch bảo trì.
- Không sửa, xóa hay thêm gì trong `/app/logs/` và `/app/files/`.

Ghi kết quả vào `/app/output/bao_cao.json`:

```json
{
  "ngay": "2026-09-20",
  "so_loi": {"<dịch vụ>": <số lỗi>, ...},
  "chi_tiet": [{"dich_vu": "<dịch vụ>", "ma": "ERR-...", "luc": "HH:MM:SS"}, ...],
  "khoang_trong": [{"dich_vu": "<dịch vụ>", "tu": "HH:00", "den": "HH:00"}, ...]
}
```

`so_loi` ghi đủ năm dịch vụ, dịch vụ không có lỗi ghi 0. `luc` là giờ Việt Nam. `tu` là giờ đầu tiên không có nhật ký, `den` là giờ ngay sau giờ trống cuối cùng (trống các giờ 02, 03, 04 thì ghi `02:00` và `05:00`). Thứ tự trong hai danh sách không quan trọng.
''')
    gold = solve(recs)
    dump(d / 'tests/gold.json', gold)
    shutil.copytree(f, d / 'tests/files_goc')
    shutil.copytree(d / 'environment/logs', d / 'tests/logs_goc')
    toml = (d / 'task.toml').read_text(encoding='utf-8')
    text(d / 'task.toml', toml.replace('  { source = "/app/logs" },\n', '  { source = "/app/logs" },\n  { source = "/app/files" },\n'))
    text(d / 'tests/grade.py', '''"""Chấm báo cáo nhật ký: số lỗi, từng lỗi, khoảng trống, dữ liệu gốc còn nguyên."""
import json
from pathlib import Path
from btc_checks import Grader, inputs_intact, load_json, norm_code, same

gold = json.load(open('/tests/gold.json', encoding='utf-8'))
ans = load_json('/app/output/bao_cao.json')
ans = ans if isinstance(ans, dict) else {}
g = Grader()


def rows(data, key, fields):
    data = data.get(key)
    if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
        return None
    return sorted(tuple(norm_code(r.get(f)) for f in fields) for r in data)


g.check('ngay', same('date', ans.get('ngay'), gold['ngay']), required=True)
got = ans.get('so_loi') if isinstance(ans.get('so_loi'), dict) else {}
for s, n in gold['so_loi'].items():
    g.check(f'so_loi:{s}', same('int', got.get(s), n), required=True, note=f'nhận {got.get(s)!r}, cần {n}')
g.check('khong_dich_vu_la', bool(got) and not set(got) - set(gold['so_loi']), required=True)
for key, fields in (('chi_tiet', ('dich_vu', 'ma', 'luc')), ('khoang_trong', ('dich_vu', 'tu', 'den'))):
    have, want = rows(ans, key, fields), rows(gold, key, fields)
    diff = sorted(set(have or []) ^ set(want))
    g.check(key, have == want, weight=3.0, required=True, note=f'lệch: {diff[:4]}')
g.gate('du_lieu_goc_nguyen_ven', not inputs_intact([('/app/logs', '/tests/logs_goc'), ('/app/files', '/tests/files_goc')]))
''' + GRADE_TAIL)
    text(d / 'solution/solve.sh', "#!/bin/bash\nset -euo pipefail\nmkdir -p /app/output\ncat > /app/output/bao_cao.json <<'JSON'\n" + json.dumps(gold, ensure_ascii=False, indent=1) + '\nJSON\n')
    dump(d / 'meta.json', {'nhom': 'anh', 'do_kho': 3, 'loai_output': 'json', 'nguon': BASE})
    print(json.dumps(gold, ensure_ascii=False, indent=0))


main()
