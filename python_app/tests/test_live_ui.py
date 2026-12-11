"""Blink Live's rebuilt window (D-026, D-027): layout at three sizes, states and keys."""

from types import SimpleNamespace

import numpy as np
import pytest
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from python_app.detector import StepResult
from python_app.window import BlinkWindow

app = QApplication.instance() or QApplication([])
STATES = ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"]
PROBS = {
    "Normal": 0.1,
    "Drowsy": 0.8,
    "Distracted": 0.04,
    "Using Phone": 0.03,
    "Eating": 0.02,
    "Drinking": 0.01,
}


def window(size=(1280, 800), states=STATES, status="UNCALIBRATED: trained on simulated data"):
    w = BlinkWindow(states, status, alerts={"warning_after_ms": 1500, "critical_after_ms": 4000})
    w._fitted_to_screen = True  # the offscreen screen is small; test the asked size
    w.setMinimumSize(*size)
    w.resize(*size)
    w.show()
    app.processEvents()
    return w


def step(t_ms, state="Drowsy", **changes):
    r = dict(
        t_ms=t_ms,
        state=state,
        probs=None if state == "Unknown" else PROBS,
        alert_level="OFF",
        play_sound=False,
        opened=[],
        image=None,
        fps=24.0,
        prompt=None,
        measurements=(0.2, 1.0, 3.0),
        alert_state=None,
        alert_ms=None,
    )
    return SimpleNamespace(**{**r, **changes})


@pytest.mark.parametrize("size", [(1024, 640), (1280, 800), (1920, 1080)])
def test_screen_warning_panels_fit_and_never_overlap_at_three_window_sizes(size):
    w = window(size)
    for i in range(30):
        w.show_result(step(i * 100, opened=["Drowsy"] if i == 5 else []))
    w.show_result(step(3100, alert_level="WARNING", alert_state="Drowsy", alert_ms=1800))
    app.processEvents()
    area = w.overlay.rect()
    parts = [x for x in (w.state_block, w.evidence, w.recording, w.shortcuts) if x.isVisible()]
    assert w.state_block.isVisible() and w.evidence.isVisible() and w.recording.isVisible()
    for part in parts:
        assert area.contains(part.geometry()), part
        assert part.geometry().height() >= part.minimumSizeHint().height() or part is w.recording
    for i, a in enumerate(parts):
        for b in parts[i + 1 :]:
            assert not a.geometry().intersects(b.geometry()), (a, b)
    assert w.banner.isVisible() and w.ack_button.isVisible()
    w.close()


def test_screen_warning_banner_names_the_open_event_when_the_face_is_lost():
    w = window()
    w.show_result(
        step(1000, state="Unknown", alert_level="WARNING", alert_state="Drowsy", alert_ms=2100)
    )
    assert w.banner.property("severity") == "WARNING"
    assert w.banner.text().startswith("Drowsy for 2.1 s")
    assert w.state_card.text() == "Unknown"
    assert all(bar.value() == 0 for bar in w.bars.values())
    assert w.state_block.probability.value.text() == "—"  # missing is a dash, never 0
    w.close()


def test_screen_warning_critical_band_fades_and_quiet_band_returns():
    w = window()
    w.show_result(step(1000, alert_level="CRITICAL", alert_state="Drowsy", alert_ms=4600))
    QTest.qWait(300)
    assert w.banner.property("severity") == "CRITICAL"
    assert w.banner.pulse.state() == w.banner.pulse.State.Running
    w.show_result(step(1100, state="Normal"))
    assert w.banner.property("severity") == "OFF" and w.banner.text() == ""
    assert not w.ack_button.isVisible()
    w.close()


def test_stat_models_no_params_shows_the_fail_closed_panel_and_ignores_session_keys():
    w = window(states=[], status="UNCALIBRATED: no params file")
    seen = []
    w.action.connect(seen.append)
    assert w.uncalibrated.isVisible() and not w.evidence.isVisible()
    assert "no params file" in w.uncalibrated.reason.text()
    w._start_stop()
    assert seen == [] and w.toast.isVisible()
    w.close()


def test_monitoring_ready_screen_shows_checks_and_starts_with_s():
    w = window()
    seen = []
    w.action.connect(seen.append)
    w.show_status("ready", "")
    w.show_checks({"camera": {"ok": True, "text": "MacBook Air Camera"}, "vision": (False, "x")})
    assert w.ready.isVisible() and not w.state_block.isVisible() and not w.recording.isVisible()
    assert w.ready.checks["Camera"].ok is True and w.ready.checks["Vision"].ok is False
    w.ready.start.click()
    assert seen == ["start"]
    w.show_status("recording", "S20261211140207")
    assert w.state_block.isVisible() and w.recording_on
    w._start_stop()
    assert seen[-1] == "stop"
    w.close()


def test_monitoring_ready_preview_draws_the_picture_but_records_nothing():
    w = window()
    w.show_status("ready", "")
    r = StepResult(0, "Unknown", None, image=np.zeros((720, 1280, 3), dtype=np.uint8), fps=24.0)
    w.show_result(r)
    assert w.video.image is not None
    assert len(w.recording.samples) == 0
    w.close()


def test_monitoring_help_overlay_lists_every_key_and_closes():
    w = window()
    w.help.toggle()
    app.processEvents()
    assert w.help.isVisible()
    words = " ".join(label.text() for label in w.help.words)
    for needle in ("Start or stop", "Acknowledge", "Sound on or off", "Label the try"):
        assert needle in words
    w.help.close_overlay()
    QTest.qWait(250)
    assert not w.help.isVisible()
    w.close()


