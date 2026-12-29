"""Khung chung của 20 task tổng hợp: thư mục task, tài liệu PDF/ảnh, container phần mềm, đáp án và lời giải mẫu."""
import json
import random
import shutil
import sys
from pathlib import Path

import pymupdf
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gen_common import ENV_BASE, FONTS, PUBLIC, ROOT, VERIFIER_BASE, compose, dump, page, pdf, png, sql, text  # noqa: E402,F401

OUT = ROOT / 'eval/tasks/tu-viet'
CHECKER = Path(__file__).with_name('bo_cham.py')
GUI_BASE = PUBLIC / 'd1.duyet-phieu-chi-gui.s0105/environment'
GUI_HELP = '''Cách tương tác màn hình desktop (`Authorization: Bearer <token>`):
- `GET http://gui.local:8000/v1/screenshot`: nhận ảnh màn hình 1280x720 (PNG).
- `POST http://gui.local:8000/v1/action`: gửi 1 thao tác JSON (`click`, `double_click`, `drag`, `type`, `key`, `scroll`, `wait`).
'''
AUDIT = 'CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);\n'


def vnd(n):
    return f'{n:,}'.replace(',', '.')


def new(name):
    d = OUT / name
    if d.exists():
        shutil.rmtree(d)
    (d / 'environment').mkdir(parents=True)
    return d


def text_pdf(path, *pages):
    """PDF có lớp chữ. Khối: ('h'|'p', chữ) hoặc ('t', tiêu đề, dòng, bề rộng cột)."""
    doc = pymupdf.open()
    fonts = {'h': ('tb', FONTS / 'timesbd.ttf', 14), 'p': ('tr', FONTS / 'times.ttf', 11.5)}
    for blocks in pages:
        pg, y = doc.new_page(), 60
        for name, file, _ in fonts.values():
            pg.insert_font(fontname=name, fontfile=str(file))

        def put(x, y, s, kind, width):
            name, file, size = fonts[kind]
            f, line = pymupdf.Font(fontfile=str(file)), ''
            for w in [*s.split(' '), None]:
                if w is None or f.text_length(f'{line} {w}'.strip(), size) > width:
                    pg.insert_text((x, y), line, fontname=name, fontsize=size)
                    line, y = w or '', y + size * 1.45
                else:
                    line = f'{line} {w}'.strip()
            return y
        for b in blocks:
            if b[0] == 't':
                _, header, rows, widths = b
                for k, row in enumerate([header, *rows]):
                    x, end = 60, y
                    for c, w in zip(row, widths):
                        end, x = max(end, put(x, y, str(c), 'p', w - 8)), x + w
                    y = end + 3
                    if k == 0:
                        pg.draw_line((60, y - 14), (60 + sum(widths), y - 14))
                y += 8
            else:
                y = put(60, y, b[1], b[0], 475) + 6
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.set_metadata({})
    doc.subset_fonts()
    doc.save(path, garbage=3, deflate=True, no_new_id=True)


