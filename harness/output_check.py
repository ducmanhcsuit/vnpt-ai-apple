"""Kiểm file kết quả bằng code, chỉ dựa vào đề bài: file có tồn tại, đọc được, đúng khóa và kiểu như mẫu JSON trong đề.
Chỉ báo điều chắc chắn: đề không có mẫu, hoặc mẫu không đọc ra được một cách rõ ràng, thì không đoán."""
import json
import re
import unicodedata

from .write_guard import strings, unaccented

HOLE = re.compile(r"<|\.\.|…")       # khóa mẫu kiểu "<mã đơn>" hoặc "DH-....": tên khóa thật do dữ liệu quyết định
NUMBER = re.compile(r"<\s*(?:số\s*>|số (?:nguyên|tiền|lượng|thực)|tổng)|số nguyên|đồng\s*>")       # chỗ trống chắc chắn là số; "<mã hàng>" thiếu ngoặc kép thì không
SLOT = "\0"         # đánh dấu chỗ trống không có ngoặc kép trong mẫu, ví dụ <số nguyên đồng>
MAGIC = {".xlsx": b"PK", ".docx": b"PK", ".zip": b"PK", ".pdf": b"%PDF"}


def paths(instruction):
    """Các file cụ thể đề yêu cầu trong /app/output, theo thứ tự xuất hiện. Đường dẫn có chỗ trống <...> thì bỏ qua."""
    found = re.findall(r"/app/output/[^\s`\"'“”),;:<>*|]+\.[A-Za-z]{2,5}(?![\w<*/])", instruction)
    return list(dict.fromkeys(unicodedata.normalize("NFC", p) for p in found))


def template(instruction):
    """Mẫu JSON của file kết quả, hoặc None nếu đề không có đúng một khối JSON đọc được, hoặc dòng chữ ngay trước khối đó
    không nêu file .json trong /app/output (khi ấy nó có thể là ví dụ gọi API hay dữ liệu đầu vào)."""
    found = []
    for m in re.finditer(r"```\w*\n(.*?)```", instruction, re.S):
        block, intro = m[1], instruction[:m.start()].rstrip().rsplit("\n", 1)[-1]
        text = re.sub(r'"(?:[^"\\]|\\.)*"|<[^<>\n]*>|,?\s*(?:\.\.\.|…)', lambda m: m[0] if m[0][0] == '"' else json.dumps(SLOT + m[0]) if m[0][0] == "<" else "", block)
        try:
            value = json.loads(text)
        except ValueError:
            if re.match(r"\s*[{\[]", block):
                return None
            continue
        if isinstance(value, (dict, list)):
            found.append((value, any(p.endswith(".json") for p in paths(intro))))
    return found[0][0] if len(found) == 1 and found[0][1] else None


def compare(want, got, at=""):
    """Các điểm got khác mẫu want. Giá trị null bỏ qua vì đã có lời nhắc riêng."""
    name = at or "cả file"
    if got is None:
        return []
    if isinstance(want, dict):
        if not isinstance(got, dict):
            return [f"{name} phải là đối tượng {{...}}"]
        free = next((v for k, v in want.items() if HOLE.search(k)), None)
        if free is not None:
            return [x for k, v in got.items() for x in compare(want.get(k, free), v, f"{at}.*".lstrip("."))]
        out = [f"{name} thiếu khóa {k}" for k in want if k not in got] + [f"{name} thừa khóa {k}" for k in got if k not in want]
        return out + [x for k in want if k in got for x in compare(want[k], got[k], f"{at}.{k}".lstrip("."))]
    if isinstance(want, list):
        if not isinstance(got, list):
            return [f"{name} phải là danh sách [...]"]
        same = want and all(type(w) is type(want[0]) for w in want)
        return [x for v in got for x in compare(want[0], v, at + "[]")] if same else []
    if isinstance(want, str) and want.startswith(SLOT):
        if isinstance(got, str) and NUMBER.search(want):
            return [f"{name} đang là chuỗi, mẫu trong đề là số: {want[1:]}"]
        whole = "số nguyên" in want and isinstance(got, float) and not got.is_integer()
        return [f"{name} phải là số nguyên"] if whole else []
    if isinstance(want, str):
        return [] if isinstance(got, str) else [f"{name} phải là chuỗi như mẫu trong đề"]
    if isinstance(want, bool) or isinstance(got, bool):
        return [] if type(want) is type(got) else [f"{name} sai kiểu so với mẫu trong đề"]
    return [] if isinstance(got, (int, float)) else [f"{name} phải là số như mẫu trong đề"]


def problems(instruction, files):
    """files: đường dẫn -> nội dung (file không phải JSON chỉ cần vài byte đầu), None nếu chưa có. Trả về danh sách lỗi chắc chắn."""
    out, want = [], template(instruction)
    only = [p for p in files if p.endswith(".json")]
    for path, data in files.items():
        ext = "." + path.rsplit(".", 1)[-1].lower()
        if data is None:
            out.append(f"{path} chưa có")
        elif not data:
            out.append(f"{path} rỗng")
        elif ext in MAGIC and not data.startswith(MAGIC[ext]):
            out.append(f"{path} không đúng định dạng {ext}")
        elif ext == ".json":
            try:
                value = json.loads(data.decode("utf-8-sig"))
            except ValueError as e:
                out.append(f"{path} không phải JSON hợp lệ: {str(e)[:120]}")
                continue
            value = json.loads(unicodedata.normalize("NFC", json.dumps(value, ensure_ascii=False)))     # chuẩn hóa sau khi đọc, để gồm cả chữ viết dạng \uXXXX
            if want is not None and len(only) == 1:
                out += [f"{path}: {x}" for x in dict.fromkeys(compare(want, value))][:8]
            if not re.search(r"(?i)không dấu", instruction) and any(map(unaccented, strings(value))):
                out.append(f"{path} có đoạn tiếng Việt không dấu")
    return out
