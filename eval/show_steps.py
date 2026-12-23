"""In từng bước agent đã làm.  .venv/bin/python eval/show_steps.py jobs/<job> <đầu tên task>"""
import json, pathlib, sys
from datetime import datetime as D
for f in sorted(pathlib.Path(sys.argv[1]).glob(sys.argv[2] + "*/agent/trajectory.json")):
    print("#####", f.parent.parent.name); st = json.loads(f.read_text())["steps"]; t0 = D.fromisoformat(st[1]["timestamp"])
    for s in st:
        if s["source"] != "agent": continue
        print(f"#{s['step_id']} t={(D.fromisoformat(s['timestamp'])-t0).total_seconds():.0f}s {s['message'][:200]!r}")
        for c in s.get("tool_calls") or []:
            a = dict(c["arguments"]); n = a.pop("note", None)
            print("   >", c["function_name"], json.dumps(a, ensure_ascii=False)[:420])
            if n: print("     note:", n[:420])
        for o in (s.get("observation") or {}).get("results", []): print("   <", str(o["content"])[:230].replace("\n", " | "))
