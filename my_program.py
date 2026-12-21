"""ここから書き始めるファイル。つながると、smabo が「こんにちは」と話す。"""
import asyncio

from smabo_program import Program


class MyProgram(Program):
    name = "my-program"                 # 好きな名前に変える
    subscribe = ["/speech/say/result"]  # 受け取るトピック

    async def on_message(self, topic, msg):
        print(topic, msg)

    async def run(self):
        await self.send("/speech/say", {"id": "hello", "text": "こんにちは"})


if __name__ == "__main__":
    asyncio.run(MyProgram().main())
