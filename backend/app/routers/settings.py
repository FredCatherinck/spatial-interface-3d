from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from app.persistence.settings_repo import get_settings, update_settings

router = APIRouter(prefix="/api/settings", tags=["settings"])


class SettingsPatch(BaseModel):
    camera_index: Optional[int] = None
    gesture_enabled: Optional[bool] = None
    voice_enabled: Optional[bool] = None
    theme: Optional[str] = None
    last_model_path: Optional[str] = None


@router.get("")
def read_settings() -> dict:
    return get_settings()


@router.put("")
def write_settings(patch: SettingsPatch) -> dict:
    data = patch.model_dump(exclude_unset=True)
    if "gesture_enabled" in data:
        data["gesture_enabled"] = int(data["gesture_enabled"])
    if "voice_enabled" in data:
        data["voice_enabled"] = int(data["voice_enabled"])
    return update_settings(data)
