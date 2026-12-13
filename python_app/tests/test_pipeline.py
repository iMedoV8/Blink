import sys
from collections import deque
from contextlib import closing
from datetime import UTC, datetime
from types import SimpleNamespace

import cv2
import pytest
from PySide6.QtWidgets import QApplication, QMessageBox

from python_app import main
from python_app.camera import Frame
from python_app.detector import Pipeline
from python_app.storage.db import connect, export_brief_csv, init_db, start_session
from python_app.vision import FrameFeatures, Vision

PARAMS = {  # hand-made for the test: the share of closed-eye frames pushes Drowsy up
    "params_version": "test",
    "calibrated": False,
    "states": ["Normal", "Drowsy"],
    "population": {
        "ear_threshold": 0.2,
        "ear_open_mu": 0.3,
        "ear_open_sd": 0.05,
        "yaw_mu": 0,
        "yaw_sd": 5,
        "pitch_mu": 0,
        "pitch_sd": 5,
    },
    "features": {
        "names": ["closed_frac"],
        "center": [0],
        "scale": [1],
        "fill": {"hand_mouth_near": 0, "hand_ear_near": 0},
    },
    "model": {"intercept": [0, -5], "coefficients": [[0], [10]]},
    "events": {"enter_prob": 0.6, "exit_prob": 0.4, "min_event_ms": 1000},
    "alerts": {
        "warning_after_ms": 1500,
        "critical_after_ms": 4000,
        "sleeping_after_ms": 6000,  # Keep these scripted closures on the ordinary cooldown path.
        "critical_states": ["Drowsy"],
        "cooldown_ms": 10000,
    },
    "timing": {
        "window_ms": 1000,
        "memory_ms": 3000,
        "hand_conf": 0.35,
        "yolo_conf": 0.15,
        "step_ms": 500,
        "observation_hz": 10,
        "yolo_every_n_frames": 6,
        "visibility_floor": 0.5,
    },
    "head_pose_z": 2.58,
}


def frame(t_ms, ear=None):
    """A scripted frame with the eyes at `ear`, or no face at all when ear is None."""
    if ear is None:
        return FrameFeatures(t_ms, False, 0.0, *[None] * 11)
    return FrameFeatures(
        t_ms, True, 1.0, ear, ear, ear, 0.1, 0.0, 0.0, 0.0, None, None, None, None, gaze_down=0.12
    )


def script():
    for t in range(0, 8000, 100):  # 8 seconds at 10 frames per second
        if t < 1000 or 4000 <= t < 6000:
            yield frame(t, ear=0.3)  # eyes open
        elif t < 4000:
            yield frame(t, ear=0.1)  # eyes closed for 3 seconds
        else:
            yield frame(t)  # no face for 2 seconds


def test_monitoring_smoke_closed_eyes_then_no_face(tmp_path):
    conn = connect(init_db(tmp_path / "smoke.sqlite"))
    start_session(conn, "S0001", "demo", params_version="test")
    pipe = Pipeline(PARAMS, "S0001", datetime(2027, 3, 1, 10, 0, tzinfo=UTC))
    for f in script():
        pipe.step(f)
    pipe.stop(8000)
    pipe.flush(conn)
    events = conn.execute("SELECT behavior, end_t_ms, incomplete FROM events").fetchall()
    assert len(events) == 1
    assert events[0][0] == "Drowsy" and events[0][1] is not None and events[0][2] == 0
    n, nulls = conn.execute(
        "SELECT COUNT(*), SUM(ear_avg IS NULL) FROM observations"
        " WHERE primary_state = 'Unknown' AND t_ms >= 6500"
    ).fetchone()
    assert n > 0 and n == nulls  # Unknown rows keep NULL, never 0
    assert export_brief_csv(conn, tmp_path / "brief.csv") == 1


def test_classify_missing_face_is_unknown_between_model_steps(tmp_path):
    pipe = Pipeline(PARAMS, "S0001", datetime(2027, 3, 1, 10, 0, tzinfo=UTC))
    for t in range(0, 3500, 100):
        pipe.step(frame(t, ear=0.1))
    visible = pipe.step(frame(3500, ear=0.1))
    assert visible.state == "Drowsy"
    assert visible.probs is not None

    hidden = pipe.step(frame(3600))
    assert hidden.state == "Unknown"
    assert hidden.probs is None
    assert hidden.alert_level == visible.alert_level == "WARNING"
    assert not hidden.play_sound and not hidden.opened

    recovered = pipe.step(frame(3700, ear=0.1))
    assert recovered.state == visible.state
    assert recovered.probs == visible.probs

    with closing(connect(init_db(tmp_path / "missing-face.sqlite"))) as conn:
        start_session(conn, "S0001", "demo", params_version="test")
        pipe.flush(conn)
        row = conn.execute(
            "SELECT primary_state, alert_level, p_normal, p_drowsy, p_distracted,"
            " p_phone, p_eating, p_drinking FROM observations WHERE t_ms = 3600"
        ).fetchone()
    assert row == ("Unknown", "WARNING", None, None, None, None, None, None)


