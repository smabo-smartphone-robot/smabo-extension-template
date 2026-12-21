import asyncio
import base64

from smabo_program import Program


def recognize(wav: bytes) -> str:
    """WAV を文字にする。ここで、好きな音声認識を呼ぶ。"""
    return f"{len(wav)} バイトの音声"


class SpeechToText(Program):
    name = "speech-to-text"
    subscribe = ["/speech/audio"]

    async def on_message(self, topic, msg):
        if msg.get("id"):  # id がないものは、認識の依頼ではない
            asyncio.create_task(self.answer(msg))

    async def answer(self, msg):
        try:
            text = await asyncio.to_thread(recognize, base64.b64decode(msg["data"]))
            result = {"text": text}
        except Exception as e:
            result = {"text": "", "error": str(e)}
        await self.send("/speech_to_text", {"id": msg["id"], **result})


if __name__ == "__main__":
    asyncio.run(SpeechToText().main())
