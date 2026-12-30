"""Lập phiếu duyệt lỗi cho người, sau khi chạy. Không gọi model, không ghi vào jobs/, không được import trong harness/.

    python eval/soi_loi.py jobs/<run-id>              # tạo eval/runs/<run-id>/phieu.csv, mỗi lượt đáng xem một dòng
    python eval/soi_loi.py jobs/<run-id> --tat-ca     # cả những lượt đúng và không có dấu hiệu gì
    python eval/soi_loi.py jobs/<run-id> --tong-hop   # đếm các mã mà người đã chốt trong phiếu

Máy chỉ nêu dấu hiệu và mã gợi ý. Người mở trajectory, điền bốn cột cuối: ma_loi, buoc_sai_dau_tien, bang_chung, quy_tac_chung."""
import collections
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

LATE = 470          # kết thúc sau chừng này giây thì dễ còn việc dở, dù có gọi finish
HUMAN = ["ma_loi", "buoc_sai_dau_tien", "bang_chung", "quy_tac_chung"]
COLUMNS = ["task", "luot", "diem", "giay", "cho_nhip", "lan_429", "model_phu", "dau_hieu", "ma_goi_y", "buoc_nen_xem", *HUMAN]
WRITE = re.compile(r"\.(?:post|put|patch|delete)\(|\b(?:POST|PUT|PATCH|DELETE)\b|\bcurl\b[^\n]*\s(?:-d|-F|--data\S*|--form\S*)[\s=]")
REMINDERS = {"khai còn việc chưa xong": "tự khai còn việc", "chưa thấy lần ghi nào": "báo xong khi chưa ghi web", "vẫn là bản cũ": "script hỏng, file cũ còn đó",
             "Đối chiếu file kết quả với đề": "file sai mẫu", "trùng với lần đã ghi": "gửi trùng bị chặn", "viết không dấu": "nội dung không dấu"}


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def signals(steps, instruction, seconds, log):
    """(dấu hiệu, mã gợi ý, bước nên xem đầu tiên) của một lượt, chỉ đọc từ trajectory."""
    found, code, look = [], "", None
    calls = [(s, c) for s in steps for c in s.get("tool_calls") or []]
    results = {r["source_call_id"] + str(s["step_id"]): str(r["content"]) for s in steps for r in (s.get("observation") or {}).get("results", [])}

    def add(text, step, suggest=""):
        nonlocal code, look
        found.append(text)
        code, look = code or suggest, look or step
    total = lambda key: sum((s.get("extra") or {}).get(key) or 0 for s in steps)
    stuck = max(map(int, re.findall(r"429 \(lần (\d+)\)", log[-1500:])), default=0) >= 4       # 429 của lần gọi cuối không có trong trajectory
    if not calls or calls[-1][1]["function_name"] != "finish":
        add("không gọi finish", steps[-1]["step_id"] if steps else "", "E8" if stuck else "E7")
    elif seconds >= LATE:
        add("kết thúc sát giờ", steps[-1]["step_id"])
    gui = any(c["function_name"] == "gui" for _, c in calls)
    if re.search(r"https?://", instruction) and not gui and not any(WRITE.search(str(c["arguments"].get("command", ""))) for _, c in calls):
        add("chưa ghi gì lên web", calls[-1][0]["step_id"] if calls else "", "E7")
    for s, c in calls:
        out = results.get(c["tool_call_id"] + str(s["step_id"]), "")
        for text, name in REMINDERS.items():
            if text in out and name not in found:
                add(name, s["step_id"])
    return found, code, look or ""


def rows(job, everything):
    for path in sorted(job.glob("*/agent/trajectory.json")):
        trial, doc = path.parent.parent, load(path)
        if not doc:
            continue
        steps = [s for s in doc["steps"] if s["source"] == "agent"]
        instruction = next((str(s["message"]) for s in doc["steps"] if s["source"] == "user"), "")
        reward = (load(trial / "verifier/reward.json") or {}).get("reward")
        reward = "" if job.name.startswith("b0") else reward        # batch public không có bộ chấm, điểm ghi ở đó không phải điểm thật
        times = [datetime.fromisoformat(s["timestamp"]) for s in doc["steps"]]
        seconds = round((times[-1] - times[0]).total_seconds())
        log = trial / "trial.log"
        found, code, look = signals(steps, instruction, seconds, log.read_text(encoding="utf-8", errors="replace") if log.exists() else "")
        if not everything and not found and (reward == "" or reward == 1):
            continue
        total = lambda key: sum((s.get("extra") or {}).get(key) or 0 for s in steps)
        name = ((load(trial / "result.json") or {}).get("task_name") or trial.name.rsplit("__", 1)[0]).split("/")[-1]
        yield dict(task=name, luot=trial.name.rsplit("__", 1)[-1], diem=reward, giay=seconds, cho_nhip=round(total("pace_wait_s")),
                   lan_429=total("rate_limited"), model_phu=sum("v-pro" not in (s.get("model_name") or "") for s in steps), dau_hieu="; ".join(found), ma_goi_y=code, buoc_nen_xem=look)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1 or not Path(args[0]).is_dir():
        raise SystemExit(__doc__)
    job = Path(args[0]).resolve()
    sheet = job.parent.parent / "eval/runs" / job.name / "phieu.csv"
    if "--tong-hop" in sys.argv:
        if not sheet.exists():
            raise SystemExit(f"Chưa có {sheet}")
        with sheet.open(encoding="utf-8-sig", newline="") as f:
            data = list(csv.DictReader(f))
        done = [r for r in data if r["ma_loi"].strip()]
        print(f"Đã duyệt {len(done)}/{len(data)} lượt")
        for code, n in collections.Counter(r["ma_loi"].strip().upper() for r in done).most_common():
            print(f"  {code}: {n}  " + ", ".join(r["task"] for r in done if r["ma_loi"].strip().upper() == code))
        rules = collections.Counter(r["quy_tac_chung"].strip() for r in done if r["quy_tac_chung"].strip())
        print("Quy tắc đề xuất:" if rules else "Chưa có quy tắc chung nào được đề xuất.")
        for rule, n in rules.most_common():
            print(f"  ({n}) {rule}")
        return
    data = list(rows(job, "--tat-ca" in sys.argv))
    if sheet.exists():
        raise SystemExit(f"{sheet} đã có, có thể đang chứa phần người điền. Đổi tên file đó rồi chạy lại.")
    sheet.parent.mkdir(parents=True, exist_ok=True)
    with sheet.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, restval="")
        w.writeheader()
        w.writerows(data)
    print(f"{len(data)} lượt cần xem, ghi ở {sheet}")
    for r in data:
        print(f"  {r['task']:40s} điểm {r['diem']!s:4s} {r['giay']:4d}s  {r['ma_goi_y'] or '?':3s} {r['dau_hieu'] or 'sai mà không có dấu hiệu máy thấy được'}")


if __name__ == "__main__":
    main()
