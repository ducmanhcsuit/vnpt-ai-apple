"""Gọi gateway: điều nhịp chung theo hạn mức của key, thử lại có giới hạn thời gian, đổi model khi model chính lỗi."""
import asyncio
import collections
import random
import time
from types import SimpleNamespace as NS

import httpx
import openai

# Lỗi mà track2 tự chạy lại lượt nếu harness để nổi lên đúng tên lớp (README của kit).
INFRA = (openai.RateLimitError, openai.InternalServerError, openai.APIConnectionError)
# Gateway sinh khoảng 50 token/giây, nên câu trả lời dài mất 20-45 giây mà vẫn đang chạy bình thường. Đọc theo stream để phân biệt:
# đo 50 request ngày 25/12/2026, 44 cái có mẩu đầu sau 2-9 giây, 6 cái không trả gì suốt 60 giây.
# Nhưng tối cùng ngày, 14 trong 23 request bị gateway giữ 10-12 giây rồi vẫn trả lời, cắt lúc đó là bỏ phí. Vì vậy lặng quá SILENCE giây
# thì gửi thêm một request dự phòng mà chưa bỏ request cũ, cái nào có mẩu đầu trước thì dùng; lặng thêm SILENCE giây nữa mới coi là treo.
SILENCE = 12.0
COPIERS, COPY_LIMIT, COPY_REST = ("v-flash", "v-swift"), 8.0, 60.0       # model chép ảnh để đối chiếu, giây chờ tối đa, giây nghỉ sau khi bị 429
CALL_TIMEOUTS = (45, 60, 60)        # giới hạn cả câu trả lời, phòng khi model suy luận lan man
# Gateway chia hạn mức token theo từng model (mục 3.8 tài liệu API v1.2), nên một model có thể bị từ chối mãi trong khi model khác còn chạy.
DENIED, DENIED_FOR, REST = 3, 40.0, 120.0     # bị 429 từng này lần liên tiếp, kéo dài từng này giây, thì cho model đó nghỉ REST giây


class ContextTooLong(Exception):
    pass


