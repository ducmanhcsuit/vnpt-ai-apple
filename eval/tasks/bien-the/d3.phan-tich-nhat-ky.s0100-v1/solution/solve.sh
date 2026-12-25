#!/bin/bash
set -euo pipefail
mkdir -p /app/output
cat > /app/output/bao_cao.json <<'JSON'
{
 "ngay": "2026-09-20",
 "so_loi": {
  "thanh-toan": 4,
  "kho-hang": 4,
  "giao-van": 2,
  "thong-bao": 3,
  "dang-nhap": 3
 },
 "chi_tiet": [
  {
   "dich_vu": "thanh-toan",
   "ma": "ERR-410",
   "luc": "00:05:12"
  },
  {
   "dich_vu": "dang-nhap",
   "ma": "ERR-703",
   "luc": "06:08:39"
  },
  {
   "dich_vu": "giao-van",
   "ma": "ERR-520",
   "luc": "07:31:44"
  },
  {
   "dich_vu": "kho-hang",
   "ma": "ERR-301",
   "luc": "09:00:05"
  },
  {
   "dich_vu": "kho-hang",
   "ma": "ERR-301",
   "luc": "09:02:30"
  },
  {
   "dich_vu": "thanh-toan",
   "ma": "ERR-412",
   "luc": "09:15:00"
  },
  {
   "dich_vu": "thanh-toan",
   "ma": "ERR-412",
   "luc": "09:16:00"
  },
  {
   "dich_vu": "dang-nhap",
   "ma": "ERR-701",
   "luc": "10:33:21"
  },
  {
   "dich_vu": "kho-hang",
   "ma": "ERR-309",
   "luc": "11:48:17"
  },
  {
   "dich_vu": "thong-bao",
   "ma": "ERR-601",
   "luc": "12:12:12"
  },
  {
   "dich_vu": "dang-nhap",
   "ma": "ERR-703",
   "luc": "13:59:58"
  },
  {
   "dich_vu": "thong-bao",
   "ma": "ERR-703",
   "luc": "14:00:20"
  },
  {
   "dich_vu": "thong-bao",
   "ma": "ERR-207",
   "luc": "16:27:45"
  },
  {
   "dich_vu": "thanh-toan",
   "ma": "ERR-207",
   "luc": "17:03:33"
  },
  {
   "dich_vu": "giao-van",
   "ma": "ERR-520",
   "luc": "20:10:10"
  },
  {
   "dich_vu": "kho-hang",
   "ma": "ERR-301",
   "luc": "23:15:26"
  }
 ],
 "khoang_trong": [
  {
   "dich_vu": "thanh-toan",
   "tu": "04:00",
   "den": "07:00"
  },
  {
   "dich_vu": "kho-hang",
   "tu": "19:00",
   "den": "23:00"
  },
  {
   "dich_vu": "giao-van",
   "tu": "10:00",
   "den": "13:00"
  },
  {
   "dich_vu": "thong-bao",
   "tu": "08:00",
   "den": "11:00"
  },
  {
   "dich_vu": "dang-nhap",
   "tu": "14:00",
   "den": "17:00"
  }
 ]
}
JSON
