"""Tóm tắt một job: python -m harness.report jobs/ex-v1 [--steps]"""
import json, re, sys
from datetime import datetime
from pathlib import Path


def secs(x):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (f(x["finished_at"]) - f(x["started_at"])).total_seconds() if x and x.get("finished_at") else 0


# Lệnh dò ngoài phạm vi đề: cần đọc lại, vì có thể vi phạm yêu cầu "chỉ làm qua phần mềm"
SUSPECT = re.compile(r"find / |\bps (aux|-e)|/proc/\d|\.vnpt_helper|/srv\b|/seed\b|/tests\b|\bnetstat\b|\bss -|\bnmap\b")

job, total = Path(sys.argv[1]), 0
for t in sorted(p for p in job.iterdir() if p.is_dir()):
    d = json.loads((t / "result.json").read_text()) if (t / "result.json").exists() else {}
    j = t / "agent" / "trajectory.json"
    steps = json.loads(j.read_text())["steps"] if j.exists() else []
    llm = [s for s in steps if s["source"] == "agent"]
    tok = sum(s["metrics"]["prompt_tokens"] + s["metrics"]["completion_tokens"] for s in llm)
    total += tok
    rw = ((d.get("verifier_result") or {}).get("rewards") or {}).get("reward")
    print(f"{t.name:46} điểm={rw} lỗi={(d.get('exception_info') or {}).get('exception_type')} bước={len(llm)} token={tok/1000:.0f}k "
          f"peak={max((s['metrics']['prompt_tokens'] for s in llm), default=0)/1000:.0f}k env={secs(d.get('environment_setup')):.0f}s "
          f"setup={secs(d.get('agent_setup')):.0f}s agent={secs(d.get('agent_execution')):.0f}s")
    for s in llm:
        for c in s.get("tool_calls") or []:
            if SUSPECT.search(json.dumps(c["arguments"], ensure_ascii=False)):
                print(f"  ! bước {s['step_id']} dò ngoài phạm vi: {json.dumps(c['arguments'], ensure_ascii=False)[:160]}")
    if "--steps" in sys.argv:
        for s in llm:
            print(f"  #{s['step_id']} [{s['model_name'].split('/')[-1]}] {s['message'][:300]!r}")
            for c in s.get("tool_calls") or []:
                print("     >", c["function_name"], json.dumps(c["arguments"], ensure_ascii=False)[:400])
            for o in (s.get("observation") or {}).get("results", []):
                print("     <", str(o["content"])[:300].replace("\n", " | "))
print(f"tổng token: {total/1e6:.2f} triệu")
