"""Trạng thái 100 task public, suy từ các batch đã chạy. Task public không có bộ chấm, nên chỉ so kết quả giữa các lượt với nhau.

    python eval/trang_thai.py                      in bảng gọn
    python eval/trang_thai.py --html docs/x.html   ghi trang xem và lọc
    python eval/trang_thai.py --so <job> [task]    so kết quả một job với các batch trước
"""
import collections
import csv
import glob
import hashlib
import json
import os
import re
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = next((d for d in (ROOT, os.path.dirname(os.path.dirname(ROOT))) if os.path.isdir(os.path.join(d, "jobs"))), ROOT)       # chạy từ worktree thì jobs/ nằm ở thư mục chính
JOBS, TASKS = os.path.join(HOME, "jobs"), os.path.join(ROOT, "tasks", "public")
BATCHES = ["b0002", "b0003", "b0004", "b0005", "b0006"]
NOTES = os.path.join(ROOT, "eval", "trang_thai.json")       # bài đã biết là sai: bản đúng, lỗi, cách sửa
NEAR = 540      # giây; lượt lâu hơn thế này coi là sát giờ
FREE = {"body", "subject", "note", "credit_note", "close_reason", "content", "sent_at", "created_at", "applied_at"}      # chữ tự do và giờ ghi
AUTO = {"outbox": {"id"}, "orders": {"id"}, "order_items": {"order_id"}, "refunds": {"id"}, "stock_slips": {"id"}, "stock_slip_items": {"slip_id"}}                # mã do phần mềm tự đánh


def norm(v):
    return unicodedata.normalize("NFC", str(v)).strip()


def tidy(v):
    """Sắp lại mảng lồng bên trong để hai bản chỉ khác thứ tự thì giống nhau."""
    if isinstance(v, dict):
        return {k: tidy(x) for k, x in v.items()}
    return sorted(map(tidy, v), key=lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True)) if isinstance(v, list) else v


