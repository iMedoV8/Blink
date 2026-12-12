from types import SimpleNamespace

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
    assert w.banner.text() == "WARNING: Drowsy"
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


def test_safety_disclaimer_says_not_a_safety_device():
    assert "Not a safety device" in DISCLAIMER and "Never use while driving" in DISCLAIMER


def test_screen_reference_theme_uses_translucent_rounded_camera_panels():
    from python_app.window import DARK_STYLESHEET

    assert "#060A12" in DARK_STYLESHEET
    assert "background-color: rgba(15, 23, 38, 0.88)" in DARK_STYLESHEET
    assert "border-radius: 18px" in DARK_STYLESHEET


def test_dashboard_state_evidence_includes_elapsed_time_and_head_pose():
    w = BlinkWindow(["Normal", "Drowsy"], "UNCALIBRATED")
    w.show_result(result(t_ms=2000, measurements=(0.27, 12, -4)))
    w.show_result(result(t_ms=4250, measurements=(0.25, 10, -2)))

    assert "2.2 s" in w.state_metrics.text()
    assert "0.25 mean EAR" in w.state_metrics.text()
    assert "Yaw 10°" in w.state_metrics.text()
    assert "Pitch -2°" in w.state_metrics.text()


def test_screen_tour_explains_the_real_live_ui_without_changing_detector_state():
    w = BlinkWindow(["Normal", "Drowsy"], "UNCALIBRATED")
    w.show_result(result(t_ms=2000, measurements=(0.27, 12, -4)))
    state = w.state_card.text()

    w.tour_button.click()
    assert w.tour_dialog.isVisible()
    assert "camera" in w.tour_dialog.message.text().lower()
    w.tour_dialog.next_button.click()
    assert "probabilit" in w.tour_dialog.message.text().lower()
    assert w.state_card.text() == state
    w.tour_dialog.done_button.click()