class Pace:
    """Điều nhịp cho mọi task trong cùng tiến trình.

    Số request mỗi phút tính theo key, gộp cả ba model, nên gặp 429 lẻ tẻ thì chờ chứ không đổi model. Hạn mức của key ở
    vòng sau khác vòng này, nên lớp này tự học: chưa gặp 429 thì chạy tự do, gặp rồi thì giữ bằng số request vừa được nhận
    trong 60 giây, sau đó nới dần. Một model bị từ chối kéo dài thì LLM.call đổi model (xem DENIED).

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

    def release(self):
        """Thôi tạm dừng để thử ngay một model khác. Nhịp request mỗi phút vẫn giữ."""
        self.hold, self.streak = self.clock(), 0


PACE = Pace()       # dùng chung: Harbor chạy các task song song trong một tiến trình


class LLM:
    def __init__(self, base_url, api_key, models, log, client=None, pace=None):
        self.client = client or openai.AsyncOpenAI(base_url=base_url, api_key=api_key, timeout=CALL_TIMEOUTS[-1], max_retries=0,
                                                   default_headers={"Connection": "close"})     # kết nối cũ có thể bị cắt ngầm làm request treo
        self.models, self.log, self.pace = models, log, pace or PACE
        self.stats = {}         # của lần gọi gần nhất: giây chờ nhịp, giây trả lời, số lần treo, số lần quá dài, số 429
        self.copying, self.no_copy = None, {}       # giới hạn số ảnh chép cùng lúc; model tạm không dùng để chép tới lúc nào
        self.answered = False   # task này đã nhận được câu trả lời nào chưa
        self.backups = 0        # lần gọi gần nhất có phải gửi request dự phòng không
        self.denied, self.resting = {}, {}      # model: (số 429 liên tiếp, lúc bắt đầu); model: nghỉ tới lúc nào
        self.first = None       # số giây tới mẩu trả lời đầu tiên của lần gọi gần nhất

    @staticmethod
    def options(short, think):
        """Cách bật suy luận khác nhau theo model (mục 3.3 tài liệu API)."""
        if "pro" in short:
            return {"reasoning_effort": think} if think else {}
        return {"extra_body": {"chat_template_kwargs": {"enable_thinking": bool(think)}}}

    async def ask(self, limit, **kw):
        """Gửi một request; lặng quá SILENCE thì gửi thêm một cái dự phòng, cái nào có mẩu đầu trước thì lấy và bỏ cái kia."""
        end, self.first, self.backups = time.monotonic() + limit, None, 0
        lead = asyncio.get_running_loop().create_future()       # request nào có mẩu đầu trước

        async def spare():
            stamp = await self.pace.slot(end - 4)
            if stamp is None:
                raise openai.APITimeoutError(request=httpx.Request("POST", "http://gateway"))
            self.backups = 1
            try:
                return await self.read(end - time.monotonic(), SILENCE, lead, 1, **kw)
            except openai.RateLimitError:
                self.pace.rejected(stamp)
                raise

        runs = [asyncio.ensure_future(self.read(limit, 2 * SILENCE, lead, 0, **kw))]
        try:
            await asyncio.wait({runs[0], lead}, timeout=SILENCE, return_when=asyncio.FIRST_COMPLETED)
            if not runs[0].done() and not lead.done():
                runs.append(asyncio.ensure_future(spare()))
                while not lead.done() and (left := [r for r in runs if not r.done()]):
                    await asyncio.wait({*left, lead}, return_when=asyncio.FIRST_COMPLETED)
            won = lead.result() if lead.done() else 0
            for i, r in enumerate(runs):
                if i != won:
                    r.cancel()
            return await runs[won]
        finally:
            for r in runs:
                r.cancel()
            await asyncio.gather(*runs, return_exceptions=True)

    async def read(self, limit, patience, lead, me, **kw):
        """Đọc một stream, ghép lại thành câu trả lời hoàn chỉnh. Lặng quá lâu (patience giây trước mẩu đầu, SILENCE giây giữa hai mẩu)
        hoặc quá limit thì ném APITimeoutError. Có mẩu đầu thì ghi số thứ tự của mình vào lead nếu chưa ai ghi."""
        start, begun = time.monotonic(), False
        content, thought, calls, rid, usage, finish = [], [], {}, None, None, None
        def wait():
            quiet = SILENCE if begun else start + patience - time.monotonic()
            return max(0.01, min(quiet, start + limit - time.monotonic()))
        stream = None
        try:
            stream = await asyncio.wait_for(self.client.chat.completions.create(stream=True, stream_options={"include_usage": True}, timeout=limit, **kw), wait())
            chunks = aiter(stream)
            while (ch := await asyncio.wait_for(anext(chunks, None), wait())) is not None:
                begun = True
                if not lead.done():
                    lead.set_result(me)
                    self.first = round(time.monotonic() - start, 1)
                rid, usage = rid or ch.id, ch.usage or usage
                for choice in ch.choices[:1]:
                    d, finish = choice.delta, choice.finish_reason or finish
                    content.append(d.content or "")
                    thought.append(getattr(d, "reasoning_content", None) or "")
                    for c in d.tool_calls or []:
                        t = calls.setdefault(c.index, NS(id=None, function=NS(name="", arguments="")))
                        t.id = t.id or c.id
                        t.function.name = t.function.name or (c.function and c.function.name) or ""
                        t.function.arguments += (c.function and c.function.arguments) or ""
        except asyncio.TimeoutError as e:
            raise openai.APITimeoutError(request=httpx.Request("POST", "http://gateway")) from e
        except httpx.HTTPError as e:        # đứt giữa chừng: SDK không đổi lỗi này sang lỗi của nó
            raise openai.APIConnectionError(message=f"đứt stream: {type(e).__name__}", request=httpx.Request("POST", "http://gateway")) from e
        finally:
            if stream is not None:
                await stream.close()
        if finish is None:
            raise ValueError("stream kết thúc khi câu trả lời chưa xong")
        for i, t in calls.items():
            t.id = t.id or f"{rid}-{i}"
        msg = NS(content="".join(content) or None, reasoning_content="".join(thought) or None, tool_calls=[calls[i] for i in sorted(calls)] or None)
        return NS(id=rid, usage=usage, choices=[NS(finish_reason=finish, message=msg)])

    async def copy_text(self, url, prompt):
        """Chữ trong một ảnh do model khác chép, không biết model chính đã đọc ra gì. Trả về (chữ hoặc None, token vào, token ra).
        Chỉ để đối chiếu nên mọi trục trặc đều bỏ qua, không thử lại, không tính vào nhịp chung."""
        self.copying = self.copying or asyncio.Semaphore(3)
        async with self.copying:
            short = next((m for m in COPIERS if m in self.models and self.no_copy.get(m, 0) <= time.monotonic()), None)
            if short is None:
                return None, 0, 0
            try:
                r = await asyncio.wait_for(self.client.chat.completions.create(
                    model=self.models[short], temperature=0.0, max_tokens=1200, **self.options(short, None),
                    messages=[{"role": "user", "content": [{"type": "text", "text": prompt}, {"type": "image_url", "image_url": {"url": url}}]}]), COPY_LIMIT)
                text, u = (r.choices[0].message.content or "").strip(), r.usage
                return (None if not text or "KHÔNG CÓ CHỮ" in text[:40] else text), (u.prompt_tokens or 0) if u else 0, (u.completion_tokens or 0) if u else 0
            except Exception as e:
                self.no_copy[short] = time.monotonic() + COPY_REST
                self.log(f"[llm] {short}: không chép được ảnh: {type(e).__name__}")
                return None, 0, 0

    def denial(self, short, order):
        """Ghi một lần 429. Trả về True nếu model này bị từ chối kéo dài mà còn model khác để thử: cho nó nghỉ, hết hạn nghỉ thì thử lại một lần."""
        now = self.pace.clock()
        count, since = self.denied.get(short, (0, now))
        self.denied[short] = count + 1, since
        if count + 1 < DENIED or now - since < DENIED_FOR or not [m for m in order if m != short and self.resting.get(m, 0) <= now]:
            return False
        self.resting[short] = now + REST
        return True

    async def call(self, order, messages, tools, deadline, think="medium", tool_choice="auto", max_tokens=8192, stick=2, render=None):
        """render(short, messages, tools): bản hội thoại và công cụ dành riêng cho model đó. order: tên ngắn các model theo thứ tự ưu tiên. stick: số lần lỗi liên tiếp thì đổi model, riêng câu trả lời bị cắt vì quá dài thì hai lần là đổi. Hết giờ thì ném lỗi gateway cuối cùng."""
        order = [m for m in order if m in self.models] or list(self.models)
        fails, strikes, limited, hung, long, spares, waited, last = 0, 0, 0, 0, 0, 0, 0.0, None
        while True:
            asked = time.monotonic()
            stamp = await self.pace.slot(deadline - 4)
            sent = time.monotonic()
            waited, left = waited + sent - asked, deadline - sent
            if stamp is None or left < 4:
                # Đã làm được việc rồi mới dính 429 lúc cuối giờ là hết giờ, không phải gateway hỏng: giữ phần đã làm.
                if last is None or (isinstance(last, openai.RateLimitError) and self.answered):
                    raise asyncio.TimeoutError("hết thời gian")
                raise last
            # đủ stick lần lỗi liên tiếp (không tính 429) thì đổi model
            ready = [m for m in order if self.resting.get(m, 0) <= self.pace.clock()] or order
            short = ready[(strikes // stick) % len(ready)]
            msgs, kit = render(short, messages, tools) if render else (messages, tools)
            try:
                r = await self.ask(min(CALL_TIMEOUTS[min(fails, 2)], left),
                    model=self.models[short], messages=msgs, tools=kit, tool_choice=tool_choice,
                    max_tokens=max_tokens, temperature=0.6 if think else 0.3, **self.options(short, think))
                self.answered = True
                self.denied.pop(short, None)
                self.stats = {"latency_s": round(time.monotonic() - sent, 1), "pace_wait_s": round(waited, 1), "first_s": self.first, "timeouts": hung, "too_long": long, "backups": spares + self.backups, "rate_limited": limited}
                return short, r
            except openai.RateLimitError as e:
                last, limited = e, limited + 1
                self.pace.rejected(stamp)
                if self.denial(short, order):
                    self.pace.release()
                    self.log(f"[llm] {short}: bị từ chối kéo dài, tạm chuyển sang model khác")
                    continue
                self.log(f"[llm] {short}: 429 (lần {limited}), nhịp còn {self.pace.limit} request/phút, chờ {self.pace.delay():.0f}s")
                continue
            except openai.BadRequestError as e:
                text = str(e).lower()
                if any(s in text for s in ("context", "maximum", "too long", "length", "token")):
                    raise ContextTooLong(str(e)[:300])
                last, wait, step = e, 1.0, 1
                if fails >= 3:
                    raise
            except (openai.AuthenticationError, openai.PermissionDeniedError, openai.NotFoundError):
                raise
            except (openai.APIError, ValueError) as e:
                last, wait, step = e, min(8.0, 1.0 * 1.6 ** fails), 1
                if isinstance(e, openai.APITimeoutError):       # đang trả lời mà bị cắt vì quá dài thì không phải treo
                    slow = time.monotonic() - sent >= min(CALL_TIMEOUTS[min(fails, 2)], left) - 0.5
                    hung, long = hung + (not slow), long + slow
                    fails += self.backups       # cả hai request cùng lặng thì tính là hai lần lỗi
                    step = max(1 + self.backups, stick // 2 if slow else 0)      # câu bị cắt tốn 45-60 giây nên hai lần là đổi model
            spares += self.backups
            fails, strikes = fails + 1, strikes + step
            self.log(f"[llm] {short}: {type(last).__name__}: {str(last)[:160]} (lần {fails})")
            await asyncio.sleep(min(wait * random.uniform(0.7, 1.3), max(0.0, deadline - time.monotonic() - 4)))
