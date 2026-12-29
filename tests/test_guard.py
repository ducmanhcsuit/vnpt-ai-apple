"""Test offline cho chặn ghi trùng, chặn thư không dấu và kiểm file kết quả. Chạy: python tests/test_guard.py"""
import json, os, subprocess, sys, tempfile, threading, unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness import output_check, prompts, write_guard

GOT = []


class App(BaseHTTPRequestHandler):
    """Web app giả: POST /new tạo bản ghi rồi chuyển trang; /loi trả trang báo lỗi 200; /login đặt cookie."""
    def do_POST(self):
        GOT.append((self.path, self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()))
        assert "X-Gui-Lai" not in self.headers, "header của harness không được lọt tới máy chủ"
        self.send_response(200 if self.path == "/loi" else 303)
        if self.path == "/login": self.send_header("Set-Cookie", "session=a")
        if self.path in ("/dang-nhap", "/ghi-co-cookie"): self.send_header("Set-Cookie", f"sid=s{len(GOT)}; Path=/")      # mỗi lần một cookie mới
        if self.path != "/loi": self.send_header("Location", "/login" if self.path == "/het-phien" else f"/don/DH-{len(GOT)}")
        self.send_header("Content-Length", "2"); self.end_headers(); self.wfile.write(b"ok")
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Length", "3"); self.end_headers(); self.wfile.write(b"xem")
    def log_message(self, *a): pass


srv = ThreadingHTTPServer(("127.0.0.1", 0), App)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}"
TMP = Path(tempfile.mkdtemp())
(TMP / "sitecustomize.py").write_text(Path(write_guard.__file__).read_text(encoding="utf-8"), encoding="utf-8")
COMMAND = 0


def script(code, same=False, **env):
    """Chạy một đoạn Python như một lệnh shell của agent. Trả về (stdout, stderr, thông báo của harness)."""
    global COMMAND
    COMMAND += not same
    e = {**os.environ, "PYTHONPATH": str(TMP), "HARNESS_LEDGER": str(TMP / "writes"), "HARNESS_COMMAND": str(COMMAND), "PYTHONIOENCODING": "utf-8", **env}
    r = subprocess.run([sys.executable, "-c", f"import requests\nU={URL!r}\n" + code], env=e, capture_output=True, text=True, encoding="utf-8")
    notes = TMP / "writes.notes"
    said = notes.read_text(encoding="utf-8").splitlines() if notes.exists() else []
    notes.unlink(missing_ok=True)
    return r.stdout.strip(), r.stderr, said


def shell(command, **env):
    """Như script, nhưng chạy cả một lệnh bash (để thử file và heredoc)."""
    return script("import os, subprocess; e={**os.environ}; " + f"subprocess.run(['timeout','20','bash','-c',{command!r}], env=e)", **env)


def new(note="Đơn theo thư", kh="KH-1", more="allow_redirects=False", path="/new"):
    return f"r=requests.post(U+{path!r}, data={{'kh':{kh!r},'note':{note!r}}}, {more}); print(r.status_code, r.headers.get('Location'), len(r.history))\n"


