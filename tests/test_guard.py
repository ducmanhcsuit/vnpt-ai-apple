"""Test offline cho chặn ghi trùng, chặn thư không dấu và kiểm file kết quả. Chạy: python tests/test_guard.py"""
import json, os, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from harness import output_check, write_guard

GOT = []


class App(BaseHTTPRequestHandler):
    """Web app giả: POST /new tạo bản ghi rồi chuyển trang; /loi trả trang báo lỗi 200; /login đặt cookie."""
    def do_POST(self):
        GOT.append((self.path, self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()))
        assert "X-Gui-Lai" not in self.headers, "header của harness không được lọt tới máy chủ"
        self.send_response(200 if self.path == "/loi" else 303)
        if self.path == "/login": self.send_header("Set-Cookie", "session=a")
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
LENH = 0


def script(code, same=False, **env):
    """Chạy một đoạn Python như một lệnh shell của agent. Trả về (stdout, stderr, thông báo của harness)."""
    global LENH
    LENH += not same
    e = {**os.environ, "PYTHONPATH": str(TMP), "HARNESS_SO_GHI": str(TMP / "so"), "HARNESS_LENH": str(LENH), "PYTHONIOENCODING": "utf-8", **env}
    r = subprocess.run([sys.executable, "-c", f"import requests\nU={URL!r}\n" + code], env=e, capture_output=True, text=True, encoding="utf-8")
    tin = TMP / "so.tin"
    said = tin.read_text(encoding="utf-8").splitlines() if tin.exists() else []
    tin.unlink(missing_ok=True)
    return r.stdout.strip(), r.stderr, said


def new(note="Đơn theo thư", kh="KH-1", more="allow_redirects=False", path="/new"):
    return f"r=requests.post(U+{path!r}, data={{'kh':{kh!r},'note':{note!r}}}, {more}); print(r.status_code, r.headers.get('Location'), len(r.history))\n"


def main():
    # chạy lại script: phần đã ghi trả kết quả cũ, phần mới vẫn gửi thật
    out, _, said = script(new()); assert out == "303 /don/DH-1 0" and len(said) == 1 and said[0].startswith("ghi\t") and "KH-1" in said[0], (out, said)
    out, err, said = script(new() + new(kh="KH-2"))
    assert out.splitlines() == ["303 /don/DH-1 0", "303 /don/DH-2 0"] and len(GOT) == 2, (out, err, GOT)
    assert [s.split("\t")[0] for s in said] == ["lap", "ghi"], said
    assert script(new(note="don  theo THU"))[0] == "303 /don/DH-1 0" and len(GOT) == 2, "chỉ khác dấu, hoa thường, khoảng trắng thì vẫn là trùng"
    out, _, _ = script(new(more="allow_redirects=True")); assert out == "200 None 1" and len(GOT) == 2, ("vẫn đi theo chuyển trang như thường", out)
    # khác một trường, khác phiên, hoặc cố ý gửi lại thì gửi thật
    n = len(GOT)
    script(new(note="Đơn khác")); script(new(more="cookies={'session':'b'}, allow_redirects=False")); script(new(more="headers={'X-Gui-Lai':'1'}, allow_redirects=False"))
    assert len(GOT) == n + 3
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
    print("ok chặn ghi trùng")

    body = "Kinh gui Quy khach, chung toi xac nhan don hang cua Quy khach. Tong thanh toan: 42484000 dong. Xin cam on."
    good = "Kính gửi Quý khách, chúng tôi xác nhận đơn hàng của Quý khách. Tổng thanh toán: 42484000 đồng."
    n = len(GOT)
    out, err, said = script(new(note=body)); assert len(GOT) == n and "không dấu" in err and said[0].startswith("khongdau\t"), (out, err, said)
    script(new(note=body), HARNESS_KHONG_DAU="1"); script(new(note=good)); script(new(note=body, kh="KH-3", more="headers={'X-Gui-Lai':'1'}")); assert len(GOT) == n + 3
    for t in ("Re: Dat hang cho phong hoc moi", "Please confirm the order and send the invoice to our office by Monday, thank you",
              good + " Thư gốc: " + body[:40], "/app/output/bao_cao_thanh_toan_khong_duoc_xoa.pdf", "SELECT ten FROM khach WHERE ma = 1"):
        assert not write_guard.unaccented(t), t
    print("ok chặn thư không dấu")
    # thiếu biến môi trường hoặc sổ không ghi được thì Python vẫn chạy bình thường
    n = len(GOT); assert script(new(), HARNESS_SO_GHI="")[0].startswith("303") and script(new(), HARNESS_SO_GHI="/khong/co/so")[0].startswith("303") and len(GOT) == n + 2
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
    mau = 'Ghi /app/output/answer.json\n```json\n{"tu_choi": {"NP-....": "<lý do>"}, "lech": [<mã hàng mà giá khác>, ...]}\n```'
    assert output_check.problems(mau, {"/app/output/answer.json": '{"tu_choi": {"NP-12": "x", "NP-13": "y"}, "lech": ["A"]}'.encode()}) == [], "khóa có dấu chấm là chỗ trống; chỗ trống không ghi là số thì không đoán"
    print("ok kiểm file kết quả")


main()