def photo(im, seed, angle=1.2, noise=9):
    """Ảnh chụp tay: hơi nghiêng, hơi nhòe, có nhiễu, sáng không đều."""
    r = random.Random(seed)
    im = im.rotate(r.uniform(-angle, angle), expand=True, fillcolor='#cfc8b8', resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.5))
    w, h = im.size
    small = Image.new('L', (max(2, w // 2), max(2, h // 2)))
    small.putdata([max(0, min(255, int(r.gauss(128, noise)))) for _ in range(small.width * small.height)])
    grain = small.resize((w, h)).convert('RGB')
    im = Image.blend(im, grain, 0.10)
    shade = Image.linear_gradient('L').rotate(r.choice([0, 90, 180])).resize((w, h)).point(lambda v: 205 + v * 50 // 255).convert('RGB')
    from PIL import ImageChops
    return ImageChops.multiply(im, shade)


def web(d, session, app_name, today, skin='co-dien', files=None):
    compose(d, 'shop', session, app_name, today, ['shop.local', 'mail.local'])
    text(d / 'environment/shop/biz.env', f'BIZ_SKIN={skin}\nBIZ_TODAY={today}\n')
    p = d / 'environment/shop/files'
    p.mkdir(exist_ok=True)
    text(p / 'gioi_thieu.txt', app_name)
    return p


def desktop(d, app_name, today, skin, start_path):
    env, tok, sess = d / 'environment', f'gui-{d.name[:6]}-tok', f'erp-{d.name[:6]}-sess'
    y = (GUI_BASE / 'docker-compose.yaml').read_text(encoding='utf-8')
    y = y.replace('gui-d1-phieu-chi-tok', tok).replace('erp-d1-phieu-chi-sess', sess).replace('Duyệt phiếu chi Đông Đô', app_name)
    text(env / 'docker-compose.yaml', y)
    s = (GUI_BASE / 'desktop/setup.sh').read_text(encoding='utf-8').replace('erp-d1-phieu-chi-sess', sess).replace('/admin/phieu-chi', start_path)
    text(env / 'desktop/setup.sh', s)
    text(env / 'desktop/collect.sh', (GUI_BASE / 'desktop/collect.sh').read_text(encoding='utf-8'))
    text(env / 'biz/biz.env', f'BIZ_SKIN={skin}\nBIZ_TODAY={today}\n')
    (env / 'biz/files').mkdir(parents=True, exist_ok=True)
    return env / 'biz/files', tok


GUI_SOLVE = '''TOK="$(cat /app/.gui_token)"
act() { curl -sf -o /dev/null -X POST -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d "$1" http://gui.local:8000/v1/action; }
key() { act "{\\"type\\":\\"key\\",\\"keys\\":[$1]}"; }
go_() { act "{\\"type\\":\\"type\\",\\"text\\":\\"$1\\"}"; }
toi_() { key '"ctrl","f"'; go_ "$1"; sleep 0.6; key '"escape"'; key '"tab"'; }
# mo_ <đường dẫn>: vào trang chi tiết; gui_ <chữ đứng ngay trước ô hoặc nút> [mã lý do]
mo_() { key '"ctrl","l"'; go_ "http://erp.local:8080$1"; key '"enter"'; sleep 1.5; }
gui_() { toi_ "$1"; [ -z "${2:-}" ] || go_ "$2"; key '"enter"'; sleep 1.5; }
'''
WEB_SOLVE = '''COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }  # giao diện quan-tri đòi xac_nhan=1
'''


def finish(d, nhom, kho, loai, de, gold, out=None, cmds='', session=None, token=None, dirs=('files',), extra=(), run=''):
    """Ghi đề, Dockerfile, task.toml, đáp án, bộ chấm, lời giải mẫu. `out` là {tên file: nội dung chữ hoặc bytes}."""
    dirs = [x for x in dirs if (d / 'environment' / x).exists()]
    svc = 'biz' if token else 'shop' if session else None
    art = ['  { source = "/app/output" },'] + [f'  {{ source = "/app/{x}" }},' for x in [*dirs, *extra]]
    if token:
        art.append('  { source = "/out/action_log.jsonl", service = "desktop" },')
    if svc:
        art.append(f'  {{ source = "/out/db_diff.jsonl", service = "{svc}" }},')
    hosts = (['gui.local'] if token else ['shop.local', 'mail.local'] if session else []) + ['pypi.org', 'files.pythonhosted.org', 'deb.debian.org']
    toml = 'schema_version = "1.4"\n\nartifacts = [\n' + '\n'.join(art) + f'\n]\n\n[task]\nname = "doi/{d.name}"\nversion = "0.1.0"\n\n[agent]\ntimeout_sec = 600.0\n\n[environment]\nbuild_timeout_sec = 600.0\nnetwork_mode = "allowlist"\nallowed_hosts = {json.dumps(hosts)}\n\n[verifier]\ntimeout_sec = 120.0\nenvironment_mode = "separate"\nnetwork_mode = "no-network"\n'
    if token:
        toml += '\n[[verifier.collect]]\nservice = "desktop"\ncommand = "sh /task/collect.sh"\n'
    if svc:
        toml += f'\n[[verifier.collect]]\nservice = "{svc}"\ncommand = "python3 /srv/app.py export-diff > /out/db_diff.tmp && mv /out/db_diff.tmp /out/db_diff.jsonl"\n'
    text(d / 'task.toml', toml)
    steps = ['mkdir -p /app/output']
    if session:
        steps.append(f"printf 'session={session}' > /app/.session")
    if token:
        steps.append(f"printf '{token}' > /app/.gui_token && chmod 600 /app/.gui_token")
    text(d / 'environment/Dockerfile', f'FROM {ENV_BASE}\n' + ''.join(f'COPY {x}/ /app/{x}/\n' for x in dirs) + 'RUN ' + ' && '.join(steps + ([run] if run else [])) + '\n')
    text(d / 'instruction.md', de)
    keep = [x for x in dirs if x not in gold.get('khong_giu', [])]
    for x in keep:
        shutil.copytree(d / 'environment' / x, d / 'tests/goc' / x)
    dump(d / 'tests/gold.json', {**{k: v for k, v in gold.items() if k != 'khong_giu'}, 'nguyen_ven': keep, 'co_db': bool(svc)})
    text(d / 'tests/Dockerfile', f'FROM {VERIFIER_BASE}\nCOPY . /tests/\n')
    text(d / 'tests/test.sh', '#!/bin/bash\npython3 /tests/grade.py\n')
    shutil.copy(CHECKER, d / 'tests/grade.py')
    for name, data in (out or {}).items():
        p = d / 'solution/out' / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data) if isinstance(data, bytes) else text(p, data)
    text(d / 'solution/solve.sh', '#!/bin/bash\nset -euo pipefail\n' + (GUI_SOLVE if token else WEB_SOLVE if session else '') + cmds
         + ('\nmkdir -p /app/output\ncp -r /solution/out/. /app/output/\n' if out else '\n'))
    dump(d / 'meta.json', {'nhom': nhom, 'do_kho': kho, 'loai_output': loai, 'nguon': 'tu-viet'})


def js(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1)


def csv_text(cols, rows, sep=','):
    return '\n'.join(sep.join(str(c) for c in r) for r in [cols, *rows])


def tables(**t):
    """Câu lệnh INSERT cho từng bảng, theo thứ tự truyền vào."""
    return ''.join(f'INSERT INTO {k} VALUES\n {sql(r)}' for k, r in t.items() if r)
