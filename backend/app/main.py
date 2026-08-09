import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.persistence.db import get_connection
from app.persistence.settings_repo import get_settings
from app.routers import models, settings, state, stream
from app.ws_hub import hub
from app.vision.gesture_worker import gesture_worker
from app.voice.voice_worker import voice_worker

logger = logging.getLogger("main")

app = FastAPI(title="Spatial Interface 3D Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(settings.router)
app.include_router(state.router)
app.include_router(models.router)
app.include_router(stream.router)

_gesture_pump_task: asyncio.Task | None = None
_voice_pump_task: asyncio.Task | None = None


async def _pump_gesture_events() -> None:
    while True:
        event = await asyncio.to_thread(gesture_worker.event_queue.get)
        if "error" in event:
            await hub.broadcast("error", {"source": "camera", "message": event["error"]})
        else:
            await hub.broadcast("gesture", event)


async def _pump_voice_events() -> None:
    while True:
        event = await asyncio.to_thread(voice_worker.event_queue.get)
        kind = event.get("kind")
        if kind == "error":
            await hub.broadcast("error", {"source": "voice", "message": event["message"]})
        elif kind == "command":
            await hub.broadcast(
                "voice_command",
                {"command": event["command"], "raw_text": event["raw_text"], "confidence": event["confidence"]},
            )
        elif kind == "partial":
            await hub.broadcast("voice_partial", {"text": event["text"], "final": False})
        elif kind == "unmatched":
            await hub.broadcast("voice_partial", {"text": event["text"], "final": True})


@app.on_event("startup")
async def on_startup() -> None:
    get_connection()

    global _gesture_pump_task, _voice_pump_task
    _gesture_pump_task = asyncio.create_task(_pump_gesture_events())
    _voice_pump_task = asyncio.create_task(_pump_voice_events())

    current_settings = get_settings()
    if current_settings.get("gesture_enabled", True):
        started = gesture_worker.start(current_settings.get("camera_index", 0))
        if not started:
            logger.warning("gesture worker failed to start: %s", gesture_worker.last_error)

    if current_settings.get("voice_enabled", True):
        started = voice_worker.start()
        if not started:
            logger.warning("voice worker failed to start: %s", voice_worker.last_error)


@app.on_event("shutdown")
async def on_shutdown() -> None:
    gesture_worker.stop()
    voice_worker.stop()
    if _gesture_pump_task is not None:
        _gesture_pump_task.cancel()
    if _voice_pump_task is not None:
        _voice_pump_task.cancel()


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "camera_running": gesture_worker.is_running,
        "camera_error": gesture_worker.last_error,
        "voice_running": voice_worker.is_running,
        "voice_error": voice_worker.last_error,
    }
