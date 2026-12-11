import subprocess
from collections import deque
from contextlib import closing
from copy import deepcopy
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QPushButton

from python_app import main
from python_app.camera import Frame
from python_app.detector import Pipeline, Prompt, StepResult
from python_app.storage.db import connect, init_db, start_session
from python_app.study import (
    TrialRunner,
    kss_row,
    load_personal,
    read_order,
    run_calibration,
    setup_step_at,
)
from python_app.tests.test_pipeline import PARAMS as PIPELINE_PARAMS
from python_app.tests.test_pipeline import frame
from python_app.window import BlinkWindow

PARAMS = {"timing": {"setup_ms": {"forward": 10_000, "blink": 10_000, "closed": 3000}}}
STARTED = datetime(2027, 3, 1, 10, 0, tzinfo=UTC)
SESSION_ID = "S0007"
ORDER_HEADER = "order_index,instructed,lighting,duration_ms,rest_ms,note\n"


def fake_r(returncode, stdout="", stderr=""):
    """Stand in for subprocess.run without starting R."""

    def run(command, *, capture_output, text, timeout):
        assert command == [
            "Rscript",
            "r/blinkstats/inst/scripts/calibrate.R",
            "--db",
            "db",
            "--session",
            "S1",
        ]
        assert capture_output and text and timeout == 30
        return SimpleNamespace(returncode=returncode, stdout=stdout, stderr=stderr)

    return run


def test_calibration_set_up_steps_follow_the_params_durations():
    assert setup_step_at(PARAMS, 0)[0] == "forward"
    assert setup_step_at(PARAMS, 15_000)[:1] == ("blink",)
    assert setup_step_at(PARAMS, 21_000)[2] == 2000
    assert setup_step_at(PARAMS, 23_000) is None


def test_calibration_exit_codes_0_2_1_and_timeout():
    ok = fake_r(0, stdout='{"calibration_id": 12, "quality": "accepted"}\n')
    assert run_calibration("db", "S1", run=ok) == ("accepted", 12)
    assert run_calibration("db", "S1", run=fake_r(2))[0].startswith("insufficient")
    assert run_calibration("db", "S1", run=fake_r(1, stderr="boom"))[0].startswith("error: boom")

    def too_slow(*args, **kwargs):
        raise subprocess.TimeoutExpired("Rscript", 30)

    assert run_calibration("db", "S1", run=too_slow) == (
        "error: R took too long; using population values",
        None,
    )


def test_calibration_missing_r_and_bad_output_use_population_values():
    def missing_r(*args, **kwargs):
        raise FileNotFoundError("Rscript")

    for run in (missing_r, fake_r(0, stdout="not JSON"), fake_r(0, stdout="{}")):
        outcome, calibration_id = run_calibration("db", "S1", run=run)
        assert outcome.startswith("error:")
        assert "using population values" in outcome
        assert calibration_id is None


def insert_personal(conn):
    return conn.execute(
        "INSERT INTO calibrations (created_utc, ear_threshold, ear_open_mu, ear_open_sd,"
        " yaw_mu, yaw_sd, pitch_mu, pitch_sd, quality)"
        " VALUES ('2027-03-01T10:00:00Z', 0.2, 0.3, 0.03, 1, 4, -3, 3, 'accepted')"
    ).lastrowid


def test_calibration_personal_values_are_read_back(tmp_path):
    with closing(connect(init_db(tmp_path / "t.sqlite"))) as conn:
        me = load_personal(conn, insert_personal(conn))
    assert me["ear_threshold"] == 0.2 and me["pitch_sd"] == 3


def test_experiment_order_file_is_read_with_numbers(tmp_path):
    path = tmp_path / "P07.csv"
    path.write_text(
        ORDER_HEADER + "1,Normal,bright,120000,5000,normal block\n2,Drinking,bright,10000,5000,\n"
    )
    order = read_order(path)
    assert order[0]["note"] == "normal block"
    assert order[1] == {
        "order_index": 2,
        "instructed": "Drinking",
        "lighting": "bright",
        "duration_ms": 10000,
        "rest_ms": 5000,
        "note": None,
    }


