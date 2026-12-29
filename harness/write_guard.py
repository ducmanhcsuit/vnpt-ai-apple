"""Chạy BÊN TRONG container dưới tên sitecustomize.py: mỗi script Python của agent tự nạp nó, agent không phải gọi gì.
Khi agent gửi lại đúng một lần ghi (POST) đã thành công ở lệnh trước, trả kết quả cũ thay vì ghi lần hai.
Khi nội dung sắp gửi là tiếng Việt không dấu, dừng trước khi gửi, vì thư đã gửi thì không rút lại được.
Khi trong mã của script có câu tiếng Việt không dấu, dừng ngay từ lần ghi đầu tiên, để không có phần nào ghi dở; mỗi câu chỉ dừng một lần.
Chỉ chặn khi chắc chắn; mọi trục trặc ở đây đều phải để request đi như thường. Chỉ dùng thư viện chuẩn."""
import ast
import base64
import hashlib
import json
import os
import re
import sys
import unicodedata
import warnings
from urllib.parse import parse_qsl, urlsplit

LEDGER, COMMAND = os.environ.get("HARNESS_LEDGER"), os.environ.get("HARNESS_COMMAND", "")
WRITTEN, REPEATED, UNACCENTED, NOTES = "written", "repeated", "unaccented", ".notes"      # loại lời nhắn và đuôi tệp chứa lời nhắn
FORCE = "X-Gui-Lai"         # header để cố ý gửi lại hoặc gửi nguyên văn; bị gỡ trước khi gửi
NOT_DONE = re.compile(r"(?i)login|dang-?_?nhap|signin|error|err=|[?&/_-]loi\b")       # chuyển tới đây thì chưa chắc đã ghi
LOGIN = re.compile(r"(?i)log-?_?in|sign-?_?in|dang-?_?nhap|/(?:auth|sessions?)\b")          # đường dẫn đăng nhập
SECRET = re.compile(rb"(?i)[\w-]*(?:pass|pwd|mat_?khau)[\w-]*\"?\s*[=:]")                    # nội dung có trường mật khẩu
# Âm tiết tiếng Việt viết không dấu, bỏ những từ trùng với tiếng Anh
BARE = set("khong cua duoc nguoi kinh gui tong thanh toan quy khach ngay xin cam chung toi theo trong voi cac nhung nay xac nhan thong bao "
           "giao phieu tien luong cong cung cap yeu cau trang thai chua dat phong vui lien nhat hoac neu nhu dia dien thoai "
           "nghi truoc phan hoi moi viec tren duoi kiem soat chuyen nhan vien hop".split())


def unaccented(text):
    """Đoạn văn tiếng Việt bị viết không dấu. Bỏ qua chuỗi ngắn, tiêu đề trả lời (chép tiêu đề của khách), tên tệp, tiếng Anh."""
    words = [w.strip(".,;:!?()[]\"'<>-").lower() for w in unicodedata.normalize("NFC", text).split()]     # chữ dạng NFD không qua được isalpha
    words = [w for w in words if w.isalpha()]
    if len(words) < 8 or re.match(r"(?i)\s*(re|fw|fwd)\s*:", text):
        return False
    hits = [w for w in words if w in BARE]
    return len(set(hits)) >= 4 and len(hits) > 2 * sum(not w.isascii() for w in words)


def fold(text):
    """Bỏ khác biệt về dạng Unicode, hoa thường và khoảng trắng thừa: chỉ khác nhau ở đó thì vẫn là cùng một lần ghi.
    Khác dấu là khác nội dung ("Hòa" và "Hoa" là hai người), phải gửi thật."""
    return " ".join(unicodedata.normalize("NFC", text).lower().split())


def sources():
    """Mã nguồn của script đang chạy: file, chuỗi sau -c, hoặc heredoc đọc từ dòng lệnh của tiến trình cha."""
    path, argv = getattr(sys.modules.get("__main__"), "__file__", None), getattr(sys, "orig_argv", [])
    if path and os.path.isfile(path):       # đọc từ heredoc thì __file__ là "<stdin>"
        with open(path, encoding="utf-8") as f:
            return [f.read()]
    if "-c" in argv:
        return [argv[argv.index("-c") + 1]]
    with open(f"/proc/{os.getppid()}/cmdline", encoding="utf-8") as f:
        return [m[2] for m in re.finditer(r"python[^\n]*<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\1(?=\s|\0|$)", f.read(), re.S)]


