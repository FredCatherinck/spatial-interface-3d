import math
from dataclasses import dataclass, field
from typing import Literal

from app.vision.hand_landmarker import Hand, Landmark

GestureName = Literal["none", "point", "pinch", "open", "closed"]

# MediaPipe Hand landmark indices
WRIST = 0
THUMB_TIP = 4
INDEX_MCP, INDEX_PIP, INDEX_TIP = 5, 6, 8
MIDDLE_MCP, MIDDLE_TIP = 9, 12
RING_MCP, RING_PIP, RING_TIP = 13, 14, 16
PINKY_MCP, PINKY_PIP, PINKY_TIP = 17, 18, 20

FINGER_JOINTS = {
    "index": (INDEX_MCP, INDEX_PIP, INDEX_TIP),
    "ring": (RING_MCP, RING_PIP, RING_TIP),
    "pinky": (PINKY_MCP, PINKY_PIP, PINKY_TIP),
}


@dataclass
class GestureConfig:
    pinch_distance_threshold: float = 0.07
    pinch_distance_max: float = 0.16
    extension_margin: float = 1.08  # tip must be this much farther from wrist than pip to count as "extended"
    rotation_smoothing_deg: float = 0.6  # ignore jitter below this per-frame delta


@dataclass
class GestureResult:
    gesture: GestureName
    pinch_strength: float
    rotation_delta_deg: float
    cursor: tuple[float, float]
    hand_size: float


def _dist(a: Landmark, b: Landmark) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def _hand_size(landmarks: list[Landmark]) -> float:
    xs = [lm.x for lm in landmarks]
    ys = [lm.y for lm in landmarks]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys))


def _finger_extended(landmarks: list[Landmark], mcp: int, pip: int, tip: int, config: GestureConfig) -> bool:
    wrist = landmarks[WRIST]
    tip_dist = _dist(landmarks[tip], wrist)
    pip_dist = _dist(landmarks[pip], wrist)
    return tip_dist > pip_dist * config.extension_margin


def _palm_center(landmarks: list[Landmark]) -> tuple[float, float]:
    idx = [WRIST, INDEX_MCP, MIDDLE_MCP, RING_MCP, PINKY_MCP]
    xs = [landmarks[i].x for i in idx]
    ys = [landmarks[i].y for i in idx]
    return sum(xs) / len(xs), sum(ys) / len(ys)


def _classify_gesture(landmarks: list[Landmark], config: GestureConfig) -> tuple[GestureName, float]:
    pinch_dist = _dist(landmarks[THUMB_TIP], landmarks[INDEX_TIP])
    if pinch_dist < config.pinch_distance_threshold:
        strength = 1.0 - max(0.0, min(1.0, pinch_dist / config.pinch_distance_threshold))
        return "pinch", strength

    extended = {
        name: _finger_extended(landmarks, mcp, pip, tip, config)
        for name, (mcp, pip, tip) in FINGER_JOINTS.items()
    }

    if all(extended.values()):
        return "open", 0.0
    if not any(extended.values()):
        return "closed", 0.0
    if extended["index"] and not extended["ring"] and not extended["pinky"]:
        return "point", 0.0

    return "none", 0.0


class GestureClassifier:
    """Stateful classifier: tracks palm rotation angle between frames.

    State is explicit instance fields (not globals) so a future multi-hand
    setup can hold one classifier per tracked hand.
    """

    def __init__(self, config: GestureConfig | None = None) -> None:
        self.config = config or GestureConfig()
        self._prev_angle_deg: float | None = None

    def reset(self) -> None:
        self._prev_angle_deg = None

    def classify(self, landmarks: list[Landmark]) -> GestureResult:
        gesture, strength = _classify_gesture(landmarks, self.config)
        cursor = _palm_center(landmarks)

        wrist = landmarks[WRIST]
        middle_mcp = landmarks[MIDDLE_MCP]
        angle_deg = math.degrees(math.atan2(middle_mcp.y - wrist.y, middle_mcp.x - wrist.x))

        rotation_delta = 0.0
        if self._prev_angle_deg is not None:
            delta = angle_deg - self._prev_angle_deg
            delta = (delta + 180) % 360 - 180  # normalize to [-180, 180]
            if abs(delta) >= self.config.rotation_smoothing_deg:
                rotation_delta = delta
        self._prev_angle_deg = angle_deg

        return GestureResult(
            gesture=gesture,
            pinch_strength=strength,
            rotation_delta_deg=rotation_delta,
            cursor=cursor,
            hand_size=_hand_size(landmarks),
        )
