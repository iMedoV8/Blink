import sys
from contextlib import closing
from threading import Event

from python_app import main
from python_app.camera import Frame
from python_app.replay import ReplayWorker
from python_app.storage.db import connect, init_db, start_session, write_rows
from python_app.tests.test_study import make_worker


def collect(worker):
    results = []

    def consume(result):
        results.append(result)
        if hasattr(worker, "frame_consumed"):
            worker.frame_consumed()

    worker.result.connect(consume)
    return results


def test_monitoring_latest_frame_handoff_has_one_pending_display():
    display = main.FrameHandoff()
    assert display.try_acquire()
    assert not display.try_acquire()
    assert not display.try_acquire()
    display.consumed()
    assert display.try_acquire()
    assert not display.try_acquire()


def test_monitoring_display_backpressure_keeps_processing_and_logging(tmp_path, monkeypatch):
    worker = make_worker(tmp_path, monkeypatch, (0, 100, 200, 300))
    worker.on_action("start")
    shown = []
    worker.result.connect(shown.append)
    worker.run()
    assert [result.t_ms for result in shown] == [0]
    with closing(connect(worker.db_path)) as conn:
        assert conn.execute("SELECT t_ms FROM observations ORDER BY t_ms").fetchall() == [
            (0,),
            (100,),
            (200,),
            (300,),
        ]


def test_monitoring_ready_start_stop_and_restart_use_separate_session_clocks(tmp_path, monkeypatch):
    worker = make_worker(tmp_path, monkeypatch, (500, 600, 700, 800, 900, 1000))
    statuses, checks, feedback = [], [], []
    worker.status.connect(lambda kind, message: statuses.append((kind, message)))
    worker.checks.connect(checks.append)
    worker.key_feedback.connect(feedback.append)
    results = collect(worker)

    def action_after_frame(result):
        if len(results) == 1:
            with closing(connect(worker.db_path)) as conn:
                assert conn.execute("SELECT COUNT(*) FROM sessions").fetchone() == (0,)
                assert conn.execute("SELECT COUNT(*) FROM observations").fetchone() == (0,)
            for action in ("stop", "start", "start"):
                worker.on_action(action)
        elif len(results) == 3:
            worker.on_action("stop")
        elif len(results) == 4:
            worker.on_action("start")

    worker.result.connect(action_after_frame)
    worker.run()
    assert [kind for kind, _ in statuses] == [
        "starting",
        "ready",
        "recording",
        "ready",
        "recording",
        "stopped",
    ]
    assert feedback == ["S: no session is recording", "S: a session is already recording"]
    assert checks[-1]["camera"] == {"ok": True, "device": "0"}
    assert checks[-1]["params"] == {"version": "test", "calibrated": False}
    assert checks[-1]["vision"] is True
    assert checks[-1]["database"] == {"path": str(worker.db_path), "writable": True}
    assert (results[0].state, results[0].probs, results[0].measurements) == (
        "Unknown",
        None,
        (0.3, 0.0, 0.0),
    )
    assert results[3].state == "Unknown" and results[3].probs is None
    with closing(connect(worker.db_path)) as conn:
        sessions = conn.execute(
            "SELECT session_id, ended_utc FROM sessions ORDER BY session_id"
        ).fetchall()
        assert len(sessions) == 2 and all(ended for _, ended in sessions)
        assert all(len(session_id) == 15 and session_id[1:].isdigit() for session_id, _ in sessions)
        observations = conn.execute(
            "SELECT session_id, t_ms FROM observations ORDER BY session_id, t_ms"
        ).fetchall()
        assert observations == [(session_id, t) for session_id, _ in sessions for t in (0, 100)]


def test_monitoring_camera_loss_names_device_and_recovers_to_ready(tmp_path, monkeypatch):
    worker = make_worker(tmp_path, monkeypatch, (0, 100), camera_device="Fake camera")
    camera = worker.make_camera()
    camera.frames.insert(1, None)
    monkeypatch.setattr(worker, "msleep", lambda _ms: None)
    statuses, checks = [], []
    worker.status.connect(lambda kind, message: statuses.append((kind, message)))
    worker.checks.connect(checks.append)
    results = collect(worker)
    worker.run()
    assert [kind for kind, _ in statuses] == [
        "starting",
        "ready",
        "camera_lost",
        "ready",
        "stopped",
    ]
    assert "Fake camera" in statuses[2][1]
    assert [check["camera"]["ok"] for check in checks] == [True, False, True]
    assert [result.t_ms for result in results] == [0, 100]