def flat(value, path=""):
    """Các cặp (đường dẫn, giá trị); mảng không kể thứ tự."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield from flat(v, f"{path}/{norm(k)}")
        if not value:
            yield path, "{}"
    elif isinstance(value, list):
        for v in value:
            yield (path + "[]", norm(json.dumps(tidy(v), ensure_ascii=False, sort_keys=True)))
        if not value:
            yield path, "[]"
    else:
        yield path, norm(value)


def read_file(path, name):
    """Nội dung so sánh được của một file kết quả."""
    ext = os.path.splitext(name)[1].lower()
    try:
        if ext == ".json":
            with open(path, encoding="utf-8") as f:
                return {(name + p, v) for p, v in flat(json.load(f))}
        if ext == ".csv":
            with open(path, encoding="utf-8-sig", newline="") as f:
                return {(name, " | ".join(map(norm, r))) for r in csv.reader(f) if any(r)}
        if ext == ".xlsx":
            import openpyxl
            book = openpyxl.load_workbook(path, data_only=False)
            return {(f"{name}:{s.title}", f"{c.coordinate}={norm(c.value)}") for s in book for r in s.iter_rows() for c in r if c.value is not None}
        if ext == ".docx":
            import docx
            d = docx.Document(path)
            texts = [p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells]
            return {(name, norm(t)) for t in texts if t.strip()}
        if ext in (".pdf", ".png", ".jpg", ".gz"):
            with open(path, "rb") as f:
                return {(name, "tệp " + hashlib.sha1(f.read()).hexdigest()[:8])}
        with open(path, encoding="utf-8") as f:
            return {(name, norm(x)) for x in f if x.strip()}
    except Exception as e:
        return {(name, f"không đọc được: {type(e).__name__}")}


def result_of(trial):
    """Tập (chỗ, giá trị) của một lượt: file kết quả và thay đổi trên phần mềm."""
    app = os.path.join(trial, "artifacts", "app")
    out = os.path.join(app, "output")
    base, found, seen = out if os.path.isdir(out) else app, set(), collections.Counter()
    for r, _, names in os.walk(base):
        for n in names:
            p = os.path.join(r, n)
            if os.path.getsize(p) < 3_000_000:
                found |= read_file(p, os.path.relpath(p, base).replace("\\", "/"))
    diff = os.path.join(trial, "artifacts", "out", "db_diff.jsonl")
    if os.path.exists(diff):
        with open(diff, encoding="utf-8") as f:
            for x in map(json.loads, f):
                t = x.get("table")
                if t and t != "audit_log":
                    skip = FREE | (AUTO.get(t, set()) if x["op"] == "insert" else set())
                    item = (f"phần mềm: {t} {x['op']}", ", ".join(f"{k}={norm(v)}" for k, v in sorted((x.get("row") or {}).items()) if k not in skip and v is not None))
                    seen[item] += 1
                    found.add(item if seen[item] == 1 else (item[0], f"{item[1]} (lần {seen[item]})"))
    return frozenset(found)


def timing(trial):
    """(giây, có gọi finish, lúc bắt đầu)."""
    try:
        with open(os.path.join(trial, "agent", "trajectory.json"), encoding="utf-8") as f:
            steps = json.load(f)["steps"]
        first, last = (datetime.fromisoformat(steps[i]["timestamp"]) for i in (0, -1))
    except (OSError, ValueError, KeyError, IndexError):
        return None, False, ""
    agent = [s for s in steps if s["source"] == "agent"]
    return round((last - first).total_seconds()), bool(agent) and any(c["function_name"] == "finish" for c in agent[-1].get("tool_calls") or []), first.astimezone().strftime("%Y-%m-%d %H:%M")


def full_name(trial):
    """Tên task; tên thư mục có thể bị cắt ngắn nên đọc trong config.json."""
    try:
        with open(os.path.join(trial, "config.json"), encoding="utf-8") as f:
            return os.path.basename(json.load(f)["task"]["path"].replace("\\", "/"))
    except (OSError, ValueError, KeyError, TypeError):
        return os.path.basename(trial).split("__")[0]


def runs_of(job, only=None):
    """[(task, lượt)] của các task public đã chạy xong trong một job."""
    found = []
    for t in sorted(glob.glob(os.path.join(JOBS, job, "*__*"))):
        name = full_name(t) if not only or only.startswith(os.path.basename(t).split("__")[0]) else ""
        if name and (not only or name == only) and os.path.exists(os.path.join(t, "result.json")) and os.path.isdir(os.path.join(TASKS, name)):
            sec, fin, start = timing(t)
            found.append((name, {"job": job, "id": t.rsplit("__", 1)[-1], "kq": result_of(t), "giay": sec, "finish": fin, "luc": start}))
    return found


def load(only=None):
    """({task: {batch: lượt}}, {task: [mọi lượt]}). Chỉ đọc các job từ ngày của batch đầu, song song theo job."""
    jobs = [j for j in sorted(os.listdir(JOBS)) if os.path.isdir(os.path.join(JOBS, j))]
    batch, every = collections.defaultdict(dict), collections.defaultdict(list)
    with ProcessPoolExecutor(6) as pool:
        for job, runs in zip(jobs, pool.map(runs_of, jobs, [only] * len(jobs))):
            for name, r in runs:
                every[name].append(r)
                if job in BATCHES:
                    batch[name][job] = r
    for rs in every.values():
        rs.sort(key=lambda r: r["luc"])
    return batch, every


def notes():
    with open(NOTES, encoding="utf-8") as f:
        return json.load(f)


def reference(task, batch, every, note):
    """Bản được coi là đúng: ghi chú chỉ định ("dung", dạng <id lượt> hoặc <id lượt>:<phần>), không có thì lấy b0006."""
    want = note.get("dung")
    if not want:
        return batch[task][BATCHES[-1]]["kq"]
    byid = {r["id"]: r["kq"] for r in every[task]}
    return frozenset(x for w in want for i, _, part in [w.partition(":")] for x in byid.get(i, ()) if x[0].startswith(part))


def diff(ref, got, most=12):
    """Các dòng khác bản đúng: "thiếu" có ở bản đúng mà lượt này không có, "thừa" thì ngược lại."""
    rows = [f"thiếu  {a}: {b}" for a, b in sorted(ref - got)] + [f"thừa   {a}: {b}" for a, b in sorted(got - ref)]
    return [r[:260] for r in rows[:most]] + ([f"… còn {len(rows) - most} dòng"] if len(rows) > most else [])


def judge(task, batch, every, note):
    """Một dòng của bảng."""
    ref, last = reference(task, batch, every, note), batch[task][BATCHES[-1]]
    same = [b for b in BATCHES if batch[task][b]["kq"] == ref] if task in batch else []
    after = [r for r in every[task] if r["luc"] > last["luc"] and (r["giay"] or 0) < 1000]
    late = last["giay"] is None or last["giay"] >= NEAR or not last["finish"]
    newest = after[-1] if after else last
    if newest["kq"] != ref:
        state = "sai"
    elif last["kq"] != ref:
        state = "da-sua"
    elif len(same) < 4 and not note.get("on") or late:
        state = "de-y"
    else:
        state = "on"
    row = lambda r: {"job": r["job"], "giay": r["giay"], "finish": r["finish"], "dung": r["kq"] == ref, "luc": r["luc"], "khac": [] if r["kq"] == ref else diff(ref, r["kq"])}
    return {"task": task, "tt": state, "khop": len(same), "loi": note.get("loi", ""), "ghi": note.get("ghi", ""), "batch": [row(batch[task][b]) for b in BATCHES], "sau": [row(r) for r in after]}


NAMES = {"sai": "Còn sai", "da-sua": "Đã sửa", "de-y": "Để ý", "on": "Ổn định"}


def show(rows):
    for tt in NAMES:
        part = [r for r in rows if r["tt"] == tt]
        print(f"\n{NAMES[tt]}: {len(part)}")
        for r in part:
            b, late = r["batch"][-1], r["sau"][-1] if r["sau"] else None
            print(f"  {r['task']:46} khớp {r['khop']}/{len(BATCHES)}  b0006 {b['giay']}s{'' if b['finish'] else ' không finish'}" + (f"  | mới nhất {late['job']} {late['giay']}s {'đúng' if late['dung'] else 'khác'}" if late else "") + (f"  | {r['loi']}" if r["loi"] else ""))


def compare(job, only):
    runs = runs_of(job, only)
    if not runs:
        raise SystemExit(f"không thấy lượt nào chạy xong trong {JOBS}/{job}")
    for name, r in runs:
        batch, every = load(name)
        ref = reference(name, batch, every, notes().get(name, {}))
        same = [b for b in BATCHES if batch[name][b]["kq"] == r["kq"]]
        print(f"\n{name}: {'GIỐNG' if r['kq'] == ref else 'KHÁC'} bản được coi là đúng. {r['giay']} giây, {'có' if r['finish'] else 'KHÔNG'} gọi finish. Trùng với: {', '.join(same) or 'không batch nào'}")
        for line in diff(ref, r["kq"], 30):
            print("  " + line)


def html(rows, path):
    run = os.path.join(ROOT, "eval", "chay.cmd")
    with open(os.path.join(ROOT, "eval", "trang_thai_mau.html"), encoding="utf-8") as f:
        page = f.read()
    data = json.dumps({"rows": rows, "ten": NAMES, "batch": BATCHES, "lenh": run, "gan": NEAR, "luc": datetime.now().strftime("%H:%M ngày %d/%m/%Y")}, ensure_ascii=False).replace("</", "<\\/")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(page.replace("/*DATA*/null", data))
    print("đã ghi", path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--so"]:
        compare(args[1], args[2] if len(args) > 2 else None)
    else:
        batch, every = load()
        ghi = notes()
        rows = [judge(t, batch, every, ghi.get(t, {})) for t in sorted(batch)]
        rows.sort(key=lambda r: list(NAMES).index(r["tt"]))      # bài cần xem lên đầu
        html(rows, args[1]) if args[:1] == ["--html"] else show(rows)
