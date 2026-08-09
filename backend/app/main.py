import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.persistence.db import get_connection
from app.persistence.settings_repo import get_settings
from app.routers import models, settings, state, stream
from app.ws_hub import hub
from app.vision.gesture_worker import gesture_worker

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

_pump_task: asyncio.Task | None = None


async def _pump_gesture_events() -> None:
    while True:
        event = await asyncio.to_thread(gesture_worker.event_queue.get)
        if "error" in event:
            await hub.broadcast("error", {"source": "camera", "message": event["error"]})
        else:
            await hub.broadcast("gesture", event)


@app.on_event("startup")
async def on_startup() -> None:
    get_connection()

    global _pump_task
    _pump_task = asyncio.create_task(_pump_gesture_events())

    current_settings = get_settings()
    if current_settings.get("gesture_enabled", True):
        started = gesture_worker.start(current_settings.get("camera_index", 0))
        if not started:
            logger.warning("gesture worker failed to start: %s", gesture_worker.last_error)


@app.on_event("shutdown")
async def on_shutdown() -> None:
    gesture_worker.stop()
    if _pump_task is not None:
        _pump_task.cancel()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "camera_running": gesture_worker.is_running, "camera_error": gesture_worker.last_error}
