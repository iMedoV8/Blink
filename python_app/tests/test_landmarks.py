# python_app/tests/test_landmarks.py
from python_app.landmarks import N_POINTS, RIGHT_EYE, blank_face


def test_monitoring_blank_face_has_one_row_per_point():
    pts = blank_face()
    assert pts.shape == (N_POINTS, 2)
    assert len(RIGHT_EYE) == 6
