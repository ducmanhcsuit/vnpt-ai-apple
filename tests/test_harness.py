"""Test offline: không cần key, mạng hay Docker. Chạy: python tests/test_harness.py"""
import asyncio, base64, json, os, subprocess, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import httpx, openai
from harbor.environments.base import ExecResult
from harbor.models.agent.context import AgentContext
from harbor.models.trajectories.trajectory import Trajectory
from harness import agent, coords, gui_helper, history, llm, prompts

SLEEP = asyncio.sleep
os.environ["VNPTAI_MODELS"] = "x/v-swift,x/v-flash,x/v-pro"
REQ = httpx.Request("POST", "http://x")


def err(cls, code, text="e"):
    return cls(text, response=httpx.Response(code, request=REQ), body=None)


def reply(content=None, *calls, p=100, think=None):
    tc = [NS(id=f"c{i}", function=NS(name=n, arguments=a if isinstance(a, str) else json.dumps(a))) for i, (n, a) in enumerate(calls)]
    return NS(id="chatcmpl-1", usage=NS(prompt_tokens=p, completion_tokens=5),
              choices=[NS(finish_reason="stop", message=NS(content=content, tool_calls=tc or None, reasoning_content=think))])


class Stream:
    """Câu trả lời gửi dần như gateway thật: tham số công cụ bị cắt đôi, usage nằm ở mẩu cuối không có choices.
    pause: giây nghỉ trước mỗi mẩu; first: riêng cho mẩu đầu. cut: lỗi ném ra, hoặc "hết" để ngừng êm, trước mẩu có finish_reason."""
    def __init__(self, r, pause=0, cut=None, first=None):
        self.closed, m = False, r.choices[0].message
        part = lambda content=None, think=None, calls=None, end=None: NS(id=r.id, usage=None, choices=[NS(finish_reason=end, delta=NS(content=content, reasoning_content=think, tool_calls=calls))])
        out = [part("", m.reasoning_content), part(m.content)]
        for i, c in enumerate(m.tool_calls or []):
            a = c.function.arguments; k = len(a) // 2
            out += [part(calls=[NS(index=i, id=c.id, function=NS(name=c.function.name, arguments=a[:k]))]), part(calls=[NS(index=i, id=None, function=NS(name=None, arguments=a[k:]))])]
        out += [cut] if cut else [part(end=r.choices[0].finish_reason), NS(id=r.id, usage=r.usage, choices=[])]
        async def gen():
            for i, x in enumerate(out):
                await SLEEP(pause if i or first is None else first)
                if isinstance(x, Exception): raise x
                if x == "hết": return
                yield x
        self.gen = gen()
    def __aiter__(self): return self.gen
    async def close(self): self.closed = True


class Env:
    def __init__(self): self.cmds = []
    async def exec(self, command, **kw):
        self.cmds.append(command)
        if "boom" in command: raise RuntimeError("Command timed out")
        return ExecResult(stdout="ket qua", stderr="", return_code=0)


async def play(script, instruction="làm đi", pace=None, env=None, copy="KHÔNG CÓ CHỮ"):
    d = Path(tempfile.mkdtemp()); seen = []
    async def create(**kw):
        seen.append(json.loads(json.dumps(kw["messages"])) and dict(kw, messages=json.loads(json.dumps(kw["messages"]))))
        if not kw.get("stream"):        # chép ảnh để đối chiếu
            seen.pop()
            if isinstance(copy, Exception): raise copy
            return NS(choices=[NS(message=NS(content=copy))], usage=NS(prompt_tokens=800, completion_tokens=60))
        x = script.pop(0)
        if isinstance(x, Exception): raise x
        return Stream(x)
    a = agent.VnptAgent(logs_dir=d, model_name="openai/x")
    orig, conn = llm.LLM.__init__, agent.VnptAgent.model_connection
    agent.LLM = lambda b, k, m, log: llm.LLM(b, k, m, log, client=NS(chat=NS(completions=NS(create=create))), pace=pace or llm.Pace(sleep=lambda s: SLEEP(0)))
    agent.VnptAgent.model_connection = property(lambda s: NS(resolved_base_url="http://x", api_key="KEY-BI-MAT"))
    env, ctx = env or Env(), AgentContext()
    try:
        await a.run(instruction, env, ctx)
    finally:
        agent.VnptAgent.model_connection = conn
        raw = (d / "trajectory.json").read_text()
        Trajectory.model_validate_json(raw)         # đúng định dạng ATIF
        assert "KEY-BI-MAT" not in raw
    return env, ctx, seen, json.loads(raw)


def paired(ms):
    """Mỗi tool_call có đúng một tin nhắn tool trả lời."""
    want = [c["id"] for m in ms for c in m.get("tool_calls") or []]
    assert want == [m["tool_call_id"] for m in ms if m["role"] == "tool"]


class Clock:
    """Đồng hồ giả để thử điều nhịp mà không phải chờ thật."""
    def __init__(self): self.t = 0.0
    def __call__(self): return self.t
    async def sleep(self, s): self.t += s; await SLEEP(0)


