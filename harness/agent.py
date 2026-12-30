"""Harness Track 2: vòng lặp gọi công cụ, tự kiểm tra trước khi kết thúc.

    track2 run -p tasks/examples --agent-import-path harness.agent:VnptAgent -n 2
"""
import asyncio
import base64
import difflib
import json
import os
import re
import shlex
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

from harbor.agents.base import AgentCapabilities, BaseAgent
from harbor.agents.terminus_2.terminus_2 import Terminus2

from . import coords, gui_helper, history, output_check, prompts, write_guard
from .llm import INFRA, LLM, ContextTooLong

VERSION = "0.3.25"
TIME_LIMIT = float(os.environ.get("HARNESS_TIME_LIMIT", 570))   # task cho 600 giây, chừa phần dọn dẹp
HURRY_AT = 110            # còn chừng này giây thì nhắc hoàn tất
GUI_STICK = int(os.environ.get("HARNESS_GUI_STICK", 4))      # task GUI: số lần lỗi liên tiếp mới đổi model (hai đợt lặng, khoảng 50 giây); task khác: 2. Đặt biến bằng 2 để đo riêng (QD-017)
HALF_AT = 290             # task GUI: nhắc làm xong thao tác bắt buộc trước khi kiểm tra kỹ; task khác: nhắc ghi bản đầu tiên nếu chưa ghi gì
ACT_AT = 35               # còn hơn chừng này giây thì vẫn kịp một lượt thao tác: chưa ghi gì lên web, hoặc bài GUI chưa tự kiểm, thì hỏi lại một lần
OFF = set(os.environ.get("HARNESS_OFF", "").split(","))      # tắt từng phần để đo riêng: copy, stale, pending (QD-025), images, tight (QD-026), table (QD-027), codes (QD-030)
MAX_STEPS = 90
TIGHT, SHORT_AFTER = 24_000, 40.0       # bài đã phải chờ hạn mức tổng cộng từ 40 giây thì lược hội thoại từ 24 nghìn token: hạn mức tính theo token mỗi phút, lượt 30-40 nghìn thì cứ hai lượt lại chờ 30-50 giây
GUI_IMAGES = (5, 3)       # task GUI: quá 5 ảnh thì chỉ giữ 3 ảnh mới nhất, ghi chú vẫn còn. Giữ 12 ảnh thì mỗi lượt gửi lại 17-24 nghìn token, ba lượt là hết hạn mức một phút
BUDGET = 40_000           # token đầu vào; V Pro và V Swift có ngữ cảnh 64K gồm cả câu trả lời
MAX_OUT = 14_000          # ký tự kết quả mỗi lệnh
HELPER = "/tmp/.vnpt_helper.py"
PUT_HELPER = f"echo {base64.b64encode(gui_helper.CODE.encode()).decode()} | base64 -d > {HELPER}"
GUARD_DIR, LEDGER = "/tmp/.vnpt_py", "/tmp/.vnpt_writes"       # write_guard.py được Python trong container tự nạp qua PYTHONPATH
PUT_GUARD = (f"mkdir -p {GUARD_DIR}; echo {base64.b64encode(Path(__file__).with_name('write_guard.py').read_bytes()).decode()} "
             f"| base64 -d > {GUARD_DIR}/sitecustomize.py")
WITH_GUARD = f"export PYTHONPATH={GUARD_DIR}${{PYTHONPATH:+:$PYTHONPATH}}"       # giữ PYTHONPATH sẵn có của image
PACKAGES = "openpyxl pillow requests beautifulsoup4"      # ít gói, không biên dịch .pyc: đỡ ghi đĩa khi chạy song song
WHEELS = Path(__file__).with_name("wheels")     # mang theo vì môi trường task của vòng 2 không có mạng (mục 6.2 tài liệu nộp bài)
WHEELS_IN = "/tmp/.harness_wheels"

NUM = {"type": "number"}


def tool(name, desc, props, required):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": required}}}


ZOOM = {"type": "array", "items": NUM, "description": "Vùng cần phóng to [x0,y0,x1,y1], tính bằng pixel trên ảnh đầy đủ"}
NOTE = {"type": "string", "description": "Dữ kiện vừa đọc được ở các ảnh trước (mã, tên, số tiền, ngày, trạng thái, quy tắc) và việc đang làm dở. "
                                         "Ảnh cũ sẽ bị xóa khỏi hội thoại, chỉ ghi chú này còn lại."}
