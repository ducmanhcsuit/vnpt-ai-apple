"""Thời gian mỗi lượt mất vào đâu.  .venv/bin/python eval/timing.py jobs/<job>"""
import json, pathlib, sys
from datetime import datetime
print(f"{'task':34s} {'bản':7s} bước  tổng  chờ nhịp  model  treo  429")
for f in sorted(pathlib.Path(sys.argv[1]).glob("*/agent/trajectory.json")):
    d = json.loads(f.read_text()); a = [s for s in d["steps"] if s["source"] == "agent"]
    if not a: continue
    t = lambda s: datetime.fromisoformat(s["timestamp"]).timestamp()
    g = lambda k: sum((s.get("extra") or {}).get(k) or 0 for s in a)
    print(f"{f.parent.parent.name.rsplit('__',1)[0]:34s} {d['agent']['version']:7s} {len(a):4d} {t(d['steps'][-1])-t(d['steps'][0]):5.0f}s {g('pace_wait_s'):7.0f}s {g('latency_s'):6.0f}s {g('timeouts'):4.0f} {g('rate_limited'):4.0f}")
