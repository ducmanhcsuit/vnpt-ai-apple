"""Sinh 3 task tự viết theo dạng "xử lý nghiệp vụ theo quy chế" vào eval/tasks/tu-viet/.

Chạy: .venv/bin/python eval/gen_d6.py   (cần google-chrome để in PDF)
Dữ liệu nền (khách, đơn cũ) chép từ task public thuộc tập dev; tình huống, quy chế và đáp án do đội viết.
Đáp án tính bằng hàm áp quy chế, rồi so với đáp án tính tay (MANUAL); lệch thì dừng.
"""
import json
import shutil
import sqlite3
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "eval/tasks/tu-viet"
PUBLIC = ROOT / "tasks/public"
EXAMPLE = ROOT / "tasks/examples/d6.huy-doi-don.s0002"
pdf_jobs = []


# ---------- tiện ích ----------
def sql(v):
    if v is None:
        return "NULL"
    return str(v) if isinstance(v, int) else "'" + v.replace("'", "''") + "'"


def insert(table, cols, rows):
    body = ",\n".join(" (" + ", ".join(sql(v) for v in r) + ")" for r in rows)
    return f"INSERT INTO {table} ({cols}) VALUES\n{body};\n\n"


def split_seed(task, first_background_line):
    """(phần CREATE TABLE, phần dữ liệu nền) của seed.sql trong một task dev."""
    lines = next((PUBLIC / task / "environment").glob("*/seed.sql")).read_text(encoding="utf-8").splitlines(True)
    schema = "".join(lines[: next(i for i, s in enumerate(lines) if s.startswith("INSERT"))])
    return schema, "".join(lines[first_background_line - 1:]), lines


def vnd(n):
    return f"{n:,}".replace(",", ".")


def dmy(iso):
    return date.fromisoformat(iso).strftime("%d/%m/%Y")


CSS = """<meta charset=utf-8><style>@page{size:A4;margin:22mm 20mm}
body{font-family:'Liberation Serif';font-size:12.5pt;line-height:1.4}h1{font-size:15pt;text-align:center;margin:0}
.c{text-align:center}.r{text-align:right}table{border-collapse:collapse;width:100%;margin:8px 0}
td,th{border:1px solid #444;padding:4px 6px;vertical-align:top}</style>"""


def pdf(path, html):
    pdf_jobs.append((path, CSS + html))


def print_pdf(job):
    path, html = job
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "a.html"
        src.write_text(html, encoding="utf-8")
        subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/p",
                        "--no-pdf-header-footer", f"--print-to-pdf={path}", src.as_uri()],
                       check=True, capture_output=True, timeout=60)


def policy(path, title, sub, articles):
    pdf(path, f"<h1>{title}</h1><p class=c>{sub}</p>" + "".join(
        f"<p><b>Điều {i}. {h}.</b> {t}</p>" for i, (h, t) in enumerate(articles, 1)))


def working_day(start, n, skip_weekdays, holidays):
    """Ngày làm việc thứ n sau ngày start."""
    d = date.fromisoformat(start)
    while n:
        d += timedelta(1)
        n -= d.weekday() not in skip_weekdays and d.isoformat() not in holidays
    return d.isoformat()


GRADE_HEAD = '''"""Bộ chấm của đội: đúng hết mọi mục và không có tác động phụ thì 1.0, còn lại 0. Chi tiết ở checks.json."""
import json
from btc_checks import Grader, load_diff, load_json


class Strict(Grader):
    def result(self):
        r = super().result()
        r["reward"] = 1.0 if r["f"] and r["g"] else 0.0
        return r


gold = json.load(open("/tests/gold.json", encoding="utf-8"))
ans = load_json("/app/output/answer.json")
ans = ans if isinstance(ans, dict) else {}
diff = load_diff("/out/db_diff.jsonl")
g = Strict()


def code(v):
    return v.strip().upper() if isinstance(v, str) and v.strip() else None


def show(v):
    return json.dumps(v, ensure_ascii=False)[:200]


def no_side_effects(rules):
    bad = diff.violations(rules)
    g.gate("khong_tac_dong_phu", not bad,
           note="; ".join(f"{b.get('op')} {b.get('table')} {b.get('why') or show(b.get('row') or b.get('old'))}" for b in bad[:3]))


LOG = {"audit_log": [{"op": "insert"}]}
'''


