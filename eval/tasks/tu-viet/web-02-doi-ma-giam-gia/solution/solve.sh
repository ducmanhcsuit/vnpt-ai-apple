#!/bin/bash
set -euo pipefail
biz() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $(cat /app/.session)" "http://shop.local:8080$p" "$@"; }
biz /admin/orders/DH-56102/ap-ma --data-urlencode 'code=DONLON15' --data-urlencode 'amount=193000'
biz /admin/orders/DH-56107/go-ma --data-urlencode 'code=GIAM50K'
biz /admin/orders/DH-56107/ap-ma --data-urlencode 'code=VUIVE12' --data-urlencode 'amount=148000'
mkdir -p /app/output
cat > /app/output/answer.json <<'JSON'
{
 "YC-3102": {
  "status": "DONE",
  "discount_vnd": 193000,
  "reason_code": null
 },
 "YC-3107": {
  "status": "DONE",
  "discount_vnd": 148000,
  "reason_code": null
 },
 "YC-3111": {
  "status": "REFUSED",
  "discount_vnd": 0,
  "reason_code": "SAI_KHACH"
 },
 "YC-3115": {
  "status": "REFUSED",
  "discount_vnd": 0,
  "reason_code": "CHUA_HIEU_LUC"
 },
 "YC-3120": {
  "status": "REFUSED",
  "discount_vnd": 0,
  "reason_code": "DUOI_TOI_THIEU"
 }
}
JSON
