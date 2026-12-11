from types import SimpleNamespace

import numpy as np
from PySide6.QtWidgets import QApplication

from python_app.detector import StepResult
from python_app.window import DISCLAIMER, BlinkWindow

app = QApplication.instance() or QApplication([])


def result(**changes):
    r = dict(
        t_ms=12_000,
        state="Drowsy",
        probs={"Normal": 0.2, "Drowsy": 0.8},
        alert_level="WARNING",
        play_sound=False,
        image=None,
        fps=17.0,
        opened=["Drowsy"],
    )
    return SimpleNamespace(**{**r, **changes})


def test_screen_warning_window_shows_state_bars_banner_and_event():
    w = BlinkWindow(["Normal", "Drowsy"], "UNCALIBRATED: trained on simulated data (v0)")
    w.show_result(result())
    assert w.state_card.text() == "Drowsy"
    assert w.bars["Drowsy"].value() == 80
    assert w.banner.text() == "Drowsy · Warning"
    assert w.ack_button.isVisibleTo(w)
    assert w.events.count() == 1


def test_screen_warning_window_shows_the_first_info_banner():
    w = BlinkWindow(["Normal", "Using Phone"], "CALIBRATED")
    w.show_result(StepResult(t_ms=1000, state="Using Phone", probs=None, alert_level="INFO"))
    assert w.banner.property("severity") == "INFO"
    assert w.banner.text() == "Using Phone · Info"


def test_screen_warning_info_banner_uses_the_configured_escalation_time():
    w = BlinkWindow(["Normal", "Using Phone"], "CALIBRATED", alerts={"warning_after_ms": 1750})
    w.show_result(StepResult(t_ms=1000, state="Using Phone", probs=None, alert_level="INFO"))
    assert w.banner.property("severity") == "INFO"
    assert w.banner.text() == "Using Phone · Info · becomes a warning after 1.75 s"


def test_screen_warning_unknown_and_camera_loss():
    w = BlinkWindow(["Normal", "Drowsy"], "UNCALIBRATED: no params file")
    w.show_result(result(state="Unknown", probs=None, alert_level="OFF", opened=[]))
    assert w.bars["Drowsy"].value() == 0 and w.banner.text() == ""
    w.show_result(None)
    assert w.state_card.text() == "Camera lost"


def test_screen_warning_acknowledge_button_sends_an_action():
    w = BlinkWindow(["Normal"], "x")
    seen = []
    w.action.connect(seen.append)
    w.ack_button.click()
    assert seen == ["acknowledge"]


def test_screen_warning_window_fits_the_available_screen_before_and_after_a_large_frame():
    w = BlinkWindow(
        ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"], "CALIBRATED"
    )
    w.resize(2000, 1200)
    w.show()
    try:
        app.processEvents()
        available = w.screen().availableGeometry()
        assert available.contains(w.frameGeometry())
        w.show_result(result(image=np.zeros((1080, 1920, 3), dtype=np.uint8)))
        app.processEvents()
        assert available.contains(w.frameGeometry())
        assert w.rect().contains(w.ack_button.geometry())
        assert w.banner.isVisible() and w.ack_button.isVisible()
    finally:
        w.close()


def test_safety_disclaimer_says_not_a_safety_device():
    assert "Not a safety device" in DISCLAIMER and "Never use while driving" in DISCLAIMER
