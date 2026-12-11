# python_app/tests/test_camera.py
import numpy as np

from python_app.camera import Camera, FpsCounter


class FakeSource:
    """Behaves like cv2.VideoCapture: hands out the images we give it."""

    def __init__(self, frames):  # a list of images, or None for "no picture"
        self.frames = list(frames)

    def read(self):
        img = self.frames.pop(0)
        return (img is not None), img

    def release(self):
        pass


def test_monitoring_camera_loss_returns_none_and_sets_lost():
    cam = Camera(FakeSource([np.zeros((4, 4, 3)), None]))
    assert cam.read() is not None
    assert cam.read() is None and cam.lost


def test_monitoring_fps_counts_the_frames_of_the_last_second():
    fps = FpsCounter()
    for t in range(0, 2000, 100):  # 10 frames per second for 2 seconds
        value = fps.tick(t)
    assert value == 10


def test_monitoring_camera_open_reports_the_device_when_capture_cannot_open(monkeypatch):
    import cv2
    import pytest

    released = []

    class UnavailableSource:
        def isOpened(self):
            return False

        def release(self):
            released.append(True)

    monkeypatch.setattr(cv2, "VideoCapture", lambda _index: UnavailableSource())
    with pytest.raises(RuntimeError, match="Camera.*42.*could not be opened"):
        Camera.open("42")
    assert released == [True]


def test_monitoring_auto_camera_prefers_builtin_laptop_over_iphone(monkeypatch):
    import cv2

    from python_app import camera as camera_mod
    from python_app.camera import CameraInfo, choose_default_camera, is_builtin_camera

    cameras = [
        CameraInfo(index=0, name="Ahmed's iPhone Camera", backend=None, builtin=False),
        CameraInfo(
            index=1,
            name="FaceTime HD Camera",
            backend=None,
            builtin=is_builtin_camera("FaceTime HD Camera"),
        ),
    ]
    assert choose_default_camera(cameras) == cameras[1]

    opened = []

    class AvailableSource(FakeSource):
        def isOpened(self):
            return True

    def fake_capture(index, *_args):
        opened.append(index)
        return AvailableSource([])

    monkeypatch.setattr(camera_mod, "list_cameras", lambda: cameras)
    monkeypatch.setattr(cv2, "VideoCapture", fake_capture)
    cam = Camera.open("auto")
    assert opened == [1]
    assert cam.device_id == "1" and cam.device_name == "FaceTime HD Camera"

    partial = Camera.open("FaceTime")
    assert opened == [1, 1] and partial.device_name == "FaceTime HD Camera"


def test_monitoring_camera_open_by_index_uses_discovered_backend(monkeypatch):
    import cv2

    from python_app import camera as camera_mod
    from python_app.camera import CameraInfo

    cameras = [
        CameraInfo(index=0, name="iPhone Camera", backend=1200, builtin=False),
        CameraInfo(index=1, name="FaceTime HD Camera", backend=1200, builtin=True),
    ]
    opened = []

    class AvailableSource(FakeSource):
        def isOpened(self):
            return True

    def fake_capture(*args):
        opened.append(args)
        return AvailableSource([])

    monkeypatch.setattr(camera_mod, "list_cameras", lambda: cameras)
    monkeypatch.setattr(cv2, "VideoCapture", fake_capture)
    cam = Camera.open("1")
    assert opened == [(1, 1200)]
    assert cam.device_id == "1" and cam.device_name == "FaceTime HD Camera"


def test_monitoring_camera_read_is_strictly_monotonic(monkeypatch):
    from python_app import camera as camera_mod

    monkeypatch.setattr(camera_mod.time, "monotonic_ns", lambda: 1_000_000_000)
    cam = Camera(FakeSource([np.zeros((4, 4, 3)), np.zeros((4, 4, 3)), np.zeros((4, 4, 3))]))
    times = [cam.read().t_ms for _ in range(3)]
    assert times == [0, 1, 2]
