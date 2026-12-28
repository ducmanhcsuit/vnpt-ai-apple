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
