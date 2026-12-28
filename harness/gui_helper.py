# Mã chạy trong container của task. Giữ dạng chuỗi để harness không phải đọc file trên máy.
CODE = r'''"""Chạy BÊN TRONG container (python3, chỉ thư viện chuẩn). Nhận JSON base64 ở argv[1], in một dòng JSON.
Dùng cho view_image và cho hai kiểu màn hình: DISPLAY cục bộ (xdotool) và desktop từ xa (HTTP API).
Mọi tọa độ là pixel trên ảnh mà model nhìn thấy."""
import base64, json, os, subprocess, sys, tempfile, time, unicodedata, urllib.error, urllib.request

req = json.loads(base64.b64decode(sys.argv[1]))
tmp = tempfile.mkdtemp()
gui = req.get("gui") or {}
os.environ.setdefault("DISPLAY", gui.get("display") or ":99")
MAX_SHOTS = 5


def run(*cmd, timeout=40):
    p = subprocess.run(cmd, capture_output=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(p.stderr.decode("utf-8", "replace")[-400:] or "lệnh %s lỗi" % cmd[0])
    return p.stdout


def size(path):
    w, h = run("identify", "-format", "%w %h\n", path + "[0]").split()[:2]
    return int(w), int(h)


def tagged(path, name):
    """Thêm dải ghi tên tệp vào DƯỚI ảnh, để tọa độ trên ảnh không đổi. Máy thiếu font thì trả về ảnh cũ."""
    text = unicodedata.normalize("NFD", name.replace("đ", "d").replace("Đ", "D")).encode("ascii", "ignore").decode()
    text = "TEP: " + text.replace("\\", "/").replace("%", "%%")
    try:
        run("convert", path, "-background", "yellow", "-gravity", "South", "-splice", "0x30", "-fill", "black",
            "-pointsize", "20", "-annotate", "+0+4", text, path + ".tag.png")
        return path + ".tag.png"
    except Exception:
        return path


def encode(path, crop=None, max_side=1500, shown=None, palette=False, tag=None):
    """crop: [x0,y0,x1,y1] theo pixel của ảnh cỡ shown (ảnh đầy đủ mà model đã thấy). Vùng cắt được phóng to."""
    w, h = size(path)
    args = ["convert", path + "[0]", "-auto-orient", "-background", "white", "-alpha", "remove"]
    if crop:
        sw, sh = shown or (w, h)
        x0, y0, x1, y1 = [float(v) for v in crop]
        x0, x1 = max(0.0, min(x0, x1)), min(float(sw), max(x0, x1))
        y0, y1 = max(0.0, min(y0, y1)), min(float(sh), max(y0, y1))
        if x1 - x0 < 4 or y1 - y0 < 4:
            raise ValueError("vùng phóng to phải là [x0,y0,x1,y1] theo pixel, nằm trong ảnh %dx%d" % (sw, sh))
        cw, ch = max(8, round((x1 - x0) * w / sw)), max(8, round((y1 - y0) * h / sh))
        args += ["-crop", "%dx%d+%d+%d" % (cw, ch, round(x0 * w / sw), round(y0 * h / sh)), "+repage"]
        w, h = cw, ch
    k = max_side / max(w, h)
    if k < 1 or (crop and k > 1):
        k = min(k, 3)
        args += ["-resize", "%dx%d!" % (max(1, round(w * k)), max(1, round(h * k)))]
    if palette:
        args += ["-colors", "256"]
    fd, out = tempfile.mkstemp(suffix=".png", dir=tmp)
    os.close(fd)
    run(*args, ("png8:" if palette else "") + out)
    if tag:
        out = tagged(out, tag)
    mime = "image/png"
    if os.path.getsize(out) > 700000:
        run("convert", out, "-quality", "88", out[:-3] + "jpg")
        out, mime = out[:-3] + "jpg", "image/jpeg"
    w, h = size(out)
    return {"mime": mime, "data": base64.b64encode(open(out, "rb").read()).decode(), "w": w, "h": h}


def api(path, body=None):
    token = open(gui["token_file"]).read().strip()
    r = urllib.request.Request(gui["url"] + path, data=None if body is None else json.dumps(body).encode(),
                               headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        return urllib.request.urlopen(r, timeout=30).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %s: %s" % (e.code, e.read().decode("utf-8", "replace")[:300]))


def shot():
    fd, path = tempfile.mkstemp(suffix=".png", dir=tmp)
    os.close(fd)
    if gui.get("url"):
        open(path, "wb").write(api("/v1/screenshot"))
    else:
        run("import", "-window", "root", path)
    return path


XKEYS = {"enter": "Return", "return": "Return", "esc": "Escape", "escape": "Escape", "tab": "Tab", "backspace": "BackSpace",
         "delete": "Delete", "space": "space", "up": "Up", "down": "Down", "left": "Left", "right": "Right", "home": "Home",
         "end": "End", "pageup": "Prior", "page_up": "Prior", "prior": "Prior", "pagedown": "Next", "page_down": "Next",
         "next": "Next", "-": "minus", "+": "plus", "=": "equal"}


def press(keys):
    if gui.get("url"):
        api("/v1/action", {"type": "key", "keys": ["pagedown" if k.lower() == "next" else "pageup" if k.lower() == "prior" else k for k in keys]})
    else:
        run("xdotool", "key", "--clearmodifiers", "+".join(XKEYS.get(k.lower(), k if len(k) > 1 and k[0].isupper() else k.lower()) for k in keys))
        time.sleep(0.12)


def point(a, kx, ky, w, h):
    x, y = a.get(kx), a.get(ky)
    if isinstance(x, list):         # model đôi khi gửi cả cặp [x, y] vào một trường
        x, y = (x + [y])[:2]
    if x is None or y is None:
        raise ValueError("%s thiếu tọa độ %s, %s" % (a.get("type"), kx, ky))
    x, y = float(x), float(y)
    if not (0 <= x <= w and 0 <= y <= h):
        raise ValueError("(%g, %g) nằm ngoài màn hình %dx%d pixel" % (x, y, w, h))
    return min(w - 1, round(x)), min(h - 1, round(y))


def act(a, w, h):
    kind = a.get("type")
    if kind == "wait":
        time.sleep(min(5.0, max(0.1, float(a.get("seconds") or 1))))
        return
    btn = a.get("button") if a.get("button") in ("left", "right", "middle") else "left"
    if kind == "key":
        keys = a["keys"]
        keys = [str(k) for k in (keys if isinstance(keys, list) else str(keys).split("+"))]
        low = {k.lower() for k in keys}
        if {"ctrl", "w"} <= low or {"ctrl", "q"} <= low or {"alt", "f4"} <= low:
            raise ValueError("không đóng tab hay cửa sổ, vì đóng tab cuối là tắt cả phần mềm. Dùng ctrl+1 để về tab đầu, hoặc click vào tab cần xem")
        press(keys)
        return
    if kind == "type":
        if a.get("replace"):
            # ctrl+a không chọn hết ở mọi phần mềm, cách này dùng được cho ô nhập một dòng ở cả trình duyệt lẫn Tk
            for k in (["end"], ["shift", "home"], ["backspace"]):
                press(k)
        if str(a["text"]):
            if gui.get("url"):
                api("/v1/action", {"type": "type", "text": str(a["text"])})
            else:
                run("xdotool", "type", "--delay", "25", "--", str(a["text"]))
                time.sleep(0.3)
        return
    if kind not in ("click", "double_click", "drag", "scroll"):
        raise ValueError("type không hợp lệ: %s" % kind)
    if kind == "scroll" and a.get("x") is None:
        a = dict(a, x=w // 2, y=h // 2)
    x, y = point(a, "x", "y", w, h)
    b = {"type": kind, "x": x, "y": y}
    if kind == "drag":
        b["to_x"], b["to_y"] = point(a, "to_x", "to_y", w, h)
    if kind == "scroll":
        b["dy"] = max(-10, min(10, int(a.get("dy") or 5)))
    if kind in ("click", "drag"):
        b["button"] = btn
    if gui.get("url"):
        api("/v1/action", b)
        return
    xd = lambda *c: run("xdotool", *[str(v) for v in c])
    n = {"left": 1, "middle": 2, "right": 3}[btn]
    if kind in ("click", "double_click"):
        xd("mousemove", x, y, "sleep", "0.05", "click", "--repeat", 2 if kind == "double_click" else 1, "--delay", 80, n)
    elif kind == "drag":
        xd("mousemove", x, y, "mousedown", n, "sleep", "0.1", "mousemove", b["to_x"], b["to_y"], "sleep", "0.1", "mouseup", n)
    else:
        xd("mousemove", x, y, "click", "--repeat", abs(b["dy"]), "--delay", 40, 5 if b["dy"] > 0 else 4)
    time.sleep(0.35)


res = {"done": 0, "images": []}


def capture(label, zoom=None, full=True):
    path = shot()
    w, h = size(path)
    if full:
        res["images"].append(dict(encode(path, palette=True), label="%s, toàn màn hình %dx%d" % (label, w, h)))
    if zoom:
        res["images"].append(dict(encode(path, zoom, 1400, (w, h)), label="%s, phóng to vùng %s" % (label, [round(float(v)) for v in zoom])))
    return w, h


try:
    if req["op"] == "view":
        path = req["path"]
        if not os.path.isfile(path):
            raise FileNotFoundError("không thấy file " + path)
        label = os.path.basename(path)
        if path.lower().endswith(".pdf"):
            info = run("pdfinfo", path).decode("utf-8", "replace")
            pages = next((int(l.split()[1]) for l in info.splitlines() if l.startswith("Pages:")), 0)
            page = str(int(req.get("page") or 1))
            label += " trang %s/%s" % (page, pages)
            run("pdftoppm", "-r", "200", "-f", page, "-l", page, "-png", "-singlefile", path, tmp + "/p")
            path = tmp + "/p.png"
        w, h = size(path)
        k = min(1.0, 1500 / max(w, h))
        shown = (max(1, round(w * k)), max(1, round(h * k)))
        crop = req.get("crop")
        im = encode(path, crop, 1500, shown, tag=label if req.get("tag") else None)
        im["label"] = label + (", phóng to vùng %s" % [round(float(v)) for v in crop] if crop else ", toàn ảnh %dx%d" % shown)
        res["images"].append(im)
    else:
        w, h = size(shot())
        actions = req.get("actions") or []
        for i, a in enumerate(actions, 1):
            if a.get("type") == "shot":
                if len(res["images"]) < MAX_SHOTS - 1:
                    time.sleep(0.4)
                    capture("Sau thao tác %d" % i, a.get("zoom"), not a.get("zoom"))
                else:
                    res["note"] = "Chỉ chụp tối đa %d ảnh mỗi lần gọi." % MAX_SHOTS
            else:
                act(a, w, h)
            res["done"] += 1
        if not actions or actions[-1].get("type") != "shot" or not res["images"]:
            time.sleep(0.4 if actions else 0)
            capture("Hiện tại", req.get("zoom"))
except Exception as e:
    res["error"] = "%s: %s" % (type(e).__name__, e)
    if req["op"] == "gui":
        try:
            capture("Lúc gặp lỗi")
        except Exception:
            pass
print("@@H@@" + json.dumps(res, ensure_ascii=False))
'''
