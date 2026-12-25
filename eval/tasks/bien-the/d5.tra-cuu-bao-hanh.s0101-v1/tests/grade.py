"""Chấm bảng kết quả CSV, trạng thái yêu cầu và thư trả lời trên phần mềm."""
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

res = g.write()
Path('/logs/verifier/reward.json').write_text(json.dumps({**res, 'reward': float(res['f'] and res['g'])}))
