"""Đổi tọa độ giữa hai cách tính của các model.

V Pro trả tọa độ theo pixel. V Swift và V Flash trả theo thang 0 đến 1000 của mỗi chiều ảnh, dù đề bài ghi pixel, và lẫn lộn hai
thang nếu hội thoại có sẵn tọa độ pixel (đo ngày 29/12/2026 bằng ảnh có nút ở vị trí biết trước). Vì vậy hội thoại luôn lưu pixel;
gửi cho model dùng thang 0 đến 1000 thì đổi cả hội thoại lẫn mô tả công cụ, nhận câu trả lời thì đổi ngược về pixel."""
import json
import re

SCALED = ("v-swift", "v-flash")
FULL = 1000.0
SCREEN = re.compile(r"toàn màn hình (\d+)x(\d+)")
SHEET = re.compile(r"toàn ảnh (\d+)x(\d+)")
WORDS = (("Tọa độ là PIXEL trên ảnh màn hình", "Tọa độ là số từ 0 đến 1000 theo chiều rộng và chiều cao ảnh màn hình"),
         ("Tọa độ là pixel trên ảnh màn hình", "Tọa độ là số từ 0 đến 1000 theo chiều rộng và chiều cao ảnh màn hình"),
         ("tính bằng pixel trên ảnh đầy đủ", "mỗi số từ 0 đến 1000 theo chiều rộng và chiều cao ảnh đầy đủ"),
         ("(pixel trên ảnh đầy đủ)", "(số từ 0 đến 1000 theo mỗi chiều ảnh đầy đủ)"),
         ('"description": "pixel"', '"description": "từ 0 đến 1000"'))


def reword(text):
    for a, b in WORDS:
        text = text.replace(a, b)
    return text


def view_key(args):
    return str(args.get("path")), int(args.get("page") or 1)


def _numbers(v):
    return [x for x in (v if isinstance(v, list) else [v]) if isinstance(x, (int, float)) and not isinstance(x, bool)]


def _spots(name, args, as_list):
    """(bản sao của args, danh sách (dict, khóa, trục đầu)). Khóa chứa cặp hay bốn số thì các trục xen kẽ x, y."""
    args, spots = dict(args), []
    for key in ("zoom", "crop"):
        if args.get(key):
            args[key] = as_list(args[key])
            spots.append((args, key, 0))
    if name == "gui" and args.get("actions"):
        args["actions"] = [dict(a) if isinstance(a, dict) else a for a in as_list(args["actions"])]
        for a in args["actions"]:
            if isinstance(a, dict):
                if a.get("zoom"):
                    a["zoom"] = as_list(a["zoom"])
                spots += [(a, k, i) for k, i in (("x", 0), ("y", 1), ("to_x", 0), ("to_y", 1), ("zoom", 0)) if a.get(k) is not None]
    return args, spots


def convert(name, args, size, to_pixel, as_list):
    """args với mọi tọa độ đã đổi sang pixel (to_pixel) hoặc sang thang 0 đến 1000. Không đổi được thì trả nguyên."""
    if name not in ("gui", "view_image") or not size:
        return args
    try:
        new, spots = _spots(name, args, as_list)
        if to_pixel and any(n > FULL for d, k, _ in spots for n in _numbers(d[k])):
            return args         # vượt 1000 thì chắc chắn model đang ghi pixel
        for d, k, axis in spots:
            def one(v, i):
                return round(v * size[i % 2] / FULL if to_pixel else v * FULL / size[i % 2])
            v = d[k]
            d[k] = [one(float(x), axis + i) for i, x in enumerate(v)] if isinstance(v, list) else one(float(v), axis)
        return new
    except (TypeError, ValueError):
        return args


def size_for(name, args, screen, sheets):
    return screen if name == "gui" else sheets.get(view_key(args))


def render(messages, tools, screen, sheets, as_list):
    """Bản hội thoại và công cụ gửi cho model dùng thang 0 đến 1000. Không sửa bản gốc."""
    out = []
    for m in messages:
        if m["role"] == "system":
            m = dict(m, content=reword(m["content"]))
        elif m.get("tool_calls"):
            calls = []
            for c in m["tool_calls"]:
                f = c["function"]
                try:
                    args = json.loads(f["arguments"])
                    args = convert(f["name"], args, size_for(f["name"], args, screen, sheets), False, as_list)
                    f = dict(f, arguments=json.dumps(args, ensure_ascii=False))
                except (ValueError, TypeError, AttributeError):
                    pass
                calls.append(dict(c, function=f))
            m = dict(m, tool_calls=calls)
        out.append(m)
    return out, json.loads(reword(json.dumps(tools, ensure_ascii=False)))