def main():
    # chạy lại script: phần đã ghi trả kết quả cũ, phần mới vẫn gửi thật
    out, _, said = script(new()); assert out == "303 /don/DH-1 0" and len(said) == 1 and said[0].startswith("written\t") and "KH-1" in said[0], (out, said)
    out, err, said = script(new() + new(kh="KH-2"))
    assert out.splitlines() == ["303 /don/DH-1 0", "303 /don/DH-2 0"] and len(GOT) == 2, (out, err, GOT)
    assert [s.split("\t")[0] for s in said] == ["repeated", "written"], said
    for same in ("đơn  theo THƯ", unicodedata.normalize("NFD", "Đơn theo thư")):
        assert script(new(note=same))[0] == "303 /don/DH-1 0" and len(GOT) == 2, "chỉ khác hoa thường, khoảng trắng, dạng Unicode thì vẫn là trùng"
    out, _, _ = script(new(more="allow_redirects=True")); assert out == "200 None 1" and len(GOT) == 2, ("vẫn đi theo chuyển trang như thường", out)
    # khác một trường, khác phiên, hoặc cố ý gửi lại thì gửi thật
    n = len(GOT)
    script(new(note="Đơn khác")); script(new(more="cookies={'session':'b'}, allow_redirects=False")); script(new(more="headers={'X-Gui-Lai':'1'}, allow_redirects=False"))
    assert len(GOT) == n + 3
    # chỉ khác dấu là hai bản ghi khác nhau, cả dạng form lẫn JSON
    n = len(GOT); script(new(kh="Trần Hòa")); out, _, said = script(new(kh="Trần Hoa")); assert len(GOT) == n + 2 and said[0].startswith("written\t"), (out, said)
    n = len(GOT); js = "r=requests.post(U+'/api', json={'ten':'Trần Hòa'}, allow_redirects=False)"
    script(js); script(js.replace("Hòa", "Hoa")); assert len(GOT) == n + 2
    # lặp có chủ ý trong cùng một lệnh thì gửi đủ; chạy lại cả lệnh thì không gửi thêm; dư ra một lần thì lần đó gửi thật
    n = len(GOT); twice = new(kh="KH-9") * 2
    script(twice); assert len(GOT) == n + 2
    script(twice); assert len(GOT) == n + 2
    script(new(kh="KH-9") * 3); assert len(GOT) == n + 3
    # không chắc là đã ghi thì không chặn: trang lỗi 200, đăng nhập, bị đẩy về trang đăng nhập
    for p in ("/loi", "/login", "/het-phien"):
        n = len(GOT); script(new(path=p)); script(new(path=p)); assert len(GOT) == n + 2, p
    n = len(GOT); up = "r=requests.post(U+'/tep', files={'f':('a.txt',b'x')}, allow_redirects=False); print(r.status_code)"
    script(up); script(up); assert len(GOT) == n + 1, "tải tệp: ranh giới multipart ngẫu nhiên không làm khác nội dung"
    n = len(GOT); js = "r=requests.post(U+'/api', json={'a':1,'b':'x'}, allow_redirects=False)"
    script(js); script(js.replace("'a':1,'b':'x'", "'b':'x','a':1")); assert len(GOT) == n + 1
    # script đăng nhập lại được cookie mới: cùng tài khoản thì vẫn nhận ra lần ghi cũ, tài khoản khác thì gửi thật
    def as_user(user, more=""):
        return f"s=requests.Session(); s.post(U+'/dang-nhap', data={{'u':{user!r},'mat_khau':'x'}}, allow_redirects=False)\nr=s.post(U+'/new', data={{'kh':'KH-20'}}, allow_redirects=False)\n" + more
    writes = lambda: sum(p == "/new" for p, _ in GOT)
    n = writes(); script(as_user("an")); script(as_user("an")); assert writes() == n + 1
    script(as_user("binh")); assert writes() == n + 2
    # phản hồi của lần ghi có đặt cookie (thông báo một lần) vẫn được nhớ
    n = len(GOT); script(new(path="/ghi-co-cookie")); script(new(path="/ghi-co-cookie")); assert len(GOT) == n + 1
    print("ok chặn ghi trùng")

    body = "Kinh gui Quy khach, chung toi xac nhan don hang cua Quy khach. Tong thanh toan: 42484000 dong. Xin cam on."
    good = "Kính gửi Quý khách, chúng tôi xác nhận đơn hàng của Quý khách. Tổng thanh toán: 42484000 đồng."
    n = len(GOT)
    out, err, said = script(new(note=body)); assert len(GOT) == n and "không dấu" in err and said[0].startswith("unaccented\t"), (out, err, said)
    script(new(note=body), HARNESS_ALLOW_UNACCENTED="1"); script(new(note=good)); script(new(note=body, kh="KH-3", more="headers={'X-Gui-Lai':'1'}")); assert len(GOT) == n + 3
    # thư không nằm sẵn trong script (ở đây viết ngược) nên ghi chú ngắn không dấu đứng trước đã được ghi: giữ nguyên chữ thì không ghi lại, thêm dấu thì thành bản ghi mới.
    # Lời nhắc UNACCENTED phải nói đúng như vậy
    short = lambda t: new(note=t, kh="KH-30")
    n = len(GOT); _, _, said = script(short("Da giao hang") + new(note=body, kh="KH-31").replace(repr(body), repr(body[::-1]) + "[::-1]")); assert len(GOT) == n + 1 and [s.split("\t")[0] for s in said] == ["written", "unaccented"], said
    script(short("Da giao hang") + new(note=good, kh="KH-31")); assert len(GOT) == n + 2
    script(short("Đã giao hàng") + new(note=good, kh="KH-31")); assert len(GOT) == n + 3
    told = prompts.UNACCENTED.format(writes="- x"); assert "giữ nguyên từng chữ" in told and "sẽ tạo thêm bản ghi" in told and '{"X-Gui-Lai": "1"}' in told, told
    # câu không dấu nằm sẵn trong script: dừng ngay ở lần ghi đầu, ghi chú ngắn đứng trước chưa bị gửi
    def letter(k, note="Da giao hang"):
        return f"import requests\nten='Lan'\n" + new(note=note, kh="KH-4").replace("U+", repr(URL) + "+") + k
    send = f"requests.post({URL!r}+'/thu', data={{'t': t}}, allow_redirects=False)\n"
    f_string = 't=f"Kinh gui {ten}, chung toi xac nhan {ten} da dat phong hop"\n'
    plus = 't="Kinh gui " + ten + ", chung toi thong bao phieu " + ten + " chua thanh toan"\n'
    joined = 't="\\n".join(["Kinh gui quy khach", "Chung toi xin cam on", f"Tong tien {ten}"])\n'
    for i, t in enumerate((f_string, plus, joined)):
        (TMP / f"s{i}.py").write_text(letter(t + send), encoding="utf-8")
        run = [f"python3 {TMP}/s{i}.py", f"python3 - <<'EOF'\n{letter(t + send)}EOF", f"cd /tmp; python3 <<EOF | cat\n{letter(t + send)}EOF\necho xong"][i]
        n = len(GOT); _, err, said = shell(run); assert len(GOT) == n and len(said) == 1 and said[0].startswith("unaccented\t") and "trong script có câu" in said[0], (run, err, said)
    # bắt lỗi rồi chạy tiếp trong cùng một lệnh thì vẫn dừng; sửa đủ dấu cả script thì ghi đủ, mỗi thứ một lần
    old = "De nghi quy khach thanh toan phieu nay truoc ngay mai, xin cam on"
    tries = f"T={old!r}\nfor k in ('KH-5','KH-6'):\n  try: requests.post(U+'/new', data={{'kh':k,'note':'Da giao'}}, allow_redirects=False)\n  except requests.RequestException: pass\n"
    n = len(GOT); script(tries); assert len(GOT) == n
    # câu chỉ để đối chiếu, không gửi: chạy lại nguyên script thì đi; còn nếu gửi thật thì vẫn bị chặn
    script(tries); assert len(GOT) == n + 2
    n = len(GOT); script(new(note=old)); assert len(GOT) == n
    fixed = letter("t='Kính gửi Lan, chúng tôi xác nhận đã đặt phòng họp'\n" + send, note="Đã giao hàng")
    n = len(GOT); script(fixed); assert len(GOT) == n + 2
    # docstring, chú thích, print, thông báo lỗi không được gửi nên không tính; đề cho phép không dấu hoặc cố ý gửi thì thôi
    other = "Chung toi xac nhan khong the giao phieu nay truoc ngay mai"
    quiet = f"{other!r}\n# {other}\nprint({other!r})\nassert 1, {other!r}\n"
    n = len(GOT); script(quiet + new(kh="KH-7")); assert len(GOT) == n + 1
    script(f"x={other!r}\n" + new(kh="KH-8"), HARNESS_ALLOW_UNACCENTED="1"); assert len(GOT) == n + 2
    script(f"x={other!r}\n" + new(kh="KH-8", more="headers={'X-Gui-Lai':'1'}, allow_redirects=False")); assert len(GOT) == n + 3
    # thư có tệp đính kèm cũng được kiểm; tên và nội dung tệp thì không
    mail = "r=requests.post(U+'/thu', data={'noi_dung':%r}, files={'f':('bao gia.txt',%r.encode())}, allow_redirects=False)"
    n = len(GOT); _, err, said = script(mail % (body, "x")); assert len(GOT) == n and said[0].startswith("unaccented\t"), (err, said)
    script((mail % (good, body[::-1])).replace(".encode()", "[::-1].encode()")); assert len(GOT) == n + 1
    assert write_guard.unaccented("De nghi Quy cong ty xem lai bang gia moi va phan hoi truoc thu Sau")
    for t in ("Re: Dat hang cho phong hoc moi", "Please confirm the order and send the invoice to our office by Monday, thank you",
              good + " Thư gốc: " + body[:40], "/app/output/bao_cao_thanh_toan_khong_duoc_xoa.pdf", "SELECT ten FROM khach WHERE ma = 1"):
        assert not write_guard.unaccented(t), t
    nfd = unicodedata.normalize("NFD", "Xin vui lòng giao cho anh Thanh theo phiếu trong hôm nay, cung cấp tin cho phòng")
    assert not write_guard.unaccented(nfd), "thư đủ dấu dạng NFD không phải là không dấu"
    n = len(GOT); script(new(note=nfd)); assert len(GOT) == n + 1
    assert write_guard.unaccented(unicodedata.normalize("NFD", body))
    print("ok chặn thư không dấu")
    # thiếu biến môi trường hoặc sổ không ghi được thì Python vẫn chạy bình thường
    n = len(GOT); assert script(new(), HARNESS_LEDGER="")[0].startswith("303") and script(new(), HARNESS_LEDGER="/khong/co/so")[0].startswith("303") and len(GOT) == n + 2
    print("ok hỏng sổ thì không cản việc")

    de = """Ghi `/app/output/answer.json`:
```json
{"don": [{"ma": "<mã>", "tien": <số nguyên đồng>}, ...], "sai": ["<mã>", ...], "tong": <tổng tiền>, "theo_kho": {"<mã kho>": <số>}}
```
Lưu bảng vào /app/output/bang.xlsx. Tệp khác ở /app/output/khoi_phuc/<thu_muc>/..."""
    assert output_check.paths(de) == ["/app/output/answer.json", "/app/output/bang.xlsx"]
    def bad(ans, xlsx=b"PK\3\4", de=de):
        return output_check.problems(de, {"/app/output/answer.json": ans if ans is None or isinstance(ans, bytes) else json.dumps(ans, ensure_ascii=False).encode(), "/app/output/bang.xlsx": xlsx})
    ok = {"don": [{"ma": "A", "tien": 5}], "sai": [], "tong": 5, "theo_kho": {"K1": 2}}
    assert bad(ok) == [] and bad({**ok, "don": []}) == [] and bad({**ok, "tong": None}) == [], "giá trị rỗng đã có lời nhắc riêng"
    for ans, word in ((None, "chưa có"), (b"", "rỗng"), (b"{'a':1}", "JSON"), ({k: v for k, v in ok.items() if k != "sai"}, "thiếu khóa sai"),
                      ({**ok, "them": 1}, "thừa khóa them"), ({**ok, "tong": "5"}, "tong"), ({**ok, "don": [{"ma": 7, "tien": 5}]}, "don[].ma"),
                      ({**ok, "don": [{"ma": "A", "tien": 5.5}]}, "don[].tien"), ({**ok, "don": {}}, "don"), ({**ok, "theo_kho": {"K1": "2"}}, "theo_kho"), ([ok], "đối tượng"),
                      ({**ok, "sai": [body]}, "không dấu")):
        got = bad(ans); assert len(got) == 1 and word in got[0], (ans, got)
    assert len(bad(ok, xlsx=b"abc")) == 1 and len(bad(ok, xlsx=None)) == 1
    assert bad({"la": 1}, de="Ghi /app/output/answer.json và /app/output/bang.xlsx, không có mẫu") == [], "đề không có mẫu thì chỉ kiểm tồn tại và đọc được"
    assert bad({"la": 1}, de=de + "\n```json\n{\"b\": 1}\n```") == [], "nhiều mẫu thì không đoán"
    sample = 'Ghi /app/output/answer.json\n```json\n{"tu_choi": {"NP-....": "<lý do>"}, "lech": [<mã hàng mà giá khác>, ...]}\n```'
    assert output_check.problems(sample, {"/app/output/answer.json": '{"tu_choi": {"NP-12": "x", "NP-13": "y"}, "lech": ["A"]}'.encode()}) == [], "khóa có dấu chấm là chỗ trống; chỗ trống không ghi là số thì không đoán"
    # khóa dạng NFD, kể cả viết \uXXXX, vẫn khớp mẫu; khóa sai thật vẫn bị báo
    dau = 'Ghi `/app/output/answer.json` đúng định dạng:\n\n```json\n{"mã": "<mã>"}\n```'
    for ascii in (True, False):
        nfd = json.dumps({unicodedata.normalize("NFD", "mã"): "A"}, ensure_ascii=ascii).encode()
        assert output_check.problems(dau, {"/app/output/answer.json": nfd}) == []
    assert len(output_check.problems(dau, {"/app/output/answer.json": b'{"ma": "A"}'})) == 2
    # khối JSON không đi liền với file kết quả thì không phải mẫu
    for api in ('Gọi API với nội dung:\n```json\n{"ma": "A", "sl": 1}\n```\nGhi tổng vào /app/output/answer.json, khóa `tong`.',
                'Ghi tổng vào /app/output/answer.json, khóa `tong`.\n\nVí dụ gọi API:\n```json\n{"ma": "A", "sl": 1}\n```'):
        assert output_check.problems(api, {"/app/output/answer.json": b'{"tong": 5}'}) == [], api
    print("ok kiểm file kết quả")


main()
