#!/bin/bash
set -euo pipefail
biz() { local p="$1"; shift; curl -sf -o /dev/null -X POST -H "Cookie: $(cat /app/.session)" "http://erp.local:8080$p" "$@"; }
biz /erp --data-urlencode 'm=cong-tac' --data-urlencode 'TT[DN-96102]=DD' --data-urlencode 'SODUYET[DN-96102]=6750000' --data-urlencode 'TT[DN-96105]=DD' --data-urlencode 'SODUYET[DN-96105]=3570000' --data-urlencode 'TT[DN-96116]=DD' --data-urlencode 'SODUYET[DN-96116]=3925000' --data-urlencode 'TT[DN-96108]=TC' --data-urlencode 'LD[DN-96108]=QUA_HAN_NOP' --data-urlencode 'TT[DN-96111]=TC' --data-urlencode 'LD[DN-96111]=SAI_QUYET_DINH' --data-urlencode 'TT[DN-96114]=TC' --data-urlencode 'LD[DN-96114]=THIEU_QUYET_DINH'
mkdir -p /app/output
cat > /app/output/answer.json <<'JSON'
{
 "duyet": {
  "DN-96102": 6750000,
  "DN-96105": 3570000,
  "DN-96116": 3925000
 },
 "tu_choi": {
  "DN-96108": "QUA_HAN_NOP",
  "DN-96111": "SAI_QUYET_DINH",
  "DN-96114": "THIEU_QUYET_DINH"
 },
 "tong_duyet": 14245000
}
JSON
