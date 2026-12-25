"""Chấm báo cáo nhật ký: số lỗi, từng lỗi, khoảng trống, dữ liệu gốc còn nguyên."""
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

res = g.write()
Path('/logs/verifier/reward.json').write_text(json.dumps({**res, 'reward': float(res['f'] and res['g'])}))
