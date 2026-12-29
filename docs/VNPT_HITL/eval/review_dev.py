"""Đánh giá thủ công sau khi chạy, chỉ trên ba bài GUI dev. Chạy từ gốc repo.
Không đưa file này, dữ liệu kỳ vọng hoặc phiếu review vào harness hay image thi.
Dùng python docs/VNPT_HITL/eval/review_dev.py --demo để xem một ví dụ.
"""
import argparse
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path

VOUCHER = "d1.duyet-phieu-chi-gui.s0104"
CREDIT = "d6.han-muc-cong-no.s0100"
MAIL = "d5.chon-nha-cung-cap.s0101"
# Kỳ vọng của đội cho review offline, không phải kết quả chính thức của BTC.
EXPECTED = {
    VOUCHER: dict(da_duyet=["PC-4442"], tu_choi={"PC-4441":"VUOT_HAN_MUC"}, tong_tien_duyet=13000000),
    CREDIT: dict(da_duyet=["DH-40100","DH-44456"], tu_choi={"DH-46408":"VUOT_HAN_MUC"}),
    MAIL: dict(de_xuat="NCC-B", tong_gia_tri=52531200, bi_loai={"NCC-A":"HET_HIEU_LUC"}),
}
TABLE = {VOUCHER:"payment_vouchers", CREDIT:"orders", MAIL:"outbox"}
LABELS = {
    "1":"chưa thực hiện", "2":"sai đối tượng hoặc nội dung",
    "3":"trùng hoặc thay đổi thừa", "4":"chưa đủ bằng chứng",
    "5":"sai file", "6":"timeout hoặc lỗi hạ tầng", "7":"khác"
}
def text(s):
    return unicodedata.normalize("NFC",str(s or ""))
def safe(s):
    return "".join(c for c in text(s) if unicodedata.category(c)[0] != "C")[:140]
def read(path):
    return json.loads(text(path.read_text(encoding="utf-8-sig")))
def files(root, name):
    if not root.is_dir() or root.is_symlink():
        return []
    return [p for p in root.rglob(name) if p.is_file() and not p.is_symlink()
            and p.resolve().is_relative_to(root.resolve())]
def gather(job, split):
    # Chỉ đọc dữ liệu của đúng ba bài sau khi kiểm tra tên với split.
    allowed = (set(split["dev"]) - set(split["holdout"])) & set(EXPECTED)
    for p in sorted(job.iterdir()):
        if not p.is_dir() or p.is_symlink():
            continue
        prefix=p.name.split("__")[0]
        if not prefix or not any(k.startswith(prefix) for k in allowed):
            continue
        meta=p/"result.json"
        try:
            if meta.is_symlink(): continue
            name=read(meta)["task_name"].split("/")[-1]
        except (ValueError,KeyError,AttributeError,OSError,TypeError):
            print("Bỏ qua thư mục thiếu result.json hoặc không xác định được task_name.")
            continue
        if name not in allowed: continue
        yield name,p

def load_trial(p):
    root=p/"artifacts"
    a=files(root,"answer.json")
    d=files(root,"db_diff.jsonl")
    try:
        answer=read(a[0]) if len(a)==1 else None
        info="đã đọc" if answer is not None else "thiếu hoặc có nhiều bản"
    except (ValueError,OSError):
        answer=None
        info="không đọc được JSON"
    diff=None
    try:
        if len(d)==1:
            parsed=[json.loads(text(line)) for line in d[0].read_text(encoding="utf-8-sig").splitlines() if line.strip()]
            # Dòng cuối của log thật là {"_end": true, "n": số dòng}. Thiếu dòng này hoặc lệch số dòng thì coi là thu chưa trọn.
            end=parsed.pop() if parsed and isinstance(parsed[-1],dict) and parsed[-1].get('_end') else None
            if end and end.get('n')==len(parsed) and all(isinstance(x,dict) and x.get('table') and isinstance(x.get('row'),dict) for x in parsed):
                diff=parsed
    except (ValueError,OSError):
        pass
    return answer,info,diff

