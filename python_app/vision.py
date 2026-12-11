# python_app/vision.py
"""Turns one camera frame into numbers. Wraps MediaPipe and YOLO so nothing else touches them."""

from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from python_app.landmarks import FACE_OVERLAY_INDICES, LEFT_EYE, RIGHT_EYE
from python_app.measures import ear, ear_avg, hand_distances, head_angles, mar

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

    @classmethod
    def missing(cls, t_ms: int, obj_class=None, obj_score=None) -> "FrameFeatures":
        return cls(
            t_ms=t_ms,
            face_visible=False,
            visibility=0.0,
            ear_l=None,
            ear_r=None,
            ear_avg=None,
            mar=None,
            yaw_deg=None,
            pitch_deg=None,
            roll_deg=None,
            hand_mouth_d=None,
            hand_ear_d=None,
            obj_class=obj_class,
            obj_score=obj_score,
        )


def to_mp_image(bgr: np.ndarray) -> mp.Image:
    """OpenCV gives BGR colours; MediaPipe wants an RGB mp.Image."""
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))


class Vision:
    def __init__(self, face, hands=None, objects=None):
        """The trackers are given (injected), so tests pass fakes. The app uses Vision.create()."""
        self.face = face  # MediaPipe FaceLandmarker
        self.hands = hands  # MediaPipe HandLandmarker
        self.objects = objects  # ObjectDetector
        # Display-only coordinates. FrameFeatures is also used for persistent exports.
        self.last_face_points: tuple[tuple[float, float], ...] | None = None

    @classmethod
    def create(cls, model_dir="python_app/models", yolo_every_n=1):
        """Load the local MediaPipe and YOLO model files."""
        model_dir = Path(model_dir)
        for filename in ("face_landmarker.task", "hand_landmarker.task", "yolo11n.pt"):
            if not (model_dir / filename).is_file():
                raise FileNotFoundError(f"Local model file required: {model_dir / filename}")

        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision as mp_vision
        from ultralytics import YOLO

        def base(file):
            return mp_python.BaseOptions(model_asset_path=f"{model_dir}/{file}")

        face = mp_vision.FaceLandmarker.create_from_options(
            mp_vision.FaceLandmarkerOptions(
                base_options=base("face_landmarker.task"),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_faces=1,
                output_facial_transformation_matrixes=True,
            )
        )
        hands = mp_vision.HandLandmarker.create_from_options(
            mp_vision.HandLandmarkerOptions(
                base_options=base("hand_landmarker.task"),
                running_mode=mp_vision.RunningMode.VIDEO,
                num_hands=2,
            )
        )
        objects = ObjectDetector(YOLO(f"{model_dir}/yolo11n.pt"), yolo_every_n)
        return cls(face, hands, objects)

    def face_points(self, mp_image, t_ms: int, width: int, height: int):
        """(478 x 2 points in pixels, 4 x 4 head matrix), or None when no face is found."""
        result = self.face.detect_for_video(mp_image, t_ms)
        if not result.face_landmarks:
            return None
        pts = np.array([(p.x * width, p.y * height) for p in result.face_landmarks[0]])
        return pts, np.asarray(result.facial_transformation_matrixes[0])

    def hand_points(self, mp_image, t_ms: int, width: int, height: int) -> list[np.ndarray]:
        """One 21 x 2 array of points in pixels per hand found; an empty list when none."""
        if self.hands is None:
            return []
        result = self.hands.detect_for_video(mp_image, t_ms)
        return [
            np.array([(p.x * width, p.y * height) for p in hand]) for hand in result.hand_landmarks
        ]

    def process(self, frame) -> FrameFeatures:
        """Every measurement for one camera frame. Missing parts are None, never 0."""
        h, w = frame.image.shape[:2]
        image = to_mp_image(frame.image)
        self.last_face_points = None
        face = self.face_points(image, frame.t_ms, w, h)
        hands = self.hand_points(image, frame.t_ms, w, h)
        obj = self.objects.detect(frame.image) if self.objects else None
        obj_class, obj_score = obj if obj else (None, None)
        if face is None:
            return FrameFeatures.missing(frame.t_ms, obj_class, obj_score)
        pts, matrix = face
        normalized = (pts[FACE_OVERLAY_INDICES, :] / (w, h)).clip(0.0, 1.0).tolist()
        self.last_face_points = tuple((x, y) for x, y in normalized)
        left, right = ear(pts, LEFT_EYE), ear(pts, RIGHT_EYE)
        yaw, pitch, roll = head_angles(matrix)
        mouth_d, ear_d = hand_distances(pts, hands)
        return FrameFeatures(
            t_ms=frame.t_ms,
            face_visible=True,
            visibility=1.0,
            ear_l=left,
            ear_r=right,
            ear_avg=ear_avg(left, right),
            mar=mar(pts),
            yaw_deg=yaw,
            pitch_deg=pitch,
            roll_deg=roll,
            hand_mouth_d=mouth_d,
            hand_ear_d=ear_d,
            obj_class=obj_class,
            obj_score=obj_score,
        )


class ObjectDetector:
    """YOLO on every Nth frame; the last answer is reused in between (YOLO is slow)."""

    def __init__(self, model, every_n: int):
        self.model, self.every_n = model, every_n  # every_n comes from params timing
        self.count = 0
        self.last = None  # (class name, score) or None

    def detect(self, bgr_image) -> tuple[str, float] | None:
        if self.count % self.every_n == 0:
            self.last = self.best(self.model.predict(bgr_image, verbose=False)[0])
        self.count += 1
        return self.last

    @staticmethod
    def best(result) -> tuple[str, float] | None:
        """The highest-scoring box whose class is one of ours, by name."""
        best = None
        boxes = result.boxes
        for cls_id, score in zip(boxes.cls.tolist(), boxes.conf.tolist(), strict=True):
            name = result.names[int(cls_id)]
            if name in OBJECT_GROUPS and (best is None or score > best[1]):
                best = (name, float(score))
        return best
