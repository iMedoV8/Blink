# python_app/vision.py
"""Turns one camera frame into numbers. Wraps MediaPipe and YOLO so nothing else touches them."""

from dataclasses import dataclass

# YOLO class names Blink cares about, and the group each belongs to. The App and Model leads
# use the same table to turn obj_class into phone_score, cup_score and food_score.
OBJECT_GROUPS = {
    "cell phone": "phone",
    "cup": "cup",
    "bottle": "cup",
    "banana": "food",
    "apple": "food",
    "sandwich": "food",
    "orange": "food",
    "hot dog": "food",
    "pizza": "food",
    "donut": "food",
    "cake": "food",
}


@dataclass(frozen=True)  # frozen: nobody can change a record after it is made
class FrameFeatures:
    t_ms: int
    face_visible: bool
    visibility: float  # 1 when a face was found, 0 when not
    ear_l: float | None
    ear_r: float | None
    ear_avg: float | None
    mar: float | None
    yaw_deg: float | None
    pitch_deg: float | None
    roll_deg: float | None
    hand_mouth_d: float | None
    hand_ear_d: float | None
    obj_class: str | None  # YOLO class name, e.g. "cell phone"
    obj_score: float | None