def test_monitoring_no_params_status_names_path_and_remedy(tmp_path, monkeypatch):
    received = []

    class FakeWindow:
        def __init__(self, *_args, **_kwargs):
            pass

        def show(self):
            pass

        def show_status(self, kind, message):
            received.append((kind, message))

    class FakeApp:
        def __init__(self, _args):
            pass

        def exec(self):
            return 0

    expected = tmp_path / "missing.json"
    monkeypatch.setattr(sys, "argv", ["blink", "--params", str(expected)])
    monkeypatch.setattr(main, "BlinkWindow", FakeWindow)
    monkeypatch.setattr(main, "QApplication", FakeApp)
    monkeypatch.setattr(main.QMessageBox, "information", lambda *_args: None)
    assert main.main() == 0
    [(kind, message)] = received
    assert kind == "no_params"
    assert str(expected) in message
    assert "run r/blinkstats/inst/scripts/make_params_v0.R or make demo" in message


def test_monitoring_keys_explain_unavailable_actions_and_toggle_sound(tmp_path, monkeypatch):
    worker = make_worker(tmp_path, monkeypatch, (0, 100), participant=None, session_type="demo")
    feedback, kss = [], []
    worker.key_feedback.connect(feedback.append)
    worker.kss_due.connect(kss.append)
    results = collect(worker)
    for action in ("start", "trials", "exclude", "acknowledge", "kss", "challenge_1", "mute"):
        worker.on_action(action)
    if hasattr(worker, "submit_kss"):
        worker.submit_kss(0, 6)
    worker.result.connect(lambda _: worker.on_action("mute") if len(results) == 1 else None)
    worker.run()
    assert not worker.kss_allowed
    assert not kss
    assert feedback[:5] == [
        "T: acted trials need a participant code",
        "X: no trial running",
        "Space: no warning to acknowledge",
        "K: sleepiness ratings are saved only in study sessions",
        "1: labels are available only in Challenge mode",
    ]
    assert [message for message in feedback if message.startswith("Sound")] == [
        "Sound off",
        "Sound on",
    ]
    assert [result.sound_on for result in results] == [False, True]
    with closing(connect(worker.db_path)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM kss").fetchone() == (0,)


def test_calibration_worker_keeps_emitting_frames_while_r_is_blocked(tmp_path, monkeypatch):
    fitting, release = Event(), Event()

    def run_calibration(_db_path, _session_id):
        fitting.set()
        return ("insufficient", None) if release.wait(0.5) else ("timed out", None)

    worker = make_worker(
        tmp_path, monkeypatch, (0, 100, 200, 300, 400, 500, 600), run_calibration=run_calibration
    )
    clock = [0]
    monkeypatch.setattr(main, "monotonic", lambda: clock[0], raising=False)
    results, while_fitting = collect(worker), []

    def during_fit(result):
        clock[0] += 1
        if (
            result.t_ms in (300, 400)
            and result.prompt
            and result.prompt.text == "Fitting your personal values"
        ):
            if fitting.wait(1) and not release.is_set():
                while_fitting.append(result)
            if result.t_ms == 400:
                release.set()

    worker.result.connect(during_fit)
    worker.on_action("start")
    worker.on_action("setup")
    worker.run()
    assert [result.t_ms for result in while_fitting] == [300, 400]
    assert 0 <= while_fitting[0].prompt.progress < while_fitting[1].prompt.progress <= 1
    assert len(results) == 7


def test_monitoring_replay_reports_recording_and_finishes_read_only(tmp_path, monkeypatch):
    live = make_worker(tmp_path, monkeypatch, (0,))
    db_path = init_db(live.db_path)
    with closing(connect(db_path)) as conn:
        start_session(conn, "S01", "demo")
        write_rows(conn, "observations", [{"session_id": "S01", "t_ms": 0, "visibility": 0}])
    live.pipeline.record = False
    replay = ReplayWorker(db_path, "S01", live.pipeline)
    statuses, checks = [], []
    replay.status.connect(lambda kind, msg: statuses.append((kind, msg)))
    replay.checks.connect(checks.append)
    results = collect(replay)
    replay.run()
    assert [kind for kind, _ in statuses] == ["starting", "recording", "stopped"]
    assert "REPLAY" in statuses[1][1]
    assert checks[0]["database"] == {"path": str(db_path), "writable": False}
    assert checks[0]["session_type"] == "replay"
    assert results[0].state == "Unknown" and results[0].face_points is None


def test_monitoring_preview_emits_the_camera_picture_and_live_face_points(tmp_path, monkeypatch):
    worker = make_worker(tmp_path, monkeypatch, (0, 100))
    camera = worker.make_camera()
    picture = object()
    camera.frames[0] = Frame(image=picture, t_ms=0)
    vision = worker.make_vision()
    process = vision.process

    def measure(camera_frame):
        vision.last_face_points = ((0.25, 0.75),) if camera_frame.image is picture else None
        return process(camera_frame)

    monkeypatch.setattr(vision, "process", measure)
    worker.make_vision = lambda: vision
    output = collect(worker)
    worker.run()
    assert output[0].image is picture
    assert output[0].face_points == ((0.25, 0.75),)
    assert output[1].face_points is None


def test_monitoring_camera_loss_records_missing_measurements_and_keeps_session(
    tmp_path, monkeypatch
):
    worker = make_worker(tmp_path, monkeypatch, (0, 100, 500))
    camera = worker.make_camera()
    camera.frames.insert(2, None)
    camera.elapsed_ms = lambda: 400
    monkeypatch.setattr(worker, "msleep", lambda _ms: None)
    worker.on_action("start")
    worker.run()
    with closing(connect(worker.db_path)) as conn:
        assert conn.execute(
            "SELECT t_ms, primary_state, ear_avg, p_normal FROM observations WHERE t_ms = 400"
        ).fetchall() == [(400, "Unknown", None, None)]
        assert conn.execute("SELECT COUNT(*) FROM sessions").fetchone() == (1,)


def test_fatigue_study_replay_k_gives_feedback_without_opening_a_rating(tmp_path, monkeypatch):
    from PySide6.QtGui import QKeySequence, QShortcut
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    worker = make_worker(tmp_path, monkeypatch, (0,))
    replay = ReplayWorker(worker.db_path, "S01", worker.pipeline)
    window = main.BlinkWindow([], "REPLAY")
    feedback = []
    replay.key_feedback.connect(feedback.append)
    window.action.connect(replay.on_action)  # as run_window() wires it
    main.connect_legacy_keys(window, replay)
    [key] = [key for key in window.findChildren(QShortcut) if key.key() == QKeySequence("K")]
    key.activated.emit()
    assert feedback and "REPLAY" in feedback[0]
    assert not window.kss_dialog.isVisible()
    window.close()
    app.processEvents()


def test_fatigue_study_worker_records_a_due_rating_once_in_the_active_session(
    tmp_path, monkeypatch
):
    from python_app.tests.test_study import ORDER_HEADER

    order_dir = tmp_path / "data" / "orders"
    order_dir.mkdir(parents=True)
    (order_dir / "P07.csv").write_text(ORDER_HEADER + "1,Normal,bright,100,0,\n")
    monkeypatch.chdir(tmp_path)
    worker = make_worker(tmp_path, monkeypatch, (0, 100, 200, 300))
    worker.on_action("start")
    worker.on_action("trials")
    due, feedback = [], []
    worker.key_feedback.connect(feedback.append)

    def rate(due_ms):
        due.append(due_ms)
        if len(due) == 1:
            worker.on_action("kss")
        else:
            worker.submit_kss(due_ms, 6)
            worker.submit_kss(due_ms, 7)

    worker.kss_due.connect(rate)
    worker.run()
    assert due == [100, 100]
    assert feedback == ["K: that sleepiness rating is no longer due"]
    with closing(connect(worker.db_path)) as conn:
        assert conn.execute("SELECT session_id, t_min, score FROM kss").fetchall() == [
            (worker.pipeline.session_id, 100 / 60_000, 6)
        ]


def test_monitoring_stop_returns_to_ready_during_camera_loss(tmp_path, monkeypatch):
    worker = make_worker(tmp_path, monkeypatch, (0,))
    worker.make_camera().frames.append(None)
    monkeypatch.setattr(worker, "msleep", lambda _ms: None)
    statuses = []

    def stop_at_loss(kind, _message):
        statuses.append(kind)
        if kind == "camera_lost":
            worker.on_action("stop")

    worker.status.connect(stop_at_loss)
    worker.on_action("start")
    worker.run()
    assert statuses == ["starting", "ready", "recording", "camera_lost", "ready", "stopped"]
    with closing(connect(worker.db_path)) as conn:
        assert conn.execute("SELECT ended_utc IS NOT NULL FROM sessions").fetchall() == [(1,)]


def test_experiment_worker_stopping_during_rest_persists_completed_trial(tmp_path, monkeypatch):
    from python_app.tests.test_study import ORDER_HEADER

    order_dir = tmp_path / "data" / "orders"
    order_dir.mkdir(parents=True)
    (order_dir / "P07.csv").write_text(ORDER_HEADER + "1,Drinking,bright,100,500,\n")
    monkeypatch.chdir(tmp_path)
    worker = make_worker(tmp_path, monkeypatch, (0, 100, 200))
    worker.on_action("start")
    worker.on_action("trials")
    results = collect(worker)
    worker.result.connect(lambda r: worker.on_action("stop") if r.t_ms == 200 else None)
    worker.run()
    assert len(results) == 3
    with closing(connect(worker.db_path)) as conn:
        rows = conn.execute("SELECT instructed, start_t_ms, end_t_ms FROM trials").fetchall()
    assert rows == [("Drinking", 0, 100)]


def test_monitoring_worker_switches_camera_on_v_and_picker_selection(tmp_path, monkeypatch):
    from python_app.camera import CameraInfo

    cameras = [
        CameraInfo(index=0, name="iPhone Camera", builtin=False),
        CameraInfo(index=1, name="FaceTime HD Camera", builtin=True),
    ]
    closed, opened, done = [], [], [False]

    class NamedCamera:
        def __init__(self, device_id, device_name, times):
            self.device_id = device_id
            self.device_name = device_name
            self.frames = [Frame(image=None, t_ms=t) for t in times]
            self.last_ms = 0

        def read(self):
            if not self.frames:
                done[0] = True
                return None
            frame = self.frames.pop(0)
            self.last_ms = frame.t_ms
            return frame

        def elapsed_ms(self):
            return self.last_ms

        def close(self):
            closed.append(self.device_id)

    def open_cam(device):
        opened.append(device)
        name = "FaceTime HD Camera" if device in ("1", "auto") else "iPhone Camera"
        dev_id = "1" if device in ("1", "auto") else "0"
        return NamedCamera(dev_id, name, (0, 100, 200))

    worker = make_worker(tmp_path, monkeypatch, (0,), camera_device="auto")
    worker.isInterruptionRequested = lambda: done[0]
    worker.make_camera = lambda: open_cam("auto")
    worker.open_camera = open_cam
    worker.list_cameras_fn = lambda: cameras
    checks, feedback = [], []
    worker.checks.connect(checks.append)
    worker.key_feedback.connect(feedback.append)
    results = collect(worker)

    def step_actions(_result):
        if len(results) == 1:
            worker.on_action("switch_camera")
        elif len(results) == 2:
            worker.on_camera_selected("1")

    worker.result.connect(step_actions)
    worker.run()
    assert opened == ["auto", "0", "1"]
    assert "1" in closed and "0" in closed
    assert "Camera: iPhone Camera" in feedback
    assert "Camera: FaceTime HD Camera" in feedback
    assert checks[-1]["camera"]["device"] == "FaceTime HD Camera"
    assert len(checks[-1]["cameras"]) == 2
