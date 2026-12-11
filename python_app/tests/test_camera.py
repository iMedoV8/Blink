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
