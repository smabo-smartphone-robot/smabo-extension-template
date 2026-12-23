"""smabo のサーバーの代わりをする小さなサーバーにつないで、やり取りを確かめる。"""
import asyncio
import base64
import json

import pytest
from websockets.asyncio.server import serve

import smabo_program
from go_forward import GoForward
from my_program import MyProgram
from photo_tool import PhotoTool
from smabo_program import Program
from speech_to_text import SpeechToText
from temperature_tool import TemperatureTool


class Server:
    """1 つの接続。届いたものを取り出し、トピックを送る。"""

    def __init__(self, ws):
        self.ws = ws
        self.subscribed = set()

    async def publish(self, topic, msg):
        await self.ws.send(json.dumps({"op": "publish", "topic": topic, "msg": msg}))

    async def next(self, topic):
        while True:
            frame = json.loads(await self.ws.recv())
            if frame["op"] == "subscribe":
                self.subscribed.add(frame["topic"])
            elif frame["topic"] == topic:
                return frame["msg"]


def play(program, *scenes):
    """program をつなぎ、つながるたびに scenes を 1 つずつ進める。scene が終わると切る。"""

    async def go():
        left, done = list(scenes), asyncio.get_running_loop().create_future()

        async def handler(ws):
            try:
                await left.pop(0)(Server(ws))
                if not left:
                    done.set_result(None)
            except Exception as e:
                if not done.done():
                    done.set_exception(e)

        async with serve(handler, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]
            main = asyncio.create_task(program.main(f"ws://127.0.0.1:{port}"))
            try:
                await asyncio.wait_for(done, 10)
            finally:
                main.cancel()
                await asyncio.gather(main, return_exceptions=True)

    asyncio.run(go())


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(smabo_program, "RETRY_S", 0.05)


def test_hello_and_reconnect():
    async def scene(server):
        hello = await server.next("/hello")
        assert hello == {"client": "my-program", "version": "0.1.0", "protocol": 8}
        assert server.subscribed == {"/server/info", "/speech/say/result"}
        assert (await server.next("/speech/say"))["text"] == "こんにちは"

    play(MyProgram(), scene, scene)


def test_warns_about_another_protocol(capsys):
    class Quiet(Program):
        subscribe = ["/end"]

        async def on_message(self, topic, msg):
            await self.send("/ended", {})

    async def scene(server):
        await server.publish("/server/info", {"protocol": 99})
        await server.publish("/end", {})
        await server.next("/ended")

    play(Quiet(), scene)
    assert "プロトコルの番号が違います" in capsys.readouterr().out


def test_go_forward_stops_and_does_not_start_again():
    def odom(x):
        return {"pose": {"pose": {"position": {"x": x, "y": 0.0}}}}

    async def drives(server):
        await server.publish("/odom", odom(1.0))
        assert (await server.next("/cmd_vel"))["linear"]["x"] == 0.1
        await server.publish("/odom", odom(1.31))
        while (await server.next("/cmd_vel"))["linear"]["x"] != 0.0:
            pass

    async def stays(server):
        await server.next("/hello")
        await server.publish("/odom", odom(1.31))
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(server.next("/cmd_vel"), 0.3)

    play(GoForward(), drives, stays)


def test_tool():
    async def scene(server):
        tools = (await server.next("/tools/list"))["tools"]
        assert [t["name"] for t in tools] == ["get_room_temperature"]
        assert json.loads(tools[0]["input_schema"])["required"] == ["room"]
        await server.publish("/tools/status", {"id": "1", "accepted": ["get_room_temperature"], "rejected": []})
        await server.publish("/tools/call", {"id": "a", "name": "get_room_temperature", "args": '{"room": "居間"}'})
        result = await server.next("/tools/result")
        assert (result["id"], result["status"]) == ("a", "succeeded")
        assert "居間" in result["content"]
        await server.publish("/tools/cancel", {"id": "a", "reason": "timeout"})  # もう終わった呼び出し
        await server.publish("/tools/call", {"id": "b", "name": "get_room_temperature", "args": "{}"})
        assert (await server.next("/tools/result"))["status"] == "aborted"

    play(TemperatureTool(), scene)


def test_photo_tool():
    async def scene(server):
        assert [t["name"] for t in (await server.next("/tools/list"))["tools"]] == ["take_wrist_photo"]
        await server.publish("/tools/call", {"id": "p", "name": "take_wrist_photo", "args": "{}"})
        result = await server.next("/tools/result")
        assert (result["id"], result["status"], result["image_mime"]) == ("p", "succeeded", "image/png")
        assert base64.b64decode(result["image_data"]).startswith(b"\x89PNG")

    play(PhotoTool(), scene)


def test_speech_to_text():
    async def scene(server):
        data = base64.b64encode(b"wav").decode()
        await server.publish("/speech/audio", {"id": "", "data": data})  # 認識の依頼ではない
        await server.publish("/speech/audio", {"id": "s1", "data": data})
        answer = await server.next("/speech_to_text")
        assert answer["id"] == "s1" and answer["text"]

    play(SpeechToText(), scene)
