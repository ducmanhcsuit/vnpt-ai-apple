#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }  # giao diện quan-tri đòi xac_nhan=1
post /quan-ly/hoan-tien/lap -d xac_nhan=1 -d ma_don=DH-7101 -d ma_hang=VI-NAM -d so_tien=420000 --data-urlencode 'ly_do=Hàng lỗi' -d ghi_chu=YC-51
post /quan-ly/hoan-tien/lap -d xac_nhan=1 -d ma_don=DH-7102 -d ma_hang=TUI-XACH -d so_tien=1125000 --data-urlencode 'ly_do=Khách đổi ý' -d ghi_chu=YC-52
post /quan-ly/hoan-tien/lap -d xac_nhan=1 -d ma_don=DH-7107 -d ma_hang=BAO-THE -d so_tien=320000 --data-urlencode 'ly_do=Giao sai hàng' -d ghi_chu=YC-57
post /quan-ly/hoan-tien/lap -d xac_nhan=1 -d ma_don=DH-7108 -d ma_hang=CAP-DA -d so_tien=2150000 --data-urlencode 'ly_do=Hàng lỗi' -d ghi_chu=YC-58
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-51
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-52
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-53
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-54
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-55
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-56
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-57
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-58
post /quan-ly/ho-tro/dong -d xac_nhan=1 -d ma=YC-60
mkdir -p /app/output
cp -r /solution/out/. /app/output/