BASE_TOOLS = [
    tool("run_shell", "Chạy lệnh bash trong container, trả về stdout và stderr. Mỗi lần là một shell mới.",
         {"command": {"type": "string"}, "timeout_sec": {"type": "integer", "description": "Mặc định 60, tối đa 180"}}, ["command"]),
    tool("view_image", "Xem một ảnh hoặc một trang PDF trong container.",
         {"path": {"type": "string"}, "page": {"type": "integer", "description": "Trang PDF, từ 1"}, "crop": ZOOM, "note": NOTE}, ["path", "note"]),
    tool("finish", "Báo đã hoàn thành nhiệm vụ.",
         {"pending": {"type": "array", "items": {"type": "string"}, "description": "Từng việc đề yêu cầu (thao tác, thư, file, đối tượng phải xét) mà chưa làm hoặc chưa thấy lưu thành công. Xong hết thì []"},
          "summary": {"type": "string"}}, ["pending", "summary"]),
]
GUI_TOOL = tool(
    "gui", "Thao tác lần lượt trên màn hình rồi trả về ảnh màn hình mới. Bỏ trống actions để chỉ chụp. Tọa độ là pixel trên ảnh màn hình.",
    {"note": NOTE,
     "actions": {"type": "array", "items": {"type": "object", "properties": {
        "type": {"type": "string", "enum": ["click", "double_click", "drag", "type", "key", "scroll", "wait", "shot"]},
        "x": {"type": "integer", "description": "pixel"}, "y": {"type": "integer", "description": "pixel"},
        "to_x": {"type": "integer"}, "to_y": {"type": "integer"}, "button": {"type": "string", "enum": ["left", "right", "middle"]},
        "text": {"type": "string", "description": "cho type: gõ vào ô đang có con trỏ"},
        "replace": {"type": "boolean", "description": "cho type: xóa sạch nội dung cũ của ô rồi mới gõ"},
        "keys": {"type": "array", "items": {"type": "string"}, "description": 'cho key, ví dụ ["ctrl","-"]'},
        "dy": {"type": "integer", "description": "cho scroll, 1 đến 10 là xuống, số âm là lên"},
        "zoom": {**ZOOM, "description": "cho shot: chỉ chụp phóng to vùng này [x0,y0,x1,y1]"},
        "seconds": NUM}, "required": ["type"]}},
     "zoom": {**ZOOM, "description": "Kèm thêm ảnh phóng to vùng này của màn hình cuối"}}, ["note"])


def detect_gui(instruction):
    """Nhận ra kiểu màn hình từ chính đề bài. None nếu task không có GUI."""
    t = re.search(r"/app/[\w./\-]*token[\w\-]*", instruction)
    m = re.search(r"(https?://[\w.\-]+(?::\d+)?)/v1/(?:screenshot|action)", instruction)
    if not m and t:       # có đề chỉ ghi địa chỉ màn hình và chỗ để token, không ghi đường dẫn API
        m = re.search(r"(?i)(?:desktop|màn hình)[^\n]{0,60}?(https?://[\w.\-]+(?::\d+)?)", instruction)
    if m:
        return {"url": m.group(1), "token_file": t.group(0) if t else "/app/.gui_token"}
    m = re.search(r"DISPLAY\s*=\s*(:\d+)", instruction)
    return {"display": m.group(1)} if m else None


# Lục hệ thống thay vì làm theo đường mà đề nêu. Chặn ở đây vì nhắc trong prompt không đủ: model vẫn thử.
PROBE = re.compile(r"\bfind\s+(?:-\w+\s+)*/(?!app\b|tmp\b)|\bps\s+(?:aux|-e|-A)|\b(?:netstat|nmap|lsof)\b|\bss\s+-|" + re.escape(HELPER))
HOST = re.compile(r"\b((?:[\w\-]+\.)+local|localhost|127\.0\.0\.1)\b")
# Công cụ hoặc thư viện có thể kết nối mạng. Lệnh không có thứ nào ở đây thì địa chỉ lạ chỉ là chữ trong file, ví dụ khi sửa cấu hình.
CLIENT = re.compile(
    r"\b(?:curl|wget|getent|nslookup|telnet|openssl|lynx|w3m|chromium|chrome|firefox|playwright|selenium|urlopen|open_connection|create_connection)\b"
    r"|/dev/(?:tcp|udp)/|\bfetch\(|\bsocket\.\w|\brequests\.\w|\burllib\d?\b|\bhttp\.client\b"
    r"|\b(?:psql|mysql|redis-cli|mongosh?)(?=[\s\"'])"        # là lệnh; "mysql://" trong file cấu hình thì không
    r"|\bgit\b[^\n;|&]*\s(?:clone|fetch|pull|push|ls-remote|submodule)\b|\b(?:pip3?|npm|pnpm|yarn)\s+(?:install|download|add|ci|i)\b"
    r"|\brequire\(\s*[\"'](?:node:)?(?:https?|http2|net|tls|dgram|axios|undici|node-fetch|ws)[\"']|(?:__import__|import_module)\(\s*[\"'](?:requests|socket|httpx|aiohttp|urllib|http)\b"
    r"|(?:^|[\s;|&(`])(?:nc|ncat|socat|ssh|scp|sftp|rsync|ftp|dig|ping)\s"
    r"|\b(?:import|from)\b[^\n]*\b(?:requests|socket|httpx|aiohttp|websockets?|smtplib|imaplib|poplib|ftplib|telnetlib|paramiko|psycopg2?|pymysql|mysql|redis|pymongo|sqlalchemy|xmlrpc)\b", re.M)


# Gửi chữ thử để dò tên trường của form: thư đã gửi thì không rút lại được. Chỉ xét trường nội dung thư, với những chữ không thể là nội dung thật.
TRIAL = re.compile(r"\b(?:body|content|message|noi_?dung)[\"']?\s*[=:]\s*[\"']?(x+|test\w{0,3}|abc|asdf|thu|thử|foo|hello)(?=[&\"'\s,}]|$)", re.I)