def test_experiment_trials_run_in_order_and_x_flags_the_current_one():
    order = [
        {
            "order_index": 1,
            "instructed": "Drinking",
            "lighting": "bright",
            "duration_ms": 1000,
            "rest_ms": 500,
        },
        {
            "order_index": 2,
            "instructed": "Eating",
            "lighting": "bright",
            "duration_ms": 1000,
            "rest_ms": 500,
        },
    ]
    runner = TrialRunner(SESSION_ID, order)
    first = runner.prompt(0)
    assert first.text == "Take a sip from the bottle" and first.timer == "1 s"
    assert runner.prompt(1200).text == "Rest"
    assert runner.prompt(1600).text == "Take a bite of the snack"
    runner.exclude_current()
    rest = runner.prompt(3000)
    assert rest.text == "Rest" and "excluded" in rest.context
    assert runner.prompt(4000) is None
    assert [(r["start_t_ms"], r["end_t_ms"], r["excluded"]) for r in runner.rows] == [
        (0, 1000, 0),
        (1600, 2600, 1),
    ]


def test_experiment_x_during_the_rest_flags_the_trial_just_shown():
    order = [
        {
            "order_index": 1,
            "instructed": "Normal",
            "lighting": "dim",
            "duration_ms": 1000,
            "rest_ms": 500,
        },
    ]
    runner = TrialRunner(SESSION_ID, order)
    runner.prompt(0)
    rest = runner.prompt(1200)
    assert rest.text == "Rest" and rest.timer == "1 s" and rest.progress == 0.4
    assert runner.rows == []
    runner.exclude_current()
    assert runner.prompt(1600) is None
    assert runner.rows[0]["excluded"] == 1


def test_experiment_stopping_during_rest_saves_the_completed_trial():
    order = [
        {
            "order_index": 1,
            "instructed": "Drinking",
            "lighting": "bright",
            "duration_ms": 1000,
            "rest_ms": 500,
        },
    ]
    runner = TrialRunner(SESSION_ID, order)
    runner.prompt(0)
    assert runner.prompt(1200).text == "Rest"
    runner.finish_if_completed(1200)
    assert len(runner.rows) == 1
    assert (runner.rows[0]["start_t_ms"], runner.rows[0]["end_t_ms"]) == (0, 1000)

    # Stopping before the trial's duration finishes does not save an incomplete trial.
    early = TrialRunner(SESSION_ID, order)
    early.prompt(0)
    early.finish_if_completed(600)
    assert early.rows == []


def test_fatigue_study_kss_row_and_refusals():
    assert kss_row(SESSION_ID, 300_000, 6) == {"session_id": SESSION_ID, "t_min": 5.0, "score": 6}
    for bad in (0, 10, 5.5, "7", True):
        with pytest.raises(ValueError):
            kss_row(SESSION_ID, 0, bad)


class FakeCamera:
    def __init__(self, times):
        self.frames = deque(Frame(image=None, t_ms=t) for t in times)

    def read(self):
        return self.frames.popleft()

    def close(self):
        pass


class FakeVision:
    def process(self, camera_frame):
        return frame(camera_frame.t_ms, ear=0.3)


def make_worker(tmp_path, monkeypatch, times, participant="P07", session_type="study", **kwargs):
    params = deepcopy(PIPELINE_PARAMS)
    params["timing"]["setup_ms"] = {"forward": 100, "blink": 100, "closed": 100}
    params["timing"]["kss_every_ms"] = 300_000
    pipeline = Pipeline(params, SESSION_ID, STARTED)
    camera = FakeCamera(times)
    worker = main.Worker(
        lambda: camera,
        FakeVision,
        pipeline,
        tmp_path / "study.sqlite",
        {
            "session_type": session_type,
            "participant": participant,
            "lighting": "bright",
            "camera_angle": "center",
            "params_version": "test",
        },
        **kwargs,
    )
    monkeypatch.setattr(worker, "isInterruptionRequested", lambda: not camera.frames)
    return worker


def start_and_consume(worker):
    worker.result.connect(lambda _: worker.frame_consumed())
    worker.on_action("start")


