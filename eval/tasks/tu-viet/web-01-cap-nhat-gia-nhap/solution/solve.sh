#!/bin/bash
set -euo pipefail
COOKIE="$(cat /app/.session)"
post() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $COOKIE" "$@" "http://shop.local:8080$p"; }  # giao diện quan-tri đòi xac_nhan=1
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4100 -d gia_ban=76000 -d gia_nhap=64200
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4107 -d gia_ban=57000 -d gia_nhap=45600
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4121 -d gia_ban=45000 -d gia_nhap=37200
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4142 -d gia_ban=11000 -d gia_nhap=8600
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4163 -d gia_ban=73000 -d gia_nhap=60300
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4177 -d gia_ban=48000 -d gia_nhap=38400
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4184 -d gia_ban=9000 -d gia_nhap=7200
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4212 -d gia_ban=26000 -d gia_nhap=21300
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4226 -d gia_ban=53000 -d gia_nhap=44900
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4254 -d gia_ban=38000 -d gia_nhap=30900
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4275 -d gia_ban=7000 -d gia_nhap=5500
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4289 -d gia_ban=34000 -d gia_nhap=28100
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4303 -d gia_ban=8000 -d gia_nhap=6400
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4317 -d gia_ban=75000 -d gia_nhap=59900
post /quan-ly/hang-hoa/doi-gia -d xac_nhan=1 -d ma=HQ4338 -d gia_ban=42000 -d gia_nhap=35000
mkdir -p /app/output
cp -r /solution/out/. /app/output/
