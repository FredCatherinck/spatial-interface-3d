import time
from typing import Any, Literal

from pydantic import BaseModel

WsEventType = Literal["gesture", "voice_command", "voice_partial", "state", "error", "hello"]


class WsEnvelope(BaseModel):
    type: WsEventType
    ts: float
    payload: dict[str, Any]

    @classmethod
    def make(cls, type_: WsEventType, payload: dict[str, Any]) -> "WsEnvelope":
        return cls(type=type_, ts=time.time(), payload=payload)
