import os
import asyncio
import tempfile
import subprocess
import platform
import shutil
import edge_tts

from .config import TTS_VOICE


def _get_player_cmd(filepath: str) -> list[str]:
    system = platform.system()
    if system == "Darwin":
        return ["afplay", filepath]
    elif system == "Linux":
        for cmd in ("ffplay", "aplay"):
            if shutil.which(cmd):
                if cmd == "ffplay":
                    return ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", filepath]
                return ["aplay", filepath]
    elif system == "Windows":
        return ["powershell", "-c", f"(New-Object Media.SoundPlayer '{filepath}').PlaySync()"]
    raise RuntimeError(f"Unsupported platform: {system}")


async def speak(text: str) -> None:
    communicate = edge_tts.Communicate(text, TTS_VOICE)
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        tmpfile = f.name
    try:
        await communicate.save(tmpfile)
        cmd = _get_player_cmd(tmpfile)
        proc = await asyncio.create_subprocess_exec(*cmd)
        await proc.wait()
    finally:
        try:
            os.unlink(tmpfile)
        except OSError:
            pass
