from pydantic import BaseModel
from typing import Literal


class Event(BaseModel):
    type: Literal["tool_call", "thinking", "output", "error", "system"]
    content: str