def out_of_scope(command, instruction, gui=None):
    """Lý do từ chối một lệnh nằm ngoài phạm vi đề, hoặc None."""
    if gui and "url" in gui and (re.search(r"\b" + re.escape(re.sub(r"^https?://|:\d+$", "", gui["url"])) + r"\b", command) or gui["token_file"] in command):
        return "không gọi thẳng máy chủ màn hình. Hãy dùng công cụ gui để xem và thao tác, đường đó đã có sẵn token."
    if PROBE.search(command):
        return "lệnh này lục hệ thống ngoài phạm vi đề. Chỉ dùng file trong /app và những đường mà đề nêu."
    extra = set(HOST.findall(command)) - set(HOST.findall(instruction))
    if extra and CLIENT.search(command):
        return f"đề không cho truy cập {', '.join(sorted(extra))}. Chỉ làm qua những địa chỉ hoặc phần mềm mà đề nêu."
    if WRITE.search(command) and (m := TRIAL.search(command)):
        return f'nội dung gửi chỉ là chữ thử ("{m[1]}"), mà thư hay bản ghi đã gửi thì không rút lại được. Muốn biết tên trường thì GET trang có form, rồi gửi luôn nội dung thật.'
    return None


# Lệnh có thể ghi lên web: gửi form hoặc gọi API không phải GET. Rộng tay: nhầm là đã ghi thì chỉ mất một lời nhắc.
WRITE = re.compile(r"\.(?:post|put|patch|delete)\(|\b(?:POST|PUT|PATCH|DELETE)\b|\bcurl\b[^\n]*\s(?:-d|-F|--data\S*|--form\S*)[\s=]|\burlopen\([^\n]*data\s*=")


BARE_KEY = re.compile(r'"(?:[^"\\]|\\.)*"|([{,]\s*)([A-Za-z_]\w*)(?=\s*:)')

TABLE = re.compile(r"[\w\-]+\.csv\b")
SHOWN = re.compile(r"\b(?:cat|head|tail|sed|less|more)\b|\bprint\(")
CALC = re.compile(r"DictReader|csv\.reader|read_csv|\bawk\b|split\(\s*[\"'][,;]|sqlite|loadtxt")       # script có đọc bảng theo từng ô

CODE = re.compile(r"\b[A-Z]{1,5}-?\d{3,}\b|\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+")       # mã đơn, mã phiếu, mã khách, địa chỉ thư trên màn hình


def as_list(v):
    """Model đôi khi gửi mảng dưới dạng chuỗi JSON, có khi thừa ký tự ở cuối hoặc thiếu ngoặc kép quanh tên khóa."""
    if isinstance(v, str):
        fixed = BARE_KEY.sub(lambda m: f'{m[1]}"{m[2]}"' if m[2] else m[0], v)     # chỉ sửa ngoài các chuỗi
        for text in (v, fixed):
            try:
                v = json.JSONDecoder().raw_decode(text.strip())[0]
                break
            except ValueError:
                pass
        else:
            raise ValueError("tham số phải là mảng JSON, không phải chuỗi")
    if isinstance(v, dict):
        v = [v]
    if v and not isinstance(v, list):
        raise ValueError("tham số phải là mảng JSON")
    return v or None


SNAPSHOT, NEW, BLANK, GUARD = "/tmp/.vnpt_files", "@@NEW@@", "@@BLANK@@", "@@GUARD@@"
MARK, OLD = "/tmp/.vnpt_moc", "@@OLD@@"      # mốc giờ trước mỗi lệnh, nghỉ 20 ms vì giờ của tệp chỉ chính xác vài mili giây; file kết quả không được ghi lại trong lệnh hỏng
BLANK_VALUE = r'(^|[:,[])[[:space:]]*(null|NaN|"")[[:space:]]*([],}]|$)'       # giá trị rỗng trong file JSON


def snapshot(root="/app", snap=SNAPSHOT):
    """Lệnh ghi lại danh sách tệp có sẵn trong root, trừ thư mục kết quả."""
    return f"find {root} -path {root}/output -prune -o -type f -print > {snap}"


def watched(command, root="/app", snap=SNAPSHOT, mark=MARK):
    """Chạy command rồi in tên các tệp mới nằm ngoài thư mục kết quả và các file JSON kết quả có giá trị rỗng.
    Giữ nguyên mã thoát của command."""
    notes = LEDGER + write_guard.NOTES
    return (f"touch {mark}; sleep 0.02; (\n{command}\n)\nrc=$?; [ $rc -ne 0 ] && cp -p {mark} {mark}.$HARNESS_COMMAND && find {root}/output -type f ! -newer {mark} 2>/dev/null | head -n 5 | sed 's/^/\\n{OLD}/'; [ -f {snap} ] && find {root} -path {root}/output -prune -o -type f -print 2>/dev/null "
            f"| grep -vxFf {snap} | head -n 20 | sed 's/^/\\n{NEW}/'; "
            f"grep -rlE --include='*.json' {shlex.quote(BLANK_VALUE)} {root}/output 2>/dev/null | head -n 5 | sed 's/^/\\n{BLANK}/'; "
            f"[ -f {notes} ] && sed 's/^/\\n{GUARD}/' {notes} && rm -f {notes}; exit $rc")


