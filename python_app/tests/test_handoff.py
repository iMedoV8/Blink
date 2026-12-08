import subprocess
import sys
from contextlib import closing

from python_app import study
from python_app.storage.db import connect, init_db, start_session, write_rows
from python_app.vision import FrameFeatures


def test_stat_models_live_accepts_explicit_paths():
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "python_app.main", "--help"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "--params" in result.stdout
    assert "--db" in result.stdout
    assert "--replay" in result.stdout


def test_fatigue_study_schedule_has_four_slots_from_drive_start():
    assert study.kss_due_times(900_000, 300_000) == (900_000, 1_200_000, 1_500_000, 1_800_000)


def test_challenge_prediction_ignores_missing_windows():
    attempt = study.ChallengeTry(["Normal", "Drinking"])
    attempt.add({"Normal": 0.6, "Drinking": 0.4})
    attempt.add(None)
    attempt.add({"Normal": 0.2, "Drinking": 0.8})
    assert attempt.predicted() == "Drinking"


def test_black_box_replay_reads_saved_measurements(tmp_path):
    from python_app.replay import replay_frames

    db = init_db(tmp_path / "replay.sqlite")
    with closing(connect(db)) as conn:
        start_session(conn, "S01", "demo")
        write_rows(
            conn,
            "observations",
            [
                {"session_id": "S01", "t_ms": 300, "visibility": 0, "ear_avg": None},
                {"session_id": "S01", "t_ms": 100, "visibility": 1, "ear_avg": 0.31},
            ],
        )
    before = db.read_bytes()
    frames = list(replay_frames(db, "S01"))
    assert all(isinstance(frame, FrameFeatures) for frame in frames)
    assert [(f.t_ms, f.ear_avg, f.face_visible) for f in frames] == [
        (100, 0.31, True),
        (300, None, False),
    ]
    assert db.read_bytes() == before


def test_monitoring_layout_layers_measurements_over_camera():
    from PySide6.QtWidgets import QApplication, QStackedLayout

    from python_app.detector import StepResult
    from python_app.window import BlinkWindow

    app = QApplication.instance() or QApplication([])
    window = BlinkWindow(["Normal"], "UNCALIBRATED")
    window.show_result(StepResult(0, "Normal", {"Normal": 1.0}, measurements=(0.32, 2.0, 4.0)))
    window.show_result(StepResult(150, "Unknown", None))
    assert window.camera_stack.stackingMode() == QStackedLayout.StackingMode.StackAll
    assert list(window.recording.samples)[-1] == (150, "Unknown", (None, None, None))
    window.close()
    assert app is not None


def test_challenge_label_shortcuts_do_not_repeat():
    from PySide6.QtGui import QShortcut
    from PySide6.QtWidgets import QApplication

    from python_app.window import BlinkWindow

    app = QApplication.instance() or QApplication([])
    window = BlinkWindow(["Normal"], "UNCALIBRATED")
    labels = [s for s in window.findChildren(QShortcut) if s.key().toString().isdigit()]
    assert len(labels) == 6 and all(not shortcut.autoRepeat() for shortcut in labels)
    window.close()
    assert app is not None


def test_safety_live_rejects_a_name_as_participant_code(monkeypatch, capsys):
    import pytest

    from python_app import main

    monkeypatch.setattr(sys, "argv", ["blink", "--participant", "First Last"])

    def unexpected_window(_):
        pytest.fail("A name reached the application startup.")

    monkeypatch.setattr(main, "QApplication", unexpected_window)
    with pytest.raises(SystemExit, match="2"):
        main.main()
    assert "participant code" in capsys.readouterr().err