def test_calibration_worker_runs_r_after_the_setup_rows_are_saved(tmp_path, monkeypatch):
    def run_calibration(db_path, session_id):
        with closing(connect(db_path)) as conn:
            assert conn.execute("SELECT session_id FROM sessions").fetchone() == (session_id,)
            before_fit = conn.execute(
                "SELECT t_ms, setup_step FROM observations WHERE session_id = ? ORDER BY t_ms",
                (session_id,),
            ).fetchall()
            assert before_fit == [(0, "forward"), (100, "blink"), (200, "closed")]
            calibration_id = insert_personal(conn)
            conn.commit()
        return "accepted", calibration_id

    worker = make_worker(
        tmp_path, monkeypatch, (0, 100, 200, 300, 400), run_calibration=run_calibration
    )
    camera = worker.make_camera()
    read = camera.read

    def read_after_fit():
        next_frame = read()
        if next_frame.t_ms == 400:
            worker.calibration_future.result(timeout=2)
        return next_frame

    monkeypatch.setattr(camera, "read", read_after_fit)
    start_and_consume(worker)
    results, outcomes = [], []
    worker.result.connect(results.append)
    worker.setup_done.connect(outcomes.append)
    worker.actions.put("setup")
    worker.run()

    assert [r.prompt.text for r in results[:4]] == [
        "Look straight ahead at the road",
        "Blink normally",
        "Close your eyes",
        "Fitting your personal values",
    ]
    assert worker.pipeline.window.me["ear_open_sd"] == 0.03
    assert worker.pipeline.window.compute()["pitch_z"] == 1.0
    assert outcomes == ["accepted"]
    with closing(connect(worker.db_path)) as conn:
        after_fit = conn.execute(
            "SELECT setup_step FROM observations WHERE t_ms >= 300 ORDER BY t_ms"
        ).fetchall()
    assert after_fit == [(None,), (None,)]


def test_experiment_worker_saves_trials_and_x_flags_the_current_one(tmp_path, monkeypatch):
    order_dir = tmp_path / "data" / "orders"
    order_dir.mkdir(parents=True)
    (order_dir / "P07.csv").write_text(
        ORDER_HEADER + "1,Normal,bright,100,100,normal block\n2,Drinking,bright,100,100,\n"
    )
    monkeypatch.chdir(tmp_path)
    worker = make_worker(tmp_path, monkeypatch, (0, 100, 200, 300, 350, 400, 500))
    start_and_consume(worker)
    results = []

    def flag_during_rest(result):
        results.append(result)
        if result.t_ms == 300:
            worker.actions.put("exclude")
        if result.t_ms == 400:
            worker.actions.put("trials")  # the same order must not run twice in this session

    worker.result.connect(flag_during_rest)
    worker.actions.put("trials")
    worker.run()

    assert results[2].prompt.text == "Take a sip from the bottle"
    assert results[3].prompt.text == "Rest"
    assert "excluded" in results[4].prompt.context
    assert results[-1].prompt is None
    with closing(connect(worker.db_path)) as conn:
        rows = conn.execute(
            "SELECT instructed, start_t_ms, end_t_ms, excluded, note FROM trials"
            " ORDER BY order_index"
        ).fetchall()
    assert rows == [("Normal", 0, 100, 0, "normal block"), ("Drinking", 200, 300, 1, None)]


