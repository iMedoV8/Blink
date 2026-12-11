# python_app/camera.py
"""Frames from a camera (or anything that behaves like one), each with a monotonic t_ms."""

import time
from collections import deque
from contextlib import suppress
from dataclasses import dataclass

import numpy as np


@dataclass
class Frame:
    image: np.ndarray  # the picture, height x width x 3 (BGR colours)
    t_ms: int  # milliseconds since the camera started, monotonic


@dataclass(frozen=True)
class CameraInfo:
    index: int
    name: str
    backend: int | None = None
    builtin: bool = False


_PHONE_OR_VIRTUAL = (
    "iphone",
    "ipad",
    "continuity",
    "desk view",
    "virtual",
    "obs ",
    "epoccam",
    "camo",
    "iriun",
    "droidcam",
)
_BUILTIN_LAPTOP = ("facetime", "macbook", "built-in", "integrated", "internal", "isight")


def is_phone_or_virtual_camera(name: str) -> bool:
    low = name.lower()
    return any(token in low for token in _PHONE_OR_VIRTUAL)


def is_builtin_camera(name: str) -> bool:
    low = name.lower()
    return not is_phone_or_virtual_camera(name) and any(token in low for token in _BUILTIN_LAPTOP)


def list_cameras() -> list[CameraInfo]:
    """List available cameras from OpenCV, with a Qt Multimedia fallback for macOS."""
    import cv2

    enumerate_devices = getattr(cv2.videoio_registry, "enumerateDevices", None)
    if enumerate_devices is not None:
        devices = []
        backends = []
        with suppress(Exception):
            backends = list(cv2.videoio_registry.getCameraBackends())
        avfoundation = getattr(cv2, "CAP_AVFOUNDATION", None)
        if avfoundation is not None and avfoundation in backends:
            with suppress(Exception):
                devices = list(enumerate_devices(avfoundation))
        if not devices:
            with suppress(Exception):
                devices = list(enumerate_devices())
        if devices:
            seen: set[tuple[int, str]] = set()
            result: list[CameraInfo] = []
            for cam in devices:
                idx = int(cam.cam_idx)
                name = str(cam.cam_name)
                if (idx, name) in seen:
                    continue
                seen.add((idx, name))
                result.append(
                    CameraInfo(
                        index=idx,
                        name=name,
                        backend=int(cam.backend),
                        builtin=is_builtin_camera(name),
                    )
                )
            return result
    with suppress(Exception):
        from PySide6.QtCore import QCoreApplication
        from PySide6.QtMultimedia import QMediaDevices

        if QCoreApplication.instance() is not None:
            inputs = list(QMediaDevices.videoInputs())
            if inputs:
                return [
                    CameraInfo(
                        index=idx,
                        name=dev.description(),
                        backend=None,
                        builtin=is_builtin_camera(dev.description()),
                    )
                    for idx, dev in enumerate(inputs)
                ]
    return []


def choose_default_camera(cameras: list[CameraInfo]) -> CameraInfo | None:
    """Prefer a built-in laptop camera over Continuity/iPhone or virtual cameras."""
    for cam in cameras:
        if cam.builtin:
            return cam
    for cam in cameras:
        if not is_phone_or_virtual_camera(cam.name):
            return cam
    return cameras[0] if cameras else None


def _open_capture(cv2_mod, index: int, backend: int | None):
    if backend is not None:
        return cv2_mod.VideoCapture(index, backend)
    return cv2_mod.VideoCapture(index)


class Camera:
    def __init__(self, source, *, device_id: str = "0", device_name: str = ""):
        """source: anything with .read() -> (ok, image) and .release(), e.g. cv2.VideoCapture(0)."""
        self._source = source
        self._t0 = time.monotonic_ns()
        self._last_t_ms = -1
        self.lost = False
        self.device_id = device_id
        self.device_name = device_name

    @classmethod
    def open(cls, device: str = "auto", *, cameras: list[CameraInfo] | None = None) -> "Camera":
        """Open 'auto' (prefers built-in laptop camera), a capture index, or a camera name."""
        import cv2

        cameras = list_cameras() if cameras is None else cameras
        picked: CameraInfo | None = None
        if device == "auto":
            picked = choose_default_camera(cameras)
            if picked is None:
                source = _open_capture(cv2, 0, None)
                device_id, device_name = "0", "0"
            else:
                source = _open_capture(cv2, picked.index, picked.backend)
                device_id, device_name = str(picked.index), picked.name
        elif device.isdecimal():
            idx = int(device)
            match = next((c for c in cameras if c.index == idx), None)
            source = _open_capture(cv2, idx, match.backend if match is not None else None)
            device_id = device
            device_name = match.name if match is not None else device
        else:
            match = next((c for c in cameras if c.name == device), None)
            if match is None:
                low = device.lower()
                partials = [c for c in cameras if low in c.name.lower()]
                if len(partials) == 1:
                    match = partials[0]
            if match is None:
                raise RuntimeError(f'Camera "{device}" is unavailable.')
            source = _open_capture(cv2, match.index, match.backend)
            device_id, device_name = str(match.index), match.name
        if not source.isOpened():
            source.release()
            raise RuntimeError(f'Camera "{device}" could not be opened.')
        return cls(source, device_id=device_id, device_name=device_name)

    def read(self) -> Frame | None:
        ok, image = self._source.read()
        if not ok or image is None:  # no picture: camera unplugged or busy
            self.lost = True
            return None  # None, never a black frame: missing is missing
        self.lost = False
        t_ms = max(self.elapsed_ms(), self._last_t_ms + 1)
        self._last_t_ms = t_ms
        return Frame(image=image, t_ms=t_ms)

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