def observe(name,answer,info,diff):
    if isinstance(answer,dict) and isinstance(answer.get('da_duyet'),list):
        answer=dict(answer,da_duyet=sorted(answer['da_duyet'],key=str))
    file_flag=('KHỚP' if answer==EXPECTED[name] else 'LỆCH') if answer is not None else 'CHƯA RÕ'
    facts=["JSON "+file_flag+" ("+info+")",
           "Kỳ vọng dev  "+json.dumps(EXPECTED[name],ensure_ascii=False)]
    if diff is None:
        return file_flag, "CHƯA RÕ", facts+["Thiếu, lặp hoặc không đọc được db_diff.jsonl. Cần đối chiếu thêm."]
    rows=[r for r in diff if r.get('table')==TABLE[name]]
    other=[r for r in diff if r.get('table') not in {TABLE[name],'audit_log'}]
    facts.append(f"{TABLE[name]} có {len(rows)} thay đổi. Bảng khác ngoài audit_log có {len(other)}.")
    if not rows:
        return file_flag,"KHÔNG THẤY THAY ĐỔI",facts+["Có tệp diff nhưng không thấy thay đổi ở bảng đích. Kiểm tra việc thu artifact."]
    warn=bool(other)
    if name==MAIL:
        warn |= len(rows)!=1
        for record in rows[:6]:
            r=record['row']
            labels=[("Nhà cung cấp đề xuất","NCC-B"),("Tổng giá trị","52531200 đồng"),("Báo giá bị loại","NCC-A")]
            lines=[x.strip() for x in text(r.get('body')).splitlines()]
            ok_labels=all([x for x in lines if x.startswith(k+":")]==[k+": "+v] for k,v in labels)
            checks={"thêm thư":record.get('op')=='insert',"thư gốc":r.get('in_reply_to')=='M-501',
                    "người nhận":r.get('to_addr')=='truong.phong@hoabinh.vn',
                    "tiêu đề":bool(text(r.get('subject')).strip()),"ba dòng mẫu":ok_labels}
            facts.append("  "+", ".join(k+" "+("✓" if val else "?") for k,val in checks.items()))
            warn |= not all(checks.values())
        facts.append("Đối chiếu đúng một thư trả lời M-501 và ba nhãn có dấu. Dấu ? có thể do khác định dạng.")
    else:
        exp=EXPECTED[name]
        targets=set(exp['da_duyet'])|set(exp['tu_choi'])
        ids={str(x['row'].get('id','')) for x in rows}
        warn |= ids!=targets or len(rows)!=len(targets)
        for record in rows[:8]:
            r=record['row']; k=str(r.get('id',''))
            changed=record.get('op')=='update' and bool(r.get('status')) and (record.get('old') or {}).get('status')!=r.get('status')
            warn |= not changed or (k in exp['tu_choi'] and r.get('reason_code')!=exp['tu_choi'][k])
            goal='duyệt' if k in exp['da_duyet'] else exp['tu_choi'].get(k,'ngoài phạm vi')
            facts.append(f"  {safe(k)} • đích {goal} • thực tế {safe(r.get('status'))} {safe(r.get('reason_code'))}")
        facts.append("Người review kiểm trạng thái từng mã, lý do và thay đổi ngoài phạm vi.")
    return file_flag,"CẦN KIỂM TRA" if warn else "CÓ DỮ LIỆU ĐỂ DUYỆT",facts

def tail(p):
    path=p/"agent"/"trajectory.json"
    if path.is_symlink() or not path.resolve().is_relative_to(p.resolve()): return []
    try:
        steps=[x for x in read(path)["steps"] if x.get("source")=="agent"]
        out=[]
        for s in steps[-6:]:
            calls=[]
            for tool in s.get("tool_calls") or []:
                t=safe(tool.get("function_name"))
                if t=="gui":
                    a=tool.get('arguments') or {}
                    acts=a.get('actions') if isinstance(a,dict) else None
                    if isinstance(acts,list):
                        t+="("+",".join(safe(x.get('type')) for x in acts[:10] if isinstance(x,dict))+")"
                calls.append(t)
            out.append("#"+safe(s.get("step_id"))+" "+(" / ".join(calls) or "không gọi tool"))
        return out
    except (ValueError,KeyError,AttributeError,OSError,TypeError): return []