def test_monitoring_worker_starts_session_and_writes_observations(tmp_path, monkeypatch):
    class FakeCamera:
        def __init__(self):
            self.frames = deque(Frame(image=None, t_ms=t) for t in (0, 1000, 1100))
            self.closed = False

        def read(self):
            return self.frames.popleft()

        def close(self):
            self.closed = True

    class FakeVision:
        def process(self, camera_frame):
            return frame(camera_frame.t_ms, ear=0.3)

    db_path = tmp_path / "worker.sqlite"
    pipe = Pipeline(PARAMS, "S0001", datetime(2027, 3, 1, 10, 0, tzinfo=UTC))
    camera = FakeCamera()
    worker = main.Worker(
        lambda: camera,
        FakeVision,
        pipe,
        db_path,
        {
            "session_type": "study",
            "participant": "P01",
            "lighting": "dim",
            "camera_angle": "side",
            "params_version": "test",
        },
    )
    monkeypatch.setattr(worker, "isInterruptionRequested", lambda: not camera.frames)
    assert not db_path.exists()
    worker.on_action("start")
    worker.run()

    with closing(connect(db_path)) as conn:
        session = conn.execute(
            "SELECT session_type, participant_code, lighting, camera_angle, params_version,"
            " valid_seconds, ended_utc FROM sessions WHERE session_id = ?",
            (worker.pipeline.session_id,),
        ).fetchone()
        observations = conn.execute(
            "SELECT t_ms, primary_state FROM observations WHERE session_id = ? ORDER BY t_ms",
            (worker.pipeline.session_id,),
        ).fetchall()
    assert session[:6] == ("study", "P01", "dim", "side", "test", 1.1)
    assert session[6] is not None
    assert observations == [(0, "Normal"), (1000, "Normal"), (1100, "Normal")]
    assert camera.closed


@pytest.mark.parametrize("failed_factory", ["vision", "camera"])
def test_monitoring_worker_reports_startup_failure_without_opening_a_session(
    tmp_path, failed_factory
):
    def unavailable():
        raise RuntimeError("device unavailable")

    def unexpected_camera():
        pytest.fail("The camera must stay closed when vision startup fails")

    db_path = tmp_path / "startup.sqlite"
    pipe = Pipeline(PARAMS, "S0001", datetime(2027, 3, 1, 10, 0, tzinfo=UTC))
    worker = main.Worker(
        unavailable if failed_factory == "camera" else unexpected_camera,
        unavailable if failed_factory == "vision" else object,
        pipe,
        db_path,
        {
            "session_type": "demo",
            "participant": None,
            "lighting": None,
            "camera_angle": None,
            "params_version": "test",
        },
    )
    results, statuses = [], []
    worker.result.connect(results.append)
    worker.status.connect(lambda kind, message: statuses.append((kind, message)))
    worker.run()

    with closing(connect(db_path)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM sessions").fetchone() == (0,)
    assert results == []
    assert [kind for kind, _ in statuses] == [
        "starting",
        "vision_failed" if failed_factory == "vision" else "camera_lost",
    ]
    assert "device unavailable" in statuses[-1][1]


def test_monitoring_main_without_params_shows_uncalibrated_and_detects_nothing(
    tmp_path, monkeypatch
):
    dialogs = []

    def unexpected_start(*args, **kwargs):
        pytest.fail("Missing params must keep the worker, camera, and vision stopped")

    def record_dialog(window, title, message):
        dialogs.append((window, title, message))

    app = QApplication.instance() or QApplication([])
    db_path = tmp_path / "uncalibrated.sqlite"
    monkeypatch.setattr(sys, "argv", ["blink"])
    monkeypatch.setattr(main, "PARAMS_FILE", tmp_path / "missing.json")
    monkeypatch.setattr(main, "DEFAULT_DB", db_path)
    monkeypatch.setattr(main, "QApplication", lambda _args: app)
    monkeypatch.setattr(QApplication, "exec", lambda self: 17)
    monkeypatch.setattr(QMessageBox, "information", record_dialog)
    monkeypatch.setattr(main, "Worker", unexpected_start)
    monkeypatch.setattr(cv2, "VideoCapture", unexpected_start)
    monkeypatch.setattr(Vision, "create", unexpected_start)

    assert main.main() == 17
    [(window, title, message)] = dialogs
    assert title == "Blink"
    assert message == main.DISCLAIMER
    assert window.badge.text() == "UNCALIBRATED"
    assert "UNCALIBRATED: no params file" in window.uncalibrated.reason.text()
    assert window.mode == "no_params"
    assert window.state_card.text() == "Unknown"
    assert not window.bars
    assert not db_path.exists()
    window.close()


def test_monitoring_live_opens_the_named_camera_when_the_phone_comes_first(monkeypatch):
    camera_name = "MacBook Air Camera"
    devices = [
        SimpleNamespace(cam_name="iPhone Camera", cam_idx=0, backend=cv2.CAP_AVFOUNDATION),
        SimpleNamespace(cam_name=camera_name, cam_idx=1, backend=cv2.CAP_AVFOUNDATION),
    ]
    images = {0: object(), 1: object()}
    app = QApplication.instance() or QApplication([])
    monkeypatch.setattr(sys, "argv", ["blink", "--camera-device", camera_name])
    monkeypatch.setattr(main, "QApplication", lambda _args: app)
    monkeypatch.setattr(QApplication, "exec", lambda self: 0)
    monkeypatch.setattr(QMessageBox, "information", lambda *args: None)
    monkeypatch.setattr(main, "load_params", lambda _path: (PARAMS, "CALIBRATED"))
    monkeypatch.setattr(cv2.videoio_registry, "enumerateDevices", lambda: devices, raising=False)
    monkeypatch.setattr(
        cv2,
        "VideoCapture",
        lambda index, _backend: SimpleNamespace(
            isOpened=lambda: True, read=lambda: (True, images[index])
        ),
    )

    def check_opened_source(worker):
        assert worker.make_camera().read().image is images[1]

    monkeypatch.setattr(main.Worker, "start", check_opened_source)
    assert main.main() == 0
