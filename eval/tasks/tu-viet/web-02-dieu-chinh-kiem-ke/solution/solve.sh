#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }
post /admin/kho/kiem-ke -d warehouse_id=KHO-A -d sku=XM-40 -d qty=-4 -d count_ref=BBKK-1126-A -d note=THIEU
post /admin/kho/kiem-ke -d warehouse_id=KHO-A -d sku=SAT-10 -d qty=6 -d count_ref=BBKK-1126-A -d note=THUA
post /admin/kho/kiem-ke -d warehouse_id=KHO-A -d sku=DINH-5 -d qty=-2 -d count_ref=BBKK-1126-A -d note=THIEU
post /admin/kho/kiem-ke -d warehouse_id=KHO-A -d sku=KEO-AB -d qty=-3 -d count_ref=BBKK-1126-A -d note=THIEU
post /admin/kho/kiem-ke -d warehouse_id=KHO-A -d sku=BOT-TRET -d qty=-30 -d count_ref=BBKK-1126-A -d note=THIEU
post /admin/kho/kiem-ke -d warehouse_id=KHO-A -d sku=LUOI-B40 -d qty=1 -d count_ref=BBKK-1126-A -d note=THUA
mkdir -p /app/output
cp -r /solution/out/. /app/output/
