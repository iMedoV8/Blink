import dataclasses
import json
from pathlib import Path

from pytest import approx

from python_app.detector import WindowFeatures, closed_frac, mean_abs_z
from python_app.vision import FrameFeatures

FIELDS = [f.name for f in dataclasses.fields(FrameFeatures)]
CASE = json.loads((Path(__file__).parent / "fixtures" / "window_case.json").read_text())


def record(**values) -> FrameFeatures:
    """A FrameFeatures with every field None except the ones given."""
    values.setdefault("face_visible", values.get("visibility", 0) > 0)
    return FrameFeatures(**{**dict.fromkeys(FIELDS), **values})


def visible_record(t_ms, **values) -> FrameFeatures:
    return record(**{**CASE["frames"][0], "t_ms": t_ms, **values})


def window_from_case(personal: dict | None = None) -> WindowFeatures:
    params = {
        "timing": {"window_ms": CASE["window_ms"], "visibility_floor": CASE["visibility_floor"]},
        "features": {"fill": CASE["fill"]},
        "population": CASE["setup"],
    }
    return WindowFeatures(params, personal=personal)


def test_drowsiness_closed_frac_counts_only_valid_frames():
    assert closed_frac([0.1, 0.3, None, 0.1], threshold=0.2) == approx(2 / 3)
    assert closed_frac([None, None], threshold=0.2) is None


def test_distraction_mean_abs_z():
    assert mean_abs_z([10, -10, None], mu=0, sd=5) == approx(2)


def test_stat_models_python_features_match_the_shared_fixture():
    wf = window_from_case()
    for frame in CASE["frames"]:
        wf.add(record(**frame))
    assert wf.compute() == approx(CASE["expected"])


def test_classify_mostly_hidden_face_gives_no_features():
    wf = window_from_case()
    for t in range(0, 1000, 100):
        wf.add(visible_record(t) if t < 400 else record(t_ms=t, visibility=0))
    assert wf.compute() is None  # 4 of 10 frames visible: Unknown


def test_phone_score_is_the_highest_phone_score_and_0_without_a_phone():
    wf = window_from_case()
    wf.add(visible_record(0, obj_class="cup", obj_score=0.9))
    assert wf.compute()["phone_score"] == 0

    wf.add(visible_record(100, obj_class="cell phone", obj_score=0.7))
    wf.add(visible_record(200, obj_class="cell phone", obj_score=0.4))
    assert wf.compute()["phone_score"] == approx(0.7)


def test_drinking_cup_score_covers_cup_and_bottle():
    wf = window_from_case()
    wf.add(visible_record(0, obj_class="cup", obj_score=0.4))
    assert wf.compute()["cup_score"] == approx(0.4)

    wf.add(visible_record(100, obj_class="bottle", obj_score=0.8))
    wf.add(visible_record(200, obj_class="cup", obj_score=0.5))
    assert wf.compute()["cup_score"] == approx(0.8)


def test_eating_hand_mouth_min_uses_the_fill_value_without_a_hand_and_food_score():
    wf = window_from_case()
    wf.add(visible_record(0, obj_class="bottle", obj_score=0.9))
    assert wf.compute()["hand_mouth_min"] == approx(3.0)
    assert wf.compute()["food_score"] == 0

    wf.add(visible_record(100, hand_mouth_d=0.4, obj_class="apple", obj_score=0.6))
    wf.add(visible_record(200, hand_mouth_d=0.8, obj_class="sandwich", obj_score=0.3))
    features = wf.compute()
    assert features["hand_mouth_min"] == approx(0.4)
    assert features["food_score"] == approx(0.6)


def test_distraction_yaw_z_and_pitch_z_for_known_personal_values():
    personal = {**CASE["setup"], "yaw_mu": 10, "yaw_sd": 2, "pitch_mu": 6, "pitch_sd": 2}
    wf = window_from_case(personal=personal)
    wf.add(visible_record(0, yaw_deg=14, pitch_deg=-2))
    wf.add(visible_record(100, yaw_deg=2, pitch_deg=6))
    features = wf.compute()
    assert features["yaw_z"] == approx(3)  # Mean of the absolute z-scores 2 and 4.
    assert features["pitch_z"] == approx(-2)  # Mean of the signed z-scores -4 and 0.


def test_classify_window_keeps_only_the_last_window_ms():
    wf = window_from_case()
    wf.add(visible_record(0, obj_class="cell phone", obj_score=0.9))
    wf.add(visible_record(100, obj_class="cell phone", obj_score=0.8))
    wf.add(visible_record(101, obj_class="cell phone", obj_score=0.6))
    wf.add(visible_record(1100))
    assert wf.compute()["phone_score"] == approx(0.6)  # Only 101 and 1100 are in the window.


def test_drowsiness_ear_z_uses_the_mean_of_valid_eye_measurements():
    wf = window_from_case()
    wf.add(visible_record(0, ear_avg=0.3))
    wf.add(visible_record(100, ear_avg=None))
    wf.add(visible_record(200, ear_avg=0.2))
    assert wf.compute()["ear_z"] == approx(-1)  # (0.25 - 0.30) / 0.05


def test_eating_mar_max_is_the_largest_mouth_opening():
    wf = window_from_case()
    wf.add(visible_record(0, mar=0.2))
    wf.add(visible_record(100, mar=0.5))
    wf.add(visible_record(200, mar=0.3))
    assert wf.compute()["mar_max"] == approx(0.5)


def test_phone_hand_ear_min_uses_the_closest_hand_or_the_fill_value():
    wf = window_from_case()
    wf.add(visible_record(0))
    assert wf.compute()["hand_ear_min"] == approx(3.0)

    wf.add(visible_record(100, hand_ear_d=0.3))
    wf.add(visible_record(200, hand_ear_d=0.7))
    assert wf.compute()["hand_ear_min"] == approx(0.3)


def test_drowsiness_blink_rate_counts_completed_blinks_on_hand_made_ear():
    wf = window_from_case(personal={**CASE["setup"], "ear_threshold": 0.24})
    for i, ear in enumerate([0.1, 0.1, 0.24, None, 0.12, 0.28, 0.12]):
        wf.add(visible_record(i * 100, ear_avg=ear))
    # One completed open-closed-open blink; the trailing closure never reopens.
    assert wf.compute()["blink_rate"] == approx(60)

    unfinished = window_from_case(personal={**CASE["setup"], "ear_threshold": 0.24})
    for i, ear in enumerate([0.28, 0.12, 0.11, 0.10]):
        unfinished.add(visible_record(i * 100, ear_avg=ear))
    assert unfinished.compute()["blink_rate"] == approx(0)


def test_drowsiness_window_prunes_at_model_tick_with_uneven_frame_times():
    wf = window_from_case(personal={**CASE["setup"], "ear_threshold": 0.24})
    for t_ms, ear in [(0, 0.30), (200, 0.10), (400, 0.30), (600, 0.30), (800, 0.30), (950, 0.30)]:
        wf.add(visible_record(t_ms, ear_avg=ear))
    # At t=950 ms the 0 ms sample is inside the 1000 ms window, so 0->200->400 is one blink.
    assert wf.compute(950)["blink_rate"] == approx(60)
    # At t=1000 ms without a new saved frame, t=0 must be pruned to match R's (0, 1000] window.
    assert wf.compute(1000)["blink_rate"] == approx(0)
