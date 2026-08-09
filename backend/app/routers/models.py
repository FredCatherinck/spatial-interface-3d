from fastapi import APIRouter, UploadFile

from app.config import MODELS_DIR

router = APIRouter(prefix="/api/models", tags=["models"])


@router.get("")
def list_models() -> list[str]:
    return sorted(p.name for p in MODELS_DIR.glob("*.gl*"))


@router.post("/import")
async def import_model(file: UploadFile) -> dict:
    dest = MODELS_DIR / file.filename
    contents = await file.read()
    dest.write_bytes(contents)
    return {"name": file.filename, "size": len(contents)}
