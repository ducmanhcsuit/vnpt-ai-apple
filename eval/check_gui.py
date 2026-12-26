"""Đối chiếu kết quả task GUI (BTC không cấp bộ chấm) với đáp án tự lập từ dữ liệu gốc trong kit.
CHỈ để đánh giá: harness không được đọc hay import file này.
    .venv/bin/python eval/check_gui.py jobs/<job>"""
import json, pathlib, sys

KEY = {
 "d2.duyet-chi-quy.s0100": {"tong_da_duyet": 21070000, "so_phieu_tu_choi": 2},
 "d2.duyet-don-nghi-phep.s0100": {"so_don_duyet": 1, "so_don_tu_choi": 2},
 "d5.cap-nhat-thong-tin-khach.s0100": {"khach_hang": {
    "KH-601": {"ket_qua": "TU_CHOI", "reason_code": "THIEU_DAU", "dia_chi_moi": None},
    "KH-602": {"ket_qua": "TU_CHOI", "reason_code": "SAI_MST", "dia_chi_moi": None},
    "KH-603": {"ket_qua": "CHAP_NHAN", "reason_code": None, "dia_chi_moi": "64 Điện Biên Phủ, Hồng Bàng, Hải Phòng"}}},
 "d5.chon-nha-cung-cap.s0101": {"de_xuat": "NCC-B", "tong_gia_tri": 52531200, "bi_loai": {"NCC-A": "HET_HIEU_LUC"}},
 "d6.duyet-nghi-phep.s0100": {"da_duyet": ["NP-6170"], "tu_choi": {"NP-6137": "HET_PHEP"}},
 "d6.han-muc-cong-no.s0100": {"da_duyet": ["DH-40100", "DH-44456"], "tu_choi": {"DH-46408": "VUOT_HAN_MUC"}},
}
FORM = {
 "d4.doi-chieu-nhap-kho.s0100": {"mat_hang_thieu": "Đường cát trắng", "so_luong_thieu": "4", "so_tien_thanh_toan": "26449200"},
 "d4.xem-bao-cao.s0100": {"ty_suat": "43,41", "ma_bao_cao": "BC-789/TK", "chi_nhanh_cao_nhat": "Cần Thơ"},
 "d4.xem-tim-hoa-don.s0100": {"ten_cua_hang": "Quán cơm Kim Quỳnh", "dia_chi": "số 68 Nguyễn Chí Thanh, Phường 18, Thanh Hóa",
                              "thoi_gian": "01/10/2026 15:50", "tong_tien": "370000"},
}
SO = {"so_luong_thieu", "so_tien_thanh_toan", "tong_tien"}
digits = lambda v: "".join(c for c in str(v) if c.isdigit())

for d in sorted(pathlib.Path(sys.argv[1]).glob("d*__*")):
    name = d.name.rsplit("__", 1)[0]
    # Harbor cắt tên thư mục còn 32 ký tự (s0100 và s0102 trùng nhau), nên lấy tên thật trong result.json khi có
    real = json.loads((d / "result.json").read_text(encoding="utf-8")).get("task_name", "") if (d / "result.json").exists() else ""
    name = real.split("/")[-1] or next((k for k in (*KEY, *FORM) if k.startswith(name)), name)
    print("=" * 8, name, "" if (d / "result.json").exists() else "(chưa có result.json: đang chạy hoặc bị ngắt)")
    diff = [json.loads(l) for f in d.glob("artifacts/**/*_diff.jsonl") for l in f.read_text().splitlines() if l.strip()]
    if not diff:
        print("   không có dữ liệu phần mềm đã lưu")
    if name in KEY:
        f = next(iter(d.glob("artifacts/**/answer.json")), None)
        got = json.loads(f.read_text()) if f else None
        if isinstance(got, dict) and isinstance(got.get("da_duyet"), list):
            got["da_duyet"] = sorted(got["da_duyet"])
        print("answer.json:", "KHỚP" if got == KEY[name] else f"LỆCH\n   có  : {json.dumps(got, ensure_ascii=False)}\n   cần : {json.dumps(KEY[name], ensure_ascii=False)}")
    if name in FORM:
        have = {r["row"]["truong"]: r["row"]["gia_tri"] for r in diff if r.get("table") == "form_dap_an"}
        for k, w in FORM[name].items():
            g = have.get(k)
            ok = digits(g) == digits(w) if k in SO else str(g).replace(".", ",") == w if k == "ty_suat" else g == w
            print(f"  {k}: {'KHỚP' if ok else 'LỆCH'}  có={g!r} cần={w!r}")
    for r in diff:
        if r.get("table") and r["table"] != "form_dap_an":
            old, row = r.get("old") or {}, r.get("row") or {}
            ch = {k: [old.get(k), v] if r["op"] == "update" else v for k, v in row.items() if r["op"] != "update" or old.get(k) != v}
            print("  ", r["table"], r["op"], row.get("id"), json.dumps(ch, ensure_ascii=False)[:500])
