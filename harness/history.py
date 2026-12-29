"""Giữ hội thoại dưới giới hạn ngữ cảnh: lược ảnh và kết quả công cụ cũ, không phá cặp tool_call và tool."""
import json
import re

from .prompts import ELIDED, NOTED, WORKED


def has_image(m):
    return isinstance(m.get("content"), list) and any(p.get("type") == "image_url" for p in m["content"])


def text_of(m):
    c = m.get("content")
    return c if isinstance(c, str) else "\n".join(p["text"] for p in c or [] if p.get("type") == "text")


def keep_reading(messages, content, reasoning, head=1000, tail=1500):
    """Nội dung của lượt trả lời sắp thêm vào hội thoại. Model đọc ảnh xong thường chỉ ghi nhận xét trong phần suy luận,
    phần này không được gửi lại, nên khi ảnh bị lược thì điều đã đọc mất theo. Lượt ngay sau view_image mà không tự ghi gì
    thì giữ phần suy luận làm ghi chú; suy luận dài giữ đoạn đầu và đoạn kết luận. Bước màn hình đã có note riêng.

    Lượt khác mà suy luận dài (từ tail ký tự) thường là đang tính toán: giữ các dòng có con số, tối đa 2.500 ký tự cuối,
    vì đoạn cuối cùng hay chỉ bàn kế hoạch và thời gian còn lại. Không giữ thì lượt sau tính lại từ đầu,
    vừa mất 15-40 giây vừa dễ sót dòng: có lượt chạy tính đúng ba lần liền rồi lần thứ tư, lúc ghi, lại ra số khác."""
    content, reasoning = content or "", (reasoning or "").strip()
    last = next((m for m in reversed(messages) if m["role"] == "assistant"), {})
    viewed = any(c["function"]["name"] == "view_image" for c in last.get("tool_calls") or [])
    if not reasoning or len(content.strip()) >= 40 or not viewed and len(reasoning) < tail:
        return content
    if not viewed:
        sums = "\n".join(x for x in reasoning.splitlines() if re.search(r"\d", x))
        return (content + "\n" + WORKED + (sums or reasoning[-tail:])[-2500:]).strip()
    if len(reasoning) > head + tail:
        reasoning = reasoning[:head] + " ...[lược]... " + reasoning[-tail:]
    return (content + "\n" + NOTED + reasoning).strip()


def drop_images(messages, keep):
    """Giữ keep ảnh mới nhất. Tin nhắn có ảnh gần nhất luôn được giữ, dù nó có nhiều ảnh hơn keep."""
    seen = 0
    for m in reversed(messages):
        if has_image(m):
            n = sum(p.get("type") == "image_url" for p in m["content"])
            if seen and seen + n > keep:
                m["content"] = (text_of(m) + "\n" + ELIDED).strip()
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


def count_images(messages):
    return sum(p.get("type") == "image_url" for m in messages if has_image(m) for p in m["content"])


def compact(messages, prompt_tokens, budget, images=(12, 12), tight=None):
    """Gọi trước mỗi lượt. Lược theo đợt để giữ cache tiền tố lâu nhất có thể. images: quá số đầu thì bỏ ảnh cũ, chỉ giữ số sau.
    tight: ngưỡng thấp hơn khi đang thiếu hạn mức; lược nhẹ tay hơn, mỗi kết quả cũ còn 1.000 ký tự đầu."""
    if count_images(messages) > images[0]:
        drop_images(messages, images[1])       # ảnh màn hình khoảng 1.000 token mỗi ảnh
    if tight and tight < prompt_tokens <= budget:
        drop_images(messages, 4)
        shrink(messages, 10, 1000)
    if prompt_tokens > budget:
        drop_images(messages, 4)
        shrink(messages, 10)
    if prompt_tokens > budget * 1.25:
        shrink(messages, 4)


def emergency(messages):
    """Gateway báo vượt ngữ cảnh: giữ system, đề bài và phần đuôi bắt đầu bằng một tin nhắn assistant."""
    drop_images(messages, 1)
    shrink(messages, 2, 150)
    if len(messages) > 14:
        cut = len(messages) - 10
        while cut < len(messages) and messages[cut]["role"] != "assistant":
            cut += 1
        if cut < len(messages):
            messages[2:cut] = [{"role": "user", "content": "[Harness] Các bước trước đã được lược bớt. Kiểm tra trạng thái hiện tại trước khi làm tiếp, không làm lại thao tác đã thành công."}]
