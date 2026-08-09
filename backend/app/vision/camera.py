import logging
import threading

import cv2
import numpy as np

from app.config import CAMERA_CAPTURE_HEIGHT, CAMERA_CAPTURE_WIDTH

logger = logging.getLogger("camera")


class Camera:
    def __init__(self, index: int) -> None:
        self.index = index
        self._cap: cv2.VideoCapture | None = None
        self._lock = threading.Lock()

    def open(self) -> bool:
        with self._lock:
            cap = cv2.VideoCapture(self.index, cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap.release()
                return False
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_CAPTURE_WIDTH)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_CAPTURE_HEIGHT)
            self._cap = cap
            return True

    def read(self) -> np.ndarray | None:
        with self._lock:
            if self._cap is None:
                return None
            ok, frame = self._cap.read()
        if not ok:
            return None
        return frame

    def close(self) -> None:
        with self._lock:
            if self._cap is not None:
                self._cap.release()
                self._cap = None

    @property
    def is_open(self) -> bool:
        return self._cap is not None
