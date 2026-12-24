"""Gọi gateway: điều nhịp chung theo hạn mức của key, thử lại có giới hạn thời gian, đổi model khi model chính lỗi."""
import asyncio
import collections
import random
import statistics
import time

import openai

# Lỗi mà track2 tự chạy lại lượt nếu harness để nổi lên đúng tên lớp (README của kit).
INFRA = (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError)
# Bình thường V Pro trả lời sau 3-15 giây; thỉnh thoảng request treo hẳn. Lần đầu cắt sớm để khỏi mất thời gian của task.
CALL_TIMEOUTS = (25, 45, 60)


class ContextTooLong(Exception):
    pass


class Pace:
    """Điều nhịp cho mọi task trong cùng tiến trình.

    Hạn mức của gateway tính theo key, gộp cả ba model, nên gặp 429 thì đổi model không giúp gì (đo ngày 22/12/2026:
    9 request mỗi khung 60 giây). Hạn mức không có
    trong tài liệu hay header, và key của BTC ở vòng sau có thể khác, nên lớp này tự học: chưa gặp 429 thì chạy
    tự do, gặp rồi thì giữ bằng số request vừa được nhận trong 60 giây, sau đó nới dần.

    Hạn mức thực lúc cao lúc thấp mà một lần 429 chỉ mất vài giây: ở batch b0003, 90% thời gian chờ là do nhịp tự đặt đã
    tụt xuống 4-5 rồi nới lại quá chậm. Vì vậy mỗi đợt nghẽn chỉ hạ một lần, sau đó nới một nấc mỗi RELAX giây.
    Bị từ chối liên tiếp mà không request nào lọt thì nghỉ dài gấp đôi mỗi lần, phòng khi gateway tính cả request bị từ chối."""
    WINDOW, FLOOR, RELAX, EPISODE, PAUSE = 60.0, 4, 45.0, 30.0, 6.0

    def __init__(self, clock=time.monotonic, sleep=asyncio.sleep):
        self.clock, self.sleep = clock, sleep
        self.sent = collections.deque()     # thời điểm gửi các request được nhận hoặc đang chờ trả lời
        self.limit, self.hold, self.changed, self.turn = None, 0.0, 0.0, None
        self.cut, self.refused, self.streak = float("-inf"), float("-inf"), 0      # lần hạ nhịp và lần 429 gần nhất, số 429 liên tiếp

    def delay(self):
        """Số giây còn phải chờ trước khi được gửi."""
        now = self.clock()
        while self.sent and now - self.sent[0] >= self.WINDOW:
            self.sent.popleft()
        if self.limit is not None and now - self.changed >= self.RELAX:
            self.limit, self.changed = self.limit + 1, now
        wait = self.hold - now
        if self.limit is not None and len(self.sent) >= self.limit:
            wait = max(wait, self.sent[len(self.sent) - self.limit] + self.WINDOW - now)
        return max(0.0, wait)

    async def slot(self, deadline):
        """Xếp hàng theo thứ tự đến để các task chia đều. Trả về dấu của lượt gửi, hoặc None nếu không kịp hạn."""
        if self.turn is None:
            self.turn = asyncio.Lock()
        async with self.turn:
            while (wait := self.delay()) > 0:
                if self.clock() + wait >= deadline:
                    return None
                await self.sleep(min(wait, 5.0) + 0.05)
            stamp = self.clock()
            self.sent.append(stamp)
            return stamp

    def rejected(self, stamp):
        """Request bị 429: không tính vào số đã nhận, hạ hạn mức (một lần mỗi đợt nghẽn) và tạm dừng cả nhóm."""
        now = self.clock()
        if stamp in self.sent:
            self.sent.remove(stamp)
        if now - self.cut >= self.EPISODE:
            self.limit, self.cut = max(self.FLOOR, min(self.limit or 10 ** 6, len(self.sent))), now
        self.changed = now
        self.streak = 1 if any(x > self.refused for x in self.sent) else self.streak + 1
        self.refused = now
        oldest = self.sent[0] + self.WINDOW - now if self.sent else 5.0
        pause = max(min(15.0, max(2.0, oldest)), min(self.WINDOW, self.PAUSE * 2 ** min(self.streak - 1, 4)))
        self.hold = max(self.hold, now + pause * random.uniform(1.0, 1.2))


PACE = Pace()       # dùng chung: Harbor chạy các task song song trong một tiến trình


