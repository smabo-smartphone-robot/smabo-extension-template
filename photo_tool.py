import asyncio
import base64
import json
import struct
import zlib

from smabo_program import Program

TOOLS = [{
    "name": "take_wrist_photo",
    "description": "手先のカメラで写真を撮って見る。つかめたかどうかを確かめるときに使う。",
    "input_schema": json.dumps({"type": "object", "properties": {}}),
    "moves": False,
}]


def sample_png(size=32):
    """見本の画像（グラデーションの PNG）。本物のカメラがないときの代わり。"""
    rows = b"".join(b"\x00" + bytes(v for x in range(size) for v in (x * 8, y * 8, 128)) for y in range(size))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    head = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


class PhotoTool(Program):
    name = "wrist-camera"
    subscribe = ["/tools/status", "/tools/call"]

    async def run(self):
        await self.send("/tools/list", {"id": "1", "tools": TOOLS})

    async def on_message(self, topic, msg):
        if topic == "/tools/status":
            print("受け付け:", msg["accepted"], "断られた:", msg["rejected"])
        elif topic == "/tools/call":
            # ここで本物のカメラの画像を読む（OpenCV なら cv2.imencode(".jpg", frame) など）
            picture = sample_png()
            await self.send("/tools/result", {
                "id": msg["id"],
                "status": "succeeded",
                "content": "手先のカメラの写真です",
                # 画像は base64 で 2 MB まで。サーバーは、ツールにカメラを見ることを許しているときだけ LLM に渡す
                "image_mime": "image/png",
                "image_data": base64.b64encode(picture).decode(),
            })


if __name__ == "__main__":
    asyncio.run(PhotoTool().main())