@pytest.mark.parametrize("participant", [None, "P07"])
def test_experiment_worker_notices_missing_participant_or_order(tmp_path, monkeypatch, participant):
    monkeypatch.chdir(tmp_path)
    worker = make_worker(tmp_path, monkeypatch, (0,), participant=participant)
    start_and_consume(worker)
    notices, results = [], []
    worker.key_feedback.connect(notices.append)
    worker.result.connect(results.append)
    worker.actions.put("trials")
    worker.run()

    assert len(notices) == 1
    assert ("participant" if participant is None else "order file") in notices[0]
    assert results[0].prompt is None
    with closing(connect(worker.db_path)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM trials").fetchone() == (0,)


def test_fatigue_study_kss_rating_is_saved_at_its_minute(tmp_path):
    pipeline = Pipeline(PIPELINE_PARAMS, SESSION_ID, STARTED)
    with closing(connect(init_db(tmp_path / "study.sqlite"))) as conn:
        start_session(conn, SESSION_ID, "study")
        pipeline.queue("kss", kss_row(SESSION_ID, 300_000, 6))
        pipeline.flush(conn)
        assert conn.execute("SELECT session_id, t_min, score FROM kss").fetchall() == [
            (SESSION_ID, 5.0, 6)
        ]


@pytest.fixture
def window():
    app = QApplication.instance() or QApplication([])
    widget = BlinkWindow(["Normal"], "UNCALIBRATED")
    widget.show()
    app.processEvents()
    yield widget
    widget.close()


def test_experiment_window_shows_and_hides_the_prompt_band(window):
    r = StepResult(
        0, "Unknown", None, prompt=Prompt("Acted trial 1 of 2", "Look at the road", "7 s", 0.3)
    )
    window.show_result(r)
    assert window.prompt_band.isVisible()
    assert window.prompt_band.context.text() == "Acted trial 1 of 2"
    assert window.prompt_band.instruction.text() == "Look at the road"
    assert window.prompt_band.timer.text() == "7 s"
    assert window.prompt_band.progress.value() == 30

    window.show_result(StepResult(100, "Unknown", None))
    assert window.prompt_band.isHidden()


@pytest.mark.parametrize("via_digit", [False, True])
def test_fatigue_study_window_offers_exactly_nine_ratings_and_emits_the_pick(window, via_digit):
    picked = []
    window.kss_rated.connect(picked.append)
    QTest.keyClick(window, Qt.Key.Key_K)
    dialog = window.findChild(QDialog)
    assert dialog.isModal() and dialog.isVisible()

    buttons = dialog.findChildren(QPushButton)
    assert [button.text() for button in buttons] == list("123456789")
    assert all(button.width() == button.height() == 52 for button in buttons)
    if via_digit:
        QTest.keyClick(dialog, Qt.Key.Key_7)
        assert picked == [7]
    else:
        QTest.mouseClick(buttons[3], Qt.MouseButton.LeftButton)
        assert picked == [4]


def test_fatigue_study_window_keeps_the_reminder_until_a_rating(window):
    window.show_kss_reminder()
    window.show_result(StepResult(100, "Unknown", None))
    active = Prompt("Acted trial 1 of 2", "Look at the road", "3 s", 0.7)
    window.show_result(StepResult(200, "Unknown", None, prompt=active))
    assert window.prompt_band.instruction.text() == active.text
    assert "How sleepy do you feel, from 1 to 9?" in window.prompt_band.context.text()
    window.show_result(None)
    assert window.prompt_band.instruction.text() == "How sleepy do you feel, from 1 to 9?"
    assert window.prompt_band.isVisible()

    window.open_kss()
    dialog = window.findChild(QDialog)
    QTest.keyClick(dialog, Qt.Key.Key_Escape)
    assert window.prompt_band.isVisible()
    window.open_kss()
    QTest.keyClick(dialog, Qt.Key.Key_7)
    assert window.prompt_band.isHidden()


def test_fatigue_study_worker_prompts_only_at_four_drive_slots(tmp_path, monkeypatch):
    order_dir = tmp_path / "data" / "orders"
    order_dir.mkdir(parents=True)
    (order_dir / "P07.csv").write_text(ORDER_HEADER + "1,Normal,bright,100,0,\n")
    monkeypatch.chdir(tmp_path)
    worker = make_worker(tmp_path, monkeypatch, (0, 50, 100, 300_100, 600_100, 900_100, 1_200_100))
    start_and_consume(worker)
    due = []
    worker.kss_due.connect(due.append)
    worker.actions.put("trials")
    worker.run()
    assert due == [100, 300_100, 600_100, 900_100]


def test_challenge_worker_saves_one_try_per_label_key(tmp_path, monkeypatch):
    worker = make_worker(tmp_path, monkeypatch, (0, 500, 600, 700), session_type="challenge")
    start_and_consume(worker)
    worker.result.connect(lambda out: worker.on_action("challenge_1") if out.t_ms == 500 else None)
    worker.run()
    with closing(connect(worker.db_path)) as conn:
        rows = conn.execute("SELECT t_ms, instructed, predicted FROM challenge").fetchall()
    assert rows == [(600, "Normal", "Normal")]
