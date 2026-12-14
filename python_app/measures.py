# python_app/measures.py
"""Pure maths on face and hand points. No cut-offs here: those come from R."""

import math

import numpy as np

from python_app.landmarks import EAR_SIDES, EYE_OUTER, MOUTH_CORNERS, MOUTH_INNER


def dist(a: np.ndarray, b: np.ndarray) -> float:
    """Straight-line distance between two points."""
    return float(np.linalg.norm(a - b))


def ear(points: np.ndarray, eye: tuple[int, ...]) -> float | None:
    """Eye Aspect Ratio for one eye. `eye` holds the six point numbers p1..p6."""
    p1, p2, p3, p4, p5, p6 = (points[i] for i in eye)
    width = dist(p1, p4)
    if width == 0:  # a broken face: no answer rather than a wrong one
        return None
    return (dist(p2, p6) + dist(p3, p5)) / (2 * width)


def ear_avg(left: float | None, right: float | None) -> float | None:
    """Mean of both eyes; the one that exists if only one is valid; None if neither."""
    valid = [e for e in (left, right) if e is not None]
    return sum(valid) / len(valid) if valid else None


def mar(points: np.ndarray) -> float | None:
    """Mouth opening: the inner-lip gap divided by the mouth width."""
    width = dist(points[MOUTH_CORNERS[0]], points[MOUTH_CORNERS[1]])
    if width == 0:
        return None
    return dist(points[MOUTH_INNER[0]], points[MOUTH_INNER[1]]) / width


def head_angles(transform: np.ndarray) -> tuple[float, float, float]:
    """(yaw, pitch, roll) in degrees from MediaPipe's 4x4 facial transformation matrix."""
    r = transform[:3, :3]
    # MediaPipe: x right, y up, z toward the camera; looking up is a negative turn about x,
    # and design.md section 9 wants it positive.
    pitch = -math.degrees(math.atan2(r[2, 1], r[2, 2]))
    yaw = math.degrees(math.atan2(-r[2, 0], math.hypot(r[2, 1], r[2, 2])))
    roll = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return yaw, pitch, roll


def hand_distances(face, hands) -> tuple[float | None, float | None]:
    """(hand_mouth_d, hand_ear_d) in eye-distances; (None, None) without a face or a hand."""
    if face is None or not hands:
        return None, None
    eye_dist = dist(face[EYE_OUTER[0]], face[EYE_OUTER[1]])
    if eye_dist == 0:
        return None, None
    mouth = (face[MOUTH_INNER[0]] + face[MOUTH_INNER[1]]) / 2
    mouth_d = min(dist(p, mouth) for hand in hands for p in hand)
    ear_d = min(dist(p, face[side]) for hand in hands for p in hand for side in EAR_SIDES)
    return mouth_d / eye_dist, ear_d / eye_dist


def box_point_distance(
    box_xyxy: tuple[float, float, float, float] | None,
    point: np.ndarray | tuple[float, float],
    eye_dist: float,
) -> float | None:
    """Shortest distance from `point` to axis-aligned box `(x1, y1, x2, y2)` in eye-distances."""
    if box_xyxy is None or eye_dist <= 0:
        return None
    x1, y1, x2, y2 = box_xyxy
    px, py = float(point[0]), float(point[1])
    dx = max(x1 - px, 0.0, px - x2)
    dy = max(y1 - py, 0.0, py - y2)
    return math.hypot(dx, dy) / eye_dist


def box_gap(
    box: tuple[float, float, float, float],
    other: tuple[float, float, float, float],
) -> float:
    """Shortest distance in pixels between two axis-aligned boxes; 0 when they touch."""
    dx = max(other[0] - box[2], 0.0, box[0] - other[2])
    dy = max(other[1] - box[3], 0.0, box[1] - other[3])
    return math.hypot(dx, dy)


def object_distances(
    face: np.ndarray | None,
    hands: list[np.ndarray],
    detections: list[tuple[str, float, tuple[float, float, float, float] | None]],
) -> dict[str, tuple[float, float | None, float | None]]:
    """Per group ('phone', 'cup', 'food'): (score, distance to the face, distance to a hand).

    Distances are in eye-distances. The face point is the mouth for cups and food, and the
    nearest of mouth, ears and eyes for phones. When a group has several boxes the one with
    the highest score x nearness wins, so a bottle on the desk cannot hide one at the mouth.
    """
    eye_dist = 0.0 if face is None else dist(face[EYE_OUTER[0]], face[EYE_OUTER[1]])
    anchors: dict[str, tuple[np.ndarray, ...]] = {}
    if eye_dist > 0:
        mouth = (face[MOUTH_INNER[0]] + face[MOUTH_INNER[1]]) / 2
        eyes = (face[EYE_OUTER[0]] + face[EYE_OUTER[1]]) / 2
        anchors = {
            "phone": (mouth, face[EAR_SIDES[0]], face[EAR_SIDES[1]], eyes),
            "cup": (mouth,),
            "food": (mouth,),
        }
    hand_boxes = [(*h.min(axis=0), *h.max(axis=0)) for h in hands]

    best: dict[str, tuple[float, float, float | None, float | None]] = {}
    for group, score, box in detections:
        face_d = hand_d = None
        if box is not None and eye_dist > 0:
            face_d = min(box_point_distance(box, a, eye_dist) for a in anchors[group])
            hand_d = min((box_gap(box, h) / eye_dist for h in hand_boxes), default=None)
        near = [d for d in (face_d, hand_d) if d is not None]
        rank = score * math.exp(-min(near)) if near else score
        if group not in best or rank > best[group][0]:
            best[group] = (rank, float(score), face_d, hand_d)
    return {g: row[1:] for g, row in best.items()}


def extract_blendshapes(
    blendshapes,
) -> tuple[float | None, float | None, float | None, float | None]:
    """Map MediaPipe's 52 face blendshapes to (gaze_down, gaze_side, jaw_open, mouth_pucker)."""
    if not blendshapes:
        return None, None, None, None
    if isinstance(blendshapes, dict):
        scores = {str(k): float(v) for k, v in blendshapes.items()}
    else:
        scores = {str(c.category_name): float(c.score) for c in blendshapes}

    gaze_down: float | None = None
    if "eyeLookDownLeft" in scores and "eyeLookDownRight" in scores:
        gaze_down = 0.5 * (scores["eyeLookDownLeft"] + scores["eyeLookDownRight"])

    gaze_side: float | None = None
    side_keys = ("eyeLookOutLeft", "eyeLookInRight", "eyeLookInLeft", "eyeLookOutRight")
    if all(k in scores for k in side_keys):
        left_look = 0.5 * (scores["eyeLookOutLeft"] + scores["eyeLookInRight"])
        right_look = 0.5 * (scores["eyeLookInLeft"] + scores["eyeLookOutRight"])
        gaze_side = max(left_look, right_look)

    jaw_open = scores.get("jawOpen")
    pucker_vals = [scores[k] for k in ("mouthPucker", "mouthFunnel") if k in scores]
    mouth_pucker = max(pucker_vals) if pucker_vals else None
    return gaze_down, gaze_side, jaw_open, mouth_pucker