def split_new(stdout, label=NEW):
    """Tách kết quả của watched thành (phần còn lại, danh sách tệp mang nhãn label)."""
    mark = re.compile(rf"\n?^{label}(.*)\n?", re.M)
    return mark.sub("", stdout or ""), mark.findall(stdout or "")


def doubtful_write(command, out):
    """Lời nhắc khi script Python vừa gửi POST mà kết quả có 401, hoặc None. requests tự đi theo chuyển trang và bỏ
    cookie đặt trong headers, nên trang sau báo 401 dù lần ghi đã thành công; gửi lại sẽ thành ghi trùng."""
    if re.search(r"\brequests\b", command) and re.search(r"\.post\(", command) and re.search(r"(?<!\d)401(?!\d)", out):
        return prompts.DOUBTFUL
    return None


def pending_items(args):
    """Các việc model tự khai là chưa xong khi gọi finish. Khai trống, "không có", hoặc sai kiểu thì coi như xong."""
    try:
        items = as_list(args.get("pending")) or []
    except ValueError:
        return []
    return [str(x)[:200] for x in items if str(x).strip() and not re.match(r"(?i)\s*(không(?: có(?: việc)?(?: nào)?)?|none|\[\]|đã xong(?: hết)?)\s*\.?\s*$", str(x))][:8]


def bullets(items):
    return "\n".join("- " + x for x in items)


def guard_notes(lines):
    """Lời nhắc từ các dòng mà write_guard để lại: đã ghi gì, lần gửi nào trùng nên không gửi, nội dung nào không dấu."""
    written, repeated, blocked = write_guard.parse_notes(lines).values()
    out = []
    if repeated:
        out.append(prompts.REPEATED.format(n=len(repeated), writes=bullets(repeated[:6])))
    if blocked:
        out.append(prompts.UNACCENTED.format(writes=bullets(blocked[:3])))
    if 0 < len(written) <= 4:        # script ghi hàng loạt thì đã tự in kết quả
        out.append(prompts.WRITTEN.format(writes=bullets(written)))
    return "\n".join(out)


def clip(text, limit=MAX_OUT):
    if len(text) <= limit:
        return text
    return f"{text[:limit * 2 // 3]}\n...[lược {len(text) - limit} ký tự, hãy lọc hoặc đọc từng phần]...\n{text[-limit // 3:]}"


class Trajectory:
    """Ghi trajectory.json (định dạng ATIF của Harbor) sau mỗi bước."""

    def __init__(self, path, model, tools, session):
        self.path = Path(path)
        self.doc = {"schema_version": "ATIF-v1.7", "session_id": session or "run",
                    "agent": {"name": "vnpt-harness", "version": VERSION, "model_name": model, "tool_definitions": tools}, "steps": []}

    def add(self, source, message, **fields):
        step = {"step_id": len(self.doc["steps"]) + 1, "timestamp": datetime.now(timezone.utc).isoformat(), "source": source,
                "message": message or "", **{k: v for k, v in fields.items() if v is not None}}
        self.doc["steps"].append(step)
        self.save()
        return step

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.doc, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)


