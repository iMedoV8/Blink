# python_app/vision.py
"""Turns one camera frame into numbers. Wraps MediaPipe and YOLO so nothing else touches them."""

from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

from python_app.landmarks import FACE_OVERLAY_INDICES, LEFT_EYE, RIGHT_EYE
from python_app.measures import (
    ear,
    ear_avg,
    extract_blendshapes,
    hand_distances,
    head_angles,
    mar,
    object_distances,
)

# YOLO class names Blink cares about, and the group each belongs to. The App and Model leads
# use the same table to turn detections into phone, cup and food proximities.
OBJECT_GROUPS = {
    "cell phone": "phone",
    "cup": "cup",
    "bottle": "cup",
    "wine glass": "cup",
    "banana": "food",
    "apple": "food",
    "sandwich": "food",
    "orange": "food",
    "hot dog": "food",
    "pizza": "food",
    "donut": "food",
    "cake": "food",
    "bowl": "food",
    "fork": "food",
    "spoon": "food",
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
    gaze_down: float | None = None
    gaze_side: float | None = None
    jaw_open: float | None = None
    mouth_pucker: float | None = None
    phone_score: float | None = None
    phone_face_d: float | None = None
    phone_hand_d: float | None = None
    cup_score: float | None = None
    cup_mouth_d: float | None = None
    food_score: float | None = None
    food_mouth_d: float | None = None

    @classmethod
    def missing(
        cls,
        t_ms: int,
        obj_class=None,
        obj_score=None,
        *,
        phone_score: float | None = None,
        cup_score: float | None = None,
        food_score: float | None = None,
    ) -> "FrameFeatures":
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
            phone_score=phone_score,
            cup_score=cup_score,
            food_score=food_score,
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
    def create(
        cls,
        model_dir="python_app/models",
        yolo_every_n=1,
        yolo_conf: float | None = None,
        hand_conf: float | None = None,
    ):
        """Load the local MediaPipe and YOLO model files."""
        model_dir = Path(model_dir)
        for filename in ("face_landmarker.task", "hand_landmarker.task", "yolo26n.pt"):
            if not (model_dir / filename).is_file():
                raise FileNotFoundError(f"Local model file required: {model_dir / filename}")

        import torch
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
                output_face_blendshapes=True,
            )
        )
        hand_kwargs: dict[str, object] = {
            "base_options": base("hand_landmarker.task"),
            "running_mode": mp_vision.RunningMode.VIDEO,
            "num_hands": 2,
        }
        if hand_conf is not None:
            hand_kwargs["min_hand_detection_confidence"] = float(hand_conf)
            hand_kwargs["min_hand_presence_confidence"] = float(hand_conf)
            hand_kwargs["min_tracking_confidence"] = float(hand_conf)
        hands = mp_vision.HandLandmarker.create_from_options(
            mp_vision.HandLandmarkerOptions(**hand_kwargs)
        )
        device = "mps" if torch.backends.mps.is_available() else None  # the Mac GPU, else default
        objects = ObjectDetector(
            YOLO(model_dir / "yolo26n.pt"), yolo_every_n, conf=yolo_conf, device=device
        )
        return cls(face, hands, objects)

    def face_detection(self, mp_image, t_ms: int, width: int, height: int):
        """(478x2 points in pixels, 4x4 matrix, 4 blendshapes), or None when no face is found."""
        result = self.face.detect_for_video(mp_image, t_ms)
        if not result.face_landmarks:
            return None
        pts = np.array([(p.x * width, p.y * height) for p in result.face_landmarks[0]])
        raw_bs = getattr(result, "face_blendshapes", None)
        blendshapes = extract_blendshapes(raw_bs[0] if raw_bs else None)
        return pts, np.asarray(result.facial_transformation_matrixes[0]), blendshapes

    def face_points(self, mp_image, t_ms: int, width: int, height: int):
        """(478 x 2 points in pixels, 4 x 4 head matrix), or None when no face is found."""
        detected = self.face_detection(mp_image, t_ms, width, height)
        if detected is None:
            return None
        pts, matrix, _ = detected
        return pts, matrix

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
        face = self.face_detection(image, frame.t_ms, w, h)
        hands = self.hand_points(image, frame.t_ms, w, h)
        detections: list[tuple[str, float, tuple[float, float, float, float] | None]] = []
        if self.objects is not None:
            if hasattr(self.objects, "detect_all"):
                detections = self.objects.detect_all(frame.image)
            else:
                obj = self.objects.detect(frame.image)
                if obj is not None:
                    detections = [(obj[0], obj[1], None)]

        top = max(detections, key=lambda d: d[1]) if detections else None
        obj_class, obj_score = (top[0], top[1]) if top else (None, None)
        grouped = [(OBJECT_GROUPS[name], score, box) for name, score, box in detections]

        if face is None:
            by_group = object_distances(None, [], grouped)
            return FrameFeatures.missing(
                frame.t_ms,
                obj_class,
                obj_score,
                phone_score=by_group["phone"][0] if "phone" in by_group else None,
                cup_score=by_group["cup"][0] if "cup" in by_group else None,
                food_score=by_group["food"][0] if "food" in by_group else None,
            )

        pts, matrix, (gaze_down, gaze_side, jaw_open, mouth_pucker) = face
        normalized = (pts[FACE_OVERLAY_INDICES, :] / (w, h)).clip(0.0, 1.0).tolist()
        self.last_face_points = tuple((x, y) for x, y in normalized)
        left, right = ear(pts, LEFT_EYE), ear(pts, RIGHT_EYE)
        yaw, pitch, roll = head_angles(matrix)
        mouth_d, ear_d = hand_distances(pts, hands)
        by_group = object_distances(pts, hands, grouped)
        phone_score, phone_face_d, phone_hand_d = by_group.get("phone", (None, None, None))
        cup_score, cup_mouth_d, _ = by_group.get("cup", (None, None, None))
        food_score, food_mouth_d, _ = by_group.get("food", (None, None, None))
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
            gaze_down=gaze_down,
            gaze_side=gaze_side,
            jaw_open=jaw_open,
            mouth_pucker=mouth_pucker,
            phone_score=phone_score,
            phone_face_d=phone_face_d,
            phone_hand_d=phone_hand_d,
            cup_score=cup_score,
            cup_mouth_d=cup_mouth_d,
            food_score=food_score,
            food_mouth_d=food_mouth_d,
        )


