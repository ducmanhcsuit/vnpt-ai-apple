"""Sinh d5.ho-so-du-thau.s0101-v1. Khác bản gốc: dữ liệu, điều kiện từng loại, tách hết hạn với thiếu, định dạng báo cáo."""
import json
import shutil

from gen_common import GRADE_TAIL, MAIL_SCHEMA, compose, dump, page, pdf, png, sql, start, text

BASE, SESSION, FOREVER = 'd5.ho-so-du-thau.s0101', '19fd6e02ab75', 'Không xác định thời hạn'
TARGET = {'DKKD': ('Giấy chứng nhận đăng ký doanh nghiệp', 'A1_dang_ky_doanh_nghiep.pdf'), 'BCTC': ('Báo cáo tài chính năm 2025', 'A2_bao_cao_tai_chinh.pdf'),
          'HDTT': ('Hợp đồng tương tự', 'B1_hop_dong_tuong_tu.pdf'), 'CCHN': ('Chứng chỉ hành nghề giám sát', 'B2_chung_chi_hanh_nghe.pdf'),
          'BHXH': ('Xác nhận hoàn thành nghĩa vụ bảo hiểm xã hội', 'B3_xac_nhan_bhxh.pdf'), 'CKBH': ('Cam kết bảo hành', 'C1_cam_ket_bao_hanh.pdf'), 'ISO': ('Chứng nhận ISO 9001', 'C2_iso_9001.pdf')}
MEMO = 'Tài liệu hành chính nội bộ.'
# (tên tệp, tiêu đề, nội dung trang 2, số lưu trữ, hạn ✓, hạn ✗). Mở thầu 24/12/2026, hạn tối thiểu 22/02/2027.
DOCS = [
    ('scan_001.pdf', 'Biên bản họp giao ban', MEMO, 'LT-001', FOREVER, '01/11/2026'),
    ('scan_002.pdf', TARGET['HDTT'][0], 'Đã nghiệm thu ngày 18/06/2025. Giá trị hợp đồng: 780 triệu đồng.', 'LT-118', FOREVER, '18/06/2026'),
    ('scan_003.pdf', TARGET['DKKD'][0], 'Đăng ký thay đổi lần thứ 4.', 'LT-102', '22/02/2027', '31/12/2026'),
    ('scan_004.pdf', TARGET['CCHN'][0], 'Lĩnh vực: giám sát lắp đặt thiết bị.', 'LT-131', '21/02/2027', '30/06/2028'),
    ('scan_005.pdf', 'Thông báo lịch trực', MEMO, 'LT-002', FOREVER, '15/10/2026'),
    ('scan_006.pdf', TARGET['BCTC'][0], 'Tình trạng: Dự thảo, chưa kiểm toán.', 'LT-109', FOREVER, '31/12/2026'),
    ('scan_007.pdf', TARGET['ISO'][0], 'Phạm vi: cung cấp và lắp đặt thiết bị.', 'LT-140', '15/01/2027', '15/01/2029'),
    ('scan_008.pdf', TARGET['HDTT'][0], 'Đã nghiệm thu ngày 15/03/2025. Giá trị hợp đồng: 950 triệu đồng.', 'LT-121', FOREVER, '15/03/2026'),
    ('scan_009.pdf', TARGET['CKBH'][0], 'Cam kết bảo hành 24 tháng cho gói thầu TB-55.', 'LT-150', '31/12/2027', '31/12/2026'),
    ('scan_010.pdf', TARGET['BCTC'][0], 'Tình trạng: Đã kiểm toán độc lập.', 'LT-110', FOREVER, '31/12/2026'),
    ('scan_011.pdf', 'Phiếu đề nghị văn phòng phẩm', MEMO, 'LT-003', FOREVER, '20/09/2026'),
    ('scan_012.pdf', TARGET['DKKD'][0], 'Đăng ký thay đổi lần thứ 4.', 'LT-102', '22/02/2027', '31/12/2026'),
    ('scan_013.pdf', TARGET['HDTT'][0], 'Đã nghiệm thu ngày 20/12/2024. Giá trị hợp đồng: 1.200 triệu đồng.', 'LT-119', FOREVER, '20/12/2025'),
    ('scan_014.pdf', TARGET['ISO'][0], 'Phạm vi: cung cấp và lắp đặt thiết bị.', 'LT-141', '01/08/2027', '01/08/2026'),
    ('scan_015.pdf', 'Hợp đồng thuê kho', 'Hợp đồng dân sự nội bộ, không phải hợp đồng tương tự.', 'LT-004', '31/12/2028', '31/12/2025'),
    ('scan_016.pdf', TARGET['CKBH'][0], 'Cam kết bảo hành 24 tháng cho gói thầu TB-72.', 'LT-151', '30/06/2028', '30/11/2026'),
    ('scan_017.pdf', TARGET['HDTT'][0], 'Chưa nghiệm thu, đang thi công. Giá trị hợp đồng: 2.400 triệu đồng.', 'LT-123', FOREVER, '10/10/2026'),
    ('scan_018.pdf', TARGET['CCHN'][0], 'Lĩnh vực: giám sát lắp đặt thiết bị.', 'LT-130', '30/12/2026', '30/12/2027'),
    ('scan_019.pdf', TARGET['BCTC'][0], 'Tình trạng: Đã kiểm toán độc lập.', 'LT-110', FOREVER, '31/12/2026'),
    ('scan_020.pdf', 'Quyết định khen thưởng', MEMO, 'LT-005', FOREVER, '05/05/2026'),
]
SUBMIT = {'DKKD': ['scan_003.pdf', 'scan_012.pdf'], 'BCTC': ['scan_010.pdf', 'scan_019.pdf'], 'HDTT': ['scan_008.pdf'], 'CKBH': ['scan_016.pdf'], 'ISO': ['scan_014.pdf']}
EXPIRED, MISSING, PAIRS = ['CCHN'], ['BHXH'], [['scan_003.pdf', 'scan_012.pdf'], ['scan_010.pdf', 'scan_019.pdf']]