def test_fatigue_study_k_outside_study_sessions_says_why_instead_of_dropping_the_rating():
    w = window()
    w.show_checks({"session_type": "demo"})
    w.open_kss()
    assert not w.kss_dialog.isVisible()
    assert "only in study sessions" in w.toast.label.text()
    w.close()


def test_sound_alert_mute_key_updates_the_sound_state_in_the_band():
    w = window()
    seen, dispatched, beeps = [], [], []
    w.action.connect(seen.append)
    w.sound_dispatched.connect(dispatched.append)
    w.beep.play = lambda: beeps.append(True)
    w._toggle_mute()
    assert seen == ["mute"] and w.banner.sound.text() == "Muted (M)"
    # An older queued CRITICAL frame from before the mute must not undo mute or beep.
    w.show_result(
        step(
            100,
            state="Drowsy",
            alert_level="CRITICAL",
            play_sound=True,
            sound_on=True,
            sound_event_ids=("S1-E0001",),
        )
    )
    assert not w.sound_on and w.banner.sound.text() == "Muted (M)"
    assert not beeps and not dispatched
    # Unmuting allows playback and reports the dispatched event id back to the worker.
    w._toggle_mute()
    assert w.sound_on and w.banner.sound.text() == "Sound on (M)"
    w.show_result(
        step(
            200,
            state="Drowsy",
            alert_level="CRITICAL",
            play_sound=True,
            sound_on=True,
            sound_event_ids=("S1-E0002",),
        )
    )
    assert beeps == [True] and dispatched == [("S1-E0002",)]
    w.close()


def test_monitoring_face_points_are_drawn_on_the_picture_not_stored():
    w = window()
    pts = {"right_eye": [(0.4, 0.4), (0.45, 0.38), (0.5, 0.4)], "oval": [(0.5, 0.2)]}
    w.show_result(
        step(100, state="Normal", image=np.zeros((480, 640, 3), dtype=np.uint8), face_points=pts)
    )
    assert w.video.points == pts
    image = w.video.grab().toImage()
    assert image.width() > 0
    w.close()


def test_monitoring_ready_screen_camera_picker_lists_cameras_and_emits_selection():
    w = window()
    w.show_status("ready", "Ready")
    picked = []
    w.camera_selected.connect(picked.append)
    w.show_checks(
        {
            "camera": {"ok": True, "device": "FaceTime HD Camera"},
            "camera_id": "1",
            "cameras": [
                {"device": "0", "label": "iPhone Camera"},
                {"device": "1", "label": "FaceTime HD Camera (built-in)"},
            ],
        }
    )
    assert not w.ready.camera_picker.isHidden()
    assert w.ready.camera_picker.count() == 2
    assert w.ready.camera_picker.currentData() == "1"
    w.ready._emit_camera(0)
    assert picked == ["0"]
    w.close()


def test_monitoring_camera_picker_disables_while_switching_and_reenables_on_checks():
    from PySide6.QtCore import Qt

    w = window()
    w.show_status("ready", "Ready")
    checks_payload = {
        "camera": {"ok": True, "device": "FaceTime HD Camera"},
        "camera_id": "1",
        "cameras": [
            {"device": "0", "label": "iPhone Camera"},
            {"device": "1", "label": "FaceTime HD Camera (built-in)"},
        ],
    }
    w.show_checks(checks_payload)
    assert w.ready.camera_picker.focusPolicy() == Qt.FocusPolicy.NoFocus
    assert w.ready.camera_picker.isEnabled()

    w.ready._emit_camera(0)
    assert not w.ready.camera_picker.isEnabled()

    w.show_status("switching_camera", "Switching to iPhone Camera…")
    assert not w.ready.camera_picker.isEnabled()
    assert "Switching" in w.video.message
    assert w.ready.checks["Camera"].ok is None

    w.show_checks(
        {
            **checks_payload,
            "camera": {"ok": True, "device": "iPhone Camera"},
            "camera_id": "0",
        }
    )
    assert w.ready.camera_picker.isEnabled()
    assert w.ready.camera_picker.currentData() == "0"
    w.close()


@pytest.mark.parametrize("size", [(1024, 640), (1280, 800), (1920, 1080)])
def test_monitoring_hud_toggle_and_non_overlap_at_three_sizes(size):
    hud_bounds = {
        "source": "personal",
        "ear_threshold": 0.16,
        "ear_open_mu": 0.28,
        "ear_open_sd": 0.03,
        "yaw_mu": 0.0,
        "yaw_sd": 6.0,
        "pitch_mu": 0.0,
        "pitch_sd": 6.0,
        "head_pose_z": 2.58,
    }
    w = window(size)
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    w.show_result(
        step(
            1000,
            state="Normal",
            image=img,
            measurements=(0.27, 4.0, -2.0),
            blink_rate=12.0,
            hud_bounds=hud_bounds,
        )
    )
    app.processEvents()
    assert w.video.hud_enabled
    hud_rect = w.video.hud_rect
    assert hud_rect is not None and hud_rect.width() > 140 and hud_rect.height() > 40
    hud_box = hud_rect.toAlignedRect()
    for part in (w.state_block, w.evidence, w.recording, w.shortcuts):
        if part.isVisible():
            assert not hud_box.intersects(part.geometry()), (size, part)
    # Paint cleanly both with valid data and when the face is lost (Unknown / None)
    assert w.video.grab().toImage().width() > 0
    w.show_result(step(1500, state="Unknown", image=img, measurements=(None, None, None)))
    assert w.video.grab().toImage().width() > 0

    # H toggles the HUD on and off with a toast
    w.toggle_hud()
    assert not w.video.hud_enabled
    assert "HUD off" in w.toast.label.text()
    w.toggle_hud()
    assert w.video.hud_enabled
    assert "HUD on" in w.toast.label.text()
    w.close()
