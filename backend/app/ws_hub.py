import asyncio
import logging
from typing import Any

from fastapi import WebSocket

from app.protocol import WsEnvelope, WsEventType

logger = logging.getLogger("ws_hub")


class WsHub:
    def __init__(self) -> None:
        self._connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._connections.discard(websocket)

    async def broadcast(self, type_: WsEventType, payload: dict[str, Any]) -> None:
        envelope = WsEnvelope.make(type_, payload)
        message = envelope.model_dump_json()
        async with self._lock:
            targets = list(self._connections)
        for ws in targets:
            try:
                await ws.send_text(message)
            except Exception:
                logger.debug("dropping dead websocket connection")
                await self.disconnect(ws)


hub = WsHub()
