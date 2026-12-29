"""Sinh 20 task tổng hợp vào eval/tasks/tu-viet/. Chạy trên Windows vì cần phông chữ: python eval/gen_tong_hop.py [tên hàm ...]"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'tong_hop'))
for mod in ('nhom_tep', 'nhom_giay', 'nhom_web', 'nhom_man_hinh'):
    if (Path(__file__).resolve().parent / f'tong_hop/{mod}.py').exists():
        for fn in importlib.import_module(mod).ALL:
            if not sys.argv[1:] or fn.__name__ in sys.argv[1:]:
                print(fn.__name__, '->', fn())
