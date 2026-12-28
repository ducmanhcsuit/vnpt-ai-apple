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
