"""Chạy BÊN TRONG container dưới tên sitecustomize.py: mỗi script Python của agent tự nạp nó, agent không phải gọi gì.
Khi agent gửi lại đúng một lần ghi (POST) đã thành công ở lệnh trước, trả kết quả cũ thay vì ghi lần hai.
Khi nội dung sắp gửi là tiếng Việt không dấu, dừng trước khi gửi, vì thư đã gửi thì không rút lại được.
Chỉ chặn khi chắc chắn; mọi trục trặc ở đây đều phải để request đi như thường. Chỉ dùng thư viện chuẩn."""
import base64
import hashlib
import json
import os
import re
import sys
import unicodedata
from urllib.parse import parse_qsl, urlsplit

LEDGER, COMMAND = os.environ.get("HARNESS_SO_GHI"), os.environ.get("HARNESS_LENH", "")
FORCE = "X-Gui-Lai"         # header để cố ý gửi lại hoặc gửi nguyên văn; bị gỡ trước khi gửi
NOT_DONE = re.compile(r"(?i)login|dang-?_?nhap|signin|error|err=|[?&/_-]loi\b")       # chuyển tới đây thì chưa chắc đã ghi
# Âm tiết tiếng Việt viết không dấu, bỏ những từ trùng với tiếng Anh
BARE = set("khong cua duoc nguoi kinh gui tong thanh toan quy khach ngay xin cam chung toi theo trong voi cac nhung nay xac nhan thong bao "
           "giao phieu tien luong cong cung cap yeu cau trang thai chua dat phong vui lien nhat hoac neu nhu dia dien thoai".split())


def unaccented(text):
    """Đoạn văn tiếng Việt bị viết không dấu. Bỏ qua chuỗi ngắn, tiêu đề trả lời (chép tiêu đề của khách), tên tệp, tiếng Anh."""
    words = [w.strip(".,;:!?()[]\"'<>-").lower() for w in text.split()]
    words = [w for w in words if w.isalpha()]
    if len(words) < 8 or re.match(r"(?i)\s*(re|fw|fwd)\s*:", text):
        return False
    hits = [w for w in words if w in BARE]
    return len(set(hits)) >= 4 and len(hits) > 2 * sum(not w.isascii() for w in words)


def fold(text):
    """Bỏ dấu, hoa thường và khoảng trắng thừa: chỉ khác nhau ở đó thì vẫn là cùng một lần ghi."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).split())


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, dict)):
        for v in value.values() if isinstance(value, dict) else value:
            yield from strings(v)


def read_body(request):
    """(nội dung để so trùng, các chuỗi văn bản, tóm tắt trường), hoặc None nếu là luồng không đọc trước được."""
    body, kind = request.body or b"", request.headers.get("Content-Type") or ""
    if isinstance(body, str):
        body = body.encode("utf-8")
    if not isinstance(body, bytes):
        return None
    edge = re.search(r"boundary=\"?([^\";]+)", kind)
    if edge:
        return hashlib.sha1(body.replace(edge[1].encode(), b"")).hexdigest(), [], "tệp"
    if "json" in kind:
        data = json.loads(body or b"null")
        return fold(json.dumps(data, sort_keys=True, ensure_ascii=False)), list(strings(data)), json.dumps(data, ensure_ascii=False)[:80]
    pairs = parse_qsl(body.decode("utf-8"), keep_blank_values=True)
    return json.dumps(sorted((k, fold(v)) for k, v in pairs)), [v for _, v in pairs], ", ".join(f"{k}={v[:30]}" for k, v in pairs[:3])


def tell(kind, text):
    with open(LEDGER + ".tin", "a", encoding="utf-8") as f:
        f.write(kind + "\t" + " ".join(text.split()) + "\n")


def look_up(key):
    """Lần ghi cũ ứng với lần gửi này, hoặc None. Lần gửi thứ n trong một lệnh ứng với lần ghi thứ n của các lệnh trước."""
    if not os.path.exists(LEDGER):
        return None
    with open(LEDGER, encoding="utf-8") as f:
        rows = [r for r in map(json.loads, f) if r["key"] == key]
    before, now = [r for r in rows if r["cmd"] != COMMAND and "status" in r], sum(r["cmd"] == COMMAND for r in rows)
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
        force, key, plain = request.headers.pop(FORCE, None), None, False
        try:
            got = read_body(request)
            if got:
                body, texts, brief = got
                where = f"POST {urlsplit(request.url).path} ({brief})"
                key = hashlib.sha1(json.dumps([request.url, request.headers.get("Cookie"), request.headers.get("Authorization"), body]).encode()).hexdigest()
                plain = not force and not os.environ.get("HARNESS_KHONG_DAU") and any(map(unaccented, texts))
                old = None if force or plain else look_up(key)
                if old:
                    r = Response()
                    r.status_code, r.reason, r.url, r.request, r.connection = old["status"], old["reason"], request.url, request, self
                    r.headers, r._content, r._content_consumed = CaseInsensitiveDict(old["headers"]), base64.b64decode(old["body"]), True
                    r.encoding = adapters.get_encoding_from_headers(r.headers)
                    note({"key": key, "cmd": COMMAND})
                    tell("lap", f"{where} -> {old['status']} {r.headers.get('Location', '')}")
                    return r
                if plain:
                    tell("khongdau", where)
        except Exception:       # sổ hỏng hoặc nội dung lạ: gửi như thường
            key = key if plain else None
        if plain:
            raise RequestException(f"[Harness] CHƯA gửi {where}: nội dung tiếng Việt không dấu. Viết lại đủ dấu rồi gửi.", request=request)
        r = real(self, request, *args, **kwargs)
        try:
            to = r.headers.get("Location", "")
            if key and (r.status_code == 201 or 300 <= r.status_code < 400) and "Set-Cookie" not in r.headers and not NOT_DONE.search(to) and len(r.content) < 200_000:
                note({"key": key, "cmd": COMMAND, "status": r.status_code, "reason": r.reason, "headers": dict(r.headers), "body": base64.b64encode(r.content).decode()})
                tell("ghi", f"{where} -> {r.status_code} {to}")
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
