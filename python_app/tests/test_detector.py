import socket
from copy import deepcopy
from datetime import UTC, datetime

import pytest

from python_app.detector import Pipeline
from python_app.tests.test_pipeline import PARAMS, frame, script


def make_pipeline(params=PARAMS):
    return Pipeline(params, "S0001", datetime(2027, 3, 1, tzinfo=UTC))


def test_screen_warning_banner_names_the_open_event_when_face_lost():
    pipeline = make_pipeline()
    for t in range(0, 3600, 100):
        pipeline.step(frame(t, ear=0.1))
    hidden = pipeline.step(frame(3600))
    assert (hidden.state, hidden.probs) == ("Unknown", None)
    assert (hidden.alert_level, hidden.alert_state, hidden.alert_ms) == ("WARNING", "Drowsy", 3600)


def test_screen_warning_banner_names_the_open_event_when_primary_state_is_normal():
    params = deepcopy(PARAMS)
    params["events"]["exit_prob"] = 0.2
    params["timing"]["step_ms"] = 100
    params["alerts"]["critical_after_ms"] = 5000
    pipeline = make_pipeline(params)
    for t in range(0, 3600, 100):
        pipeline.step(frame(t, ear=0.1))
    for t in range(3600, 4100, 100):
        pipeline.step(frame(t, ear=0.3))
    visible = pipeline.step(frame(4100, ear=0.3))
    assert visible.state == "Normal"
    assert 0.2 <= visible.probs["Drowsy"] < 0.6
    assert (visible.alert_level, visible.alert_state, visible.alert_ms) == (
        "WARNING",
        "Drowsy",
        4100,
    )


def test_screen_warning_selects_severity_then_existing_priority():
    params = deepcopy(PARAMS)
    params["states"] = ["Normal", "Using Phone", "Drowsy"]
    params["model"] = {"intercept": [0, 0, 0], "coefficients": [[0], [0], [0]]}
    params["events"] = {"enter_prob": 0.3, "exit_prob": 0.2, "min_event_ms": 0}
    params["alerts"]["critical_states"] = ["Using Phone"]
    pipeline = make_pipeline(params)
    tied = pipeline.step(frame(0, ear=0.3))
    assert (tied.alert_level, tied.alert_state, tied.alert_ms) == ("INFO", "Drowsy", 0)
    critical = pipeline.step(frame(4000, ear=0.3))
    assert (critical.alert_level, critical.alert_state, critical.alert_ms) == (
        "CRITICAL",
        "Using Phone",
        4000,
    )


@pytest.mark.parametrize("sound_on", [True, False])
def test_sound_alert_plays_once_when_critical_respects_cooldown_and_mute(sound_on):
    pipeline = make_pipeline()
    pipeline.sound_on = sound_on
    results = [
        pipeline.step(frame(t, ear=0.3 if 5000 <= t < 7000 else 0.1)) for t in range(0, 13000, 100)
    ]
    assert [result.t_ms for result in results if result.play_sound] == ([4000] if sound_on else [])
    assert next(result for result in results if result.t_ms == 4000).alert_level == "CRITICAL"
    suppressed = next(result for result in results if result.t_ms == 12000)
    assert suppressed.alert_level == "OFF"
    assert (suppressed.alert_state, suppressed.alert_ms) == (None, None)
    assert pipeline.n_events == 2


def test_safety_pipeline_runs_a_scripted_session_without_sockets(monkeypatch):
    def no_socket(*args, **kwargs):
        pytest.fail("A Blink pipeline must run offline")

    monkeypatch.setattr(socket, "socket", no_socket)
    monkeypatch.setattr(socket, "create_connection", no_socket)
    pipeline = make_pipeline()
    for measurement in script():
        pipeline.step(measurement)
    pipeline.stop(8000)
    assert [event["behavior"] for event in pipeline.rows["events"]] == ["Drowsy"]


def test_sound_alert_unmuting_an_existing_critical_event_does_not_play_it():
    pipeline = make_pipeline()
    pipeline.sound_on = False
    for t in range(0, 4100, 100):
        critical = pipeline.step(frame(t, ear=0.1))
    assert critical.alert_level == "CRITICAL" and not critical.play_sound
    pipeline.sound_on = True
    assert not pipeline.step(frame(4500, ear=0.1)).play_sound


def test_calibration_hud_bounds_come_from_params_and_flip_to_personal():
    pipeline = make_pipeline()
    bounds = pipeline.hud_bounds()
    assert bounds["source"] == "population"
    assert bounds["ear_threshold"] == PARAMS["population"]["ear_threshold"]
    assert bounds["head_pose_z"] == PARAMS["head_pose_z"]

    # Feed a completed open -> closed -> open blink inside the 3 s memory
    ears = [0.30, 0.30, 0.10, 0.10, 0.30, 0.30]
    for i, ear in enumerate(ears):
        res = pipeline.step(frame(i * 100, ear=ear))
    assert res.hud_bounds == bounds
    assert res.blink_rate == pytest.approx(20.0)

    personal = {
        **PARAMS["population"],
        "ear_threshold": 0.145,
        "yaw_mu": 2.5,
        "yaw_sd": 4.0,
    }
    pipeline.window.me = personal
    updated = pipeline.step(frame(600, ear=0.30))
    assert updated.hud_bounds["source"] == "personal"
    assert updated.hud_bounds["ear_threshold"] == pytest.approx(0.145)
    assert updated.hud_bounds["yaw_mu"] == pytest.approx(2.5)
    assert updated.hud_bounds["head_pose_z"] == PARAMS["head_pose_z"]
