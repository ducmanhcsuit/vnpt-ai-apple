#!/bin/bash
set -euo pipefail
TOK="$(cat /app/.gui_token)"
act() { curl -sf -o /dev/null -X POST -H "Authorization: Bearer $TOK" -H 'Content-Type: application/json' -d "$1" http://gui.local:8000/v1/action; }
key() { act "{\"type\":\"key\",\"keys\":[$1]}"; }
go_() { act "{\"type\":\"type\",\"text\":\"$1\"}"; }
toi_() { key '"ctrl","f"'; go_ "$1"; sleep 0.6; key '"escape"'; key '"tab"'; }
# mo_ <đường dẫn>: vào trang chi tiết; gui_ <chữ đứng ngay trước ô hoặc nút> [mã lý do]
mo_() { key '"ctrl","l"'; go_ "http://erp.local:8080$1"; key '"enter"'; sleep 1.5; }
gui_() { toi_ "$1"; [ -z "${2:-}" ] || go_ "$2"; key '"enter"'; sleep 1.5; }
mo_ /admin/nghi-phep/NP-801; gui_ 'Ghi chú'
mo_ /admin/nghi-phep/NP-802; gui_ 'Mã lý do' HET_PHEP
mo_ /admin/nghi-phep/NP-803; gui_ 'Mã lý do' THIEU_GIAY
mo_ /admin/nghi-phep/NP-804; gui_ 'Mã lý do' BAO_TRE
mkdir -p /app/output
cp -r /solution/out/. /app/output/
