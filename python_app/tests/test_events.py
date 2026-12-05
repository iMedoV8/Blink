from python_app.detector import EventTracker


def run(probs, step_ms=500):
    """Feed a list of probabilities, one every step_ms; return the tracker and what happened."""
    tracker = EventTracker(enter_prob=0.6, exit_prob=0.4, min_event_ms=1000)
    changes = [tracker.update(i * step_ms, p) for i, p in enumerate(probs)]
    return tracker, changes


def test_drowsiness_three_seconds_high_opens_one_event_with_the_right_start():
    tracker, changes = run([0.1, 0.9, 0.9, 0.9])
    assert changes == [None, None, None, "opened"]
    assert tracker.open_since == 500


def test_drowsiness_a_short_blink_opens_nothing():
    assert "opened" not in run([0.1, 0.9, 0.1, 0.1])[1]


def test_drowsiness_a_150_ms_blink_opens_nothing():
    probs = [0.1] * 4 + [0.9] * 3 + [0.1] * 4  # 3 samples 50 ms apart: high for 150 ms
    assert "opened" not in run(probs, step_ms=50)[1]


def test_classify_wobbling_between_the_cut_offs_makes_no_extra_events():
    _, changes = run([0.9, 0.9, 0.9, 0.5, 0.65, 0.45, 0.55, 0.3])
    assert changes.count("opened") == 1 and changes.count("closed") == 1


def test_event_log_hidden_face_changes_nothing_and_stop_reports_the_open_event():
    tracker, changes = run([0.9, 0.9, 0.9, None, None])
    assert changes.count("opened") == 1 and "closed" not in changes
    assert tracker.stop() is True and tracker.open_since is None
