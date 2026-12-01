from python_app.detector import AlertPolicy

ALERTS = {
    "warning_after_ms": 1500,
    "critical_after_ms": 4000,
    "critical_states": ["Drowsy"],
    "cooldown_ms": 10000,
}


def test_screen_warning_escalates_info_warning_critical():
    policy = AlertPolicy(ALERTS)
    levels = [policy.level("Drowsy", opened_ms=0, now_ms=t) for t in (0, 1500, 4000)]
    assert levels == ["INFO", "WARNING", "CRITICAL"]


def test_screen_warning_non_critical_state_stops_at_warning():
    assert AlertPolicy(ALERTS).level("Eating", 0, 60_000) == "WARNING"


def test_sound_alert_acknowledged_never_reaches_critical():
    assert AlertPolicy(ALERTS).level("Drowsy", 0, 9000, acknowledged=True) == "WARNING"


def test_screen_warning_cooldown_keeps_a_new_event_quiet():
    policy = AlertPolicy(ALERTS)
    policy.closed("Drowsy", t_ms=5000)
    assert policy.level("Drowsy", opened_ms=8000, now_ms=12_000) == "OFF"
    assert policy.level("Drowsy", opened_ms=20_000, now_ms=20_000) == "INFO"