def select(label, choices):
    while True:
        v=input(label+"  ").strip().lower()
        if v in choices:return choices[v]
def annotate(record):
    yn={"y":"đạt","n":"sai","?":"chưa rõ"}
    print("Dùng y = đạt, n = sai, ? = chưa rõ. Không khẳng định khi thiếu bằng chứng.")
    record["file"]=select("1. Báo cáo đúng đủ?",yn)
    record["effect"]=select("2. Thay đổi trên phần mềm đúng đủ?",yn)
    record["scope"]=select("3. Không có thay đổi thừa, trùng hoặc sai phạm vi?",yn)
    flags=[record[k] for k in ('file','effect','scope')]
    record["review"]="FAIL" if "sai" in flags else ("UNKNOWN" if "chưa rõ" in flags else "PASS")
    if record["review"]!="PASS":
        print("  ".join(k+" = "+v for k,v in LABELS.items()))
        record["cause"]=select("Lỗi chính?",LABELS)
        record["step"]=input("Bước sai đầu tiên, để trống nếu chưa rõ  ").strip()
        record["better_action"]=input("Ở bước này agent nên làm gì khác?  ").strip()
    record["evidence"]=input("Bằng chứng ngắn, không nhập bí mật hay dữ liệu cá nhân  ").strip()
    if not record['evidence'] and record['review']=='PASS':
        record['review']='UNKNOWN'
        print("Thiếu ghi chú bằng chứng nên tạm để UNKNOWN.")
    return record

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("jobs",type=Path,nargs="*")
    ap.add_argument("--review",action="store_true",help="Hỏi người review và lưu đánh giá cục bộ ở eval/runs/")
    ap.add_argument("--demo",action="store_true",help="Chạy ví dụ mô phỏng, không dùng job thật")
    args=ap.parse_args()
    if args.demo:
        if args.jobs:ap.error("Không kết hợp demo với job thật.")
        print("MÔ PHỎNG • bài 3 • JSON đúng, diff rỗng, không có log thật")
        case_list=[(MAIL,None)]
    else:
        if not args.jobs:ap.error("Cần ít nhất một đường dẫn job hoặc --demo")
        try:
            split=read(Path('eval/split.json'))
            case_list=[item for j in args.jobs for item in gather(j,split)]
        except (OSError,ValueError,TypeError,KeyError) as ex: ap.error(f"Kiểm tra thư mục repo, split hoặc job. {ex}")
        if not case_list:ap.error("Không có lượt thuộc ba bài GUI dev đã chọn với task_name hợp lệ.")
    dest=None
    if args.review:
        output=Path("eval/runs/hitl")
        if not output.resolve().is_relative_to(Path('eval').resolve()) or output.resolve().is_relative_to(Path('jobs').resolve()):
            ap.error("Đích lưu phiếu không hợp lệ.")
        output.mkdir(exist_ok=True,parents=True)
        dest=output/(("demo-" if args.demo else "review-")+datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".jsonl")
        dest.touch(exist_ok=False)
        print("Nơi lưu từng phiếu",dest)
    for name,p in case_list:
        file_flag,flag,facts=observe(name,*load_trial(p)) if p else observe(name,EXPECTED[name],"mô phỏng",[])
        print("\n"+safe(str(p) if p else "DEMO")+"  •  "+name+"  •  "+flag)
        print("\n".join(facts))
        if p:print("Cuối lượt", " → ".join(tail(p)) or "không có trajectory đọc được")
        if dest:
            row=annotate(dict(task=name,trial=str(p) if p else "DEMO",file_signal=file_flag,app_signal=flag))
            with dest.open("a",encoding="utf-8") as f: f.write(json.dumps(row,ensure_ascii=False)+"\n")
            print("Đánh giá của người review",row["review"])
    if not dest:print("\nChạy lại với --review để ghi nhãn. Dữ liệu này chỉ hỗ trợ rà soát dev, không phải điểm của BTC.")
if __name__=='__main__': main()
