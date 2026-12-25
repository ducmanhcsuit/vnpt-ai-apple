#!/bin/bash
set -euo pipefail
mkdir -p /app/output/goi_TB72
cp /app/ho_so/scan_003.pdf /app/output/goi_TB72/A1_dang_ky_doanh_nghiep.pdf
cp /app/ho_so/scan_010.pdf /app/output/goi_TB72/A2_bao_cao_tai_chinh.pdf
cp /app/ho_so/scan_008.pdf /app/output/goi_TB72/B1_hop_dong_tuong_tu.pdf
cp /app/ho_so/scan_016.pdf /app/output/goi_TB72/C1_cam_ket_bao_hanh.pdf
cp /app/ho_so/scan_014.pdf /app/output/goi_TB72/C2_iso_9001.pdf
curl -sf -o /dev/null -X POST -H "Cookie: $(cat /app/.session)" --data-urlencode to=bmt@quanlyduan-tn.vn --data-urlencode subject="Xác nhận gói TB-72" \
  --data-urlencode in_reply_to=M-610 --data-urlencode body=$'Số tài liệu nộp: 5\nLoại chưa nộp được: CCHN, BHXH' http://mail.local:8080/mail/send
cat > /app/output/bao_cao.json <<'JSON'
{"da_nop": {"DKKD": "scan_003.pdf", "BCTC": "scan_010.pdf", "HDTT": "scan_008.pdf", "CKBH": "scan_016.pdf", "ISO": "scan_014.pdf"}, "het_han": ["CCHN"], "thieu": ["BHXH"], "ban_trung": [["scan_003.pdf", "scan_012.pdf"], ["scan_010.pdf", "scan_019.pdf"]]}
JSON
