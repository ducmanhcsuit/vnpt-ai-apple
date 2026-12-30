"""Bộ chấm của đội: đúng hết mọi mục và không có tác động phụ thì 1.0, còn lại 0. Chi tiết ở checks.json."""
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
