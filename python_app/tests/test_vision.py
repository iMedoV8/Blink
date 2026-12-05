# python_app/tests/test_vision.py
import dataclasses
import sqlite3
from types import SimpleNamespace

import numpy as np
from pytest import approx

from python_app.camera import Frame
from python_app.landmarks import RIGHT_EYE, blank_face
from python_app.storage.db import SCHEMA
from python_app.vision import FrameFeatures, ObjectDetector, Vision


def test_monitoring_frame_features_match_the_observations_table():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA.read_text())
    columns = {row[1] for row in conn.execute("PRAGMA table_info(observations)")}
    fields = {f.name for f in dataclasses.fields(FrameFeatures)} - {"face_visible"}
    assert fields <= columns  # every field has a column


class FakeLandmarker:
    """Pretends to be a MediaPipe landmarker: returns the result we give it."""

    def __init__(self, result):
        self.result = result

    def detect_for_video(self, image, t_ms):
        return self.result


def face_result(points_px, width=640, height=480):
    """A fake MediaPipe face result from points in pixels (MediaPipe uses 0..1 fractions)."""
    marks = [SimpleNamespace(x=x / width, y=y / height) for x, y in points_px]
    return SimpleNamespace(face_landmarks=[marks], facial_transformation_matrixes=[np.eye(4)])


NO_FACE = SimpleNamespace(face_landmarks=[], facial_transformation_matrixes=[])


def test_drowsiness_face_points_come_back_in_pixels():
    vision = Vision(FakeLandmarker(face_result([(320, 120)] * 478)))
    pts, matrix = vision.face_points(None, t_ms=0, width=640, height=480)
    assert pts.shape == (478, 2)
    assert tuple(pts[0]) == (320, 120)
    assert matrix.shape == (4, 4)


def test_drowsiness_no_face_gives_none():
    assert Vision(FakeLandmarker(NO_FACE)).face_points(None, 0, 640, 480) is None


class FakeYolo:
    """Behaves like an Ultralytics model: same boxes every time; counts the calls."""

    names = {0: "person", 39: "bottle", 67: "cell phone"}

    def __init__(self, classes, scores):
        self.calls = 0
        boxes = SimpleNamespace(cls=np.array(classes), conf=np.array(scores))
        self.result = SimpleNamespace(boxes=boxes, names=self.names)

    def predict(self, image, verbose=False):
        self.calls += 1
        return [self.result]


def test_phone_best_object_is_chosen_by_name_and_people_are_ignored():
    yolo = FakeYolo(classes=[0, 39, 67], scores=[0.99, 0.5, 0.8])
    assert ObjectDetector(yolo, every_n=1).detect(None) == ("cell phone", 0.8)


def test_phone_yolo_runs_on_every_nth_frame_and_reuses_the_answer():
    yolo = FakeYolo(classes=[39], scores=[0.6])
    detector = ObjectDetector(yolo, every_n=3)
    answers = [detector.detect(None) for _ in range(6)]
    assert yolo.calls == 2  # frames 0 and 3
    assert answers == [("bottle", 0.6)] * 6


def test_phone_nothing_of_ours_gives_none():
    assert ObjectDetector(FakeYolo([0], [0.9]), every_n=1).detect(None) is None


IMAGE = np.zeros((480, 640, 3), dtype=np.uint8)


def test_monitoring_no_face_gives_unknown_measurements_not_zeros():
    vision = Vision(FakeLandmarker(NO_FACE))
    f = vision.process(Frame(IMAGE, t_ms=100))
    assert f.face_visible is False and f.visibility == 0
    assert f.ear_avg is None and f.yaw_deg is None and f.hand_mouth_d is None


def test_monitoring_a_face_gives_its_eye_openness():
    pts = blank_face()
    p1, p2, p3, p4, p5, p6 = RIGHT_EYE
    pts[p1], pts[p4] = (300, 200), (310, 200)  # right eye 10 wide, 3 tall
    pts[p2], pts[p6], pts[p3], pts[p5] = (303, 198.5), (303, 201.5), (307, 198.5), (307, 201.5)
    f = Vision(FakeLandmarker(face_result(pts))).process(Frame(IMAGE, t_ms=100))
    assert f.face_visible and f.ear_r == approx(0.3)
    assert f.ear_l is None  # the fake left eye has width 0


def test_monitoring_process_keeps_the_bottle_with_or_without_a_face():
    objects = ObjectDetector(FakeYolo([39], [0.6]), every_n=1)
    for result, face_visible in ((face_result(blank_face()), True), (NO_FACE, False)):
        tracker = Vision(FakeLandmarker(result), objects=objects)
        f = tracker.process(Frame(IMAGE, t_ms=100))
        assert f.face_visible is face_visible
        assert f.obj_class == "bottle"
        assert f.obj_score == approx(0.6)