class LLM:
    def __init__(self, base_url, api_key, models, log, client=None, pace=None):
        self.client = client or openai.AsyncOpenAI(base_url=base_url, api_key=api_key, timeout=CALL_TIMEOUTS[-1], max_retries=0,
                                                   default_headers={"Connection": "close"})     # kết nối cũ có thể bị cắt ngầm làm request treo
        self.models, self.log, self.pace = models, log, pace or PACE
        self.stats = {}         # của lần gọi gần nhất: giây chờ nhịp, giây trả lời, số lần treo, số 429
        self.recent = collections.deque(maxlen=12)      # giây trả lời của các lần gọi gần đây trong task này

    @staticmethod
    def options(short, think):
        """Cách bật suy luận khác nhau theo model (mục 3.3 tài liệu API)."""
        if "pro" in short:
            return {"reasoning_effort": think} if think else {}
        return {"extra_body": {"chat_template_kwargs": {"enable_thinking": bool(think)}}}

    def patience(self, fails, quick):
        """Số giây chờ một câu trả lời, theo tốc độ vừa đo: gateway chậm đi thì ngưỡng tự nới tới mức thường.
        Bước trên màn hình (quick) trả lời ngắn và đều, 95% dưới 11 giây, nên cắt request treo từ 14 giây. Bước khác
        có khi viết script dài, 95% dưới 18 giây (đo trên batch 23/12/2026), cắt dưới 20 giây thì lợi không bù phần cắt nhầm."""
        if fails == 0 and len(self.recent) >= 4:
            return min(CALL_TIMEOUTS[0], max(14.0 if quick else 20.0, 2.5 * statistics.median(self.recent)))
        return CALL_TIMEOUTS[min(fails, 2)]

    async def call(self, order, messages, tools, deadline, think="medium", tool_choice="auto", max_tokens=8192, quick=False):
        """order: tên ngắn các model theo thứ tự ưu tiên. Hết giờ thì ném lỗi gateway cuối cùng."""
        order = [m for m in order if m in self.models] or list(self.models)
        fails, limited, hung, waited, last = 0, 0, 0, 0.0, None
        while True:
            asked = time.monotonic()
            stamp = await self.pace.slot(deadline - 4)
            sent = time.monotonic()
            waited, left = waited + sent - asked, deadline - sent
            if stamp is None or left < 4:
                # Đã làm được việc rồi mới dính 429 lúc cuối giờ là hết giờ, không phải gateway hỏng: giữ phần đã làm.
                if last is None or (isinstance(last, openai.RateLimitError) and self.recent):
                    raise asyncio.TimeoutError("hết thời gian")
                raise last
            # hai lần lỗi liên tiếp (không tính 429) thì đổi model
            short = order[(fails // 2) % len(order)]
            try:
                r = await self.client.chat.completions.create(
                    model=self.models[short], messages=messages, tools=tools, tool_choice=tool_choice,
                    max_tokens=max_tokens, temperature=0.6 if think else 0.3, timeout=min(self.patience(fails, quick), left), **self.options(short, think))
                if not r.choices:
                    raise ValueError("gateway trả về choices rỗng")
                self.recent.append(time.monotonic() - sent)
                self.stats = {"latency_s": round(time.monotonic() - sent, 1), "pace_wait_s": round(waited, 1), "timeouts": hung, "rate_limited": limited}
                return short, r
            except openai.RateLimitError as e:
                last, limited = e, limited + 1
                self.pace.rejected(stamp)
                self.log(f"[llm] {short}: 429 (lần {limited}), nhịp còn {self.pace.limit} request/phút, chờ {self.pace.delay():.0f}s")
                continue
            except openai.BadRequestError as e:
                text = str(e).lower()
                if any(s in text for s in ("context", "maximum", "too long", "length", "token")):
                    raise ContextTooLong(str(e)[:300])
                last, wait = e, 1.0
                if fails >= 3:
                    raise
            except (openai.AuthenticationError, openai.PermissionDeniedError, openai.NotFoundError):
                raise
            except (openai.APIError, ValueError) as e:
                last, wait = e, min(8.0, 1.0 * 1.6 ** fails)
                hung += isinstance(e, openai.APITimeoutError)
            fails += 1
            self.log(f"[llm] {short}: {type(last).__name__}: {str(last)[:160]} (lần {fails})")
            await asyncio.sleep(min(wait * random.uniform(0.7, 1.3), max(0.0, deadline - time.monotonic() - 4)))
