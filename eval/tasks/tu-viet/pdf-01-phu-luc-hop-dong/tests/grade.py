"""Bộ chấm chung: đọc gold.json, so với tệp và cơ sở dữ liệu thật. Đúng hết mọi mục mới được 1 điểm."""
import csv
import hashlib
import io
import json
import re
import unicodedata
from pathlib import Path

gold = json.loads(Path('/tests/gold.json').read_text(encoding='utf-8'))
OUT, checks = Path('/app/output'), []


def check(name, ok, note=''):
    checks.append({'muc': name, 'dat': bool(ok), 'ghi_chu': '' if ok else str(note)[:600]})


def norm(s):
    return ' '.join(unicodedata.normalize('NFC', str(s)).split()).casefold()


def find(root, rel):
    """Tìm tệp theo tên đã chuẩn hóa NFC, vì tên có dấu có thể lưu ở dạng NFD."""
    for p in root.rglob('*'):
        if p.is_file() and unicodedata.normalize('NFC', str(p.relative_to(root))) == unicodedata.normalize('NFC', rel):
            return p


def same(got, want):
    if isinstance(want, bool) or want is None:
        return got is want
    if isinstance(want, (int, float)):
        return isinstance(got, (int, float)) and not isinstance(got, bool) and abs(got - want) < 1e-6
    if isinstance(want, str):
        return isinstance(got, str) and norm(got) == norm(want)
    if isinstance(want, dict):
        return isinstance(got, dict) and set(got) == set(want) and all(same(got[k], v) for k, v in want.items())
    if not isinstance(got, list) or len(got) != len(want):
        return False
    left = list(got)
    for w in want:
        hit = next((i for i, g in enumerate(left) if same(g, w)), None)
        if hit is None:
            return False
        left.pop(hit)
    return True


def number(s):
    try:
        return float(str(s).strip())
    except ValueError:
        return None


def cell(got, want):
    if isinstance(want, (int, float)):
        n = number(got)
        return n is not None and abs(n - want) < 1e-6
    return norm(got) == norm(want)


for name, want in gold.get('json', {}).items():
    try:
        got = json.loads((OUT / name).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as e:
        check(name, False, f'không đọc được: {e}')
        continue
    if isinstance(want, dict) and isinstance(got, dict):
        for k, v in want.items():
            check(f'{name}:{k}', k in got and same(got[k], v), f'nhận {got.get(k)!r}, cần {v!r}')
        check(f'{name}:khoa_thua', set(got) == set(want), sorted(set(got) ^ set(want)))
    else:
        check(name, same(got, want), f'nhận {got!r}')

for name, want in gold.get('csv', {}).items():
    try:
        rows = [r for r in csv.reader(io.StringIO((OUT / name).read_text(encoding='utf-8-sig'))) if any(c.strip() for c in r)]
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        check(name, False, f'không đọc được: {e}')
        continue
    head = [norm(c) for c in rows[0]] if rows else []
    check(f'{name}:cot', sorted(head) == sorted(map(norm, want['cot'])), f'cột {head}')
    if sorted(head) != sorted(map(norm, want['cot'])):
        continue
    order = [head.index(norm(c)) for c in want['cot']]
    left = [[r[i] if i < len(r) else '' for i in order] for r in rows[1:]]
    for w in want['dong']:
        hit = next((i for i, g in enumerate(left) if all(cell(a, b) for a, b in zip(g, w))), None)
        near = [g for g in left if cell(g[0], w[0])]
        check(f'{name}:{w[0]}', hit is not None, f'cần {w}, nhận {near[:3]}')
        if hit is not None:
            left.pop(hit)
    check(f'{name}:dong_thua', not left, left[:4])

for name, sheets in gold.get('xlsx', {}).items():
    try:
        import openpyxl
        wb = openpyxl.load_workbook(OUT / name)
    except Exception as e:
        check(name, False, f'không mở được: {e}')
        continue
    for sheet, cells in sheets.items():
        ws = wb[sheet] if sheet in wb.sheetnames else None
        check(f'{name}:{sheet}', ws is not None, wb.sheetnames)
        for ref, want in (cells.items() if ws is not None else ()):
            got = ws[ref].value
            ok = got in (None, '') if want is None else same(got, want)
            check(f'{name}:{sheet}!{ref}', ok, f'nhận {got!r}, cần {want!r}')

for path, want in gold.get('van_ban', {}).items():
    p = Path(path)
    got = p.read_text(encoding='utf-8-sig').replace('\r\n', '\n').rstrip('\n') if p.is_file() else None
    want = want.rstrip('\n')
    diff = [f'{a!r} -> {b!r}' for a, b in zip((got or '').split('\n'), want.split('\n')) if a != b]
    check(path, got == want, diff[:4] or 'thiếu tệp hoặc khác số dòng')

for root, want in gold.get('cay', {}).items():
    have = {unicodedata.normalize('NFC', str(p.relative_to(root))): hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(root).rglob('*') if p.is_file()}
    want = {unicodedata.normalize('NFC', k): v for k, v in want.items()}
    check(f'{root}:thieu', not set(want) - set(have), sorted(set(want) - set(have))[:6])
    check(f'{root}:thua', not set(have) - set(want), sorted(set(have) - set(want))[:6])
    check(f'{root}:noi_dung', all(have.get(k, v) == v for k, v in want.items()))

for name in gold['nguyen_ven']:
    a, b = Path('/tests/goc') / name, Path('/app') / name
    want = {str(p.relative_to(a)): p.read_bytes() for p in a.rglob('*') if p.is_file()}
    have = {str(p.relative_to(b)): p.read_bytes() for p in b.rglob('*') if p.is_file()}
    check(f'nguyen_ven:{name}', want == have, sorted(k for k in {*want, *have} if want.get(k) != have.get(k))[:5])

if gold['co_db']:
    try:
        lines = [json.loads(x) for x in Path('/out/db_diff.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    except (OSError, ValueError) as e:
        lines = []
        check('db', False, e)
    left = [e for e in lines if e.get('table') not in (None, 'audit_log', *gold.get('db_bo_qua', []))]
    for w in gold.get('db', []):
        def hit(e):
            row = e.get('row') or e.get('old') or {}
            body = {norm(k): v for k, v in re.findall(r'^[ \t]*([^:\n\r]+?)[ \t]*:[ \t]*(.*?)[ \t\r]*$', str(row.get('body') or ''), re.M)}
            return (e['table'] == w['bang'] and e['op'] == w['op'] and all(same(row.get(k), v) for k, v in w['dong'].items())
                    and all(line_ok(body.get(norm(k)), v) for k, v in w.get('than_thu', {}).items()))

        def line_ok(got, want):
            if got is None:
                return False
            if isinstance(want, int):
                return re.sub(r'\D', '', got) == str(want)
            return norm(got).rstrip('.') == norm(want)
        i = next((i for i, e in enumerate(left) if hit(e)), None)
        check(f"db:{w['bang']}:{next(iter(w['dong'].values()))}", i is not None, f'thiếu {w}')
        if i is not None:
            left.pop(i)
    check('db:khong_thua', not left, left[:3])

ok = bool(checks) and all(c['dat'] for c in checks)
logs = Path('/logs/verifier')
logs.mkdir(parents=True, exist_ok=True)
(logs / 'checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding='utf-8')
(logs / 'reward.json').write_text(json.dumps({'reward': float(ok), 'p': sum(c['dat'] for c in checks) / max(1, len(checks))}))
for c in checks:
    if not c['dat']:
        print('SAI', c['muc'], c['ghi_chu'])
print('DUNG' if ok else 'CHUA DUNG')
