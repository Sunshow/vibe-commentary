import os
from dotenv import load_dotenv

load_dotenv()


TTS_VOICE = os.getenv("VIBE_TTS_VOICE", "zh-CN-YunyangNeural")
HOST = os.getenv("VIBE_HOST", "127.0.0.1")
PORT = int(os.getenv("VIBE_PORT", "8765"))
