from typing import Any

from app.persistence.db import cursor

_COLUMNS = ("camera_index", "gesture_enabled", "voice_enabled", "theme", "last_model_path")


def get_settings() -> dict[str, Any]:
    with cursor() as cur:
        cur.execute(f"SELECT {', '.join(_COLUMNS)} FROM settings WHERE id = 1;")
        row = cur.fetchone()
    result = dict(row)
    result["gesture_enabled"] = bool(result["gesture_enabled"])
    result["voice_enabled"] = bool(result["voice_enabled"])
    return result


def update_settings(patch: dict[str, Any]) -> dict[str, Any]:
    fields = {k: v for k, v in patch.items() if k in _COLUMNS and v is not None}
    if fields:
        set_clause = ", ".join(f"{col} = ?" for col in fields)
        with cursor() as cur:
            cur.execute(f"UPDATE settings SET {set_clause} WHERE id = 1;", list(fields.values()))
    return get_settings()
