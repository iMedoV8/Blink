# python_app/tests/test_measures.py
import math

import numpy as np
import pytest
from pytest import approx

from python_app.landmarks import MOUTH_CORNERS, MOUTH_INNER, RIGHT_EYE, blank_face
from python_app.measures import ear, ear_avg, head_angles, mar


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
