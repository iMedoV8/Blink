# python_app/tests/test_measures.py
import math

import numpy as np
import pytest
from pytest import approx

from python_app.landmarks import (
    EAR_SIDES,
    EYE_OUTER,
    MOUTH_CORNERS,
    MOUTH_INNER,
    RIGHT_EYE,
    blank_face,
)
from python_app.measures import (
    box_point_distance,
    ear,
    ear_avg,
    extract_blendshapes,
    hand_distances,
    head_angles,
    mar,
    object_distances,
)


def eye_face(height: float):
    """A face whose right eye is 10 wide and `height` tall."""
    pts = blank_face()
    p1, p2, p3, p4, p5, p6 = RIGHT_EYE
    pts[p1], pts[p4] = (0, 0), (10, 0)
    pts[p2], pts[p6] = (3, height / 2), (3, -height / 2)
    pts[p3], pts[p5] = (7, height / 2), (7, -height / 2)
    return pts


def test_drowsiness_ear_of_a_hand_made_open_eye_is_0_3():
    assert ear(eye_face(3), RIGHT_EYE) == approx(0.3)


def test_drowsiness_ear_of_a_closed_eye_is_0():
    assert ear(eye_face(0), RIGHT_EYE) == approx(0)


def test_drowsiness_ear_of_a_broken_eye_is_none():
    assert ear(blank_face(), RIGHT_EYE) is None  # every point at (0, 0): width 0


def test_drowsiness_ear_avg_uses_whatever_eyes_exist():
    assert ear_avg(0.2, 0.4) == approx(0.3)
    assert ear_avg(None, 0.4) == approx(0.4)
    assert ear_avg(None, None) is None


def test_eating_mar_of_a_mouth_40_wide_and_20_open_is_0_5():
    pts = blank_face()
    pts[MOUTH_CORNERS[0]], pts[MOUTH_CORNERS[1]] = (0, 0), (40, 0)
    pts[MOUTH_INNER[0]], pts[MOUTH_INNER[1]] = (20, -10), (20, 10)
    assert mar(pts) == approx(0.5)


def test_eating_mar_without_a_mouth_is_none():
    assert mar(blank_face()) is None


def rotation(yaw=0.0, pitch=0.0, roll=0.0) -> np.ndarray:
    """A 4x4 matrix for a known head turn in degrees (roll, then yaw, then pitch axes)."""
    y, p, r = (math.radians(a) for a in (yaw, -pitch, roll))
    rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    m = np.eye(4)
    m[:3, :3] = rz @ ry @ rx  # @ multiplies matrices
    return m


@pytest.mark.parametrize("yaw, pitch, roll", [(30, 0, 0), (0, 20, 0), (0, 0, 10), (30, -15, 5)])
def test_distraction_head_angles_recover_a_known_turn(yaw, pitch, roll):
    assert head_angles(rotation(yaw, pitch, roll)) == approx((yaw, pitch, roll), abs=1e-6)


def test_distraction_looking_up_gives_positive_pitch():
    diagonal = math.sqrt(0.5)
    transform = np.eye(4)
    transform[1:3, 1:3] = [[diagonal, diagonal], [-diagonal, diagonal]]
    assert (transform[:3, :3] @ np.array([0, 0, 1]))[1] > 0
    assert head_angles(transform)[1] > 0


def test_distraction_turning_to_the_drivers_left_gives_positive_yaw():
    diagonal = math.sqrt(0.5)
    transform = np.eye(4)
    transform[:3, :3] = [[diagonal, 0, diagonal], [0, 1, 0], [-diagonal, 0, diagonal]]
    assert (transform[:3, :3] @ np.array([0, 0, 1]))[0] > 0
    assert head_angles(transform)[0] > 0


