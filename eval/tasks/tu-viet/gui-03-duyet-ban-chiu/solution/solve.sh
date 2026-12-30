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
mo_ '/quan-ly/duyet-cong-no/xem?ma=DH-9101'; gui_ 'Ghi chú duyệt'; gui_ 'trước khi xác nhận'
mo_ '/quan-ly/duyet-cong-no/xem?ma=DH-9102'; gui_ 'Mã lý do' VUOT_HAN_MUC; gui_ 'trước khi xác nhận'
mo_ '/quan-ly/duyet-cong-no/xem?ma=DH-9103'; gui_ 'Mã lý do' VUOT_HAN_MUC; gui_ 'trước khi xác nhận'
mo_ '/quan-ly/duyet-cong-no/xem?ma=DH-9104'; gui_ 'Mã lý do' NO_QUA_HAN; gui_ 'trước khi xác nhận'
mkdir -p /app/output
cp -r /solution/out/. /app/output/