def literal(node):
    """Phần chữ viết sẵn của một biểu thức; chỗ điền biến thành khoảng trắng. Ghép cả f-string, phép cộng và join."""
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else " "
    if isinstance(node, ast.JoinedStr):
        return "".join(map(literal, node.values))
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return literal(node.left) + literal(node.right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "join" and node.args and isinstance(node.args[0], (ast.List, ast.Tuple)):
        return " ".join(map(literal, node.args[0].elts))
    return " "


def script_texts(source):
    """Các chuỗi viết sẵn trong mã, trừ chú thích, docstring, print và thông báo lỗi, vì chúng không được gửi đi."""
    todo = [ast.parse(source)]
    while todo:
        node = todo.pop()
        if isinstance(node, (ast.Raise, ast.Assert)) or isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) \
                or isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "print":
            continue
        text = literal(node)
        if text.strip():
            yield text
        todo.extend(ast.iter_child_nodes(node))


def bare_in_script(cache=[]):
    """{mã băm: câu} của các câu tiếng Việt không dấu trong script. Không đọc được mã thì coi như không có."""
    if not cache:
        found = {}
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                for source in sources():
                    found.update((hashlib.sha1(t.encode()).hexdigest(), t) for t in script_texts(source) if unaccented(t))
        except Exception:
            pass
        cache.append(found)
    return cache[0]


def unsent_script():
    """Một câu không dấu trong script mà chưa lệnh nào trước đây bị dừng vì nó, hoặc None. Nhớ lại để lần sau cho qua:
    câu đó có thể chỉ là dữ liệu đối chiếu; nếu thật sự được gửi thì vẫn bị chặn ở chính lần gửi đó."""
    found = bare_in_script()
    if not found:
        return None
    seen = {h for r in rows() if "bare" in r and r["cmd"] != COMMAND for h in r["bare"]}
    fresh = [t for h, t in found.items() if h not in seen]
    if fresh:
        note({"cmd": COMMAND, "bare": list(found)})
    return fresh[0] if fresh else None


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, dict)):
        for v in value.values() if isinstance(value, dict) else value:
            yield from strings(v)


def form_texts(body, edge):
    """Các trường chữ của một form multipart; phần là tệp đính kèm hoặc không phải UTF-8 thì bỏ qua."""
    for part in body.split(b"--" + edge):
        head, _, value = part.partition(b"\r\n\r\n")
        if value and b"filename" not in head:
            try:
                yield value.decode("utf-8").strip()
            except UnicodeDecodeError:
                pass


def read_body(request):
    """(nội dung để so trùng, các chuỗi văn bản, tóm tắt trường), hoặc None nếu là luồng không đọc trước được."""
    body, kind = request.body or b"", request.headers.get("Content-Type") or ""
    if isinstance(body, str):
        body = body.encode("utf-8")
    if not isinstance(body, bytes):
        return None
    edge = re.search(r"boundary=\"?([^\";]+)", kind)
    if edge:
        return hashlib.sha1(body.replace(edge[1].encode(), b"")).hexdigest(), list(form_texts(body, edge[1].encode())), "tệp"
    if "json" in kind:
        data = json.loads(body or b"null")
        return fold(json.dumps(data, sort_keys=True, ensure_ascii=False)), list(strings(data)), json.dumps(data, ensure_ascii=False)[:80]
    pairs = parse_qsl(body.decode("utf-8"), keep_blank_values=True)
    return json.dumps(sorted((k, fold(v)) for k, v in pairs)), [v for _, v in pairs], ", ".join(f"{k}={v[:30]}" for k, v in pairs[:3])


def tell(kind, text):
    """Để lại một dòng cho harness; parse_notes đọc lại."""
    with open(LEDGER + NOTES, "a", encoding="utf-8") as f:
        f.write(kind + "\t" + " ".join(text.split()) + "\n")


def parse_notes(lines):
    """Các dòng của tell, chia theo loại."""
    kinds = {WRITTEN: [], REPEATED: [], UNACCENTED: []}
    for kind, _, text in (x.partition("\t") for x in lines):
        if kind in kinds:
            kinds[kind].append(text)
    return kinds


def rows():
    if not os.path.exists(LEDGER):
        return []
    with open(LEDGER, encoding="utf-8") as f:
        return [json.loads(x) for x in f]


def identity(cookie):
    """Người gửi. Cookie do một lần đăng nhập đã thấy cấp thì thay bằng chính lần đăng nhập đó, để script đăng nhập lại
    cùng tài khoản vẫn được nhận ra. Cookie không rõ nguồn thì giữ nguyên, tức là coi như người khác."""
    logins, out = [r for r in rows() if "login" in r], []
    for pair in sorted(p.strip() for p in (cookie or "").split(";") if p.strip()):
        owners = {r["login"] for r in logins if pair in r["cookies"]}
        out.append([pair.split("=")[0], owners.pop()] if len(owners) == 1 else pair)
    return out


def new_cookies(response):
    """Các cặp tên=giá trị mà phản hồi đặt."""
    headers = getattr(response.raw, "headers", None)
    return [c.split(";")[0].strip() for c in headers.getlist("Set-Cookie")] if hasattr(headers, "getlist") else []


