#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }
post /admin/orders/DH-6001/cancel
post /admin/orders/DH-6004/cancel
post /admin/orders/DH-6007/cancel
post /mail/send --data-urlencode to=vanphong@thcsleloi.edu.vn --data-urlencode subject='Trả lời yêu cầu hủy đơn' --data-urlencode in_reply_to=M-701 --data-urlencode body=$'Đơn hàng: DH-6001\nKết quả: DA_HUY\nMã lý do: KHONG'
post /mail/send --data-urlencode to=muahang@nhattanpack.vn --data-urlencode subject='Trả lời yêu cầu hủy đơn' --data-urlencode in_reply_to=M-702 --data-urlencode body=$'Đơn hàng: DH-6002\nKết quả: TU_CHOI\nMã lý do: DANG_GIAO'
post /mail/send --data-urlencode to=hanhchinh@hongngocclinic.vn --data-urlencode subject='Trả lời yêu cầu hủy đơn' --data-urlencode in_reply_to=M-703 --data-urlencode body=$'Đơn hàng: DH-6004\nKết quả: DA_HUY\nMã lý do: KHONG'
post /mail/send --data-urlencode to=kientrucmoc.office@gmail.com --data-urlencode subject='Trả lời yêu cầu hủy đơn' --data-urlencode in_reply_to=M-704 --data-urlencode body=$'Đơn hàng: DH-6005\nKết quả: TU_CHOI\nMã lý do: SAI_EMAIL'
post /mail/send --data-urlencode to=htx@rautanquy.vn --data-urlencode subject='Trả lời yêu cầu hủy đơn' --data-urlencode in_reply_to=M-707 --data-urlencode body=$'Đơn hàng: DH-6007\nKết quả: DA_HUY\nMã lý do: KHONG'
post /mail/send --data-urlencode to=vanphong@thcsleloi.edu.vn --data-urlencode subject='Trả lời yêu cầu hủy đơn' --data-urlencode in_reply_to=M-709 --data-urlencode body=$'Đơn hàng: DH-6009\nKết quả: TU_CHOI\nMã lý do: DA_GIAO'
mkdir -p /app/output
cp -r /solution/out/. /app/output/
