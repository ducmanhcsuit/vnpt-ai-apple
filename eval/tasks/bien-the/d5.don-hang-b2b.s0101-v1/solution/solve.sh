#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"; BIZ=http://shop.local:8080; ROWS=""
post() { local p="$1"; shift; curl -sf -o /dev/null -w '%{redirect_url}' -X POST -H "Cookie: $COOKIE" "$@" "$BIZ$p"; }
new() { ID="$(post /admin/orders/new --data-urlencode customer_id="$1")"; ID="${ID##*/}"; }
item() { post "/admin/orders/$ID/items" -d sku="$1" -d qty="$2" -d price="$3" >/dev/null; }
reply() {
  post /mail/send --data-urlencode to="$2" --data-urlencode subject="Xác nhận đơn hàng" --data-urlencode in_reply_to="$3" --data-urlencode body="Tổng thanh toán: $4 đồng" >/dev/null
  ROWS="$ROWS${ROWS:+, }{\"khach\": \"$1\", \"ma_don\": \"$ID\", \"tong_tien\": $4}"
}
new KH-301
item BAN-120 7 1620000
item GHE-XOAY 18 1185000
item DEN-LED 15 298000
item TAI-NGHE 8 668000
reply KH-301 muahang@phugiaoffice.vn M-224 42484000
new KH-302
item GHE-XOAY 22 1080000
item DEN-LED 25 267000
item TU-HS 5 2060000
reply KH-302 vattu@xltruonghai.vn M-225 40735000
new KH-303
item BAN-120 20 1478000
item MUC-BR 40 526000
reply KH-303 ketoan@dnq8.edu.vn M-219 50600000
new KH-306
item MUC-BR 12 655000
item BAN-120 5 1850000
reply KH-306 hanhchinh@ccleha.vn M-222 17110000
mkdir -p /app/output
echo "{\"don_moi\": [$ROWS], \"sai_gia\": [\"GHE-XOAY\", \"MUC-BR\"], \"ngung_ban\": [\"MAY-HUY\"]}" > /app/output/tong_hop.json
