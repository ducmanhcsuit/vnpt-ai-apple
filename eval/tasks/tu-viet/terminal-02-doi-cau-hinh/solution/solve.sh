#!/bin/bash
set -euo pipefail
cp /solution/moi/ung_dung.ini /app/cau_hinh/ung_dung.ini
cp /solution/moi/.env.van_hanh /app/cau_hinh/.env.van_hanh
cp /solution/moi/cong.yaml /app/cau_hinh/cong.yaml
mkdir -p /app/output
cp -r /solution/out/. /app/output/
