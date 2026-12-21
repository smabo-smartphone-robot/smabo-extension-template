import asyncio
import math

from smabo_program import Program


class GoForward(Program):
    name = "go-forward"
    subscribe = ["/odom"]
    position = None
    started = False

    async def on_message(self, topic, msg):
        p = msg["pose"]["pose"]["position"]
        self.position = (p["x"], p["y"])

    async def drive(self, speed):
        await self.send("/cmd_vel", {"linear": {"x": speed}, "angular": {"z": 0.0}})

    async def run(self):
        if self.started:  # つなぎ直したときに、もう一度走らせない
            return
        while self.position is None:  # 最初の位置を待つ
            await asyncio.sleep(0.1)
        self.started = True
        start = self.position
        try:
            while math.dist(start, self.position) < 0.3:
                await self.drive(0.1)  # 送り続ける。途切れると、ロボットが自分で止まる
                await asyncio.sleep(0.1)
            print("着きました")
        finally:
            await self.drive(0.0)  # 途中で終わるときも止める


if __name__ == "__main__":
    asyncio.run(GoForward().main())
