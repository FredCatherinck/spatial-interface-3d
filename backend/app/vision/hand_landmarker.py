from dataclasses import dataclass

import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.core.base_options import BaseOptions

from app.config import HAND_LANDMARKER_MODEL_PATH


@dataclass
class Landmark:
    x: float  # normalized 0..1, image space
    y: float
    z: float


@dataclass
class Hand:
    handedness: str  # "Left" | "Right" (as reported by the camera image, mirrored from the user's POV)
    landmarks: list[Landmark]
    score: float


class HandLandmarkerWrapper:
    def __init__(self) -> None:
        options = mp_vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=str(HAND_LANDMARKER_MODEL_PATH)),
            running_mode=mp_vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self._landmarker = mp_vision.HandLandmarker.create_from_options(options)
        self._frame_index = 0

    def detect(self, frame_bgr: np.ndarray) -> list[Hand]:
        rgb = frame_bgr[:, :, ::-1]
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))

        timestamp_ms = self._frame_index * 33
        self._frame_index += 1

        result = self._landmarker.detect_for_video(mp_image, timestamp_ms)

        hands: list[Hand] = []
        for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
            hands.append(
                Hand(
                    handedness=handedness[0].category_name,
                    landmarks=[Landmark(lm.x, lm.y, lm.z) for lm in landmarks],
                    score=handedness[0].score,
                )
            )
        return hands

    def close(self) -> None:
        self._landmarker.close()
