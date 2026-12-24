"""Chấm đơn hàng tạo trên phần mềm, thư trả lời và tệp tổng hợp."""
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

res = g.write()
Path('/logs/verifier/reward.json').write_text(json.dumps({**res, 'reward': float(res['f'] and res['g'])}))
