import asyncio
import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .models import Event
from .config import HOST, PORT
from .tts import speak

app = FastAPI(title="Vibe Commentary", version="0.1.0")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/events")
async def handle_event(event: Event):
    text = event_to_commentary(event)
    asyncio.create_task(speak(text))
    return JSONResponse({"status": "queued", "text": text})


def event_to_commentary(event: Event) -> str:
    labels = {
        "tool_call": None,  # hook already generates natural language
        "thinking": "正在思考",
        "output": "输出了结果",
        "error": "出错了",
        "system": "系统消息",
    }
    prefix = labels.get(event.type, event.type)
    if prefix:
        return f"{prefix}：{event.content}"
    return event.content


def main():
    uvicorn.run("vibe_commentary.server:app", host=HOST, port=PORT, reload=True)


if __name__ == "__main__":
    main()
