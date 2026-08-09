import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import Response, StreamingResponse

from app.app_state import state
from app.ws_hub import hub
from app.vision.gesture_worker import gesture_worker

router = APIRouter(tags=["stream"])
logger = logging.getLogger("stream")


@router.websocket("/ws/events")
async def ws_events(websocket: WebSocket) -> None:
    await hub.connect(websocket)
    await hub.broadcast("state", {"mode": state.mode, "source": "rest"})
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                message = json.loads(raw)
            except ValueError:
                continue
            if message.get("type") == "set_mode":
                new_mode = message.get("payload", {}).get("mode")
                if new_mode in ("3d", "web", "system"):
                    state.mode = new_mode
                    await hub.broadcast("state", {"mode": state.mode, "source": "remote"})
    except WebSocketDisconnect:
        pass
    finally:
        await hub.disconnect(websocket)


@router.get("/stream/camera")
async def stream_camera() -> Response:
    if not gesture_worker.is_running:
        return Response(status_code=503, content="camera worker not running")

    return StreamingResponse(
        gesture_worker.mjpeg_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
