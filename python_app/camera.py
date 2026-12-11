# python_app/camera.py
"""Frames from a camera (or anything that behaves like one), each with a monotonic t_ms."""

import time
from collections import deque
from dataclasses import dataclass

import numpy as np


@dataclass
class Frame:
    image: np.ndarray  # the picture, height x width x 3 (BGR colours)
    t_ms: int  # milliseconds since the camera started, monotonic


class Camera:
    def __init__(self, source):
        """source: anything with .read() -> (ok, image) and .release(), e.g. cv2.VideoCapture(0)."""
        self._source = source
        self._t0 = time.monotonic_ns()
        self.lost = False

    @classmethod
    def open(cls, device: str = "0") -> "Camera":
        """Open a capture index or an exact name from OpenCV's camera list."""
        import cv2

        if device.isdecimal():
            source = cv2.VideoCapture(int(device))
        else:
            enumerate_devices = getattr(cv2.videoio_registry, "enumerateDevices", None)
            if enumerate_devices is None:
                raise RuntimeError("This OpenCV version needs a numeric --camera-device index.")
            for camera in enumerate_devices():
                if camera.cam_name == device:
                    source = cv2.VideoCapture(camera.cam_idx, camera.backend)
                    break
            else:
                raise RuntimeError(f'Camera "{device}" is unavailable.')
        if not source.isOpened():
            source.release()
            raise RuntimeError(f'Camera "{device}" could not be opened.')
        return cls(source)

    def read(self) -> Frame | None:
        ok, image = self._source.read()
        if not ok or image is None:  # no picture: camera unplugged or busy
            self.lost = True
            return None  # None, never a black frame: missing is missing
        self.lost = False
        return Frame(image=image, t_ms=self.elapsed_ms())

    def elapsed_ms(self) -> int:
        """The capture clock keeps running when no picture is available."""
        return (time.monotonic_ns() - self._t0) // 1_000_000

    def close(self) -> None:
        self._source.release()


class FpsCounter:
    """Frames per second over the last second (shown in the status bar)."""

    def __init__(self):
        self._times = deque()  # t_ms of recent frames, oldest first

    def tick(self, t_ms: int) -> float:
        self._times.append(t_ms)
        while t_ms - self._times[0] >= 1000:  # keep only the last second
            self._times.popleft()
        return float(len(self._times))
