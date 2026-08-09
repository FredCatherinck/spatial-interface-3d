from fastapi import APIRouter
from pydantic import BaseModel

from app.app_state import Mode, state
from app.ws_hub import hub

router = APIRouter(prefix="/api/state", tags=["state"])


class StatePatch(BaseModel):
    mode: Mode


@router.get("")
def read_state() -> dict:
    return {"mode": state.mode}


@router.post("")
async def write_state(patch: StatePatch) -> dict:
    state.mode = patch.mode
    await hub.broadcast("state", {"mode": state.mode, "source": "rest"})
    return {"mode": state.mode}
