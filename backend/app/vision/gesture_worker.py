import logging
import queue
import threading
import time
from typing import AsyncIterator

import asyncio
import cv2
import numpy as np

from app.config import CAMERA_TARGET_FPS, DEFAULT_CAMERA_INDEX
from app.vision.camera import Camera
from app.vision.gesture_classifier import GestureClassifier
from app.vision.hand_landmarker import HandLandmarkerWrapper

logger = logging.getLogger("gesture_worker")

ACCENT_BGR = (255, 224, 76)  # matches frontend --accent (#4ce0ff)

HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),  # thumb
    (0, 5), (5, 6), (6, 7), (7, 8),  # index
    (5, 9), (9, 10), (10, 11), (11, 12),  # middle
    (9, 13), (13, 14), (14, 15), (15, 16),  # ring
    (13, 17), (17, 18), (18, 19), (19, 20),  # pinky
    (0, 17),
]

FRAME_INTERVAL_S = 1.0 / CAMERA_TARGET_FPS


class LatestFrameBuffer:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jpeg: bytes | None = None

    def set(self, jpeg_bytes: bytes) -> None:
        with self._lock:
            self._jpeg = jpeg_bytes

    def get(self) -> bytes | None:
        with self._lock:
            return self._jpeg


def _draw_landmarks(frame: np.ndarray, landmarks) -> None:
    h, w = frame.shape[:2]
    points = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]
    for a, b in HAND_CONNECTIONS:
        cv2.line(frame, points[a], points[b], ACCENT_BGR, 2, cv2.LINE_AA)
    for x, y in points:
        cv2.circle(frame, (x, y), 4, ACCENT_BGR, -1, cv2.LINE_AA)


class GestureWorker:
    def __init__(self) -> None:
        self.is_running = False
        self.last_error: str | None = None
        self.event_queue: "queue.Queue[dict]" = queue.Queue()

        self._camera: Camera | None = None
        self._landmarker: HandLandmarkerWrapper | None = None
        self._classifier = GestureClassifier()
        self._frame_buffer = LatestFrameBuffer()
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()

    def start(self, camera_index: int = DEFAULT_CAMERA_INDEX) -> bool:
        if self.is_running:
            return True

        camera = Camera(camera_index)
        if not camera.open():
            self.last_error = f"não foi possível abrir a câmera de índice {camera_index}"
            self.event_queue.put({"present": False, "error": self.last_error})
            return False

        self._camera = camera
        self._landmarker = HandLandmarkerWrapper()
        self._classifier.reset()
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        self.is_running = True
        self.last_error = None
        return True

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2)
        if self._camera is not None:
            self._camera.close()
        if self._landmarker is not None:
            self._landmarker.close()
        self.is_running = False
        self._thread = None
        self._camera = None
        self._landmarker = None

    def _run(self) -> None:
        assert self._camera is not None and self._landmarker is not None
        while not self._stop_event.is_set():
            loop_start = time.monotonic()
            frame = self._camera.read()
            if frame is None:
                time.sleep(0.05)
                continue

            frame = cv2.flip(frame, 1)  # mirror for a natural selfie-view
            hands = self._landmarker.detect(frame)

            if hands:
                hand = hands[0]
                result = self._classifier.classify(hand.landmarks)
                _draw_landmarks(frame, hand.landmarks)
                self.event_queue.put(
                    {
                        "hand": hand.handedness.lower(),
                        "present": True,
                        "gesture": result.gesture,
                        "cursor": {"x": result.cursor[0], "y": result.cursor[1]},
                        "pinch_strength": result.pinch_strength,
                        "rotation": {"delta_deg": result.rotation_delta_deg, "axis": "z"},
                        "confidence": hand.score,
                        "hand_size": result.hand_size,
                    }
                )
            else:
                self._classifier.reset()
                self.event_queue.put({"present": False, "gesture": "none"})

            ok, jpeg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if ok:
                self._frame_buffer.set(jpeg.tobytes())

            elapsed = time.monotonic() - loop_start
            remaining = FRAME_INTERVAL_S - elapsed
            if remaining > 0:
                time.sleep(remaining)

    async def mjpeg_generator(self) -> AsyncIterator[bytes]:
        boundary = b"--frame\r\n"
        while self.is_running:
            jpeg = self._frame_buffer.get()
            if jpeg is not None:
                yield (
                    boundary
                    + b"Content-Type: image/jpeg\r\n"
                    + f"Content-Length: {len(jpeg)}\r\n\r\n".encode()
                    + jpeg
                    + b"\r\n"
                )
            await asyncio.sleep(FRAME_INTERVAL_S)


gesture_worker = GestureWorker()