async def simulate(rpm, minutes, workers, counts_rejected, fixed=False):
    """Gateway giả với hạn mức rpm (cửa sổ trượt, hoặc khung 60 giây cố định nếu fixed). Trả về (số được nhận, số bị 429, số theo từng task)."""
    clock, window, ok, bad, per = Clock(), [], 0, 0, [0] * workers
    pace = llm.Pace(clock=clock, sleep=clock.sleep)
    async def worker(i):
        nonlocal ok, bad
        while clock.t < minutes * 60:
            stamp = await pace.slot(minutes * 60)
            if stamp is None: return
            window[:] = [x for x in window if (x // 60 == clock.t // 60 if fixed else clock.t - x < 60)]
            if len(window) < rpm:
                window.append(clock.t); ok += 1; per[i] += 1
            else:
                bad += 1; pace.rejected(stamp)
                if counts_rejected: window.append(clock.t)
            clock.t += 0.2; await SLEEP(0)
    await asyncio.gather(*map(worker, range(workers)))
    return ok, bad, per


async def busy_gateway(cap, minutes, counts_rejected=False, workers=2):
    """Gateway có hạn mức thay đổi theo thời gian: cap(giây) là số request được nhận trong 60 giây gần nhất.
    Mỗi task nghỉ 10 giây giữa hai lần gọi. Trả về (số được nhận mỗi phút, số bị 429)."""
    clock, window, ok, bad = Clock(), [], 0, 0
    pace, ready = llm.Pace(clock=clock, sleep=clock.sleep), [0.0] * workers
    while clock.t < minutes * 60:
        i = min(range(workers), key=ready.__getitem__)
        clock.t = max(clock.t, ready[i])
        stamp = await pace.slot(minutes * 60)
        if stamp is None: break
        window[:] = [x for x in window if clock.t - x < 60]
        good = len(window) < cap(clock.t)
        if good or counts_rejected: window.append(clock.t)
        if good: ok += 1
        else: bad += 1; pace.rejected(stamp)
        ready[i] = clock.t + (10 if good else 0.3)
    return ok / minutes, bad


async def stream():
    sleep = asyncio.sleep; llm.asyncio = NS(**{**vars(asyncio), "sleep": lambda s: sleep(0)})
    # đọc theo stream: chỉ cắt khi im lặng, câu trả lời dài vẫn đang chạy thì chờ tới giới hạn tổng
    async def ask(*streams, silence=1.5, limits=(20, 20, 20), seconds=30):
        todo, old = list(streams), (llm.SILENCE, llm.CALL_TIMEOUTS)
        async def create(**kw):
            assert kw["stream"] and kw["stream_options"] == {"include_usage": True}
            x = todo.pop(0)
            if isinstance(x, Exception): raise x
            return x
        m = llm.LLM("http://x", "k", {"v-pro": "x/v-pro"}, lambda s: None, client=NS(chat=NS(completions=NS(create=create))), pace=llm.Pace())
        llm.SILENCE, llm.CALL_TIMEOUTS = silence, limits
        try: _, r = await m.call(["v-pro"], [], [], time.monotonic() + seconds)
        finally: llm.SILENCE, llm.CALL_TIMEOUTS = old
        assert all(s.closed for s in streams if isinstance(s, Stream)), "stream nào cũng phải được đóng"
        return r, m.stats
    two = reply("đọc", ("run_shell", {"command": "ls -la"}), ("run_shell", {"command": "pwd"}), think="nghĩ")
    r, st = await ask(Stream(two, pause=0.3))
    msg = r.choices[0].message
    assert [(c.id, c.function.name, json.loads(c.function.arguments)["command"]) for c in msg.tool_calls] == [("c0", "run_shell", "ls -la"), ("c1", "run_shell", "pwd")]
    assert (msg.content, msg.reasoning_content, r.usage.prompt_tokens, r.id) == ("đọc", "nghĩ", 100, "chatcmpl-1")
    assert st["timeouts"] == st["too_long"] == 0 and st["latency_s"] > 1.5 and st["first_s"] <= 1.5, ("tổng lâu hơn SILENCE nhưng vẫn chảy đều thì không cắt", st)
    for bad, want in ((Stream(two, pause=9), (0, 0)), (Stream(two, cut=httpx.ReadError("đứt")), (0, 0)), (Stream(two, cut="hết"), (0, 0))):
        r, st = await ask(bad, Stream(two)); assert (st["timeouts"], st["too_long"]) == want and r.choices[0].message.content == "đọc", st
    r, st = await ask(Stream(two, pause=0.2), Stream(two), limits=(0.7, 20, 20)); assert (st["timeouts"], st["too_long"]) == (0, 1), st
    # request bị giữ lâu rồi mới trả lời thì không bỏ; treo hẳn thì request dự phòng thay ngay; cả hai cùng treo mới tính là treo
    old, new = reply("cũ", ("run_shell", {"command": "a"})), reply("mới", ("run_shell", {"command": "b"}))
    for streams, want in (([Stream(old, first=0.2)], ("cũ", 0, 0)),                                  # nhanh: không gửi thêm
                          ([Stream(old, first=1.5), Stream(new, first=9)], ("cũ", 1, 0)),            # chỉ chậm: vẫn dùng request cũ
                          ([Stream(old, first=9), Stream(new, first=0.2)], ("mới", 1, 0)),           # treo: dùng request dự phòng
                          ([Stream(old, first=9), err(openai.RateLimitError, 429), Stream(new)], ("mới", 1, 1)),     # dự phòng bị 429
                          ([Stream(old, first=9), Stream(old, first=9), Stream(new)], ("mới", 1, 1))):
        r, st = await ask(*streams, silence=1.0)
        got = r.choices[0].message.content, st["backups"], st["timeouts"]
        assert got == want, (got, want)
    print("ok đọc theo stream")


async def broken_gateway():
    sleep = asyncio.sleep
    llm.asyncio = NS(**{**vars(asyncio), "sleep": lambda s: sleep(0.05)})
    keep, agent.TIME_LIMIT = agent.TIME_LIMIT, 13.0
    try:
        await play([err(openai.InternalServerError, 500)] * 2000)
        raise SystemExit("phải ném lỗi gateway")
    except openai.InternalServerError:
        print("ok gateway hỏng: lỗi nổi lên để track2 chạy lại")
        busy = lambda: llm.Pace(sleep=lambda s: sleep(min(s, 0.05)))
        _, ctx, _, _ = await play([reply(None, ("run_shell", {"command": "ls"}))] + [err(openai.RateLimitError, 429)] * 2000, pace=busy())
        assert ctx.metadata["steps"] == 1, "429 lúc cuối giờ sau khi đã làm việc: dừng êm, giữ phần đã làm"
        try:
            await play([err(openai.RateLimitError, 429)] * 2000, pace=busy())
            raise SystemExit("429 ngay từ đầu tới hết giờ thì vẫn phải nổi lỗi")
        except openai.RateLimitError:
            print("ok 429 cuối giờ")
        _, ctx, _, _ = await play([reply(None, ("run_shell", {"command": "ls"}))] + [err(openai.InternalServerError, 500)] * 2000)
        assert ctx.metadata["steps"] == 1, "5xx tới hết giờ sau khi đã làm việc: dừng êm, giữ phần đã làm"
        print("ok gateway hỏng giữa chừng: giữ phần đã làm")
    finally:
        agent.TIME_LIMIT = keep; llm.asyncio = asyncio


async def main():
    # Hạn mức tụt trong 40 giây mỗi 4 phút (người khác dùng chung key, hoặc gateway bận) rồi trở lại 9.
    rate, bad = await busy_gateway(lambda t: 3 if t % 240 < 40 else 9, 120)
    print(f"   gateway lúc rảnh lúc bận: nhận {rate:.1f}/phút, {bad} lần 429 trong 2 giờ")
    assert rate > 6, "nghẽn ngắn không được làm chậm cả các phút sau"
    rate, bad = await busy_gateway(lambda t: 9, 120, counts_rejected=True)
    print(f"   429 tính vào hạn mức: nhận {rate:.1f}/phút, {bad} lần 429 trong 2 giờ")
    assert rate > 5.5, "bị từ chối liên tiếp thì phải nghỉ dài dần, không tự khóa mình"
    clock = Clock(); pace = llm.Pace(clock=clock, sleep=clock.sleep)
    stamps = [await pace.slot(999) for _ in range(9)]
    for x in stamps[-3:]: pace.rejected(x)
    assert pace.limit == 8, ("một đợt nghẽn chỉ hạ nhịp một lần", pace.limit)
    for rpm, counts, fixed in ((9, False, True), (9, False, False), (9, True, False), (30, False, True), (120, False, False)):
        runs = [await simulate(rpm, 20, 4, counts, fixed) for _ in range(8)]       # điều nhịp có yếu tố ngẫu nhiên: lấy trung bình 8 lượt
        ok, bad, per = sum(r[0] for r in runs) / 8, sum(r[1] for r in runs) / 8, [sum(x) // 8 for x in zip(*(r[2] for r in runs))]
        print(f"   điều nhịp: hạn mức {rpm}/phút ({'khung cố định' if fixed else 'cửa sổ trượt'}), 429 {'có' if counts else 'không'} tính vào hạn mức -> nhận {ok / 20:.1f}/phút, bị từ chối {bad / (ok + bad):.0%}, chia theo task {per}")
        assert ok / 20 > rpm * 0.7 and bad / (ok + bad) < 0.15 and max(per) < 1.5 * min(per)
    print("ok điều nhịp")
    fin = ("finish", {"summary": "xong"})
    env, ctx, seen, t = await play([reply("đọc", ("run_shell", {"command": "ls"})), reply(None, fin), reply(None, fin)])
    assert len(seen) == 3 and "chấm khó tính" in seen[2]["messages"][-1]["content"], "finish lần đầu phải qua bước tự kiểm tra"
    assert {"latency_s", "pace_wait_s", "timeouts"} <= set(t["steps"][2]["extra"])
    assert t["steps"][2]["extra"]["response_id"] == "chatcmpl-1" and ctx.n_input_tokens == 300
    assert seen[0]["model"] == "x/v-pro" and seen[0]["reasoning_effort"] == "medium"
    for s in seen: paired(s["messages"])
    print("ok vòng lặp và trajectory")

    _, _, seen, _ = await play([reply(None, ("run_shell", '{"command": "ls')), reply("nói suông"), reply(None, ("run_shell", {"command": "boom"})),
                                reply(None, ("la_lung", {})), reply(None, ("run_shell", {})), reply(None, fin), reply(None, fin)])
    assert seen[2]["tool_choice"] == "required" and "timed out" in seen[3]["messages"][-1]["content"]
    for s in seen: paired(s["messages"])
    print("ok tham số hỏng, công cụ lỗi, không gọi công cụ")

    sleep = asyncio.sleep
    llm.asyncio = NS(**{**vars(asyncio), "sleep": lambda s: sleep(0)})
    e = err(openai.InternalServerError, 500)
    _, _, seen, _ = await play([e, e, reply(None, fin), reply(None, fin)])
    assert [s["model"] for s in seen] == ["x/v-pro", "x/v-pro", "x/v-swift", "x/v-pro"], ("5xx hai lần thì đổi model", [s["model"] for s in seen])
    man = "Duyệt đơn, màn hình ảo (`DISPLAY=:99`)"
    _, _, seen, _ = await play([e] * 3 + [reply(None, fin)] * 2, man)
    assert {s["model"] for s in seen} == {"x/v-pro"}, ("task GUI: lỗi ba lần vẫn gọi lại V Pro", [s["model"] for s in seen])
    _, _, seen, _ = await play([e] * 4 + [reply(None, fin)] * 2, man)
    assert [s["model"] for s in seen] == ["x/v-pro"] * 4 + ["x/v-swift", "x/v-pro"], ("task GUI: V Pro hỏng hẳn thì vẫn có dự phòng", [s["model"] for s in seen])
    # câu trả lời bị cắt vì quá dài: hai lần là đổi model, cả ở task GUI (hạn 0,3 giây thì mọi lần hết giờ đều tính là quá dài)
    limits, llm.CALL_TIMEOUTS = llm.CALL_TIMEOUTS, (0.3,) * 3
    try: _, _, seen, _ = await play([openai.APITimeoutError(request=REQ)] * 2 + [reply(None, fin)] * 2, man)
    finally: llm.CALL_TIMEOUTS = limits
    assert [s["model"] for s in seen[:3]] == ["x/v-pro"] * 2 + ["x/v-swift"], [s["model"] for s in seen]
    clock = Clock(); e = err(openai.RateLimitError, 429)
    _, _, seen, _ = await play([e, e, reply(None, fin), reply(None, fin)], pace=llm.Pace(clock=clock, sleep=clock.sleep))
    assert {s["model"] for s in seen} == {"x/v-pro"} and clock.t > 4, "429 thì chờ, không đổi model"
    _, _, seen, _ = await play([reply(None, ("run_shell", {"command": "a"}), ("run_shell", {"command": "b"})),
                                err(openai.BadRequestError, 400, "maximum context length"), reply(None, fin), reply(None, fin)])
    for s in seen: paired(s["messages"])
    # tọa độ: hội thoại lưu pixel, model dùng thang 0 đến 1000 thấy bản đã đổi, câu trả lời đổi ngược về pixel
    size, px = (1280, 720), {"note": "n", "actions": [{"type": "click", "x": 640, "y": 180}, {"type": "drag", "x": 64, "y": 72, "to_x": 1280, "to_y": 720},
                                                     {"type": "shot", "zoom": [0, 0, 640, 360]}, {"type": "type", "text": "x"}], "zoom": [128, 72, 256, 144]}
    norm = coords.convert("gui", px, size, False, agent.as_list)
    assert norm["actions"][0] == {"type": "click", "x": 500, "y": 250} and norm["zoom"] == [100, 100, 200, 200], norm
    assert coords.convert("gui", norm, size, True, agent.as_list) == px and px["actions"][0]["x"] == 640, "đổi đi đổi lại phải như cũ, không sửa bản gốc"
    assert coords.convert("gui", {"actions": '[{"type":"click","x":500,"y":250}]'}, size, True, agent.as_list)["actions"] == [{"type": "click", "x": 640, "y": 180}]
    assert coords.convert("gui", {"actions": [{"type": "click", "x": [500, 250]}]}, size, True, agent.as_list)["actions"][0]["x"] == [640, 180]
    for same in ({"actions": [{"type": "click", "x": 1100, "y": 200}]}, {"actions": "hỏng"}, {"actions": [{"type": "click", "x": "a", "y": 1}]}, {}):
        assert coords.convert("gui", same, size, True, agent.as_list) == same, same       # vượt 1000 là pixel; tham số hỏng để công cụ tự báo lỗi
    assert coords.convert("gui", px, None, True, agent.as_list) is px and coords.convert("run_shell", {"x": 5}, size, True, agent.as_list) == {"x": 5}
    call = {"role": "assistant", "content": "", "tool_calls": [{"id": "1", "type": "function", "function": {"name": "gui", "arguments": json.dumps(px)}}]}
    msgs = [{"role": "system", "content": prompts.SYSTEM + prompts.GUI}, {"role": "user", "content": "đề ghi pixel"}, call]
    shown, kit = coords.render(msgs, [*agent.BASE_TOOLS, agent.GUI_TOOL], size, {}, agent.as_list)
    assert json.loads(shown[2]["tool_calls"][0]["function"]["arguments"]) == norm and json.loads(call["tool_calls"][0]["function"]["arguments"]) == px
    assert "pixel" not in json.dumps(kit, ensure_ascii=False).lower() and "pixel" not in shown[0]["content"].lower() and shown[1] is msgs[1]
    print("ok đổi tọa độ theo model")
    # hạn mức riêng của một model đã hết: đổi model sau khi bị từ chối kéo dài, hết hạn nghỉ thì thử lại đúng một lần
    clock, asked, back = Clock(), [], [False]
    async def create(**kw):
        asked.append((kw["model"], clock.t))
        if kw["model"] == "x/v-pro" and not back[0]: raise err(openai.RateLimitError, 429)
        return Stream(reply("ok"))
    m = llm.LLM("http://x", "k", {n: "x/" + n for n in ("v-pro", "v-swift", "v-flash")}, lambda s: None,
                client=NS(chat=NS(completions=NS(create=create))), pace=llm.Pace(clock=clock, sleep=clock.sleep))
    turn = lambda: m.call(["v-pro", "v-swift", "v-flash"], [], [], time.monotonic() + 1e6)
    first = (await turn())[0]
    assert first == "v-swift" and llm.DENIED_FOR <= clock.t < 120, (first, clock.t)
    n = len(asked)
    assert (await turn())[0] == "v-swift" and len(asked) == n + 1, "đang nghỉ thì không hỏi lại model bị từ chối"
    clock.t += llm.REST; n = len(asked)
    assert (await turn())[0] == "v-swift" and [x for x, _ in asked[n:]] == ["x/v-pro", "x/v-swift"], asked[n:]
    clock.t += llm.REST; back[0] = True
    assert (await turn())[0] == "v-pro" and not m.denied, "hết bị từ chối thì về model chính"
    print("ok 5xx đổi model, 429 giữ model, 429 kéo dài thì đổi, vượt ngữ cảnh")

    llm.asyncio = asyncio

    # nửa giờ hoặc sắp hết giờ mà /app/output còn trống thì nhắc ghi; đã ghi, hoặc đề không cần file, thì không nhắc
    class Output(Env):
        def __init__(self, out): super().__init__(); self.out = out
        async def exec(self, command, **kw):
            self.cmds.append(command)
            if isinstance(self.out, Exception): raise self.out
            return ExecResult(stdout=self.out, stderr="", return_code=0)
    de, keep = "Ghi vào `/app/output/answer.json`", agent.TIME_LIMIT
    async def reminders(limit, instruction, out):
        agent.TIME_LIMIT = limit
        try: _, _, seen, _ = await play([reply(None, ("run_shell", {"command": "ls"})), reply(None, fin), reply(None, fin)], instruction, env=Output(out))
        finally: agent.TIME_LIMIT = keep
        for s in seen: paired(s["messages"])
        return [m["content"] for m in seen[-1]["messages"][2:] if m["role"] == "user"]
    assert ["CHƯA có file" in m for m in await reminders(200.0, de, "")] == [True], "nhắc đúng một lần"
    for out in ("/app/output/answer.json", RuntimeError("Command timed out")):
        assert await reminders(200.0, de, out) == [], out
    assert await reminders(200.0, "Duyệt đơn trên phần mềm", "") == [] and await reminders(500.0, de, "") == []
    gap = await reminders(100.0, de, ""); assert len(gap) == 1 and "CHƯA có file" in gap[0] and "Còn khoảng" in gap[0], gap
    du = await reminders(100.0, de, "/app/output/a"); assert len(du) == 1 and "CHƯA có file" not in du[0], du
    for m in (gap[0], du[0]): assert -1 < m.index("bấm nút") < m.index("hi kết quả đầy đủ nhất") < m.index("gọi finish"), ("sắp hết giờ: thao tác trước, ghi file sau, finish cuối", m)
    print("ok nhắc ghi bản nháp")

    # báo xong khi đề có web hay màn hình mà chưa ghi gì: hỏi lại đúng một lần nếu còn kịp; đã ghi, hoặc đề không có web, thì cho kết thúc
    async def finishes(limit, instruction, command="ls", n=4):
        agent.TIME_LIMIT = limit
        try: _, _, seen, traj = await play([reply(None, ("run_shell", {"command": command}))] + [reply(None, fin)] * n, instruction)
        finally: agent.TIME_LIMIT = keep
        for s in seen: paired(s["messages"])
        return [r["content"] for s in traj["steps"] for r in (s.get("observation") or {}).get("results", [])][1:]
    shop, gui = "Đóng phiếu tại `http://shop.local:8080`", "Duyệt đơn, màn hình ảo (`DISPLAY=:99`)"
    for limit, de, command, want in ((90.0, shop, "curl -s http://shop.local:8080/x", ["CHƯA kết thúc", "OK"]), (90.0, shop, "curl -s http://shop.local:8080/x -d a=1", ["OK"]),
                                     (90.0, shop, "python3 - <<'E'\nrequests.post(u, data=d)\nE", ["OK"]), (30.0, shop, "ls", ["OK"]), (90.0, "Tính tổng", "ls", ["OK"]),
                                     (90.0, gui, "ls", ["CHƯA kết thúc", "OK"]), (30.0, gui, "ls", ["OK"]), (500.0, gui, "ls", ["Chưa kết thúc", "OK"]),
                                     (500.0, shop, "ls", ["Chưa kết thúc", "CHƯA kết thúc", "OK"]), (500.0, shop, "curl -X POST http://shop.local:8080/x", ["Chưa kết thúc", "OK"])):
        got = await finishes(limit, de, command)
        assert len(got) == len(want) and all(w in g for w, g in zip(want, got)), (limit, de, command, [g[:60] for g in got])
    print("ok hỏi lại khi báo xong mà chưa thao tác")

    img = {"type": "image_url", "image_url": {"url": "data:x"}}
    ms = [{"role": "system", "content": "s"}, {"role": "user", "content": "đề"}]
    for i in range(30):
        ms += [{"role": "assistant", "content": "", "tool_calls": [{"id": f"c{i}", "function": {"name": "r", "arguments": json.dumps({"command": "x" * 3000})}}]},
               {"role": "tool", "tool_call_id": f"c{i}", "content": [{"type": "text", "text": "y" * 2000}, img] if i % 2 else "z" * 9000}]
    history.compact(ms, 90000, 40000); paired(ms)
    assert sum(map(history.has_image, ms)) <= 2 and len(json.dumps(ms)) < 80000
    for m in ms:
        for c in m.get("tool_calls") or []: json.loads(c["function"]["arguments"])
    history.emergency(ms); paired(ms); assert len(ms) <= 14 and ms[1]["content"] == "đề" and ms[3]["role"] == "assistant"
    # thiếu hạn mức thì lược từ ngưỡng thấp hơn và nhẹ tay hơn; dưới ngưỡng, hoặc đủ hạn mức, thì để nguyên
    def long():
        ms = [{"role": "system", "content": "s"}, {"role": "user", "content": "đề"}]
        for i in range(12):
            ms += [{"role": "assistant", "content": "", "tool_calls": [{"id": f"c{i}", "function": {"name": "r", "arguments": "{}"}}]}, {"role": "tool", "tool_call_id": f"c{i}", "content": f"K{i} " + "z" * 5000}]
        return ms
    for used, tight, first in ((30000, None, 5003), (20000, 24000, 5003), (30000, 24000, 1000), (45000, 24000, 300)):
        ms = long(); history.compact(ms, used, 40000, tight=tight); paired(ms)
        assert first <= len(ms[3]["content"]) < first + 200 and len(ms[-1]["content"]) > 5000, (used, tight, len(ms[3]["content"]))
    print("ok lược hội thoại")
    # công cụ gui: mảng gửi dạng chuỗi, nhiều ảnh trong một kết quả, ghi chú còn lại sau khi ảnh bị xóa
    assert agent.as_list('[{"type": "shot"}], "zoom": 1}') == [{"type": "shot"}] and agent.as_list([]) is None and agent.as_list("[1,2]") == [1, 2]
    assert agent.as_list('[{"type": "click", "x": 411, y: 278}, {type: "type", "text": "a, ma: 5"}]') == [{"type": "click", "x": 411, "y": 278}, {"type": "type", "text": "a, ma: 5"}]
    for bad in ("abc", 5):
        try: agent.as_list(bad); raise SystemExit("phải báo lỗi")
        except ValueError: pass
    class GuiEnv(Env):
        async def exec(self, command, **kw):
            self.cmds.append(command)
            im = {"mime": "image/png", "data": "QUJD", "label": "Hiện tại"}
            return ExecResult(stdout="@@H@@" + json.dumps({"done": 1, "images": [im, im]}), stderr="", return_code=0)
    xa = {"url": "http://gui.local:8000", "token_file": "/app/.gui_token"}
    for de, want in (("gửi `POST http://gui.local:8000/v1/action`, token ở `/app/.gui_token`", xa),
                     ("mở hộp thư trên Chromium ở màn hình desktop ảo (`http://gui.local:8000`, token nằm ở `/app/.gui_token`)", xa),
                     ("Màn hình ảo đã chạy sẵn (`DISPLAY=:99`, 1280x800)", {"display": ":99"}),
                     ("trang quản lý `http://shop.local:8080`, phiên ở `/app/.session`", None),
                     ("màn hình đơn hàng tại `http://shop.local:8080/admin`", None)):
        assert agent.detect_gui(de) == want, de
    a = agent.VnptAgent(logs_dir=Path(tempfile.mkdtemp()), model_name="openai/x"); a.gui, a.instruction, a.deadline = {"display": ":99"}, "", time.monotonic() + 99
    out = await a.dispatch(GuiEnv(), "gui", {"note": "n", "actions": '[{"type":"shot"}]'})
    assert sum(p["type"] == "image_url" for p in out) == 2 and "1/1" in out[0]["text"]
    ms = [{"role": "system", "content": "s"}, {"role": "user", "content": "đề"}]
    for i in range(12):
        ms += [{"role": "assistant", "content": "", "tool_calls": [{"id": f"g{i}", "function": {"name": "gui", "arguments": json.dumps({"note": f"PC-{i} 5 triệu"})}}]},
               {"role": "tool", "tool_call_id": f"g{i}", "content": [dict(p) for p in out]}]
    history.compact(ms, 20000, 40000); paired(ms)
    kept = [sum(p.get("type") == "image_url" for p in m["content"]) for m in ms if history.has_image(m)]
    assert sum(kept) == 12 and all(f"PC-{i} " in json.dumps(ms, ensure_ascii=False) for i in range(12)), kept
    # bài GUI chỉ giữ vài ảnh màn hình mới nhất, bỏ theo đợt; ghi chú của các bước cũ vẫn còn đủ
    ms = [{"role": "system", "content": "s"}, {"role": "user", "content": "đề"}]; held = []
    for i in range(12):
        ms += [{"role": "assistant", "content": "", "tool_calls": [{"id": f"g{i}", "function": {"name": "gui", "arguments": json.dumps({"note": f"PC-{i} 5 triệu"})}}]},
               {"role": "tool", "tool_call_id": f"g{i}", "content": [dict(out[1]), dict(out[2])]}]
        history.compact(ms, 9000, 40000, agent.GUI_IMAGES); paired(ms); held.append(history.count_images(ms))
    assert held == [1, 2, 3, 4, 5, 3, 4, 5, 3, 4, 5, 3] and history.has_image(ms[-1]), held
    assert all(f"PC-{i} " in json.dumps(ms, ensure_ascii=False) for i in range(12))
    print("ok công cụ gui")
    # mã ghi chú lần đầu được đối chiếu với bản đọc độc lập của ảnh trước đó: chỉ báo khi ảnh có mã gần giống mà model chưa ghi, mỗi mã một lần
    look = lambda note: reply(None, ("gui", {"note": note, "actions": [{"type": "shot"}]}))
    async def warned(*notes, copy="DH-44190\nDH-41912\nKH-4139"):
        _, _, seen, traj = await play([look(n) for n in notes] + [reply(None, fin)] * 3, "Màn hình ảo (`DISPLAY=:99`), đơn DH-40000", env=GuiEnv(), copy=copy)
        for s in seen: paired(s["messages"])
        return ["đọc nhầm" in r["content"] for s in traj["steps"][2:2 + len(notes)] for r in s["observation"]["results"]]
    assert await warned("mở danh sách", "có DH-41912, DH-41910 của KH-4139", "từ chối DH-41910") == [False, True, False]
    assert await warned("mở danh sách", "có DH-41912, DH-44190 của KH-4139") == [False, False]
    assert await warned("DH-41910", "đơn DH-40000, HD-99871, thư M-12") == [False, False]        # chưa có ảnh; mã trong đề; mã không giống mã nào trên ảnh
    assert await warned("mở", "có DH-41910", copy=err(openai.RateLimitError, 429)) == [False, False]
    mail = "M-601 ctv@binhthanh.vn\nM-602 ketoan@saoviet.vn"       # địa chỉ thư đọc rụng chữ thì khác độ dài vẫn báo
    assert await warned("mở", "M-601 từ ctv@binhanh.vn", "gửi ctv@binhanh.vn", copy=mail) == [False, True, False]
    assert await warned("mở", "M-601 từ ctv@binhthanh.vn, M-602 từ ketoan@saoviet.vn.", copy=mail) == [False, False]
    print("ok đối chiếu mã trên màn hình")

    # ảnh bị lược thì điều đã đọc vẫn còn: suy luận ngay sau khi xem ảnh được giữ làm ghi chú nếu model không tự ghi
    class ViewEnv(Env):
        async def exec(self, command, **kw):
            if "@@H@@" in command or agent.HELPER in command and "test -s" in command:
                return ExecResult(stdout="@@H@@" + json.dumps({"done": 0, "images": [{"mime": "image/png", "data": "QUJD", "label": "a"}]}), stderr="", return_code=0)
            return ExecResult(stdout="ket qua", stderr="", return_code=0)
    xem = ("view_image", {"path": "/a.png"})
    _, _, seen, _ = await play([reply(None, xem, think="chưa xem gì"), reply(None, *[xem] * 13, think="ngưỡng là 37 triệu"), reply("Tôi ghi: hạn mức áp dụng là 52 triệu đồng cho nhóm B", xem, think="suy luận thừa"),
                                reply(None, ("run_shell", {"command": "ls"}), think="x" * 9000 + "CUỐI"), reply(None, fin, think="sau lệnh shell"), reply(None, fin)], env=ViewEnv())
    ms = seen[-1]["messages"]; nói = [m["content"] for m in ms if m["role"] == "assistant"]; paired(ms)
    assert history.ELIDED in json.dumps(ms, ensure_ascii=False), "ảnh đầu phải bị lược"
    assert nói[0] == "" and "ngưỡng là 37 triệu" in nói[1] and nói[2].startswith("Tôi ghi") and "suy luận thừa" not in nói[2], nói
    assert len(nói[3]) < 2700 and nói[3].endswith("CUỐI") and nói[4] == "", "ghi chú dài được cắt, giữ phần kết luận; lượt không xem ảnh và nghĩ ngắn thì không thêm"
    print("ok giữ ghi chú đọc ảnh")

    # tính xong trong phần suy luận mà không viết ra thì lượt sau phải tính lại từ đầu: giữ đoạn kết luận, kể cả khi không xem ảnh
    tính = "đọc từng dòng " * 300 + "Còn lại: MA-1 13 + 12 = 25"
    _, _, seen, _ = await play([reply(None, ("run_shell", {"command": "ls"}), think=tính), reply("Đã ghi rõ: MA-1 còn 25, tổng 66 triệu, tạo đơn ngay", ("run_shell", {"command": "ls"}), think=tính),
                                reply(None, ("run_shell", {"command": "ls"}), think="nghĩ ngắn"), reply(None, fin), reply(None, fin)])
    nói = [m["content"] for m in seen[-1]["messages"] if m["role"] == "assistant"]
    assert nói[0].endswith("13 + 12 = 25") and nói[0].startswith("[Đã tính") and len(nói[0]) < 2700, nói[0][:200]
    assert nói[1] == "Đã ghi rõ: MA-1 còn 25, tổng 66 triệu, tạo đơn ngay" and nói[2] == "", nói
    dài = history.keep_reading([], "", "MA-1: 14 - 1 + 12 = 25\n" + "Sắp hết giờ, phải làm nhanh, chọn cách nào đây.\n" * 60)
    assert dài.endswith("MA-1: 14 - 1 + 12 = 25"), dài
    print("ok giữ kết quả đã tính")

    # chép ảnh độc lập: bản chép đi kèm ảnh, không lộ điều model chính đã đọc, tính vào token; hỏng, hết chữ hoặc bị tắt thì như không có
    def last_view(seen): return next(m["content"] for m in reversed(seen[-1]["messages"]) if m["role"] == "tool" and isinstance(m["content"], list))
    view = lambda: [reply(None, xem, xem), reply(None, fin), reply(None, fin)]
    _, ctx, seen, traj = await play(view(), env=ViewEnv(), copy="Họ tên: Trần Văn A, số 0451"); got = last_view(seen); paired(seen[-1]["messages"])
    assert "Trần Văn A, số ####" in got[-1]["text"] and "đối chiếu" in got[-1]["text"] and sum(p["type"] == "image_url" for p in got) == 1, got
    assert ctx.n_input_tokens == 3 * 100 + 2 * 800 and ctx.n_output_tokens == 3 * 5 + 2 * 60, (ctx.n_input_tokens, ctx.n_output_tokens)
    assert "Trần Văn A" in json.dumps(traj["steps"][2]["observation"], ensure_ascii=False) and traj["steps"][2]["extra"]["copy_tokens"] == [1600, 120]
    for bad in ("KHÔNG CÓ CHỮ", err(openai.RateLimitError, 429), RuntimeError("x")):
        _, _, seen, _ = await play(view(), env=ViewEnv(), copy=bad); assert [p["type"] for p in last_view(seen)] == ["text", "image_url"], bad
    agent.OFF = {"copy"}; _, _, seen, _ = await play(view(), env=ViewEnv(), copy="Trần Văn A"); agent.OFF = set()
    assert "Trần Văn A" not in json.dumps(seen[-1]["messages"], ensure_ascii=False)
    print("ok chép ảnh độc lập để đối chiếu")

    # model tự khai còn việc chưa xong thì nhắc làm nốt đúng một lần; khai trống thì thôi
    left = lambda x: ("finish", {"pending": x, "summary": "s"})
    for x, n in ((["Chưa gửi thư cho kế toán"], 1), ([], 0), (["không có"], 0), ("hỏng", 0), ('["Đơn B chưa duyệt"]', 1), (["Không có quyền duyệt đơn B nên chưa duyệt"], 1)):
        _, _, seen, traj = await play([reply(None, left(x))] * 4); out = [r["content"] for s in traj["steps"][2:] for r in s["observation"]["results"]]
        assert ["khai còn việc" in o for o in out] == [False] + [True] * n + [False] and out[-1] == "OK", (x, out)
    print("ok khai việc còn thiếu")

    # Chạy thật mã trong container, thay lệnh hệ thống bằng lệnh giả ghi lại tham số
    box = Path(tempfile.mkdtemp()); (box / "h.py").write_text(gui_helper.CODE); logf = box / "log"
    for name, body in (("identify", "echo 1280 800"), ("import", 'for a; do f=$a; done; echo x > "$f"'), ("convert", 'for a; do f=${a#png8:}; done; echo x > "$f"'),
                       ("xdotool", f'echo "$@" >> {logf}')):
        (box / name).write_text("#!/bin/sh\n" + body + "\n"); (box / name).chmod(0o755)
    def helper(actions):
        logf.write_text("")
        arg = base64.b64encode(json.dumps({"op": "gui", "gui": {"display": ":99"}, "actions": actions}).encode()).decode()
        o = subprocess.run([sys.executable, str(box / "h.py"), arg], capture_output=True, text=True, timeout=30, env={**os.environ, "PATH": f"{box}:{os.environ['PATH']}"})
        return json.loads(o.stdout.split("@@H@@")[1]), logf.read_text().splitlines()
    r, did = helper([{"type": "click", "x": 75, "y": 39}, {"type": "click", "x": [75, 39]}, {"type": "click", "x": [75], "y": 39}])
    assert r["done"] == 3 and len(set(did)) == 1 and did[0].startswith("mousemove 75 39 "), (r, did)
    r, did = helper([{"type": "click", "x": 5}, {"type": "key", "keys": ["tab"]}])
    assert r["done"] == 0 and "thiếu tọa độ" in r["error"] and not did, (r, did)
    for keys in (["ctrl", "w"], "ctrl+W", ["alt", "F4"]):
        r, did = helper([{"type": "key", "keys": keys}, {"type": "click", "x": 5, "y": 5}])
        assert r["done"] == 0 and "không đóng" in r["error"] and not did, (r, did)
    r, did = helper([{"type": "key", "keys": ["ctrl", "1"]}]); assert did == ["key --clearmodifiers ctrl+1"], did
    r, did = helper([{"type": "scroll", "dy": 3}, {"type": "scroll", "x": 10, "y": 20, "dy": -2}, {"type": "scroll", "x": [10, 20]}])
    assert r["done"] == 3 and did == ["mousemove 640 400 click --repeat 3 --delay 40 5", "mousemove 10 20 click --repeat 2 --delay 40 4", "mousemove 10 20 click --repeat 5 --delay 40 5"], (r, did)
    r, did = helper([{"type": "click", "x": 1300, "y": 5}])
    assert "ngoài màn hình" in r["error"] and not did
    r, did = helper([{"type": "type", "text": "5 đ", "replace": True}])
    assert did == ["key --clearmodifiers End", "key --clearmodifiers shift+Home", "key --clearmodifiers BackSpace", "type --delay 25 -- 5 đ"], did
    print("ok mã chạy trong container")

    de = "Làm trên `http://gui.local:8000`, `http://shop.local:8080/admin`"
    for cmd in ("find / -iname '*.pdf'", "ps aux | grep x", "curl http://erp.local:8080/a", "getent hosts erp.local", "cat /tmp/.vnpt_helper.py",
                "curl localhost:8080", "ls; find  /home"):
        assert agent.out_of_scope(cmd, de), cmd
    for cmd in ("find /app -type f", "find . -name x", "curl -s http://shop.local:8080/admin/orders", "curl http://gui.local:8000/v1/screenshot",
                "python3 -c 'steps = 1'", "find /tmp -name a", "pip install lxml", "echo 'chạy trong /srv/app' > /app/output/a"):
        assert not agent.out_of_scope(cmd, de), cmd
    # địa chỉ lạ chỉ là chữ trong nội dung file thì cho chạy; lệnh có công cụ hay thư viện kết nối mạng thì mới từ chối
    for cmd in ("sed -i 's#http://127.0.0.1:8090;#http://127.0.0.1:8100;#' portal.conf", "grep -rn 127.0.0.1 /app/config",
                "sed -i 's#mysql://127.0.0.1:3306#mysql+pymysql://127.0.0.1:3307#' app.conf", "sed -i 's/127.0.0.1/0.0.0.0/' /app/mysql/my.cnf",
                "cat > /app/output/c.yaml <<'EOF'\nimage: mysql:8\nhost: 127.0.0.1\nEOF",
                "cat > /app/output/a.conf <<'EOF'\nlisten 127.0.0.1:8443;\nserver_name kho.noi-bo.local;\n# limit requests per minute, websocket, redis\nEOF",
                "python3 - <<'EOF'\nimport os, json, shutil\nt = open('a.json').read().replace('\"listen\": \"127.0.0.1:8090\"', '\"listen\": \"127.0.0.1:8100\"')\nEOF"):
        assert not agent.out_of_scope(cmd, de), cmd
    for cmd in ("cd /tmp && wget -q http://erp.local:8000/a.pdf", "python3 -c 'import json, requests; requests.get(\"http://erp.local:8080/a\")'",
                "python3 - <<'EOF'\nfrom urllib.request import urlopen\nurlopen('http://localhost:8080')\nEOF", "timeout 3 nc -z 127.0.0.1 22",
                "python3 -c 'import socket; socket.create_connection((\"127.0.0.1\", 80))'", "exec 3<>/dev/tcp/127.0.0.1/80", "psql -h db.local -c 'select 1'",
                "cat > /tmp/x.py <<'EOF'\nimport httpx\nhttpx.get('http://erp.local')\nEOF", "node -e 'fetch(\"http://erp.local/a\")'",
                "git clone http://erp.local/kho.git", "git -C /tmp/a pull http://erp.local/kho", "pip install --index-url http://erp.local/simple x",
                "node -e 'require(\"http\").get(\"http://erp.local\")'", "python3 -c '__import__(\"requests\").get(\"http://erp.local\")'",
                "mysql -h 127.0.0.1 -e 'select 1'", "python3 -c 'import subprocess; subprocess.run([\"psql\", \"-h\", \"db.local\"])'"):
        assert agent.out_of_scope(cmd, de), cmd
    xa = {"url": "http://gui.local:8000", "token_file": "/app/.gui_token"}
    for cmd in ("curl -s http://gui.local:8000/api/thu", "T=$(cat /app/.gui_token); echo $T", "python3 -c 'urlopen(\"http://gui.local:8000/v1/screenshot\")'"):
        assert "gui" in agent.out_of_scope(cmd, de, xa), cmd
    for cmd in ("ls -la /app", "cat > /app/output/answer.json <<'EOF'\n{}\nEOF", "pdftotext /app/files/a.pdf -"):
        assert not agent.out_of_scope(cmd, de, xa), cmd
    env, _, seen, _ = await play([reply(None, ("run_shell", {"command": "ps aux"})), reply(None, fin), reply(None, fin)])
    assert not any("ps aux" in c for c in env.cmds) and "từ chối" in seen[1]["messages"][-1]["content"]
    web = "Trả lời thư tại http://shop.local:8080"
    for cmd in ('curl -s -X POST http://shop.local:8080/mail/send --data "to=a@b.vn&subject=Re: test&body=x&in_reply_to=M-1"', "curl http://shop.local:8080/m -d 'to=a&noi_dung=test'",
                "python3 -c \"import requests; requests.post('http://shop.local:8080/m', data={'body': 'xxx'})\""):
        assert "chữ thử" in agent.out_of_scope(cmd, web), cmd
    for cmd in ("curl http://shop.local:8080/m -d 'to=a&body=Kính gửi anh'", "python3 -c \"import requests; body = x; requests.post('http://shop.local:8080/m', data={'body': body})\"",
                "curl http://shop.local:8080/m -d 'body=OK'", "grep 'body=x' /tmp/a.html"):
        assert not agent.out_of_scope(cmd, web), cmd
    print("ok chặn lệnh ngoài phạm vi")
    # tệp mới ngoài thư mục kết quả: báo đúng một lần, giữ mã thoát; tệp có sẵn, tệp trong output và trong /tmp thì không báo
    app = Path(tempfile.mkdtemp()); (app / "files/con").mkdir(parents=True); (app / "output").mkdir(); snap = app.parent / (app.name + ".ds")
    (app / "files/có sẵn.pdf").write_text("a")
    sh = lambda c: subprocess.run(["bash", "-c", c], capture_output=True, text=True)
    assert agent.split_new(sh(agent.watched("echo a", str(app), str(snap))).stdout) == ("a\n", []), "chưa có danh sách ban đầu thì không báo"
    assert sh(agent.snapshot(str(app), str(snap))).returncode == 0
    r = sh(agent.watched(f"cd {app}; echo b >> 'files/có sẵn.pdf'; echo x > output/a.json; echo x > 'files/con/tạm 1.txt'; echo ra; exit 3", str(app), str(snap)))
    assert r.returncode == 3 and agent.split_new(r.stdout) == ("ra\n", [f"{app}/files/con/tạm 1.txt"]), r
    class Stray(Env):
        async def exec(self, command, **kw):
            self.cmds.append(command)
            return ExecResult(stdout="ket qua\n" + (f"{agent.NEW}/app/files/out.txt\n" if agent.NEW in command else ""), stderr="", return_code=0)
    ls = ("run_shell", {"command": "ls"})
    _, _, seen, _ = await play([reply(None, ls), reply(None, ls), reply(None, fin), reply(None, fin)], env=Stray())
    tools = [m["content"] for m in seen[-1]["messages"] if m["role"] == "tool"]
    assert ["/app/files/out.txt" in x for x in tools] == [True, False, True] and agent.NEW not in "".join(tools), tools
    _, _, seen, _ = await play([reply(None, ls), reply(None, fin), reply(None, fin)])
    assert "ngoài /app/output" not in json.dumps(seen[-1]["messages"][2:], ensure_ascii=False)
    print("ok báo tệp thừa")

    # script hỏng mà file kết quả cũ còn đó: nêu tên file cũ; file vừa ghi trong lệnh đó, hoặc lệnh chạy xong, thì không
    mark = snap.parent / (app.name + ".moc"); (app / "output/cũ.csv").write_text("a"); time.sleep(0.02)
    old = lambda c: agent.split_new(sh(agent.watched(c, str(app), str(snap), str(mark))).stdout, agent.OLD)[1]
    assert old(f"echo x > {app}/output/a.json; exit 1") == [f"{app}/output/cũ.csv"] and old("true") == []
    (app / "output/cũ.csv").unlink()
    class Broken(Env):
        async def exec(self, command, **kw):
            self.cmds.append(command); bad = "hong.py" in command; ask = agent.MARK + ".1" in command and "watched" not in command and "timeout -k" not in command
            return ExecResult(stdout=("Traceback (most recent call last)\n" if bad else "ra\n") + (f"{agent.OLD}/app/output/a.csv\n" if bad or ask else ""), stderr="", return_code=int(bad))
    for cmd, want in (("python3 /tmp/hong.py", [True, True, False]), ("ls", [False, False, False])):
        _, _, seen, traj = await play([reply(None, ("run_shell", {"command": cmd})), reply(None, fin), reply(None, fin)], env=Broken())
        out = [r["content"] for s in traj["steps"][2:] for r in s["observation"]["results"]]
        assert ["/app/output/a.csv" in o for o in out] == want and agent.OLD not in "".join(out), (cmd, out)
    print("ok báo file kết quả cũ khi script hỏng")

    # bảng chỉ in ra xem: nhắc một lần lúc in, một lần khi ghi kết quả; đã có script đọc theo từng ô, hoặc bảng là file kết quả, thì không
    show, calc = "cat /app/files/ty_gia.csv", "python3 -c \"import csv; print(list(csv.DictReader(open('ty_gia.csv'))))\""
    save, post = "echo 1 > /app/output/a.json", "curl -s http://x/y -d a=1"
    for cmds, want in (([show, show, save, save], "B-G-"), ([show, post, save], "BG-"), ([show, calc, save], "B--"), ([calc, show, save], "---"), (["ls /app", save], "--"),
                       (["cat /app/output/ket_qua.csv", save], "--"), ([show + "; " + save, save], "G-")):
        _, _, seen, traj = await play([reply(None, ("run_shell", {"command": c})) for c in cmds] + [reply(None, fin)] * 3, "Ghi `/app/output/ket_qua.csv` và `/app/output/a.json`")
        out = [r["content"] for s in traj["steps"][2:] for r in s["observation"]["results"]][:len(cmds)]
        got = "".join("G" if "Vừa ghi kết quả mà chưa script" in o else "B" if "không gõ lại từ trí nhớ" in o else "-" for o in out)
        assert got == want, (cmds, got, want)
    print("ok nhắc tính bảng bằng script")

    # file JSON kết quả có giá trị rỗng: báo ngay sau lệnh, mỗi file một lần, nhắc lại lúc tự kiểm; đề cho phép để trống thì không báo
    for f in (app / "output").iterdir(): f.unlink()
    empty = lambda text: ((app / "output/kết quả.json").write_text(text), agent.split_new(sh(agent.watched("echo ra; exit 3", str(app), str(snap))).stdout, agent.BLANK))[1][1]
    for text in ('{"a": [{"ma": null}]}', '{"a":null}', '{\n  "ma": "",\n  "b": 1\n}', '{"x": NaN}', '[1, null, 2]'):
        assert empty(text) == [f"{app}/output/kết quả.json"], text
    for text in ('{"a": 0, "b": [], "c": false}', '{"a": "null là chữ"}', '{"a": "khác \\"\\" rỗng"}'):
        assert empty(text) == [], text
    assert sh(agent.watched("echo ra; exit 3", str(app), str(snap))).returncode == 3
    class Blank(Env):
        async def exec(self, command, **kw):
            self.cmds.append(command)
            return ExecResult(stdout="ket qua\n" + (f"{agent.BLANK}/app/output/a.json\n" if agent.BLANK in command else ""), stderr="", return_code=0)
    async def blanks(de):
        _, _, seen, _ = await play([reply(None, ls), reply(None, ls), reply(None, fin), reply(None, fin)], de, env=Blank())
        return ["giá trị rỗng" in m["content"] for m in seen[-1]["messages"] if m["role"] == "tool"]
    assert await blanks("Ghi /app/output/a.json") == [True, False, True]
    assert await blanks("Không có thì ghi null") == await blanks("Không rõ thì để trống") == [False] * 3
    print("ok báo giá trị rỗng")

    # cài gói từ bản mang theo; chỉ thử mạng khi cách đó hỏng; không đưa gói vào được cũng không làm hỏng lượt
    assert {n.name.split("-")[0] for n in agent.WHEELS.glob("*.whl")} >= {"openpyxl", "et_xmlfile", "pillow", "requests", "beautifulsoup4", "soupsieve"}
    class Box(Env):
        def __init__(self, rc=0, broken=False): super().__init__(); self.rc, self.broken, self.up = rc, broken, []
        async def upload_dir(self, src, dst):
            if self.broken: raise RuntimeError("hỏng")
            self.up.append((src, dst))
        async def exec(self, command, **kw):
            self.cmds.append(command); return ExecResult(stdout="", stderr="", return_code=self.rc if "pip install" in command else 0)
    a = agent.VnptAgent(logs_dir=Path(tempfile.mkdtemp()), model_name="openai/x")
    for box, installs in ((Box(), 1), (Box(rc=1), 2), (Box(rc=1, broken=True), 2)):
        await a.setup(box)
        got = [c for c in box.cmds if "pip install" in c]
        assert len(got) == installs and "--no-index" in got[0] and "--no-index" not in "".join(got[1:]), got
        assert box.broken or box.up == [(agent.WHEELS, agent.WHEELS_IN)]
    print("ok cài gói không cần mạng")

    # requests làm rơi cookie đặt trong header khi chuyển trang: 401 in ra không có nghĩa là chưa ghi
    post = "python3 -c \"import requests; r=requests.post(u, headers={'Cookie': c}, data=d); print(r.status_code)\""
    assert "xem lại" in agent.doubtful_write(post, "401 <h1>Chưa đăng nhập</h1>")
    assert "xem lại" in agent.doubtful_write("s = requests.Session()\ns.post(u)", "gửi M-1: 401")
    for cmd, out in ((post, "303"), (post, "tổng 14010 đ"), ("python3 -c 'requests.get(u)'", "401"), ("curl -X POST u", "HTTP/1.0 401"), ("ls", "401")):
        assert not agent.doubtful_write(cmd, out), (cmd, out)
    print("ok nhắc 401 sau khi ghi")

    # finish: file kết quả sai so với đề thì bị trả lại, nhiều nhất hai lần; đúng rồi thì xong ngay
    class Files(Env):
        def __init__(self, *texts): super().__init__(); self.texts = list(texts)
        async def exec(self, command, **kw):
            self.cmds.append(command)
            if "base64 -w0" not in command: return ExecResult(stdout="x", stderr="", return_code=0)
            t = self.texts.pop(0) if len(self.texts) > 1 else self.texts[0]
            return ExecResult(stdout="-\n" if t is None else base64.b64encode(t.encode()).decode() + "\n", stderr="", return_code=0)
    de = 'Ghi /app/output/a.json\n```json\n{"tong": <số>, "ma": ["<mã>", ...]}\n```'
    good, bad = '{"tong": 1, "ma": []}', '{"tong": "1"}'
    for texts, turns, told in (((good,), 2, 0), ((bad, good), 2, 1), ((None, bad, good), 3, 2), ((bad,), 3, 2)):
        _, _, seen, t = await play([reply(None, fin) for _ in range(4)], de, env=Files(*texts))
        got = [o["content"] for s in t["steps"] for o in (s.get("observation") or {}).get("results", [])]
        assert len(seen) == turns and sum("bằng code" in g for g in got) == told and got[-1] == "OK", (texts, len(seen), got)
    assert "chưa có" in got[0] or "thiếu khóa ma" in got[0]
    print("ok kiểm file kết quả trước khi kết thúc")

    # lời nhắc của write_guard: tách khỏi output, không lặp lại ở lệnh sau, giữ nguyên mã thoát
    led, agent.LEDGER = agent.LEDGER, str(Path(tempfile.mkdtemp()) / "sổ")
    try:
        r = sh(agent.watched(f"printf 'repeated\\tPOST /new (kh=1) -> 303 /don/7\\nwritten\\tPOST /b (x=2) -> 303 /b/1\\n' > '{agent.LEDGER}.notes'; echo ra; exit 3", str(app), str(snap)))
        out, lines = agent.split_new(r.stdout, agent.GUARD)
        assert r.returncode == 3 and lines == ["repeated\tPOST /new (kh=1) -> 303 /don/7", "written\tPOST /b (x=2) -> 303 /b/1"], r
        note = agent.guard_notes(lines); assert "KHÔNG gửi lại" in note and "/don/7" in note and "/b/1" in note and '{"X-Gui-Lai": "1"}' in note, note
        assert agent.split_new(sh(agent.watched("echo ra", str(app), str(snap))).stdout, agent.GUARD)[1] == []
    finally: agent.LEDGER = led
    assert agent.guard_notes([]) == "" == agent.guard_notes(["written\tPOST /b"] * 5), "ghi hàng loạt thì không liệt kê"
    print("ok lời nhắc khi ghi")
    # PYTHONPATH sẵn có của image vẫn còn sau thư mục của harness
    for had in ("", "/a:/b"):
        r = subprocess.run(["bash", "-c", agent.WITH_GUARD + "; echo $PYTHONPATH"], env={**os.environ, "PYTHONPATH": had}, capture_output=True, text=True)
        assert r.stdout.strip() == agent.GUARD_DIR + (":" + had if had else ""), r
    # ba quy tắc ngắn có mặt trong prompt gửi đi, ở cả đề có màn hình lẫn không
    for de in ("đề", "Duyệt đơn, màn hình ảo (`DISPLAY=:99`)"):
        _, _, seen, _ = await play([reply(None, fin)] * 2, de); system = seen[0]["messages"][0]["content"]
        for rule in ("phải viết đủ dấu", "độ lệch cố định", "không tạo bản ghi thử"): assert rule in system, (de, rule)
    print("ok ba quy tắc ngắn")
    compile(gui_helper.CODE, "helper", "exec"); assert len(agent.clip("a" * 99999)) < 15000

    # HARNESS_ACT_FIRST=0 trả đúng nguyên văn lời nhắc trước 0.3.11; mặc định thì nhắc thao tác trước
    def hurry(**env):
        code = "import json; from harness import prompts as p; print(json.dumps([p.HURRY, p.HURRY_EMPTY, p.ACT_FIRST]))"
        clean = {k: v for k, v in os.environ.items() if k != "HARNESS_ACT_FIRST"}
        return json.loads(subprocess.check_output([sys.executable, "-c", code], env={**clean, **env}, cwd=Path(__file__).resolve().parent.parent))
    assert hurry(HARNESS_ACT_FIRST="0")[:2] == [
        "[Harness] Còn khoảng {left} giây. Hãy hoàn tất ngay: ghi kết quả đầy đủ nhất hiện có đúng định dạng, rồi gọi finish.",
        "[Harness] Còn khoảng {left} giây mà /app/output CHƯA có file nào. Không đọc thêm gì nữa: ngay lượt này ghi kết quả đầy đủ nhất từ những gì đã biết, đúng tên file và định dạng, rồi gọi finish."]
    normal, empty, act = hurry()
    assert act in normal and act in empty
    print("ok công tắc HARNESS_ACT_FIRST")


# Hai phần phải chờ thật và test_guard.py chạy ở tiến trình riêng, song song với phần còn lại. Chạy một phần: python tests/test_harness.py stream
PARTS = {"stream": stream, "broken_gateway": broken_gateway, "main": main}
if len(sys.argv) > 1:
    asyncio.run(PARTS[sys.argv[1]]())
else:
    here = Path(__file__).resolve()
    jobs = {n: subprocess.Popen([sys.executable, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for n, a in
            {**{n: [str(here), n] for n in PARTS}, "guard": [str(here.with_name("test_guard.py"))]}.items()}
    outs = {n: (j.communicate()[0].decode("utf-8", "replace"), j.returncode) for n, j in jobs.items()}
    print(*(o for o, _ in outs.values()), sep="")
    failed = [n for n, (_, rc) in outs.items() if rc]
    if failed: raise SystemExit("HỎNG: " + ", ".join(failed))
    print("TẤT CẢ ĐẠT")
