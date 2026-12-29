#!/bin/bash
# Đóng gói bài nộp vòng 2: dựng image, tự kiểm như tài liệu BTC, tạo code.zip và image.tar.gz trong build/nop-bai/.
# Chạy trong WSL, ở gốc repo:  bash nop-bai/dong-goi.sh [thư mục harness, mặc định harness]
# Mã trong ZIP và trong image được chép từ cùng một bản, rồi so lại từng file.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); root=$(dirname "$here")
src=$(cd "${1:-$root/harness}" && pwd); out="$root/build/nop-bai"; tag=harness:v1
stage=$(mktemp -d); trap 'rm -rf "$stage"' EXIT
fail() { echo "HỎNG: $*" >&2; exit 1; }

echo "== 1. Chép mã từ $src"
mkdir -p "$stage/code" "$out"
cp -r "$src" "$stage/code/harness"
find "$stage/code/harness" -name __pycache__ -prune -exec rm -rf {} +
for f in submission.json Dockerfile README.md requirements.txt; do cp "$here/$f" "$stage/code/$f"; done
find "$stage/code" -type f \( -name '*.py' -o -name '*.md' -o -name '*.txt' -o -name '*.json' -o -name Dockerfile \) -exec sed -i 's/\r$//' {} +
chmod -R u=rwX,go=rX "$stage/code"
ls "$stage"/code/harness/wheels/*.whl >/dev/null 2>&1 || fail "harness/ không có wheels/: ở vòng 2 môi trường task không có mạng để cài thư viện"

echo "== 2. Tìm bí mật"
if find "$stage/code" -name '.env*' -o -name 'api-keys*' | grep .; then fail "có file bí mật"; fi
for env in "$root"/.env.team*; do      # đội có thể có nhiều key
  [ -f "$env" ] || continue
  # so với giá trị thật của key, chỉ in tên file chứ không in key
  while IFS='=' read -r name value; do
    value=$(echo "$value" | tr -d "\"'\r"); case "$name" in *KEY*|*TOKEN*|*SECRET*) ;; *) continue ;; esac
    [ ${#value} -ge 8 ] || continue
    if grep -rlF -- "$value" "$stage/code"; then fail "có giá trị của $name trong mã"; fi
  done < "$env"
done

echo "== 3. Dựng image $tag"
docker build --provenance=false --sbom=false --platform linux/amd64 -t $tag "$stage/code"

echo "== 4. Tự kiểm với giới hạn của vòng 2"
limits=(--rm --network none --read-only --user 65534:65534 --tmpfs /tmp:size=1g --tmpfs /work:size=1g -e HOME=/work
        --cap-drop ALL --security-opt no-new-privileges --memory 4g --cpus 2 -e LITELLM_LOCAL_MODEL_COST_MAP=True)
docker run "${limits[@]}" --entrypoint python $tag -c "
import importlib, importlib.metadata, json, platform
from harbor.agents.base import BaseAgent
m, c = '$(python3 -c "import json;print(json.load(open('$stage/code/submission.json'))['agent_import_path'])")'.split(':')
cls = getattr(importlib.import_module(m), c)
assert issubclass(cls, BaseAgent), 'lớp agent phải là lớp con BaseAgent'
print('OK', platform.python_version(), 'harbor', importlib.metadata.version('harbor'))"
info=$(docker image inspect -f '{{.Architecture}} {{.Config.WorkingDir}} {{.Config.Volumes}}' $tag); echo "$info"
[ "$info" = "amd64 /harness map[]" ] || fail "kiến trúc, WORKDIR hoặc VOLUME sai: $info"
# test tạo lệnh xdotool giả rồi chạy, nên cần thư mục tạm cho phép chạy file; harness thật thì không cần
echo "-- test offline trong image"
docker run "${limits[@]}" --tmpfs /kiem-tam:exec,mode=1777 -e TMPDIR=/kiem-tam -v "$(dirname "$src")/tests:/kiem/tests:ro" -v "$stage/code/harness:/kiem/harness:ro" --entrypoint python $tag /kiem/tests/test_harness.py > "$out/test.log" 2>&1 \
  || { tail -20 "$out/test.log"; fail "test offline"; }
tail -1 "$out/test.log"

echo "== 5. code.zip"
[ -f "$here/bao_cao_ky_thuat.pdf" ] && cp "$here/bao_cao_ky_thuat.pdf" "$stage/code/" || echo "!! CHƯA CÓ nop-bai/bao_cao_ky_thuat.pdf: gói này CHƯA nộp được"
rm -f "$out/code.zip" "$out/image.tar.gz"
(cd "$stage/code" && python3 -c "
import pathlib, zipfile
with zipfile.ZipFile('$out/code.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(pathlib.Path('.').rglob('*')):
        if p.is_file(): z.write(p)")
mkdir "$stage/zip"; python3 -m zipfile -e "$out/code.zip" "$stage/zip"
(cd "$stage/zip" && find harness -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum) > "$stage/a"
docker run --rm --network none --entrypoint sh $tag -c 'find harness -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum' > "$stage/b"
diff "$stage/a" "$stage/b" || fail "mã trong ZIP khác mã trong image"
echo "mã trong ZIP và image khớp $(wc -l < "$stage/a") file"

echo "== 6. image.tar.gz"
docker save $tag | gzip > "$out/image.tar.gz"
size() { stat -c %s "$1"; }
[ "$(size "$out/image.tar.gz")" -le 2000000000 ] || fail "image.tar.gz quá 2 GB"
[ "$(size "$out/code.zip")" -le 1000000000 ] || fail "code.zip quá 1 GB"
(cd "$out" && ls -lh code.zip image.tar.gz && sha256sum image.tar.gz code.zip | tee sha256.txt)