def test_phone_hand_distances_are_in_eye_distances():
    face = blank_face()
    face[EYE_OUTER[0]], face[EYE_OUTER[1]] = (0, 0), (10, 0)  # eyes 10 apart
    face[MOUTH_INNER[0]], face[MOUTH_INNER[1]] = (5, 8), (5, 12)  # mouth centre (5, 10)
    face[EAR_SIDES[0]], face[EAR_SIDES[1]] = (-2, 0), (12, 0)
    hand = np.full((21, 2), (5.0, 14.0))  # every hand point at (5, 14)
    mouth_d, ear_d = hand_distances(face, [hand])
    assert mouth_d == approx(0.4)  # 4 pixels / 10
    assert ear_d == approx(math.hypot(7, 14) / 10)


def test_phone_no_hand_or_no_face_gives_none():
    assert hand_distances(blank_face(), []) == (None, None)
    assert hand_distances(None, [np.zeros((21, 2))]) == (None, None)


def test_eating_hand_mouth_d_uses_the_closest_hand_point_not_only_fingertips():
    face = blank_face()
    face[EYE_OUTER[0]], face[EYE_OUTER[1]] = (0, 0), (10, 0)
    face[MOUTH_INNER[0]], face[MOUTH_INNER[1]] = (5, 8), (5, 12)
    hand = np.full((21, 2), (5.0, 40.0))  # 30 pixels from the mouth centre
    hand[0] = (5, 11)  # wrist is 1 pixel from the mouth centre
    mouth_d, _ = hand_distances(face, [hand])
    assert mouth_d == approx(0.1)


def test_phone_box_point_distance_zero_when_overlapping_and_scaled_by_eye_dist():
    assert box_point_distance((10, 10, 30, 30), (20, 20), eye_dist=10.0) == approx(0.0)
    assert box_point_distance((10, 10, 30, 30), (33, 34), eye_dist=10.0) == approx(0.5)
    assert box_point_distance((10, 10, 30, 30), (20, 20), eye_dist=0.0) is None
    assert box_point_distance(None, (20, 20), eye_dist=10.0) is None


def test_drinking_object_distances_picks_bottle_near_mouth_over_desk_bottle():
    face = blank_face()
    face[EYE_OUTER[0]], face[EYE_OUTER[1]] = (0, 0), (10, 0)  # eye_dist = 10
    face[MOUTH_INNER[0]], face[MOUTH_INNER[1]] = (5, 8), (5, 12)  # mouth = (5, 10)
    face[EAR_SIDES[0]], face[EAR_SIDES[1]] = (-2, 0), (12, 0)
    detections = [
        ("cup", 0.90, (50, 50, 70, 80)),  # far desk bottle (d > 5.0)
        ("cup", 0.45, (2, 8, 8, 18)),  # bottle touching mouth (d = 0.0)
        ("phone", 0.70, (14, -2, 20, 6)),  # phone 2 px from right ear (12, 0) -> d = 0.2
    ]
    out = object_distances(face, [np.array([[14.0, 8.0], [20.0, 12.0]])], detections)
    assert out["cup"] == approx((0.45, 0.0, 0.6))
    assert out["phone"] == approx((0.70, 0.2, 0.2))
    assert "food" not in out


def test_classify_extract_blendshapes_returns_gaze_jaw_and_pucker():
    from types import SimpleNamespace

    cats = [
        SimpleNamespace(category_name="eyeLookDownLeft", score=0.6),
        SimpleNamespace(category_name="eyeLookDownRight", score=0.8),
        SimpleNamespace(category_name="eyeLookOutLeft", score=0.5),
        SimpleNamespace(category_name="eyeLookInRight", score=0.7),
        SimpleNamespace(category_name="eyeLookInLeft", score=0.1),
        SimpleNamespace(category_name="eyeLookOutRight", score=0.2),
        SimpleNamespace(category_name="jawOpen", score=0.42),
        SimpleNamespace(category_name="mouthPucker", score=0.31),
        SimpleNamespace(category_name="mouthFunnel", score=0.55),
    ]
    assert extract_blendshapes(cats) == approx((0.7, 0.6, 0.42, 0.55))
    assert extract_blendshapes(None) == (None, None, None, None)
    assert extract_blendshapes([]) == (None, None, None, None)