class VnptAgent(BaseAgent):
    MODEL_CONNECTION = Terminus2.MODEL_CONNECTION
    capabilities = AgentCapabilities(base_url=True, atif=True)
    failed = 0                # số thứ tự của lệnh gần nhất bị hỏng mà để lại file kết quả cũ, 0 là chưa có
    acted = False             # đã chạy lệnh nào có thể ghi lên web chưa
    screen, sheets = None, {}
    stray = blank = ()        # tệp mới ngoài /app/output; file kết quả có giá trị rỗng, theo lệnh shell gần nhất

    @staticmethod
    def name():
        return "vnpt-harness"

    def version(self):
        return VERSION

    async def setup(self, environment):
        """Cài thư viện Python và file trợ giúp. Lỗi ở đây không làm hỏng lượt: model vẫn tự xoay xở được."""
        have = "python3 -c 'import openpyxl,PIL,requests,bs4' 2>/dev/null"
        pip = "python3 -m pip install -q --no-compile --no-cache-dir --disable-pip-version-check --root-user-action=ignore"
        try:
            await environment.upload_dir(WHEELS, WHEELS_IN)
        except Exception as e:
            self.logger.warning("setup: không đưa được gói cài sẵn vào: %s", e)
        local = f"{have} || timeout 60 {pip} --no-index --find-links {WHEELS_IN} {PACKAGES}; rc=$?; rm -rf {WHEELS_IN}; exit $rc"
        # dự phòng khi gói mang theo không hợp với image: tải từ mạng, không có mạng thì bỏ cuộc nhanh
        net = f"{have} || timeout 60 {pip} --retries 1 --timeout 8 {PACKAGES}"
        for cmd, limit in ((snapshot(), 30), (PUT_HELPER, 30), (PUT_GUARD, 30), (local, 75), (net, 75)):
            try:
                r = await environment.exec(cmd, timeout_sec=limit)
                if r.return_code:
                    self.logger.warning("setup: %s", ((r.stdout or "") + (r.stderr or ""))[-300:])
                elif cmd == local:
                    break
            except Exception as e:
                self.logger.warning("setup: %s", e)

    # ---------- công cụ ----------
    async def shell(self, env, command, timeout_sec=60):
        limit = int(max(3, min(180, float(timeout_sec or 60), self.deadline - time.monotonic() - 5)))
        self.commands += 1
        self.acted = self.acted or bool(WRITE.search(command))
        extra = {"HARNESS_LEDGER": LEDGER, "HARNESS_COMMAND": str(self.commands)}
        if re.search(r"không dấu", unicodedata.normalize("NFC", self.instruction), re.I):
            extra["HARNESS_ALLOW_UNACCENTED"] = "1"
        if self.gui and "display" in self.gui:
            extra["DISPLAY"] = self.gui["display"]
        r = await env.exec(watched(f"{WITH_GUARD}; timeout -k 3 {limit} bash -c {shlex.quote(command)}"), env=extra, timeout_sec=limit + 10)
        stdout, self.stray = split_new(r.stdout)
        stdout, self.blank = split_new(stdout, BLANK)
        stdout, wrote = split_new(stdout, GUARD)
        stdout, old = split_new(stdout, OLD)
        if re.search(r'null|rỗng|để trống|""', unicodedata.normalize("NFC", self.instruction), re.I):
            self.blank = []       # đề có nói tới giá trị rỗng: model tự quyết
        out = "\n".join(s.rstrip() for s in (stdout, r.stderr) if s and s.strip())
        late = f"\n[quá {limit} giây, lệnh bị dừng]" if r.return_code in (124, 137) else ""
        broke = "Traceback (most recent call last)" in out or "/app/output" in command
        old = old if broke and "stale" not in OFF else []
        self.failed = self.commands if old else self.failed
        hand = self.by_hand(command, out) if "table" not in OFF else None
        notes = self.reminders(command, out, wrote, old) + ([hand] if hand else [])
        return clip(out or "(không có output)") + f"\n[exit {r.return_code}]" + late + "".join("\n" + x for x in notes)

    def by_hand(self, command, out):
        """Bảng chỉ mới in ra xem mà chưa script nào đọc theo từng ô: nhắc lúc in ra, và nhắc lại một lần khi đã ghi kết quả.
        Model tra bảng đúng ở lượt đầu, vài lượt sau nhẩm lại từ trí nhớ thì hay sai một hai dòng."""
        if ".csv" in command and CALC.search(command):
            self.scripted = True
        if self.scripted:
            return None
        first = not self.tables
        if ".csv" in command and SHOWN.search(command):
            self.tables += [n for n in dict.fromkeys(TABLE.findall(command) + TABLE.findall(out)) if n not in self.tables and not re.search(r"output/\S*" + re.escape(n), self.instruction + command)]
        if not self.tables or not first and self.typed:
            return None
        files = ", ".join(self.tables[:4])
        if WRITE.search(command) or re.search(r"output/", command) and re.search(r">|open\(|dump", command):
            self.typed = True
            return prompts.TYPED.format(files=files)
        return prompts.TABLE.format(files=files) if first else None

    def reminders(self, command, out, wrote, old=()):
        """Các lời nhắc kèm sau kết quả một lệnh. Mỗi tệp thừa hay file có giá trị rỗng chỉ nhắc một lần."""
        fresh = [p for p in self.stray if p not in self.told]
        self.told.update(fresh)
        empty = [p for p in self.blank if (BLANK, p) not in self.told]
        self.told.update((BLANK, p) for p in empty)
        notes = [prompts.STRAY.format(files=", ".join(fresh)) if fresh else None, prompts.EMPTY.format(files=", ".join(empty)) if empty else None,
                 prompts.STALE.format(files=", ".join(old)) if old else None, guard_notes(wrote), doubtful_write(command, out)]
        return [x for x in notes if x]

    async def helper(self, env, req):
        arg = base64.b64encode(json.dumps(req).encode()).decode()
        limit = int(max(5, min(90, self.deadline - time.monotonic() - 3)))
        r = await env.exec(f"test -s {HELPER} || {{ {PUT_HELPER}; }}; python3 {HELPER} {arg}", timeout_sec=limit)
        line = next((x for x in (r.stdout or "").splitlines() if x.startswith("@@H@@")), None)
        if not line:
            return "Lỗi công cụ: " + ((r.stdout or "") + (r.stderr or ""))[-500:]
        d = json.loads(line[5:])
        notes = [f"Đã thực hiện {d['done']}/{len(req.get('actions') or [])} thao tác."] if req["op"] == "gui" else []
        notes += [d["note"]] if d.get("note") else []
        notes += ["LỖI: " + d["error"]] if d.get("error") else []
        parts = [{"type": "text", "text": " ".join(notes)}] if notes else []
        for im in d["images"]:
            if req["op"] == "gui" and (m := coords.SCREEN.search(im["label"])):
                self.screen = int(m[1]), int(m[2])
            elif req["op"] == "view" and (m := coords.SHEET.search(im["label"])):
                self.sheets[coords.view_key(req)] = int(m[1]), int(m[2])
            parts += [{"type": "text", "text": f"[{im['label']}]"}, {"type": "image_url", "image_url": {"url": f"data:{im['mime']};base64,{im['data']}"}}]
        return parts if d["images"] else " ".join(notes) or "Không có ảnh."

    async def dispatch(self, env, name, args):
        try:
            if name == "run_shell":
                reason = out_of_scope(str(args["command"]), self.instruction, self.gui)
                if reason:
                    return "Harness từ chối, lệnh CHƯA chạy: " + reason
                return await self.shell(env, str(args["command"]), args.get("timeout_sec"))
            if name == "view_image":
                return await self.helper(env, {"op": "view", "path": str(args["path"]), "page": args.get("page"), "crop": as_list(args.get("crop"))})
            if name == "gui" and self.gui:
                return await self.helper(env, {"op": "gui", "gui": self.gui, "actions": as_list(args.get("actions")), "zoom": as_list(args.get("zoom"))})
            return f"Không có công cụ {name}."
        except KeyError as e:
            return f"Thiếu tham số {e}."
        except Exception as e:      # lệnh lỗi là thông tin cho model, không làm hỏng lượt
            return f"Lỗi khi chạy {name}: {type(e).__name__}: {str(e)[:300]}"

    async def nothing_written(self, env):
        """Đề cần file trong /app/output mà chưa có file nào. Không kiểm tra được thì coi như đã có, để khỏi nhắc sai."""
        if "/app/output" not in self.instruction:
            return False
        try:
            r = await env.exec("find /app/output -type f 2>/dev/null | head -n 1", timeout_sec=10)
            return not (r.stdout or "").strip()
        except Exception as e:
            self.logger.warning("không kiểm tra được /app/output: %s", e)
            return False

    async def copy_images(self, shown, context, step):
        """Thêm bản chép độc lập vào kết quả của các lần xem ảnh trong lượt này. shown: [(nội dung tin nhắn tool, dòng kết quả trong trajectory)].
        Che chữ số: model phụ đọc dấu tiếng Việt tốt hơn V Pro nhưng đọc chữ số mờ kém hơn, và V Pro hay theo bản chép (QD-028)."""
        jobs = [(out, line, self.llm.copy_text(p["image_url"]["url"], prompts.COPY)) for out, line in shown for p in out if p["type"] == "image_url"]
        spent = [0, 0]
        for (out, line, _), (text, tin, tout) in zip(jobs, await asyncio.gather(*(j[2] for j in jobs))):
            spent = [spent[0] + tin, spent[1] + tout]
            if text:
                out.append({"type": "text", "text": prompts.COPIED.format(text=clip(re.sub(r"\d", "#", text), 2500))})
                line["content"] += "\n" + out[-1]["text"]
        context.n_input_tokens, context.n_output_tokens = context.n_input_tokens + spent[0], context.n_output_tokens + spent[1]
        step["extra"]["copy_tokens"] = spent

    async def misread(self, note, context, step):
        """Mã hoặc địa chỉ thư được ghi chú lần đầu mà bản đọc độc lập của ảnh vừa xem không có, trong khi có mã gần giống model chưa ghi: nhiều khả năng đọc nhầm.
        Đọc nhầm ở danh sách thì model mang mã sai đó tới tận file kết quả, dù các trang sau hiện mã đúng."""
        fresh = [c for c in dict.fromkeys(CODE.findall(note)) if c not in self.codes]
        self.codes.update(fresh)
        if not fresh or not self.shots or "codes" in OFF:
            return None
        read = await asyncio.gather(*(self.llm.copy_text(u, prompts.CODES) for u in self.shots[-2:]))
        context.n_input_tokens, context.n_output_tokens = context.n_input_tokens + sum(r[1] for r in read), context.n_output_tokens + sum(r[2] for r in read)
        step["extra"]["copy_tokens"] = [sum(r[1] for r in read), sum(r[2] for r in read)]
        seen = set(CODE.findall("\n".join(r[0] or "" for r in read)))
        near = {c: difflib.get_close_matches(c, [x for x in seen - self.codes if ("@" in x if "@" in c else len(x) == len(c))], n=2, cutoff=0.75) for c in fresh if c not in seen}
        pairs = [f"{c}: trên ảnh có {' và '.join(xs)}" for c, xs in near.items() if xs]
        return prompts.MISREAD.format(codes=bullets(pairs)) if pairs else None

    async def still_stale(self, env):
        """File kết quả chưa được ghi lại kể từ lần script hỏng gần nhất."""
        try:
            r = await env.exec(f"[ -f {MARK}.{self.failed} ] && find /app/output -type f ! -newer {MARK}.{self.failed} 2>/dev/null | head -n 5 | sed 's/^/{OLD}/'", timeout_sec=10)
            return split_new(r.stdout, OLD)[1]
        except Exception as e:
            self.logger.warning("không kiểm được file cũ: %s", e)
            return []

    async def output_problems(self, env):
        """Lỗi chắc chắn của các file kết quả so với đề. Không kiểm tra được thì coi như không có lỗi."""
        want = output_check.paths(unicodedata.normalize("NFC", self.instruction))[:10]
        if not want:
            return []
        # mỗi file một dòng: "-" là chưa có; file không phải JSON chỉ lấy vài byte đầu
        cmd = "; ".join(f"[ -f {shlex.quote(p)} ] && {{ head -c {400_000 if p.endswith('.json') else 8} {shlex.quote(p)} | base64 -w0; echo; }} || echo -" for p in want)
        try:
            r = await env.exec(cmd, timeout_sec=10)
            lines = (r.stdout or "").split("\n")[:len(want)]
            if len(lines) < len(want):
                return []
            files = {p: None if x == "-" else base64.b64decode(x, validate=True) for p, x in zip(want, lines)}
            return output_check.problems(unicodedata.normalize("NFC", self.instruction), files)
        except Exception as e:
            self.logger.warning("không kiểm được file kết quả: %s", e)
            return []

    # ---------- vòng lặp chính ----------
    def render(self, short, messages, tools):
        return coords.render(messages, tools, self.screen, self.sheets, as_list) if short in coords.SCALED else (messages, tools)

    def to_pixel(self, short, msg):
        """Đổi tọa độ trong câu trả lời của model dùng thang 0 đến 1000 về pixel, để hội thoại và công cụ chỉ thấy pixel."""
        for t in (msg.tool_calls or []) if short in coords.SCALED else []:
            args, bad = self.parse(t.function.arguments)
            if not bad:
                size = coords.size_for(t.function.name, args, self.screen, self.sheets)
                t.function.arguments = json.dumps(coords.convert(t.function.name, args, size, True, as_list), ensure_ascii=False)

    def record(self, short, r, msg, context):
        u = r.usage
        p, c = (u.prompt_tokens or 0, u.completion_tokens or 0) if u else (0, 0)
        context.n_input_tokens = (context.n_input_tokens or 0) + p
        context.n_output_tokens = (context.n_output_tokens or 0) + c
        calls = [{"tool_call_id": t.id, "function_name": t.function.name, "arguments": self.parse(t.function.arguments)[0]} for t in msg.tool_calls or []]
        return p, self.traj.add("agent", msg.content, model_name=self.llm.models[short], reasoning_content=getattr(msg, "reasoning_content", None) or None,
                                tool_calls=calls or None, metrics={"prompt_tokens": p, "completion_tokens": c}, llm_call_count=1,
                                extra={"response_id": r.id, "finish_reason": r.choices[0].finish_reason, **self.llm.stats})

    @staticmethod
    def parse(raw):
        try:
            a = json.loads(raw or "{}")
            return (a, None) if isinstance(a, dict) else ({}, "tham số phải là một object JSON")
        except ValueError as e:
            return {}, f"tham số không phải JSON hợp lệ: {e}"

    async def run(self, instruction, environment, context):
        start = time.monotonic()
        self.deadline = start + TIME_LIMIT
        self.gui, self.instruction = detect_gui(instruction), instruction
        self.stray, self.blank, self.told, self.commands, self.acted, self.failed = [], [], set(), 0, False, 0
        self.tables, self.scripted, self.typed = [], False, False
        self.shots, self.codes = [], set(CODE.findall(instruction))      # ảnh của lần xem màn hình gần nhất, các mã đã biết
        web = not self.gui and re.search(r"https?://", instruction)
        self.screen, self.sheets = None, {}       # cỡ màn hình và cỡ từng ảnh đã xem, để đổi tọa độ (coords.py)
        names = [n.strip() for n in os.environ["VNPTAI_MODELS"].split(",") if n.strip()]
        models = {n.split("/")[-1]: n for n in names}
        conn = self.model_connection
        self.llm = LLM(conn.resolved_base_url, conn.api_key, models, self.logger.info)
        tools = [*BASE_TOOLS[:2], GUI_TOOL, BASE_TOOLS[2]] if self.gui else BASE_TOOLS
        # V Swift và V Flash định vị nút trên ảnh không chính xác nên chỉ là phương án dự phòng,
        # và task GUI gọi lại V Pro lâu hơn rồi mới đổi. Vẫn giữ dự phòng vì vòng 2 BTC không chạy lại lượt hỏng do gateway.
        order = ["v-pro", "v-swift", "v-flash"]
        self.traj = Trajectory(self.logs_dir / "trajectory.json", models.get("v-pro", names[0]), tools, self.session_id)
        system = prompts.SYSTEM + (prompts.GUI if self.gui else "")
        messages = [{"role": "system", "content": system}, {"role": "user", "content": instruction}]
        self.traj.add("system", system)
        self.traj.add("user", instruction)

        used, verified, hurried, halfway, idle, choice, refused, pushed, waited = 0, False, False, False, 0, "auto", 0, False, 0.0
        for _ in range(MAX_STEPS):
            left = self.deadline - time.monotonic()
            if left < 12:
                break
            if left < HURRY_AT and not hurried:
                hurried = halfway = True
                messages.append({"role": "user", "content": (prompts.HURRY_EMPTY if await self.nothing_written(environment) else prompts.HURRY).format(left=int(left))})
            elif left < HALF_AT and not halfway and not verified:
                halfway = True
                remind = prompts.HALF if self.gui else prompts.DRAFT if await self.nothing_written(environment) else None
                if remind:
                    messages.append({"role": "user", "content": remind.format(left=int(left))})
            history.compact(messages, used, BUDGET, GUI_IMAGES if self.gui and "images" not in OFF else (12, 12),
                            TIGHT if waited >= SHORT_AFTER and "tight" not in OFF else None)
            try:
                short, r = await self.llm.call(order, messages, tools, self.deadline, "low" if hurried else "medium", choice,
                                               stick=GUI_STICK if self.gui else 2, render=self.render)
            except ContextTooLong as e:
                self.logger.warning("ngữ cảnh quá dài: %s", e)
                if len(messages) <= 3:
                    raise RuntimeError("đề bài vượt giới hạn ngữ cảnh") from e
                history.emergency(messages)
                used = 0
                continue
            except asyncio.TimeoutError:
                break
            except Exception as e:
                # Gateway hỏng ngay từ đầu, chưa làm được gì: để lỗi nổi lên, vòng 1 track2 sẽ chạy lại lượt.
                # Đã làm được một phần thì giữ lại và kết thúc êm: vòng 2 BTC không chạy lại (mục 6.3 tài liệu nộp bài).
                if type(e) in INFRA and not self.llm.answered:
                    raise
                self.logger.error("dừng sớm: %s: %s", type(e).__name__, str(e)[:300])
                break
            msg, choice = r.choices[0].message, "auto"
            waited += self.llm.stats["pace_wait_s"]
            self.to_pixel(short, msg)
            used, step = self.record(short, r, msg, context)
            said = history.keep_reading(messages, msg.content, getattr(msg, "reasoning_content", None))
            if not msg.tool_calls:
                idle += 1
                if idle >= 4:
                    break
                messages += [{"role": "assistant", "content": said or "(trống)"}, {"role": "user", "content": prompts.NUDGE}]
                choice = "required"
                continue
            idle = 0
            messages.append({"role": "assistant", "content": said, "tool_calls": [
                {"id": t.id, "type": "function", "function": {"name": t.function.name,
                 "arguments": t.function.arguments if not self.parse(t.function.arguments)[1] else "{}"}} for t in msg.tool_calls]})
            results, done, shown = [], False, []
            for t in msg.tool_calls:
                args, bad = self.parse(t.function.arguments)
                if bad:
                    out = f"Lỗi: {bad}. Nếu lệnh quá dài hãy chia nhỏ."
                elif t.function.name == "finish":
                    if len(msg.tool_calls) > 1:
                        out = "Hãy xem kết quả các công cụ khác trước, rồi gọi finish riêng."
                    elif not verified and self.deadline - time.monotonic() > HURRY_AT:
                        wrong = await self.output_problems(environment)
                        verified, out = True, (prompts.VERIFY_GUI if self.gui else prompts.VERIFY).format(instruction=instruction)
                        if self.stray:
                            out += "\n" + prompts.STRAY.format(files=", ".join(self.stray))
                        if self.failed and (old := await self.still_stale(environment)):
                            out += "\n" + prompts.STILL_STALE.format(files=", ".join(old))
                        if self.blank:
                            out += "\n" + prompts.EMPTY.format(files=", ".join(self.blank))
                        if wrong:
                            refused, out = refused + 1, out + "\n" + prompts.WRONG.format(problems=bullets(wrong))
                    elif refused < 2 and self.deadline - time.monotonic() > 30 and (wrong := await self.output_problems(environment)):
                        refused, out = refused + 1, prompts.WRONG.format(problems=bullets(wrong))      # tối đa hai lần, phòng khi đề khác mẫu
                    elif not pushed and "pending" not in OFF and self.deadline - time.monotonic() > ACT_AT and (todo := pending_items(args)):
                        pushed, out = True, prompts.PENDING.format(left=int(self.deadline - time.monotonic()), items=bullets(todo))
                    elif not pushed and self.deadline - time.monotonic() > ACT_AT and (web and not self.acted or self.gui and not verified):
                        # sắp hết giờ, model hay bỏ thao tác vì ngại rủi ro dù đã có đủ đáp án và còn đủ giờ cho một script
                        pushed, out = True, (prompts.NOT_ACTED_GUI if self.gui else prompts.NOT_ACTED).format(left=int(self.deadline - time.monotonic()))
                    else:
                        out, done = "OK", True
                else:
                    look = self.gui and t.function.name == "gui"
                    out, wrong_code = await asyncio.gather(self.dispatch(environment, t.function.name, args), self.misread(str(args.get("note") or ""), context, step) if look else asyncio.sleep(0))
                    if look and isinstance(out, list):
                        self.shots = [p["image_url"]["url"] for p in out if p["type"] == "image_url"]
                    if wrong_code:
                        out = out + [{"type": "text", "text": wrong_code}] if isinstance(out, list) else out + "\n" + wrong_code
                    if not look:
                        self.codes.update(CODE.findall(out if isinstance(out, str) else history.text_of({"content": out})))
                messages.append({"role": "tool", "tool_call_id": t.id, "content": out})
                text = out if isinstance(out, str) else "\n".join(p.get("text", "[ảnh]") for p in out)
                results.append({"source_call_id": t.id, "content": text})
                if t.function.name == "view_image" and isinstance(out, list) and "copy" not in OFF:
                    shown.append((out, results[-1]))
                step["observation"] = {"results": results}
                self.traj.save()
            if shown and self.deadline - time.monotonic() > ACT_AT:
                await self.copy_images(shown, context, step)
                self.traj.save()
            if done:
                break
        context.metadata = {"seconds": round(time.monotonic() - start, 1), "steps": len(self.traj.doc["steps"]) - 2, "verified": verified}