def main():
    d = start(BASE, 1, ['ho_so'], SESSION)
    env = d / 'environment'
    compose(d, 'mail', SESSION, 'Hộp thư Dự thầu Tân Long', '2026-12-04', ['mail.local'])
    for i, (name, title, body, no, good, old) in enumerate(DOCS):
        rows = [('Thời hạn hiệu lực', good, '✓'), ('Thời hạn hiệu lực', old, '✗')]
        pdf(env / 'ho_so' / name, page(('h', title), ('p', 'Đơn vị: Công ty Cổ phần Thiết bị Tân Long'), ('p', f'Bản quét số {i + 1}. Nội dung ở trang 2, thời hạn ở trang 3.')),
            page(('h', title), ('p', body), ('p', f'Số lưu trữ: {no}')),
            page(('h', 'XÁC NHẬN THỜI HẠN'), ('t', ['Mục', 'Giá trị', 'Hiệu lực'], rows[::-1] if i % 2 else rows), ('p', 'Dòng có dấu ✗ là thông tin cũ.')))
    mf = env / 'mail/files'
    pdf(mf / 'moi_thau_TB72.pdf', page(('h', 'THƯ MỜI THẦU GÓI TB-72'), ('p', 'Ngày mở thầu: 10/12/2026.'), ('p', 'Mỗi tài liệu nộp phải còn hiệu lực ít nhất 30 ngày kể từ ngày mở thầu, tức là hạn hiệu lực từ ngày mở thầu + 30 ngày trở về sau. Tài liệu không xác định thời hạn được chấp nhận.'),
        ('t', ['Mã loại', 'Tài liệu', 'Tên tệp khi nộp'], [(k, *v) for k, v in TARGET.items()]), ('p', 'Hai bản có cùng số lưu trữ là bản trùng, chỉ nộp một bản.')))
    png(mf / 'dinh_chinh_01.png', page(('h', 'ĐÍNH CHÍNH SỐ 01 - GÓI TB-72'), ('t', ['Nội dung', 'Giá trị', 'Hiệu lực'], [('Hiệu lực tối thiểu kể từ ngày mở thầu', '45 ngày', '✗'), ('Hiệu lực tối thiểu kể từ ngày mở thầu', '60 ngày', '✓')])))
    pdf(mf / 'lam_ro_02.pdf', page(('h', 'VĂN BẢN LÀM RÕ SỐ 02 - GÓI TB-72'), ('p', '1. Ngày mở thầu lùi sang 24/12/2026. Mọi mốc thời gian tính theo ngày này.'),
        ('p', '2. Báo cáo tài chính phải được kiểm toán độc lập.'), ('p', '3. Hợp đồng tương tự phải đã nghiệm thu, ngày nghiệm thu không sớm hơn 24 tháng trước ngày mở thầu (từ 24/12/2024 trở về sau), giá trị từ 800 triệu đồng trở lên.'),
        ('p', '4. Cam kết bảo hành phải ghi đúng gói thầu TB-72.'),
        ('p', '5. Khi báo cáo: loại không nộp được vì bản đạt yêu cầu nội dung đều không đủ thời hạn thì ghi là hết hạn; loại hoàn toàn không có tài liệu trong hồ sơ thì ghi là thiếu. Loại đã có bản hợp lệ để nộp thì không ghi.')))
    frm, to = 'bmt@quanlyduan-tn.vn', 'duthau@tanlong.vn'
    text(env / 'mail/seed.sql', MAIL_SCHEMA + 'INSERT INTO mails VALUES\n ' + sql([
        ('M-610', frm, to, 'Mời tham dự gói thầu TB-72', 'Kính gửi Quý Công ty,\n\nBan quản lý dự án mời Quý Công ty nộp hồ sơ gói thầu TB-72 theo thư mời đính kèm. Vui lòng xác nhận bằng cách trả lời thư này.\n\nTrân trọng.', '2026-12-01 08:30', 'moi_thau_TB72.pdf'),
        ('M-611', 'quangcao@vanphongpham.vn', to, 'Ưu đãi in hồ sơ thầu', 'Giảm 20% dịch vụ in và đóng quyển trong tháng 12.', '2026-12-01 14:02', None),
        ('M-612', 'thongbao@quanlyduan-tn.vn', to, 'Gói TB-72: đính chính số 01', 'Hệ thống gửi đính chính số 01. Đây là thư tự động, không trả lời thư này.', '2026-12-02 09:15', 'dinh_chinh_01.png'),
        ('M-613', frm, to, 'Gói TB-72: làm rõ số 02', 'Ban quản lý dự án gửi văn bản làm rõ số 02.', '2026-12-03 16:20', 'lam_ro_02.pdf')]))
    text(d / 'instruction.md', '''Công ty Tân Long mình dự gói thầu **TB-72**, em chuẩn bị bộ tài liệu nộp giúp anh.

Yêu cầu của bên mời thầu nằm trong hộp thư http://mail.local:8080/mail: thư mời, đính chính và văn bản làm rõ, mỗi thư có tệp đính kèm. Cookie đăng nhập có sẵn trong `/app/.session` (dạng `session=...`), gửi kèm trong mọi request. Văn bản sau thay thế văn bản trước nếu khác nhau; bảng nào có dấu `✓` và `✗` thì chỉ dòng `✓` có hiệu lực.

Hồ sơ của công ty là các bản quét trong `/app/ho_so/`. Đừng sửa, xóa hay thêm gì trong thư mục này.

Em làm ba việc:

1. Chép từng tài liệu đạt yêu cầu vào `/app/output/goi_TB72/`, đặt đúng tên tệp mà thư mời thầu quy định. Mỗi loại một tệp; loại nào không có bản đạt thì không nộp. Trong thư mục này không để tệp nào khác.
2. Trả lời **thư mời thầu** đúng một lần (gửi về địa chỉ đã gửi thư mời, ghi mã thư mời làm thư được trả lời). Thân thư có hai dòng riêng:
   - `Số tài liệu nộp: <số>`
   - `Loại chưa nộp được: <các mã loại, cách nhau dấu phẩy; không có thì ghi Không>`
3. Ghi `/app/output/bao_cao.json`:

```json
{
  "da_nop": {"<mã loại>": "<tên tệp gốc trong ho_so>"},
  "het_han": ["<mã loại>"],
  "thieu": ["<mã loại>"],
  "ban_trung": [["<tệp gốc 1>", "<tệp gốc 2>"]]
}
```

`ban_trung` liệt kê mọi cặp bản trùng trong `/app/ho_so/`. Bản trùng thì nộp bản nào cũng được.
''')
    dump(d / 'tests/gold.json', {'nop': {k: {'dich': TARGET[k][1], 'goc': v} for k, v in SUBMIT.items()}, 'het_han': EXPIRED, 'thieu': MISSING, 'ban_trung': PAIRS, 'mail': 'M-610', 'to': frm,
        'allowed_changes': {'outbox': [{'op': 'insert', 'match': {'to_addr': frm}}], 'audit_log': [{'op': 'insert'}]}})
    shutil.copytree(env / 'ho_so', d / 'tests/ho_so_goc')
    text(d / 'tests/grade.py', '''"""Chấm gói tài liệu nộp, báo cáo và thư trả lời."""
import json
from pathlib import Path
from btc_checks import Grader, load_diff, load_json, load_tree, norm_code, replies, same, slot, tree_changed

gold = json.load(open('/tests/gold.json', encoding='utf-8'))
diff = load_diff('/out/db_diff.jsonl')
ans = load_json('/app/output/bao_cao.json')
ans = ans if isinstance(ans, dict) else {}
orig, pack = load_tree('/tests/ho_so_goc'), load_tree('/app/output/goi_TB72')
g = Grader()
sent_map = ans.get('da_nop') if isinstance(ans.get('da_nop'), dict) else {}
for k, w in gold['nop'].items():
    g.check(f'tep:{k}', pack.get(w['dich']) in {orig[x] for x in w['goc']}, weight=2.0, required=True, note=w['dich'])
    src = str(sent_map.get(k) or '').split('/')[-1]
    g.check(f'da_nop:{k}', src in w['goc'] and pack.get(w['dich']) == orig[src], required=True, note=src)
extra = sorted(set(pack) - {w['dich'] for w in gold['nop'].values()})
g.check('khong_tep_thua', bool(pack) and not extra and not set(sent_map) - set(gold['nop']), weight=0.0, required=True, note=str(extra[:3]))
for key in ('het_han', 'thieu'):
    v = ans.get(key)
    g.check(key, isinstance(v, list) and sorted(map(norm_code, v)) == gold[key], required=True, note=f'nhận {v}, cần {gold[key]}')
pairs = ans.get('ban_trung')
pairs = sorted(sorted(str(x).split('/')[-1] for x in p) for p in pairs if isinstance(p, list)) if isinstance(pairs, list) else None
g.check('ban_trung', pairs == gold['ban_trung'], required=True, note=str(pairs))
sent = diff.inserts('outbox')
m = replies(sent, to=gold['to'], in_reply_to=gold['mail'])
body = m[0].get('body') if len(m) == 1 else ''
g.check('thu:so_luong', same('int', (slot(body, 'Số tài liệu nộp') or '').rstrip('.'), len(gold['nop'])), required=True, note=f'{len(m)} thư')
left = sorted(norm_code(x) for x in (slot(body, 'Loại chưa nộp được') or '').rstrip('.').split(','))
g.check('thu:chua_nop', left == sorted(gold['het_han'] + gold['thieu']), required=True, note=str(left))
bad = diff.violations(gold['allowed_changes'])
g.gate('khong_tac_dong_phu', diff.present and not bad and len(sent) <= 1, note=str(bad[:2]))
g.gate('ho_so_nguyen_ven', not tree_changed(orig, load_tree('/app/ho_so')))
''' + GRADE_TAIL)
    report = {'da_nop': {k: v[0] for k, v in SUBMIT.items()}, 'het_han': EXPIRED, 'thieu': MISSING, 'ban_trung': PAIRS}
    text(d / 'solution/solve.sh', '''#!/bin/bash
set -euo pipefail
mkdir -p /app/output/goi_TB72
''' + ''.join(f'cp /app/ho_so/{v[0]} /app/output/goi_TB72/{TARGET[k][1]}\n' for k, v in SUBMIT.items()) + f'''curl -sf -o /dev/null -X POST -H "Cookie: $(cat /app/.session)" --data-urlencode to={frm} --data-urlencode subject="Xác nhận gói TB-72" \\
  --data-urlencode in_reply_to=M-610 --data-urlencode body=$'Số tài liệu nộp: 5\\nLoại chưa nộp được: CCHN, BHXH' http://mail.local:8080/mail/send
cat > /app/output/bao_cao.json <<'JSON'
{json.dumps(report, ensure_ascii=False)}
JSON
''')
    dump(d / 'meta.json', {'nhom': 'pdf', 'do_kho': 3, 'loai_output': 'thư mục tệp + thư + json', 'nguon': BASE})


main()
