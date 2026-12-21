"""smabo のサーバーにつなぐプログラムのひな形。"""
import asyncio
import json
import os
import traceback

import websockets

# 見つからないときは、環境変数 SMABO_SERVER を ws://<スマホの IP アドレス>:9090 にする
SERVER = os.environ.get("SMABO_SERVER", "ws://smabo-app.local:9090")
PROTOCOL = 6  # smabo-protocol の番号
RETRY_S = 3  # 切れたら、この秒数だけ待ってつなぎ直す


class Program:
    name = "my-program"  # つなぐパス。英数字・-・_ の 32 文字まで
    version = "0.1.0"
    subscribe = []       # 受け取るトピック

    async def on_message(self, topic, msg):
        """トピックが届くたびに呼ばれる。時間のかかる処理は asyncio.create_task で分ける。"""

    async def run(self):
        """つながるたびに 1 回呼ばれる。自分から送るものはここに書く。"""

    async def send(self, topic, msg):
        await self.ws.send(json.dumps({"op": "publish", "topic": topic, "msg": msg}))

    async def _run(self):
        try:
            await self.run()
        except Exception:
            traceback.print_exc()

    async def _receive(self):
        async for text in self.ws:
            frame = json.loads(text)
            if frame.get("op") != "publish":
                continue
            topic, msg = frame["topic"], frame["msg"]
            if topic == "/server/info" and msg["protocol"] != PROTOCOL:
                print(f"プロトコルの番号が違います: サーバー {msg['protocol']}、自分 {PROTOCOL}")
            if topic in self.subscribe:
                await self.on_message(topic, msg)

    async def _connected(self):
        for topic in {*self.subscribe, "/server/info"}:
            await self.ws.send(json.dumps({"op": "subscribe", "topic": topic}))
        await self.send("/hello", {"protocol": PROTOCOL, "client": self.name, "version": self.version})
        print("つながりました")
        run = asyncio.create_task(self._run())
        try:
            await self._receive()  # 切れるまで続く
        finally:
            run.cancel()
            await asyncio.gather(run, return_exceptions=True)

    async def main(self, server=SERVER):
        while True:
            try:
                async with websockets.connect(f"{server}/{self.name}", max_size=2**24) as self.ws:
                    await self._connected()
            except (OSError, websockets.WebSocketException) as e:
                print("つながりません:", e)
            await asyncio.sleep(RETRY_S)
