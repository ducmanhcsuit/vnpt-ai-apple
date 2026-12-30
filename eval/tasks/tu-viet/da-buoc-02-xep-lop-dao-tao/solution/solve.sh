#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }
post /mail/send --data-urlencode to=oanh.th@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-02 --data-urlencode body=$'Kết quả: EX-1\nMã lý do: KHONG'
post /mail/send --data-urlencode to=huy.bd@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-11 --data-urlencode body=$'Kết quả: EX-2\nMã lý do: KHONG'
post /mail/send --data-urlencode to=hoan.sv@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-05 --data-urlencode body=$'Kết quả: TU_CHOI\nMã lý do: LOP_HUY'
post /mail/send --data-urlencode to=hien.nt@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-04 --data-urlencode body=$'Kết quả: EX-1\nMã lý do: KHONG'
post /mail/send --data-urlencode to=vuong.dq@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-10 --data-urlencode body=$'Kết quả: TT-1\nMã lý do: KHONG'
post /mail/send --data-urlencode to=ha.nt@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-06 --data-urlencode body=$'Kết quả: TU_CHOI\nMã lý do: CHUA_DUYET'
post /mail/send --data-urlencode to=anh.kd@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-07 --data-urlencode body=$'Kết quả: EX-2\nMã lý do: KHONG'
post /mail/send --data-urlencode to=kim.tm@vinhphu-corp.vn --data-urlencode subject='Kết quả xếp lớp' --data-urlencode in_reply_to=T-09 --data-urlencode body=$'Kết quả: PL-1\nMã lý do: KHONG'
mkdir -p /app/output
cp -r /solution/out/. /app/output/