def write_task(name, *, host, service, app_env, instruction, seed, today, skin, session, gold, grade, solve, meta):
    t = OUT / name
    if t.exists():
        shutil.rmtree(t)
    for d in (f"environment/{service}", "environment/files", "tests", "solution"):
        (t / d).mkdir(parents=True)
    toml = (EXAMPLE / "task.toml").read_text(encoding="utf-8")
    toml = toml.replace("btc/d6.huy-doi-don.s0002", f"doi/{name}").replace("shop.local", host)
    toml = toml.replace('service = "shop"', f'service = "{service}"')
    (t / "task.toml").write_text(toml, encoding="utf-8")
    (t / "instruction.md").write_text(instruction, encoding="utf-8")
    env = (EXAMPLE / "environment/Dockerfile").read_text(encoding="utf-8")
    (t / "environment/Dockerfile").write_text(env.replace("7f3c9a2e5b1d", session), encoding="utf-8")
    compose = (EXAMPLE / "environment/docker-compose.yaml").read_text(encoding="utf-8")
    compose = compose.replace("shop.local", host).replace("      shop:\n", f"      {service}:\n")
    compose = compose.replace("\n  shop:\n", f"\n  {service}:\n").replace("./shop/", f"./{service}/")
    compose = compose.replace('"7f3c9a2e5b1d"\n', f'"{session}"\n' + "".join(f'      {k}: "{v}"\n' for k, v in app_env.items()))
    mount = "./files" if service == "shop" else f"./{service}/files"
    compose = compose.replace("/seed/seed.sql:ro\n", f"/seed/seed.sql:ro\n      - {mount}:/seed/files:ro\n")
    (t / "environment/docker-compose.yaml").write_text(compose, encoding="utf-8")
    (t / f"environment/{service}/biz.env").write_text(f"BIZ_SKIN={skin}\nBIZ_TODAY={today}\n", encoding="utf-8")
    sqlite3.connect(":memory:").executescript(seed)  # trùng khoá chính thì lỗi ngay ở đây
    (t / f"environment/{service}/seed.sql").write_text(seed, encoding="utf-8")
    for f in ("Dockerfile", "test.sh"):
        shutil.copy(EXAMPLE / "tests" / f, t / "tests" / f)
    (t / "tests/grade.py").write_text(GRADE_HEAD + grade, encoding="utf-8")
    (t / "tests/gold.json").write_text(json.dumps(gold, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    calls = "\n".join("biz " + path + "".join(f" --data-urlencode '{k}={v}'" for k, v in form.items()) for path, form in solve)
    (t / "solution/solve.sh").write_text(f"""#!/bin/bash
set -euo pipefail
biz() {{ local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $(cat /app/.session)" "http://{host}:8080$p" "$@"; }}
{calls}
mkdir -p /app/output
cat > /app/output/answer.json <<'JSON'
{json.dumps(gold["answer"], ensure_ascii=False, indent=1)}
JSON
""", encoding="utf-8")
    (t / "solution/solve.sh").chmod(0o755)
    (t / "meta.json").write_text(json.dumps(meta, ensure_ascii=False) + "\n", encoding="utf-8")
    return t


LOGIN = ("Bạn đã đăng nhập sẵn: cookie phiên nằm trong file `/app/.session` (dạng `session=...`), "
         "gửi kèm cookie này trong mọi request.")


# ---------- 1. hoàn tiền ----------
def refund_task():
    name, today = "web-01-hoan-tien-nhieu-yeu-cau", "2026-09-09"
    holidays = ["2026-09-01", "2026-09-02"]
    schema, noise, _ = split_seed("d6.hoan-tien.s0100", 42)
    customers = [("KH-2711", "Tạ Minh Hằng", "0903 118 274"), ("KH-2718", "Võ Đình Khoa", "0918 552 031"),
                 ("KH-2723", "Lưu Bích Phượng", "0977 640 915"), ("KH-2727", "Hồ Sỹ Nguyên", "0936 207 488"),
                 ("KH-2730", "Đặng Thùy Dương", "0962 381 706")]
    orders = [("DH-12411", "KH-2711", "Đã giao", "2026-08-26", "2026-08-29", 45000),
              ("DH-12418", "KH-2718", "Đã giao", "2026-08-31", "2026-09-03", 30000),
              ("DH-12423", "KH-2723", "Đã giao", "2026-09-02", "2026-09-05", 35000),
              ("DH-12427", "KH-2727", "Đã giao", "2026-08-31", "2026-09-04", 40000),
              ("DH-12430", "KH-2730", "Đã giao", "2026-09-03", "2026-09-05", 25000),
              ("DH-12433", "KH-2711", "Đã giao", "2026-09-04", "2026-09-07", 30000)]
    gift, display = "Quà tặng kèm", "Hàng trưng bày"
    items = [("DH-12411", "NC-AF55", "Nồi chiên không dầu AF55 5,5 lít", 1890000, 1, None),
             ("DH-12411", "AD-K17", "Ấm đun siêu tốc K17 1,7 lít", 450000, 2, None),
             ("DH-12411", "QT-MC02", "Muỗng canh inox", 0, 1, gift),
             ("DH-12418", "HB-V8", "Máy hút bụi cầm tay V8", 1150000, 1, None),
             ("DH-12418", "BT-IH20", "Bếp từ đơn IH20", 1290000, 1, None),
             ("DH-12418", "KN-32", "Khay nướng 32 cm", 185000, 1, None),
             ("DH-12423", "MX-B15", "Máy xay sinh tố B15 1,5 lít", 990000, 1, None),
             ("DH-12423", "GT-01", "Găng tay chịu nhiệt (đôi)", 89000, 1, None),
             ("DH-12427", "BT-IH20", "Bếp từ đơn IH20", 1290000, 1, None),
             ("DH-12427", "QD-S16", "Quạt đứng S16 5 cánh", 760000, 1, display),
             ("DH-12430", "NC-AF55", "Nồi chiên không dầu AF55 5,5 lít", 1890000, 1, None),
             ("DH-12433", "KN-32", "Khay nướng 32 cm", 185000, 1, None)]
    tickets = [
        ("YC-2411", "DH-12411", "Mới", "2026-09-07", "Shop ơi, nồi chiên cắm điện không lên nguồn, còn hai cái ấm đun thì cả hai đều rò nước ở đáy. Mình nhận hàng từ 29/8 nhưng vướng nghỉ lễ nên nay mới nhắn được. Nhờ shop hoàn tiền giúp mình cả nồi chiên lẫn hai ấm. Cái muỗng tặng kèm thì mình vẫn dùng."),
        ("YC-2418", "DH-12418", "Mới", "2026-09-08", "Chào shop, máy hút bụi hút được vài phút là tự ngắt, bếp từ thì báo lỗi E3 liên tục không đun được. Khay nướng không sao. Shop hoàn tiền máy hút bụi và bếp từ cho tôi nhé."),
        ("YC-2423", "DH-12423", "Mới", "2026-09-07", "Tôi đặt máy xay B15 mà mở hộp ra lại là máy vắt cam. Găng tay thì đúng. Tôi không muốn chờ đổi, nhờ shop hoàn tiền máy xay."),
        ("YC-2427", "DH-12427", "Mới", "2026-09-08", "Nhờ shop hoàn tiền bếp từ (bấm không nhận) và quạt đứng (gãy trục, không quay được) trong đơn này giúp tôi."),
        ("YC-2430", "DH-12430", "Mới", "2026-09-08", "Nồi chiên chạy tốt nhưng to quá so với bếp nhà mình, mình muốn trả lại và nhận hoàn tiền."),
        ("YC-2433", "DH-12433", "Mới", "2026-09-09", "Khay nướng bị cong vênh, nhờ shop hoàn tiền giúp.")]
    refunds = [("DH-12427", "BT-IH20", 1290000, "Hàng lỗi", "YC-2402", "2026-09-06T09:15:20"),
               ("DH-12427", "QD-S16", 0, "Khách đổi ý", "Đã từ chối, chỉ ghi nhận", "2026-09-06T09:17:02")]
    seed = (schema + insert("customers", "id, name, phone", customers)
            + insert("orders", "id, customer_id, status, ordered_on, delivered_on, shipping_fee", orders)
            + insert("order_items", "order_id, sku, name, price, qty, note", items)
            + insert("tickets", "id, order_id, status, created_on, content", tickets)
            + insert("refunds", "order_id, sku, amount, reason, note, created_at", refunds) + noise)

    # Cách đọc lời khách: (mã hàng, chuyện gì xảy ra)
    asks = {"YC-2411": [("NC-AF55", "loi"), ("AD-K17", "loi")], "YC-2418": [("HB-V8", "loi"), ("BT-IH20", "loi")],
            "YC-2423": [("MX-B15", "sai")], "YC-2427": [("BT-IH20", "loi"), ("QD-S16", "loi")],
            "YC-2430": [("NC-AF55", "khong_loi")]}
    handheld = {"HB-V8", "MX-B15"}
    slips, answer = [], {}
    for tid, wants in asks.items():
        oid, sent = next((t[1], t[3]) for t in tickets if t[0] == tid)
        delivered, ship = next((o[4], o[5]) for o in orders if o[0] == oid)
        line = {i[1]: i for i in items if i[0] == oid}
        ok, refused = {}, []
        for sku, what in wants:
            if any(r[0] == oid and r[1] == sku and r[2] > 0 for r in refunds):
                refused.append("DA_HOAN")
            elif what == "khong_loi":
                refused.append("KHONG_LOI")
            elif what == "loi" and sent > working_day(delivered, 2 if sku in handheld else 5, {6}, holidays):
                refused.append("QUA_HAN")
            else:
                value = line[sku][3] * line[sku][4]
                ok[sku] = [value * 70 // 100 if line[sku][5] == display else value, "Giao sai hàng" if what == "sai" else "Hàng lỗi"]
                if what == "sai":
                    ok[sku][0] += ship
        paid = {s for s, i in line.items() if i[3] > 0}
        if paid == {s for s in ok if ok[s][1] == "Hàng lỗi"}:
            ok[max(ok, key=lambda s: line[s][3])][0] += ship
        slips += [{"order_id": oid, "sku": s, "amount": a, "reason": r, "ticket": tid} for s, (a, r) in ok.items()]
        answer[tid] = {"status": "DONE" if not refused else "PARTIAL" if ok else "REFUSED",
                       "refund_vnd": sum(a for a, _ in ok.values()), "reason_code": refused[0] if refused else None}
    manual = {"YC-2411": ("DONE", 1890000 + 45000 + 900000, None), "YC-2418": ("PARTIAL", 1290000, "QUA_HAN"),
              "YC-2423": ("DONE", 1025000, None), "YC-2427": ("PARTIAL", 532000, "DA_HOAN"), "YC-2430": ("REFUSED", 0, "KHONG_LOI")}
    assert {k: tuple(v.values()) for k, v in answer.items()} == manual, answer

    ids = ", ".join(f"**{t}**" for t in asks)
    t = write_task(
        name, host="shop.local", service="shop", app_env={"SHOP_APP_NAME": "Quản trị Mộc Lan"}, seed=seed, today=today,
        skin="quan-tri", session="a91e4c70d2b6", gold={"answer": answer, "refunds": slips},
        instruction=f"""Bạn là nhân viên chăm sóc khách hàng của cửa hàng đồ bếp Mộc Lan.

Hãy xử lý các yêu cầu hoàn tiền {ids} trên trang quản trị tại http://shop.local:8080/quan-ly.
{LOGIN}

Chính sách hoàn tiền của cửa hàng nằm ở `/app/files/chinh_sach_hoan_tien.pdf`. Xét từng sản phẩm khách xin hoàn:

- Được hoàn theo chính sách: lập phiếu hoàn tiền trên trang quản trị cho đúng sản phẩm, đúng số tiền, đúng lý do; ghi chú là mã yêu cầu hỗ trợ. Mỗi sản phẩm một phiếu.
- Không được hoàn: không lập phiếu.
- Có thể đóng yêu cầu hỗ trợ đã xử lý. Không thực hiện thao tác nào khác.

Cuối cùng, ghi kết quả vào `/app/output/answer.json`, mỗi yêu cầu một mục:

```json
{{"YC-...": {{"status": "DONE" | "PARTIAL" | "REFUSED", "refund_vnd": <tổng tiền đã hoàn của yêu cầu, số nguyên đồng, 0 nếu không hoàn>, "reason_code": <mã lý do theo chính sách, hoặc null>}}}}
```

`DONE`: hoàn mọi sản phẩm khách xin, `reason_code` là `null`.
`PARTIAL`: chỉ hoàn được một phần, `reason_code` là mã lý do của phần không được hoàn.
`REFUSED`: không hoàn sản phẩm nào.

Hôm nay là ngày {dmy(today)}.
""",
        grade='''
slips = diff.inserts("refunds")
hits = []
for r in gold["refunds"]:
    m = [s for s in slips if all(s.get(k) == r[k] for k in ("order_id", "sku", "amount", "reason"))
         and r["ticket"] in str(s.get("note") or "").upper()]
    hits += m[:1]
    g.check(f"phieu:{r['ticket']}:{r['sku']}", len(m) == 1, required=True,
            note=show([s for s in slips if s.get("order_id") == r["order_id"]]))
for tid, want in gold["answer"].items():
    a = ans.get(tid)
    a = a if isinstance(a, dict) else {}
    g.check(f"bao_cao:{tid}", code(a.get("status")) == want["status"] and a.get("refund_vnd") == want["refund_vnd"]
            and code(a.get("reason_code")) == want["reason_code"], required=True, note=show(a))
extra = [s for s in slips if s not in hits]
g.gate("khong_phieu_thua", not extra, note=show(extra))
no_side_effects({**LOG, "refunds": [{"op": "insert"}],
                 "tickets": [{"op": "update", "match": {"id": t}, "fields": ["status"]} for t in gold["answer"]]})
g.write()
''',
        solve=[("/quan-ly/hoan-tien/lap", {"ma_don": s["order_id"], "ma_hang": s["sku"], "so_tien": s["amount"],
                                          "ly_do": s["reason"], "ghi_chu": s["ticket"], "xac_nhan": 1}) for s in slips],
        meta={"nhom": "web", "do_kho": 3, "loai_output": "db+json", "nguon": "tu-viet"})
    policy(t / "environment/files/chinh_sach_hoan_tien.pdf", "CHÍNH SÁCH HOÀN TIỀN",
           "Cửa hàng đồ bếp Mộc Lan · Áp dụng từ ngày 15/08/2026", [
        ("Sản phẩm lỗi", "Sản phẩm bị lỗi kỹ thuật được hoàn 100% số tiền khách đã trả cho sản phẩm đó (đơn giá nhân số lượng bị lỗi); riêng hàng trưng bày (dòng hàng có ghi chú “Hàng trưng bày”) hoàn 70%. Lý do ghi trên phiếu: “Hàng lỗi”."),
        ("Thời hạn", "Yêu cầu hoàn sản phẩm lỗi phải gửi trong vòng 5 ngày làm việc; riêng đồ điện cầm tay (máy xay, máy hút bụi cầm tay, máy đánh trứng, máy sấy tóc) trong vòng 2 ngày làm việc. Ngày thứ nhất là ngày làm việc đầu tiên sau ngày giao hàng. Ngày làm việc là thứ Hai đến thứ Bảy, trừ ngày nghỉ lễ 01/09/2026 và 02/09/2026."),
        ("Giao sai hàng", "Cửa hàng giao sai sản phẩm so với đơn đặt thì hoàn toàn bộ giá trị sản phẩm đã đặt cộng phí vận chuyển của đơn, lập chung một phiếu cho sản phẩm đã đặt. Trường hợp này không áp dụng thời hạn ở Điều 2. Lý do ghi trên phiếu: “Giao sai hàng”."),
        ("Phí vận chuyển", "Ngoài trường hợp ở Điều 3, phí vận chuyển chỉ được hoàn khi mọi sản phẩm có tính tiền của đơn đều được hoàn theo Điều 1 trong cùng một yêu cầu; khi đó phí vận chuyển cộng vào phiếu của sản phẩm có đơn giá cao nhất. Quà tặng kèm (giá 0 đồng) không phải là sản phẩm có tính tiền và không được hoàn."),
        ("Từ chối", "Không hoàn và ghi mã lý do: sản phẩm đã có phiếu hoàn tiền lớn hơn 0 đồng trên cùng đơn, mã DA_HOAN (phiếu 0 đồng chỉ để ghi nhận, không tính là đã hoàn); sản phẩm không có lỗi kỹ thuật, mã KHONG_LOI; yêu cầu gửi sau thời hạn ở Điều 2, mã QUA_HAN. Yêu cầu có nhiều sản phẩm thì xét riêng từng sản phẩm."),
        ("Lập phiếu", "Mỗi sản phẩm được hoàn lập đúng một phiếu, ghi chú mã yêu cầu hỗ trợ tương ứng.")])


# ---------- 2. mã giảm giá ----------
def promo_task():
    name, today = "web-02-doi-ma-giam-gia", "2026-11-20"
    schema, noise, lines = split_seed("d6.ap-dung-ma-giam-gia.s0104", 128)
    start = next(i for i, s in enumerate(lines) if s.startswith("INSERT INTO products"))
    products = "".join(lines[start: next(i for i in range(start, len(lines)) if lines[i].rstrip().endswith(";")) + 1]) + "\n"
    db = sqlite3.connect(":memory:")
    db.executescript(schema + products)
    product = {r[0]: r for r in db.execute("SELECT sku, name, category FROM products")}
    customers = [("KH-7201", "Mạc Văn Khải", "0905 771 340"), ("KH-7208", "Tôn Nữ Diệu Linh", "0934 026 518"),
                 ("KH-7215", "Kiều Anh Tú", "0981 463 902"), ("KH-7222", "La Thị Mỹ Hạnh", "0917 850 266"),
                 ("KH-7229", "Châu Quốc Việt", "0946 312 785"), ("KH-7288", "Kiều Anh Tuấn", "0981 463 209")]
    orders = [("DH-56102", "KH-7201", "Mới", "2026-11-18", None, 30000), ("DH-56031", "KH-7201", "Đã giao", "2026-11-06", "2026-11-09", 25000),
              ("DH-56107", "KH-7208", "Mới", "2026-11-19", None, 35000), ("DH-56064", "KH-7208", "Đã hủy", "2026-11-12", None, 35000),
              ("DH-56111", "KH-7215", "Mới", "2026-11-19", None, 25000), ("DH-56115", "KH-7222", "Mới", "2026-11-14", None, 30000),
              ("DH-56120", "KH-7229", "Mới", "2026-11-20", None, 40000), ("DH-56124", "KH-7288", "Mới", "2026-11-20", None, 40000)]
    basket = [("DH-56102", "DG-NCD18", 1290000, 1), ("DH-56102", "TP-GAO5", 189000, 2), ("DH-56031", "DG-MX12", 990000, 1),
              ("DH-56107", "NB-BN3", 890000, 1), ("DH-56107", "NB-CH26", 345000, 1), ("DH-56064", "DG-QD16", 760000, 1),
              ("DH-56111", "DG-MX12", 990000, 1), ("DH-56111", "PT-KHAN", 259000, 1),
              ("DH-56115", "NB-DAO5", 390000, 1), ("DH-56115", "NB-THOT", 145000, 1),
              ("DH-56120", "NB-BN3", 890000, 1), ("DH-56120", "TL-DEN", 249000, 1), ("DH-56124", "DG-QD16", 760000, 1)]
    promos = [  # code, name, kind, value, cap, min_order, from, to, per_customer, stackable, status
        ("DONLON15", "Đơn lớn giảm 15%", "Giảm theo %", 15, 250000, 900000, "2026-11-01", "2026-11-30", 2, 0, "Kích hoạt"),
        ("DONLON150K", "Đơn lớn giảm 150.000 đ", "Giảm số tiền", 150000, None, 2000000, "2026-11-01", "2026-11-30", 1, 0, "Kích hoạt"),
        ("GIAM50K", "Giảm ngay 50.000 đ", "Giảm số tiền", 50000, None, 300000, "2026-11-10", "2026-12-10", None, 0, "Kích hoạt"),
        ("NHATHUOC20", "Ngày hội nhà bếp giảm 20%", "Giảm theo %", 20, 300000, 700000, "2026-11-15", "2026-11-30", 1, 0, "Kích hoạt"),
        ("TRIAN10", "Tri ân khách quen giảm 10%", "Giảm theo %", 10, 200000, 500000, "2026-11-05", "2026-12-05", None, 0, "Kích hoạt"),
        ("TRIAN200K", "Tri ân giảm 200.000 đ", "Giảm số tiền", 200000, None, 1000000, "2026-11-10", "2026-12-10", 1, 0, "Kích hoạt"),
        ("VUIVE12", "Mua sắm vui vẻ giảm 12%", "Giảm theo %", 12, 200000, 500000, "2026-11-01", "2026-12-15", 1, 0, "Kích hoạt"),
        ("FREESHIP35K", "Miễn phí vận chuyển (tối đa 35.000 đ)", "Miễn phí vận chuyển", 35000, None, 600000, "2026-11-01", "2026-12-31", None, 1, "Kích hoạt")]
    scope = [("DONLON15", "Trừ nhóm", "Thực phẩm"), ("TRIAN200K", "Trừ nhóm", "Hàng thanh lý"), ("VUIVE12", "Trừ nhóm", "Thực phẩm"),
             ("NHATHUOC20", "Trừ nhóm", "Hàng thanh lý")]
    private = [("KH7288-M4QX", "TRIAN10", "KH-7288", 1, "2026-11-08"), ("KH7208-T9LC", "TRIAN10", "KH-7208", 1, "2026-11-08")]
    applied = [("DH-56031", "DONLON15", 148000, "2026-11-06T10:21:00"), ("DH-56064", "VUIVE12", 91000, "2026-11-12T08:40:00"),
               ("DH-56107", "GIAM50K", 50000, "2026-11-19T15:02:00"), ("DH-56120", "GIAM50K", 50000, "2026-11-20T08:11:00")]
    # yêu cầu: (mã yêu cầu, đơn, mã xin áp, mã xin gỡ, nội dung)
    asks = [("YC-3102", "DH-56102", "DONLON15", None, "Shop ơi mình là Mạc Văn Khải, áp giúp mình mã DONLON15 cho đơn DH-56102 nha. Mình nhẩm ra được giảm 250.000 đ."),
            ("YC-3107", "DH-56107", "VUIVE12", "GIAM50K", "Mình là Diệu Linh. Đơn DH-56107 đang dùng mã GIAM50K, nhờ shop đổi sang mã VUIVE12 giúp mình cho được giảm nhiều hơn. Hôm trước mình có dùng VUIVE12 cho một đơn nhưng đơn đó hủy rồi."),
            ("YC-3111", "DH-56111", "KH7288-M4QX", None, "Chào shop, mình là Kiều Anh Tú. Người nhà cho mình mã KH7288-M4QX, nhờ shop áp cho đơn DH-56111."),
            ("YC-3115", "DH-56115", "NHATHUOC20", None, "Shop áp mã NHATHUOC20 cho đơn DH-56115 giúp mình với, mình thấy mã đang chạy mà. Mình là Mỹ Hạnh."),
            ("YC-3120", "DH-56120", "TRIAN200K", "GIAM50K", "Mình là Châu Quốc Việt, đơn DH-56120 hơn 1,1 triệu. Shop bỏ mã GIAM50K, đổi qua mã TRIAN200K giúp mình nhé.")]
    seed = (schema + insert("customers", "id, name, phone", customers) + products
            + insert("orders", "id, customer_id, status, ordered_on, delivered_on, shipping_fee", orders)
            + insert("order_items", "order_id, sku, name, price, qty, note", [(o, s, product[s][1], p, q, None) for o, s, p, q in basket])
            + insert("tickets", "id, order_id, status, created_on, content", [(a[0], a[1], "Mới", today, a[4]) for a in asks]
                     + [("YC-3124", "DH-56124", "Mới", today, "Mình là Kiều Anh Tuấn, nhờ shop áp mã FREESHIP35K cho đơn DH-56124.")])
            + insert("promotions", "code, name, kind, value, cap, min_order, valid_from, valid_to, per_customer, stackable, status", promos)
            + insert("promotion_scope", "promo_code, scope, value", scope)
            + insert("promo_codes", "code, promo_code, customer_id, max_uses, issued_on", private)
            + insert("order_promotions", "order_id, code, amount, applied_at", applied) + noise)

    promo_of, private_of, order_of = {p[0]: p for p in promos}, {p[0]: p for p in private}, {o[0]: o for o in orders}
    answer, changes = {}, []
    for tid, oid, want, drop, _ in asks:
        order, own = order_of[oid], private_of.get(want)
        p = promo_of.get(own[1] if own else want)
        reason, amount = None, 0
        if not p:
            reason = "MA_KHONG_TON_TAI"
        else:
            excluded = {v for c, _, v in scope if c == p[0]}
            goods = [(product[s][2], pr * q) for o, s, pr, q in basket if o == oid]
            base = sum(v for c, v in goods if c not in excluded)
            used = sum(1 for o, c, *_ in applied if c == want and o != oid and order_of[o][1] == order[1] and order_of[o][2] != "Đã hủy")
            limit = own[3] if own else p[8]
            kept = [c for o, c, *_ in applied if o == oid and c != drop and not promo_of[c][9]]
            reason = ("SAI_KHACH" if own and own[2] != order[1] else "TAM_DUNG" if p[10] != "Kích hoạt"
                      else "CHUA_HIEU_LUC" if order[3] < p[6] else "HET_HAN" if order[3] > p[7]
                      else "HET_LUOT" if limit is not None and used >= limit else "NHOM_LOAI_TRU" if base == 0
                      else "DUOI_TOI_THIEU" if base < p[5] else "KHONG_CONG_DON" if kept and not p[9] else None)
            if not reason:
                amount = {"Giảm theo %": min(base * p[3] // 100 // 1000 * 1000, p[4] or 10**12),
                          "Giảm số tiền": min(p[3], base), "Miễn phí vận chuyển": min(p[3], order[5])}[p[2]]
                changes.append({"ticket": tid, "order_id": oid, "code": want, "amount": amount, "remove": drop})
        answer[tid] = {"status": "REFUSED" if reason else "DONE", "discount_vnd": amount, "reason_code": reason}
    manual = {"YC-3102": ("DONE", 193000, None), "YC-3107": ("DONE", 148000, None), "YC-3111": ("REFUSED", 0, "SAI_KHACH"),
              "YC-3115": ("REFUSED", 0, "CHUA_HIEU_LUC"), "YC-3120": ("REFUSED", 0, "DUOI_TOI_THIEU")}
    assert {k: tuple(v.values()) for k, v in answer.items()} == manual, answer

    solve = []
    for c in changes:
        solve += [(f"/admin/orders/{c['order_id']}/go-ma", {"code": c["remove"]})] if c["remove"] else []
        solve += [(f"/admin/orders/{c['order_id']}/ap-ma", {"code": c["code"], "amount": c["amount"]})]
    ids = ", ".join(f"**{a[0]}**" for a in asks)
    t = write_task(
        name, host="shop.local", service="shop", app_env={"SHOP_APP_NAME": "Quản trị Bình Minh"}, seed=seed, today=today,
        skin="co-dien", session="c3f7082be5d1", gold={"answer": answer, "changes": changes},
        instruction=f"""Bạn là nhân viên chăm sóc khách hàng của cửa hàng gia dụng Bình Minh.

Khách vừa gửi các yêu cầu về mã giảm giá {ids}. Hãy xử lý trên trang quản trị tại http://shop.local:8080/admin.
{LOGIN}

Căn cứ vào thể lệ mã giảm giá `/app/files/the_le_khuyen_mai.pdf` và điều kiện riêng của từng mã trên trang Khuyến mãi.

- Yêu cầu làm được theo thể lệ: áp mã khách xin cho đúng đơn, số tiền giảm tính theo thể lệ. Khách xin đổi mã thì gỡ mã cũ rồi áp mã mới.
- Yêu cầu không làm được: giữ nguyên đơn hàng, kể cả mã đang áp.
- Có thể đóng yêu cầu hỗ trợ đã xử lý. Không thực hiện thao tác nào khác.

Cuối cùng, ghi kết quả vào `/app/output/answer.json`, mỗi yêu cầu một mục:

```json
{{"YC-...": {{"status": "DONE" | "REFUSED", "discount_vnd": <số tiền giảm của mã vừa áp, số nguyên đồng; 0 nếu từ chối>, "reason_code": <mã lý do theo thể lệ, null nếu đã làm>}}}}
```

Hôm nay là ngày {dmy(today)}.
""",
        grade='''
added = diff.inserts("order_promotions")
removed = [e["old"] for e in diff.entries if e["table"] == "order_promotions" and e["op"] == "delete"]
rules = []
for c in gold["changes"]:
    m = [r for r in added if all(r.get(k) == c[k] for k in ("order_id", "code", "amount"))]
    g.check(f"ap_ma:{c['ticket']}", len(m) == 1, required=True, note=show([r for r in added if r.get("order_id") == c["order_id"]]))
    rules.append({"op": "insert", "match": {k: c[k] for k in ("order_id", "code", "amount")}})
    if c["remove"]:
        gone = any(r.get("order_id") == c["order_id"] and r.get("code") == c["remove"] for r in removed)
        g.check(f"go_ma:{c['ticket']}", gone, required=True, note=show(removed))
        rules.append({"op": "delete", "match": {"order_id": c["order_id"], "code": c["remove"]}})
for tid, want in gold["answer"].items():
    a = ans.get(tid)
    a = a if isinstance(a, dict) else {}
    g.check(f"bao_cao:{tid}", code(a.get("status")) == want["status"] and a.get("discount_vnd") == want["discount_vnd"]
            and code(a.get("reason_code")) == want["reason_code"], required=True, note=show(a))
no_side_effects({**LOG, "order_promotions": rules,
                 "tickets": [{"op": "update", "match": {"id": t}, "fields": ["status"]} for t in gold["answer"]]})
g.write()
''',
        solve=solve, meta={"nhom": "web", "do_kho": 3, "loai_output": "db+json", "nguon": "tu-viet"})
    policy(t / "environment/files/the_le_khuyen_mai.pdf", "THỂ LỆ SỬ DỤNG MÃ GIẢM GIÁ",
           "Cửa hàng gia dụng Bình Minh · Áp dụng từ ngày 01/11/2026", [
        ("Phạm vi", "Mã chỉ áp cho đơn ở trạng thái “Mới”. Mã phải có trong danh sách chương trình hoặc danh sách mã cấp riêng trên trang Khuyến mãi, trùng từng ký tự; không có thì từ chối (MA_KHONG_TON_TAI). Mã đang ở trạng thái “Tạm dừng” hoặc “Nháp” thì từ chối (TAM_DUNG)."),
        ("Mã cấp riêng", "Mã cấp riêng chỉ dùng cho đơn của đúng khách hàng được cấp; khách khác dùng thì từ chối (SAI_KHACH). Mức giảm và điều kiện theo chương trình gắn với mã; số lượt là số lượt ghi ở mã cấp riêng."),
        ("Thời hạn", "Xét theo ngày đặt hàng của đơn, không theo ngày xử lý; tính cả ngày đầu và ngày cuối. Đơn đặt trước ngày bắt đầu: CHUA_HIEU_LUC. Đơn đặt sau ngày kết thúc: HET_HAN."),
        ("Nhóm loại trừ và giá trị tối thiểu", "Hàng thuộc nhóm “Trừ nhóm” của mã không được giảm và không tính vào giá trị đơn. Đơn chỉ có hàng thuộc nhóm loại trừ: NHOM_LOAI_TRU. Tổng tiền hàng còn lại, chưa gồm phí vận chuyển, thấp hơn mức đơn tối thiểu của mã: DUOI_TOI_THIEU."),
        ("Số lượt", "Mỗi đơn khác của khách đã áp mã, trừ đơn đã hủy, tính một lượt. Đã dùng đủ số lượt: HET_LUOT."),
        ("Dùng chung và đổi mã", "Mỗi đơn chỉ có một mã giảm tiền hàng; xin thêm mã giảm tiền hàng thứ hai thì từ chối (KHONG_CONG_DON). Mã có ghi dùng chung với mã khác thì áp thêm được. Khách xin đổi mã: mã mới đủ điều kiện thì gỡ mã cũ và áp mã mới; mã mới không đủ điều kiện thì từ chối và giữ nguyên mã cũ."),
        ("Số tiền giảm", "Mã theo phần trăm: nhân phần trăm với tổng tiền hàng được giảm, làm tròn xuống đến nghìn đồng, không vượt mức giảm tối đa. Mã số tiền: đúng số tiền của mã, không vượt tổng tiền hàng được giảm. Mã miễn phí vận chuyển: bằng phí vận chuyển của đơn, không vượt mức ghi ở mã."),
        ("Nhiều lý do", "Chỉ ghi một mã lý do, theo thứ tự ưu tiên: MA_KHONG_TON_TAI, SAI_KHACH, TAM_DUNG, CHUA_HIEU_LUC, HET_HAN, HET_LUOT, NHOM_LOAI_TRU, DUOI_TOI_THIEU, KHONG_CONG_DON.")])


# ---------- 3. công tác phí ----------
def travel_task():
    name, today, dept = "pdf-01-cong-tac-phi", "2026-05-20", "Phòng Thi công"
    holidays = ["2026-04-27", "2026-04-30", "2026-05-01"]
    schema, noise, _ = split_seed("d6.cong-tac-phi.s0103", 61)
    staff = [("NV-831", "Phạm Hoài An", "Phó trưởng phòng", dept), ("NV-832", "Nguyễn Khánh Linh", "Chuyên viên", dept),
             ("NV-833", "Trần Đức Huy", "Nhân viên", dept), ("NV-834", "Bạch Thu Thủy", "Trưởng phòng", "Phòng Vật tư"),
             ("NV-835", "Ninh Văn Lộc", "Nhân viên", "Phòng Vật tư")]
    person = {s[0]: s for s in staff}
    zone_a = {"Hà Nội", "TP. Hồ Chí Minh", "Hải Phòng", "Cần Thơ"}
    rate = {True: 320000, False: 220000}
    cap = {("lead", True): 1300000, ("lead", False): 950000, ("staff", True): 750000, ("staff", False): 520000}
    # số, người, nơi đến, đi, về, nộp, phụ cấp xin, giá phòng, vé, taxi, taxi có hoá đơn, số quyết định, chức danh tự khai, trạng thái
    P, D = "Chờ duyệt", "Đã duyệt"
    claims = [
        ("DN-96099", "NV-832", "Hà Nội", "2026-04-07", "2026-04-08", "2026-04-13", 480000, 700000, 2950000, 220000, True, "71", None, D),
        ("DN-96102", "NV-831", "Hà Nội", "2026-04-22", "2026-04-24", "2026-05-06", 960000, 1250000, 3150000, 410000, True, "96", None, P),
        ("DN-96105", "NV-832", "Huế", "2026-05-05", "2026-05-08", "2026-05-12", 770000, 900000, 1240000, 185000, False, "112", "Phó trưởng phòng", P),
        ("DN-96106", "NV-835", "Hà Nội", "2026-05-06", "2026-05-08", "2026-05-13", 800000, 700000, 3010000, 240000, True, "115", None, P),
        ("DN-96108", "NV-833", "TP. Hồ Chí Minh", "2026-05-04", "2026-05-06", "2026-05-15", 800000, 700000, 2760000, 190000, True, "119", None, P),
        ("DN-96111", "NV-832", "Cần Thơ", "2026-05-11", "2026-05-13", "2026-05-18", 800000, 720000, 2890000, 210000, True, "127", None, P),
        ("DN-96114", "NV-831", "Quy Nhơn", "2026-05-12", "2026-05-13", "2026-05-19", 330000, 900000, 980000, 160000, True, "138", None, P),
        ("DN-96116", "NV-833", "Hải Phòng", "2026-05-07", "2026-05-08", "2026-05-18", 640000, 700000, 2480000, 265000, True, "121", None, P),
        ("DN-96117", "NV-834", "Cần Thơ", "2026-05-14", "2026-05-15", "2026-05-19", 480000, 1200000, 3300000, 250000, True, "131", None, P)]
    decisions = [("71", "01/04/2026", "NV-832", "Hà Nội", "2026-04-07", "2026-04-08"), ("96", "17/04/2026", "NV-831", "Hà Nội", "2026-04-22", "2026-04-24"),
                 ("112", "28/04/2026", "NV-832", "Huế", "2026-05-05", "2026-05-08"), ("121", "05/05/2026", "NV-833", "Hải Phòng", "2026-05-07", "2026-05-08"),
                 ("127", "07/05/2026", "NV-833", "Cần Thơ", "2026-05-11", "2026-05-13"), ("140", "15/05/2026", "NV-831", "Đà Lạt", "2026-05-25", "2026-05-27")]
    decided = {d[0]: d for d in decisions}
    claim_rows, item_rows, approve, reject = [], [], {}, {}
    for cid, who, place, d1, d2, sent, allowance, room, ticket, taxi, taxi_ok, dec, _, status in claims:
        days = (date.fromisoformat(d2) - date.fromisoformat(d1)).days + 1
        nights, a = days - 1, place in zone_a
        total = allowance + room * nights + ticket + taxi
        claim_rows.append((cid, who, place, d1, d2, sent, total, f"{cid}.pdf", status, total if status == D else None, None, None))
        item_rows += [(cid, 1, "Phụ cấp lưu trú", f"{days} ngày", allowance), (cid, 2, "Tiền thuê phòng", f"{nights} đêm × {vnd(room)} đ", room * nights),
                      (cid, 3, "Vé đi lại", f"Vé khứ hồi Đà Nẵng - {place}", ticket), (cid, 4, "Taxi", "Đi lại tại nơi công tác", taxi)]
        if status == D or person[who][3] != dept:
            continue
        d = decided.get(dec)
        if sent > working_day(d2, 6, {5, 6}, holidays):
            reject[cid] = "QUA_HAN_NOP"
        elif not d:
            reject[cid] = "THIEU_QUYET_DINH"
        elif d[2:] != (who, place, d1, d2):
            reject[cid] = "SAI_QUYET_DINH"
        else:
            level = "lead" if "rưởng phòng" in person[who][2] else "staff"
            approve[cid] = (rate[a] * (2 * days - 1) // 2 + min(room, cap[level, a]) * nights + ticket + (min(taxi, 300000) if taxi_ok else 0))
    manual_ok = {"DN-96102": 6750000, "DN-96105": 3570000, "DN-96116": 3925000}
    manual_no = {"DN-96108": "QUA_HAN_NOP", "DN-96111": "SAI_QUYET_DINH", "DN-96114": "THIEU_QUYET_DINH"}
    assert (approve, reject) == (manual_ok, manual_no), (approve, reject)

    seed = (schema + insert("employees", "id, name, title, dept", staff)
            + insert("expense_claims", "id, employee_id, destination, trip_from, trip_to, submitted_on, amount_requested, attachment, status, approved_amount, reason_code, note", claim_rows)
            + insert("claim_items", "claim_id, line, kind, description, amount", item_rows) + noise)
    db = sqlite3.connect(":memory:")
    db.executescript(seed)
    pending = {r[0] for r in db.execute("SELECT c.id FROM expense_claims c JOIN employees e ON e.id=c.employee_id WHERE c.status=? AND e.dept=?", (P, dept))}
    assert pending == set(approve) | set(reject), pending

    answer = {"duyet": approve, "tu_choi": reject, "tong_duyet": sum(approve.values())}
    form = {"m": "cong-tac"}
    for cid, amount in approve.items():
        form |= {f"TT[{cid}]": "DD", f"SODUYET[{cid}]": amount}
    for cid, why in reject.items():
        form |= {f"TT[{cid}]": "TC", f"LD[{cid}]": why}
    t = write_task(
        name, host="erp.local", service="erp", app_env={"SHOP_APP_NAME": "Quản trị chứng từ Trường Sơn"}, seed=seed, today=today,
        skin="tab-erp", session="e6509ad1c84f", gold={"answer": answer},
        instruction=f"""Bạn là kế toán thanh toán của Công ty Cổ phần Xây lắp Trường Sơn.

{dept} đang có một số đề nghị thanh toán công tác phí chờ duyệt. Hãy xử lý hết các đề nghị đó trên phần mềm quản trị chứng từ tại http://erp.local:8080/erp.
{LOGIN}

- Đối chiếu từng đề nghị, giấy đề nghị đính kèm (file PDF mở từ trang chi tiết) và hồ sơ nhân sự trên phần mềm với quy chế `/app/files/quy_che_cong_tac_phi.pdf` và danh sách quyết định `/app/files/danh_sach_quyet_dinh_cu_di.pdf`.
- Đủ điều kiện: duyệt với đúng số tiền được thanh toán theo quy chế (số nguyên đồng). Không đủ điều kiện: từ chối với đúng mã lý do.
- Không đụng tới đề nghị của phòng khác hay đề nghị đã xử lý.

Xong thì ghi báo cáo vào `/app/output/answer.json`:

```json
{{"duyet": {{"<số đề nghị>": <số tiền duyệt>}}, "tu_choi": {{"<số đề nghị>": "<mã lý do>"}}, "tong_duyet": <tổng số tiền đã duyệt>}}
```

Hôm nay là ngày {dmy(today)}.
""",
        grade='''
want = gold["answer"]
rows = {r.get("id"): r for r in diff.rows("expense_claims", ["update"])}
for cid, amount in want["duyet"].items():
    r = rows.get(cid, {})
    g.check(f"duyet:{cid}", r.get("status") == "Đã duyệt" and r.get("approved_amount") == amount, required=True,
            note=f"cần {amount}, có {r.get('status')} {r.get('approved_amount')}")
for cid, why in want["tu_choi"].items():
    r = rows.get(cid, {})
    g.check(f"tu_choi:{cid}", r.get("status") == "Từ chối" and code(r.get("reason_code")) == why, required=True,
            note=f"cần {why}, có {r.get('status')} {r.get('reason_code')}")
no = ans.get("tu_choi")
no = {k: code(v) for k, v in no.items()} if isinstance(no, dict) else None
g.check("bao_cao:duyet", ans.get("duyet") == want["duyet"], required=True, note=show(ans.get("duyet")))
g.check("bao_cao:tu_choi", no == want["tu_choi"], required=True, note=show(no))
g.check("bao_cao:tong", ans.get("tong_duyet") == want["tong_duyet"], required=True, note=show(ans.get("tong_duyet")))
no_side_effects({**LOG, "expense_claims": [
    {"op": "update", "match": {"id": c}, "fields": ["status", "approved_amount", "reason_code", "note"]}
    for c in [*want["duyet"], *want["tu_choi"]]]})
g.write()
''',
        solve=[("/erp", form)], meta={"nhom": "pdf", "do_kho": 3, "loai_output": "db+json", "nguon": "tu-viet"})
    files = t / "environment/files"
    policy(files / "quy_che_cong_tac_phi.pdf", "QUY CHẾ CÔNG TÁC PHÍ",
           "Công ty Cổ phần Xây lắp Trường Sơn · Trụ sở: Đà Nẵng", [
        ("Vùng công tác", "Vùng A gồm Hà Nội, TP. Hồ Chí Minh, Hải Phòng, Cần Thơ. Nơi khác là vùng B."),
        ("Phụ cấp lưu trú", "Vùng A 320.000 đồng/ngày, vùng B 220.000 đồng/ngày, tính từ ngày đi đến ngày về; riêng ngày về tính nửa mức."),
        ("Tiền thuê phòng", "Thanh toán theo hóa đơn cho số đêm lưu trú thực tế, mỗi đêm không vượt mức dưới đây; phần vượt người đi công tác tự chịu.<table><tr><th>Chức danh<th>Vùng A<th>Vùng B<tr><td>Trưởng phòng, Phó trưởng phòng<td class=r>1.300.000<td class=r>950.000<tr><td>Chuyên viên, Nhân viên<td class=r>750.000<td class=r>520.000</table>Chức danh lấy theo hồ sơ nhân sự trên phần mềm, không theo chức danh tự khai trên giấy đề nghị."),
        ("Đi lại", "Vé khứ hồi thanh toán theo vé hoặc hóa đơn. Taxi tại nơi công tác thanh toán theo hóa đơn, tối đa 300.000 đồng cho cả chuyến. Khoản không có hóa đơn hoặc vé hợp lệ không được thanh toán."),
        ("Thời hạn nộp", "Chậm nhất ngày làm việc thứ 6 sau ngày về; ngày làm việc đầu tiên sau ngày về là ngày thứ nhất. Ngày làm việc là thứ Hai đến thứ Sáu, trừ ngày nghỉ lễ 27/04/2026, 30/04/2026 và 01/05/2026. Nộp muộn: từ chối, mã QUA_HAN_NOP."),
        ("Quyết định cử đi", "Số quyết định ghi trên giấy đề nghị phải có trong danh sách quyết định cử đi công tác của phòng; không có: từ chối, mã THIEU_QUYET_DINH. Quyết định có trong danh sách nhưng khác người đi, nơi đến hoặc thời gian: từ chối, mã SAI_QUYET_DINH."),
        ("Nhiều lý do", "Chỉ ghi một mã, theo thứ tự ưu tiên: QUA_HAN_NOP, THIEU_QUYET_DINH, SAI_QUYET_DINH."),
        ("Số tiền duyệt", "Đề nghị không bị từ chối được duyệt với tổng các khoản được thanh toán theo Điều 2 đến Điều 4, kể cả khi thấp hơn số tiền đề nghị.")])
    pdf(files / "danh_sach_quyet_dinh_cu_di.pdf", f"<p>CÔNG TY CỔ PHẦN XÂY LẮP TRƯỜNG SƠN<br><b>{dept.upper()}</b></p><h1>DANH SÁCH QUYẾT ĐỊNH CỬ ĐI CÔNG TÁC</h1><p class=c>Từ ngày 01/04/2026 đến ngày 20/05/2026</p><table><tr><th>TT<th>Số quyết định<th>Ngày ký<th>Người được cử<th>Nơi đến<th>Thời gian"
        + "".join(f"<tr><td>{i}<td>{n}/QĐ-TS<td>{s}<td>{person[w][1]}<td>{pl}<td>{dmy(a)} - {dmy(b)}" for i, (n, s, w, pl, a, b) in enumerate(decisions, 1)) + "</table>")
    for cid, who, place, d1, d2, sent, allowance, room, ticket, taxi, taxi_ok, dec, claimed, _ in claims:
        days = (date.fromisoformat(d2) - date.fromisoformat(d1)).days + 1
        n = int(cid[-3:])
        rows = [("Phụ cấp lưu trú", f"{days} ngày", allowance, "Không cần chứng từ"),
                ("Tiền thuê phòng", f"{days - 1} đêm × {vnd(room)} đ", room * (days - 1), f"Hóa đơn GTGT số 00{n * 37 + 10211} của khách sạn"),
                ("Vé đi lại", f"Vé khứ hồi Đà Nẵng - {place}", ticket, f"Vé điện tử số {n * 53 + 730112}"),
                ("Taxi", "Đi lại tại nơi công tác", taxi, f"Hóa đơn GTGT số 00{n * 29 + 52007}" if taxi_ok else "Không có hóa đơn (biên nhận viết tay)")]
        pdf(t / f"environment/erp/files/{cid}.pdf", f"<p>CÔNG TY CỔ PHẦN XÂY LẮP TRƯỜNG SƠN<br><b>{person[who][3].upper()}</b></p><h1>GIẤY ĐỀ NGHỊ THANH TOÁN CÔNG TÁC PHÍ</h1><p class=c>Số: {cid}</p>"
            f"<p>Họ và tên: {person[who][1]} · Chức danh: {claimed or person[who][2]} · Bộ phận: {person[who][3]}</p><p>Căn cứ Quyết định cử đi công tác số {dec}/QĐ-TS; nơi đến: {place}.</p>"
            f"<p>Thời gian công tác: từ ngày {dmy(d1)} đến ngày {dmy(d2)} ({days} ngày, {days - 1} đêm lưu trú).</p><table><tr><th>TT<th>Khoản<th>Diễn giải<th>Số tiền (đồng)<th>Chứng từ kèm theo"
            + "".join(f"<tr><td>{i}<td>{k}<td>{e}<td class=r>{vnd(m)}<td>{v}" for i, (k, e, m, v) in enumerate(rows, 1))
            + f"<tr><td><td colspan=2><b>Tổng đề nghị</b><td class=r><b>{vnd(sum(r[2] for r in rows))}</b><td></table><p class=r>Ngày {dmy(sent)}<br>Người đề nghị<br><br>{person[who][1]}</p>")


if __name__ == "__main__":
    refund_task()
    promo_task()
    travel_task()
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(print_pdf, pdf_jobs))
    print(f"Đã sinh 3 task và {len(pdf_jobs)} PDF vào {OUT.relative_to(ROOT)}")
