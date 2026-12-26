"""Giữ hội thoại dưới giới hạn ngữ cảnh: lược ảnh và kết quả công cụ cũ, không phá cặp tool_call và tool."""
import json

from .prompts import ELIDED, IMAGE_ELIDED, NOTED

NOTE_LIMIT = 6000         # ký tự; chỉ khoảng 1% ghi chú đọc ảnh dài hơn mức này


def has_image(m):
    return isinstance(m.get("content"), list) and any(p.get("type") == "image_url" for p in m["content"])


def text_of(m):
    c = m.get("content")
    return c if isinstance(c, str) else "\n".join(p["text"] for p in c or [] if p.get("type") == "text")


def clip(text, limit=NOTE_LIMIT):
    """Cắt ghi chú dài: giữ đoạn đầu và đoạn kết luận."""
    return text if len(text) <= limit else text[:limit * 2 // 3] + " ...[lược]... " + text[-limit // 3:]


def keep_reading(messages, content, reasoning):
    """Nội dung của lượt trả lời sắp thêm vào hội thoại. Model đọc ảnh xong thường chỉ ghi nhận xét trong phần suy luận,
    phần này không được gửi lại, nên khi ảnh bị lược thì điều đã đọc mất theo. Lượt ngay sau view_image mà không tự ghi gì
    thì giữ phần suy luận làm ghi chú. Phép tính thường nằm ở giữa suy luận, nên chỉ cắt khi rất dài. Bước màn hình đã có note riêng."""
    content, reasoning = content or "", (reasoning or "").strip()
    last = next((m for m in reversed(messages) if m["role"] == "assistant"), {})
    viewed = any(c["function"]["name"] == "view_image" for c in last.get("tool_calls") or [])
    if not viewed or not reasoning or len(content.strip()) >= 40:
        return content
    return (content + "\n" + NOTED + clip(reasoning)).strip()


def notes_of(messages):
    """Những gì model tự ghi: nội dung trả lời và tham số note của các lượt xem ảnh, thao tác màn hình."""
    found = []
    for m in messages:
        if m["role"] != "assistant":
            continue
        found.append(m.get("content") or "")
        for c in m.get("tool_calls") or []:
            try:
                found.append(str(json.loads(c["function"]["arguments"]).get("note") or ""))
            except (ValueError, AttributeError):
                pass
    return "\n".join(x.strip() for x in found if x.strip())


def drop_images(messages, keep):
    """Giữ keep ảnh mới nhất. Tin nhắn có ảnh gần nhất luôn được giữ, dù nó có nhiều ảnh hơn keep."""
    seen = 0
    for m in reversed(messages):
        if has_image(m):
            n = sum(p.get("type") == "image_url" for p in m["content"])
            if seen and seen + n > keep:
                m["content"] = (text_of(m) + "\n" + IMAGE_ELIDED).strip()
            seen += n


def shrink(messages, keep_recent, limit=300):
    """Rút gọn mọi tin nhắn tool và tham số tool_call cũ, trừ keep_recent tin nhắn cuối. Hai tin đầu là system và đề bài."""
    for m in messages[2:max(2, len(messages) - keep_recent)]:
        if m["role"] == "tool":
            t = text_of(m)
            if len(t) > limit + 100 or has_image(m):
                m["content"] = t[:limit] + "\n" + ELIDED
        for c in m.get("tool_calls") or []:
            if len(c["function"]["arguments"]) > 1500:
                try:
                    a = json.loads(c["function"]["arguments"])
                    a = {k: (v[:500] + " ...[lược]" if isinstance(v, str) and len(v) > 600 else v) for k, v in a.items()}
                    c["function"]["arguments"] = json.dumps(a, ensure_ascii=False)
                except (ValueError, AttributeError):
                    pass


def compact(messages, prompt_tokens, budget):
    """Gọi trước mỗi lượt. Lược theo đợt để giữ cache tiền tố lâu nhất có thể."""
    drop_images(messages, 12)       # ảnh màn hình khoảng 1.000 token mỗi ảnh
    if prompt_tokens > budget:
        drop_images(messages, 4)
        shrink(messages, 10)
    if prompt_tokens > budget * 1.25:
        shrink(messages, 4)


def emergency(messages):
    """Gateway báo vượt ngữ cảnh: giữ system, đề bài, ghi chú của model và phần đuôi bắt đầu bằng một tin nhắn assistant."""
    drop_images(messages, 1)
    shrink(messages, 2, 150)
    if len(messages) > 14:
        cut = len(messages) - 10
        while cut < len(messages) and messages[cut]["role"] != "assistant":
            cut += 1
        if cut < len(messages):
            notes = clip(notes_of(messages[2:cut]))
            messages[2:cut] = [{"role": "user", "content": "[Harness] Các bước trước đã được lược bớt. Kiểm tra trạng thái hiện tại trước khi làm tiếp, không làm lại thao tác đã thành công."
                                + ("\nGhi chú của bạn từ các bước đó:\n" + notes if notes else "")}]
