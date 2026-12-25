#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }
reply() { post /mail/send --data-urlencode to="$1" --data-urlencode subject="Kết quả bảo hành" --data-urlencode in_reply_to="$2" --data-urlencode body="$3"; }
post /admin/tickets/YC-501/close
reply kythuat@bienngoc.vn M-501 $'Kết quả: CON_HAN\nBảo hành đến: 11/03/2026'
post /admin/tickets/YC-502/close
reply vanphong@mnhoasen.edu.vn M-502 $'Kết quả: CON_HAN\nBảo hành đến: 05/03/2026'
post /admin/tickets/YC-503/close
reply quancotu@gmail.com M-503 $'Kết quả: HET_HAN\nBảo hành đến: 28/02/2026'
post /admin/tickets/YC-504/close
reply hanhchinh@pkantam.vn M-504 $'Kết quả: CON_HAN\nBảo hành đến: 09/04/2026'
reply muahang@goviet.vn M-505 $'Kết quả: KHONG_DU_DIEU_KIEN\nBảo hành đến: Không áp dụng'
reply quanly@songque.vn M-506 $'Kết quả: KHONG_DU_DIEU_KIEN\nBảo hành đến: Không áp dụng'
post /admin/tickets/YC-507/close
reply letan@canhomay.vn M-507 $'Kết quả: CON_HAN\nBảo hành đến: 06/03/2026'
post /admin/tickets/YC-508/close
reply giatsachthom@gmail.com M-508 $'Kết quả: HET_HAN\nBảo hành đến: 04/03/2026'
post /admin/tickets/YC-509/close
reply admin@luatminhtri.vn M-509 $'Kết quả: CON_HAN\nBảo hành đến: 17/06/2026'
post /admin/tickets/YC-510/close
reply cosovatchat@saobac.edu.vn M-510 $'Kết quả: HET_HAN\nBảo hành đến: 04/03/2026'
post /admin/tickets/YC-511/close
reply banhmena@gmail.com M-511 $'Kết quả: CON_HAN\nBảo hành đến: 20/03/2026'
post /admin/tickets/YC-512/close
reply datphong@doithong.vn M-512 $'Kết quả: HET_HAN\nBảo hành đến: 02/03/2026'
mkdir -p /app/output
cat > /app/output/ket_qua.csv <<'CSV'
ma_yeu_cau,serial,ket_qua,han_bao_hanh,da_dong
YC-501,PN24A1187,CON_HAN,11/03/2026,co
YC-502,PN25B0316,CON_HAN,05/03/2026,co
YC-503,PN25C7720,HET_HAN,28/02/2026,co
YC-504,PN23D4405,CON_HAN,09/04/2026,co
YC-505,PN26E0092,KHONG_DU_DIEU_KIEN,,khong
YC-506,PN25A6631,KHONG_DU_DIEU_KIEN,,khong
YC-507,PN23E1509,CON_HAN,06/03/2026,co
YC-508,PN25B0808,HET_HAN,04/03/2026,co
YC-509,PN24A2046,CON_HAN,17/06/2026,co
YC-510,PN24D3318,HET_HAN,04/03/2026,co
YC-511,PN25C9134,CON_HAN,20/03/2026,co
YC-512,PN23E0277,HET_HAN,02/03/2026,co
CSV
