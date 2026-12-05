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
