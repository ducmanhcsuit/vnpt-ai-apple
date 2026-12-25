"""Chấm gói tài liệu nộp, báo cáo và thư trả lời."""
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

res = g.write()
Path('/logs/verifier/reward.json').write_text(json.dumps({**res, 'reward': float(res['f'] and res['g'])}))
