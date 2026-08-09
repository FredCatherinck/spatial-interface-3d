from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = BACKEND_ROOT / "data"
MODELS_DIR = DATA_DIR / "models"
DB_PATH = DATA_DIR / "app.db"

HOST = "0.0.0.0"
PORT = 8000

DEFAULT_CAMERA_INDEX = 0
CAMERA_CAPTURE_WIDTH = 640
CAMERA_CAPTURE_HEIGHT = 480
CAMERA_TARGET_FPS = 20

VOSK_MODEL_DIR = DATA_DIR / "vosk-model-pt"
HAND_LANDMARKER_MODEL_PATH = DATA_DIR / "hand_landmarker.task"

DATA_DIR.mkdir(parents=True, exist_ok=True)
MODELS_DIR.mkdir(parents=True, exist_ok=True)
