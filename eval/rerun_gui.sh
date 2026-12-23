#!/bin/bash
# Chạy lại 3 task GUI bị dở khi máy khởi động lại. Dùng: eval/rerun_gui.sh <tên job mới, ví dụ gui-v5>
cd "$(dirname "$0")/.." || exit 1
JOB=${1:?thiếu tên job}
[ -e "jobs/$JOB" ] && { echo "jobs/$JOB đã có, hãy chọn tên khác"; exit 1; }
mkdir -p eval/log
.venv/bin/track2 run -p tasks/public --agent-import-path harness.agent:VnptAgent -n 2 --job-name "$JOB" \
  -i '*d6.han-muc-cong-no.s0100' -i '*d5.chon-nha-cung-cap.s0101' -i '*d2.duyet-chi-quy.s0100' 2>&1 | tee "eval/log/$JOB.log"
