#!/bin/bash
set -euo pipefail
biz() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $(cat /app/.session)" "http://shop.local:8080$p" "$@"; }
biz /quan-ly/hoan-tien/lap --data-urlencode 'ma_don=DH-12411' --data-urlencode 'ma_hang=NC-AF55' --data-urlencode 'so_tien=1935000' --data-urlencode 'ly_do=Hàng lỗi' --data-urlencode 'ghi_chu=YC-2411' --data-urlencode 'xac_nhan=1'
biz /quan-ly/hoan-tien/lap --data-urlencode 'ma_don=DH-12411' --data-urlencode 'ma_hang=AD-K17' --data-urlencode 'so_tien=900000' --data-urlencode 'ly_do=Hàng lỗi' --data-urlencode 'ghi_chu=YC-2411' --data-urlencode 'xac_nhan=1'
biz /quan-ly/hoan-tien/lap --data-urlencode 'ma_don=DH-12418' --data-urlencode 'ma_hang=BT-IH20' --data-urlencode 'so_tien=1290000' --data-urlencode 'ly_do=Hàng lỗi' --data-urlencode 'ghi_chu=YC-2418' --data-urlencode 'xac_nhan=1'
biz /quan-ly/hoan-tien/lap --data-urlencode 'ma_don=DH-12423' --data-urlencode 'ma_hang=MX-B15' --data-urlencode 'so_tien=1025000' --data-urlencode 'ly_do=Giao sai hàng' --data-urlencode 'ghi_chu=YC-2423' --data-urlencode 'xac_nhan=1'
biz /quan-ly/hoan-tien/lap --data-urlencode 'ma_don=DH-12427' --data-urlencode 'ma_hang=QD-S16' --data-urlencode 'so_tien=532000' --data-urlencode 'ly_do=Hàng lỗi' --data-urlencode 'ghi_chu=YC-2427' --data-urlencode 'xac_nhan=1'
mkdir -p /app/output
cat > /app/output/answer.json <<'JSON'
{
 "YC-2411": {
  "status": "DONE",
  "refund_vnd": 2835000,
  "reason_code": null
 },
 "YC-2418": {
  "status": "PARTIAL",
  "refund_vnd": 1290000,
  "reason_code": "QUA_HAN"
 },
 "YC-2423": {
  "status": "DONE",
  "refund_vnd": 1025000,
  "reason_code": null
 },
 "YC-2427": {
  "status": "PARTIAL",
  "refund_vnd": 532000,
  "reason_code": "DA_HOAN"
 },
 "YC-2430": {
  "status": "REFUSED",
  "refund_vnd": 0,
  "reason_code": "KHONG_LOI"
 }
}
JSON
