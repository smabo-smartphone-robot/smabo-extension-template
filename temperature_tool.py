import asyncio
import json

from smabo_program import Program

TOOLS = [{
    "name": "get_room_temperature",
    "description": "部屋の温度を調べる。暑いか寒いかを聞かれたときに使う。",
    "input_schema": json.dumps({"type": "object", "properties": {"room": {"type": "string"}}, "required": ["room"]}),
    "moves": False,  # 体を動かすツールは True。省くと True になる
}]


class TemperatureTool(Program):
    name = "temperature"
    subscribe = ["/tools/status", "/tools/call", "/tools/cancel"]

    async def run(self):
        self.calls = {}
        await self.send("/tools/list", {"id": "1", "tools": TOOLS})

    async def on_message(self, topic, msg):
        if topic == "/tools/status":
            print("受け付け:", msg["accepted"], "断られた:", msg["rejected"])
        elif topic == "/tools/call":
            self.calls[msg["id"]] = asyncio.create_task(self.answer(msg))
        elif msg["id"] in self.calls:  # /tools/cancel
            self.calls[msg["id"]].cancel()

    async def answer(self, call):
        try:
            args = json.loads(call["args"])
            text = f"{args['room']}は 24.5 度です"  # ここで、本物のセンサーなどを読む
            result = {"status": "succeeded", "content": text}
        except Exception as e:
            result = {"status": "aborted", "reason": str(e)}
        finally:
            self.calls.pop(call["id"], None)
        await self.send("/tools/result", {"id": call["id"], **result})


if __name__ == "__main__":
    asyncio.run(TemperatureTool().main())