class ObjectDetector:
    """YOLO on every Nth frame; the last answer is reused in between (YOLO is slow)."""

    def __init__(self, model, every_n: int, conf: float | None = None, device=None):
        self.model, self.every_n = model, every_n  # every_n and conf come from params timing
        self.options = {k: v for k, v in (("conf", conf), ("device", device)) if v is not None}
        self.count = 0
        self.last_all: list[tuple[str, float, tuple[float, float, float, float] | None]] = []

    def detect_all(
        self, bgr_image
    ) -> list[tuple[str, float, tuple[float, float, float, float] | None]]:
        if self.count % self.every_n == 0:
            self.last_all = self.extract_all(
                self.model.predict(bgr_image, verbose=False, **self.options)[0]
            )
        self.count += 1
        return list(self.last_all)

    def detect(self, bgr_image) -> tuple[str, float] | None:
        found = self.detect_all(bgr_image)
        return max(((n, s) for n, s, _ in found), key=lambda d: d[1], default=None)

    @staticmethod
    def extract_all(
        result,
    ) -> list[tuple[str, float, tuple[float, float, float, float] | None]]:
        """Every box whose class is one of ours, with (name, score, xyxy_or_none)."""
        boxes = result.boxes
        cls_list = boxes.cls.tolist()
        conf_list = boxes.conf.tolist()
        raw_xyxy = getattr(boxes, "xyxy", None)
        xyxy_list = raw_xyxy.tolist() if raw_xyxy is not None else [None] * len(cls_list)
        found: list[tuple[str, float, tuple[float, float, float, float] | None]] = []
        for cls_id, score, box in zip(cls_list, conf_list, xyxy_list, strict=True):
            name = result.names[int(cls_id)]
            if name in OBJECT_GROUPS:
                coords = (
                    (float(box[0]), float(box[1]), float(box[2]), float(box[3]))
                    if box is not None
                    else None
                )
                found.append((name, float(score), coords))
        return found
