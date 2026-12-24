"""Hàm dùng chung cho script sinh task biến thể: vẽ tài liệu thành ảnh, ghi file, khung task."""
import json
import re
import shutil
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'eval/tasks/bien-the'
PUBLIC = ROOT / 'tasks/public'
FONTS = Path('C:/Windows/Fonts')
ENV_BASE = 'vnptaihackathon/track2-env-base@sha256:3737df3e0e3b27601753ce36c12c8a294d7f513aca2f153b4983cfc2410f2c41'
VERIFIER_BASE = 'vnptaihackathon/track2-verifier-base@sha256:3e849538653f22ad62a3fa8a6d5ad44bafc24c1e001d19df48825a36159c2148'
WIDTH, PAD = 880, 36


def _font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


F = {'h': _font('segoeuib.ttf', 23), 'p': _font('segoeui.ttf', 18), 'b': _font('segoeuib.ttf', 18), 's': _font('seguisym.ttf', 18)}


def _pick(word, kind):
    return F['s'] if re.search('[✓✗]', word) else F[kind]


def _lines(text, kind, width):
    out, cur, x = [], [], 0
    for word in text.split(' '):
        for piece in re.split('([✓✗])', word):
            if piece:
                w = _pick(piece, kind).getlength(piece)
                if cur and x + w > width:
                    out.append(cur)
                    cur, x = [], 0
                cur.append((x, piece, _pick(piece, kind)))
                x += w
        x += F[kind].getlength(' ')
    return out + [cur] if cur else out


def _text(d, x, y, text, kind, width, step):
    for line in _lines(text, kind, width):
        if d:
            for dx, piece, font in line:
                d.text((x + dx, y), piece, font=font, fill='#1b1b1b')
        y += step
    return y


def _draw(d, blocks):
    y = PAD
    for b in blocks:
        if b[0] == 't':
            _, header, rows = b
            n = len(header)
            need = [max(F['b'].getlength(str(r[i])) for r in [header, *rows]) + 20 for i in range(n)]
            total = WIDTH - 2 * PAD
            cols = [w * total / sum(need) for w in need]
            for k, row in enumerate([header, *rows]):
                kind, x = ('b' if k == 0 else 'p'), PAD
                h = max(_text(None, 0, 0, str(c), kind, cols[i] - 14, 26) for i, c in enumerate(row)) + 12
                for i, c in enumerate(row):
                    if d:
                        d.rectangle((x, y, x + cols[i], y + h), outline='#555', fill='#e9e4d4' if k == 0 else 'white')
                        _text(d, x + 7, y + 5, str(c), kind, cols[i] - 14, 26)
                    x += cols[i]
                y += h
            y += 16
        else:
            y = _text(d, PAD, y, b[1], b[0], WIDTH - 2 * PAD, 34 if b[0] == 'h' else 27) + 9
    return y + PAD


def page(*blocks):
    im = Image.new('RGB', (WIDTH, int(_draw(None, blocks))), '#faf6ea')
    _draw(ImageDraw.Draw(im), blocks)
    return im


def pdf(path, *pages):
    path.parent.mkdir(parents=True, exist_ok=True)
    t = time.gmtime(0)
    pages[0].save(path, 'PDF', save_all=True, append_images=list(pages[1:]), resolution=110, quality=88, creationDate=t, modDate=t)


def png(path, im):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def text(path, s):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(s if s.endswith('\n') else s + '\n', encoding='utf-8', newline='\n')


def dump(path, obj):
    text(path, json.dumps(obj, ensure_ascii=False, indent=1))


def sql(rows):
    def q(v):
        return 'NULL' if v is None else str(v) if isinstance(v, int) else "'" + str(v).replace("'", "''") + "'"
    return ',\n '.join('(' + ', '.join(map(q, r)) + ')' for r in rows) + ';\n'


def start(base, version, env_copies, session=None, extra=''):
    """Thư mục task mới; task.toml và docker-compose.yaml lấy từ task gốc để giữ giới hạn giờ và mạng."""
    d = OUT / f'{base}-v{version}'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    toml = (PUBLIC / base / 'task.toml').read_text(encoding='utf-8')
    text(d / 'task.toml', toml.replace(f'"btc/{base}"', f'"doi/{base}-v{version}"'))
    run = 'mkdir -p /app/output' + (f" && printf 'session={session}' > /app/.session" if session else '') + extra
    text(d / 'environment/Dockerfile', f'FROM {ENV_BASE}\n' + ''.join(f'COPY {a}/ /app/{a}/\n' for a in env_copies) + f'RUN {run}\n')
    text(d / 'tests/Dockerfile', f'FROM {VERIFIER_BASE}\nCOPY . /tests/\n')
    text(d / 'tests/test.sh', '#!/bin/bash\npython3 /tests/grade.py\n')
    return d


def compose(d, service, session, app_name, today, aliases):
    text(d / f'environment/{service}/biz.env', f'BIZ_SKIN=co-dien\nBIZ_TODAY={today}\n')
    text(d / 'environment/docker-compose.yaml', f'''services:
  main:
    depends_on:
      {service}:
        condition: service_healthy
  {service}:
    image: vnptaihackathon/track2-biz-app@sha256:70569ca34ce409835367aa8806605320f89d0cc2b0d93a3a2f8547e644908be5
    pull_policy: missing
    env_file: ./{service}/biz.env
    environment:
      SHOP_SESSION_TOKEN: "{session}"
      SHOP_APP_NAME: "{app_name}"
      SHOP_FILES: "/seed/files"
    volumes:
      - ./{service}/seed.sql:/seed/seed.sql:ro
      - ./{service}/files:/seed/files:ro
    healthcheck:
      test: ["CMD", "python3", "-c", "import socket; socket.create_connection(('127.0.0.1', 8080), 2).close()"]
      interval: 1s
      timeout: 3s
      retries: 30
    networks:
      default:
        aliases: {json.dumps(aliases)}
''')


# Điểm 0/1: đúng hết mới được 1. Điểm từng phần theo công thức BTC nằm ở khoá "p" và trong checks.json.
GRADE_TAIL = '''
res = g.write()
Path('/logs/verifier/reward.json').write_text(json.dumps({**res, 'reward': float(res['f'] and res['g'])}))
'''
MAIL_SCHEMA = '''CREATE TABLE mails (id TEXT PRIMARY KEY, from_addr TEXT, to_addr TEXT, subject TEXT, body TEXT, received_at TEXT, attachment TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, to_addr TEXT, subject TEXT, body TEXT, in_reply_to TEXT, sent_at TEXT);
CREATE TABLE audit_log (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT, detail TEXT, created_at TEXT);
'''