def look_up(key):
    """Lần ghi cũ ứng với lần gửi này, hoặc None. Lần gửi thứ n trong một lệnh ứng với lần ghi thứ n của các lệnh trước."""
    same = [r for r in rows() if r.get("key") == key]
    before, now = [r for r in same if r["cmd"] != COMMAND and "status" in r], sum(r["cmd"] == COMMAND for r in same)
    return before[now] if now < len(before) else None


def note(row):
    with open(LEDGER, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def install(adapters):
    from requests import Response
    from requests.exceptions import RequestException
    from requests.structures import CaseInsensitiveDict
    real = adapters.HTTPAdapter.send

    def send(self, request, *args, **kwargs):
        if request.method != "POST":
            return real(self, request, *args, **kwargs)
        force, key, login, no_accents = request.headers.pop(FORCE, None), None, None, False
        try:
            got = read_body(request)
            if got:
                body, texts, brief = got
                where = f"POST {urlsplit(request.url).path} ({brief})"
                key = hashlib.sha1(json.dumps([request.url, identity(request.headers.get("Cookie")), request.headers.get("Authorization"), body]).encode()).hexdigest()
                raw = request.body.encode("utf-8") if isinstance(request.body, str) else request.body or b""
                if LOGIN.search(urlsplit(request.url).path) or SECRET.search(raw):
                    login = hashlib.sha1(json.dumps([request.url, body]).encode()).hexdigest()
                no_accents = not force and not os.environ.get("HARNESS_ALLOW_UNACCENTED") and any(map(unaccented, texts))
                bare = None if force or no_accents or os.environ.get("HARNESS_ALLOW_UNACCENTED") else unsent_script()
                if bare:
                    no_accents = True
                    where += f': trong script có câu "{" ".join(bare.split())[:80]}". Dừng từ lần ghi này để không ghi dở: viết đủ dấu cho MỌI nội dung sẽ gửi, kể cả ghi chú ngắn; nếu câu đó không được gửi đi thì chạy lại nguyên script'
                old = None if force or no_accents else look_up(key)
                if old:
                    r = Response()
                    r.status_code, r.reason, r.url, r.request, r.connection = old["status"], old["reason"], request.url, request, self
                    r.headers, r._content, r._content_consumed = CaseInsensitiveDict(old["headers"]), base64.b64decode(old["body"]), True
                    r.encoding = adapters.get_encoding_from_headers(r.headers)
                    note({"key": key, "cmd": COMMAND})
                    tell(REPEATED, f"{where} -> {old['status']} {r.headers.get('Location', '')}")
                    return r
                if no_accents:
                    tell(UNACCENTED, where)
        except Exception:       # sổ hỏng hoặc nội dung lạ: gửi như thường
            key = key if no_accents else None
        if no_accents:
            raise RequestException(f"[Harness] CHƯA gửi {where}: nội dung tiếng Việt không dấu. Viết lại đủ dấu rồi gửi.", request=request)
        r = real(self, request, *args, **kwargs)
        try:
            to, given = r.headers.get("Location", ""), "Set-Cookie" in r.headers
            if login and given:
                note({"login": login, "cookies": new_cookies(r)})
            if key and (r.status_code == 201 or 300 <= r.status_code < 400) and not (login and given) and not NOT_DONE.search(to) and len(r.content) < 200_000:
                note({"key": key, "cmd": COMMAND, "status": r.status_code, "reason": r.reason, "headers": dict(r.headers), "body": base64.b64encode(r.content).decode()})
                tell(WRITTEN, f"{where} -> {r.status_code} {to}")
        except Exception:
            pass
        return r

    adapters.HTTPAdapter.send = send


class Hook:
    """Chờ tới khi script nạp requests.adapters rồi mới gắn vào, để script không dùng requests không bị chậm."""
    busy = False

    def find_spec(self, name, path=None, target=None):
        if name != "requests.adapters" or self.busy:
            return None
        import importlib.util
        self.busy = True
        try:
            spec = importlib.util.find_spec(name)
        finally:
            self.busy = False
        if spec and spec.loader:
            run = spec.loader.exec_module

            def exec_module(module):
                run(module)
                sys.meta_path.remove(self)
                try:
                    install_later(module)
                except Exception:
                    pass
            spec.loader.exec_module = exec_module
        return spec


def install_later(adapters):
    """requests chưa nạp xong lúc này nên chưa import được Response; bọc send để lần gửi đầu tiên mới gắn thật."""
    real = adapters.HTTPAdapter.send

    def first(self, *args, **kwargs):
        if adapters.HTTPAdapter.send is first:
            adapters.HTTPAdapter.send = real
            try:
                install(adapters)
            except Exception:
                adapters.HTTPAdapter.send = real
        return adapters.HTTPAdapter.send(self, *args, **kwargs)
    adapters.HTTPAdapter.send = first


if LEDGER:
    sys.meta_path.insert(0, Hook())
