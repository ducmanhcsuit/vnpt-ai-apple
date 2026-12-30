#!/bin/bash
# Chạy lại từng bài public bằng bản harness đang có trong thư mục này. Gọi qua eval/chay.cmd; chạy bằng root trong WSL.
#   chay_mot_bai.sh <mã job> <tên task> [tên task…]
# Mỗi key chỉ chịu được một lượt: đang có lượt track2 khác thì chờ tới khi máy rảnh.
set -f
src=$(cd "$(dirname "$0")/.." && pwd)
home=$src; [ -d "$home/jobs" ] || home=$(cd "$src/../.." && pwd)
run=/root/do-harness/tay job=$1; shift
[ $# -gt 0 ] || { echo "Thiếu tên task."; exit 2; }
pick=()
for t in "$@"; do [ -d "$src/tasks/public/$t" ] || { echo "Không có task $t trong tasks/public."; exit 2; }; pick+=(-i "*$t"); done
[ -f "$home/.env.team2" ] || { echo "Thiếu $home/.env.team2 (key 2)."; exit 2; }
docker info >/dev/null 2>&1 || { echo "Docker chưa chạy. Mở Docker Desktop rồi thử lại."; exit 2; }
# Đồng hồ WSL có lúc bị chỉnh cho chạy nhanh tới 8%, khi đó hạn giờ của bài ngắn đi mà không báo gì.
/opt/vnpt-track2-venv/bin/python - <<'PY'
import time
a = time.monotonic(), time.clock_gettime(time.CLOCK_MONOTONIC_RAW); time.sleep(2); b = time.monotonic(), time.clock_gettime(time.CLOCK_MONOTONIC_RAW)
fast = (b[0] - a[0]) / (b[1] - a[1]) - 1
if abs(fast) > 0.01: print(f"CẢNH BÁO: đồng hồ WSL lệch nhịp {fast:+.1%}, bài sẽ bị cắt giờ sai. Đồng bộ lại giờ Windows rồi chạy lại.")
PY
mkdir -p $run; exec 9>$run.lock
flock -n 9 || { echo "Đang có lượt chạy thủ công khác, chờ tới lượt…"; flock 9; }
quiet=0 told=
while [ $quiet -lt 3 ]; do       # rảnh liền 10 giây mới tính là rảnh, vì script khác có thể sắp mở lượt kế tiếp
  if pgrep -f "track2 (run|batch)" >/dev/null; then
    quiet=0; [ -n "$told" ] || { told=1; echo "Đang có lượt track2 khác dùng key, chờ tới khi xong (Ctrl+C để thôi)…"; }; sleep 20
  else quiet=$((quiet + 1)); sleep 5; fi
done
rsync -a --delete --exclude __pycache__ "$src/harness/" $run/harness/
rsync -a "$src/track2" "$src/track2.json" "$src/RELEASE" "$src/CHECKSUMS.json" "$src/IMAGES.txt" "$src/pyproject.toml" "$src/README.md" $run/
mkdir -p $run/tasks/public; for t in "$@"; do rsync -a "$src/tasks/public/$t" $run/tasks/public/; done
ln -sfn /opt/vnpt-track2-venv $run/.venv
cd $run && echo "Harness $(sed -n 's/^VERSION = "\(.*\)"/\1/p' harness/agent.py), job $job, bắt đầu $(date +%H:%M)"
.venv/bin/track2 run -p tasks/public "${pick[@]}" --agent-import-path harness.agent:VnptAgent --job-name "$job" -n 1 -k 1 -o "$home/jobs" --env-file "$home/.env.team2" 9>&-
