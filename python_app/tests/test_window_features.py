import dataclasses
import json
from math import exp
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
        "timing": {
            "window_ms": CASE["window_ms"],
            "memory_ms": CASE["memory_ms"],
            "visibility_floor": CASE["visibility_floor"],
        },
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
    assert wf.compute() == approx(CASE["expected"], abs=1e-9, rel=0)


def test_classify_mostly_hidden_face_gives_no_features():
    wf = window_from_case()
    for t in range(0, 1000, 100):
        wf.add(visible_record(t) if t < 400 else record(t_ms=t, visibility=0))
    assert wf.compute() is None  # 4 of 10 frames visible: Unknown


def test_phone_near_selects_the_best_distance_weighted_score():
    wf = window_from_case()
    wf.add(visible_record(0, obj_class="cup", obj_score=0.9, cup_score=0.9, cup_mouth_d=0))
    assert wf.compute()["phone_near"] == 0
    wf.add(visible_record(100, phone_score=0.9, phone_face_d=5))
    assert wf.compute()["phone_near"] == approx(0.9 * exp(-5))
    wf.add(visible_record(200, phone_score=0.7, phone_face_d=0.1))
    wf.add(visible_record(300, phone_score=0.4, phone_face_d=0))
    assert wf.compute()["phone_near"] == approx(0.7 * exp(-0.1))


def test_drinking_cup_near_covers_cup_and_bottle():
    wf = window_from_case()
    wf.add(visible_record(0, obj_class="cup", obj_score=0.4, cup_score=0.4, cup_mouth_d=0.2))
    assert wf.compute()["cup_near"] == approx(0.4 * exp(-0.2))
    wf.add(visible_record(100, obj_class="bottle", obj_score=0.8, cup_score=0.8, cup_mouth_d=0.3))
    wf.add(visible_record(200, obj_class="cup", obj_score=0.5, cup_score=0.5, cup_mouth_d=0))
    assert wf.compute()["cup_near"] == approx(0.8 * exp(-0.3))


def test_eating_hand_mouth_near_uses_fill_without_a_hand_and_scores_food():
    wf = window_from_case()
    wf.add(visible_record(0, obj_class="bottle", obj_score=0.9, cup_score=0.9, cup_mouth_d=0))
    assert wf.compute()["hand_mouth_near"] == 0
    assert wf.compute()["food_near"] == 0
    wf.add(
        visible_record(
            100,
            hand_mouth_d=0.4,
            obj_class="apple",
            obj_score=0.6,
            food_score=0.6,
            food_mouth_d=0.2,
        )
    )
    wf.add(
        visible_record(
            200,
            hand_mouth_d=0.8,
            obj_class="sandwich",
            obj_score=0.3,
            food_score=0.3,
            food_mouth_d=0,
        )
    )
    features = wf.compute()
    assert features["hand_mouth_near"] == approx(exp(-0.4))
    assert features["food_near"] == approx(0.6 * exp(-0.2))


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
    for t, score in [(0, 0.9), (100, 0.8), (101, 0.6)]:
        wf.add(visible_record(t, phone_score=score, phone_face_d=0, hand_ear_d=1 - score))
    wf.add(visible_record(1100))
    assert wf.compute()["hand_ear_near"] == approx(exp(-0.4))
    assert wf.compute()["phone_near"] == approx(0.9)
    wf.add(visible_record(3100))
    assert wf.compute()["phone_near"] == approx(0.6)


def test_drowsiness_ear_z_uses_the_mean_of_valid_eye_measurements():
    wf = window_from_case()
    wf.add(visible_record(0, ear_avg=0.3))
    wf.add(visible_record(100, ear_avg=None))
    wf.add(visible_record(200, ear_avg=0.2))
    assert wf.compute()["ear_z"] == approx(-1)  # (0.25 - 0.30) / 0.05


def test_eating_mouth_open_and_motion():
    wf = window_from_case()
    wf.add(visible_record(0, mar=0.2))
    wf.add(visible_record(100, mar=0.5))
    wf.add(visible_record(200, mar=0.3))
    assert wf.compute()["mouth_open"] == approx(1 / 3)
    assert wf.compute()["mouth_motion"] == approx(0.25)


def test_phone_hand_ear_near_uses_the_closest_hand_or_the_fill_value():
    wf = window_from_case()
    wf.add(visible_record(0))
    assert wf.compute()["hand_ear_near"] == 0

    wf.add(visible_record(100, hand_ear_d=0.3))
    wf.add(visible_record(200, hand_ear_d=0.7))
    assert wf.compute()["hand_ear_near"] == approx(exp(-0.3))


def test_drowsiness_blink_rate_counts_completed_blinks_on_hand_made_ear():
    wf = window_from_case(personal={**CASE["setup"], "ear_threshold": 0.24})
    for i, ear in enumerate([0.1, 0.1, 0.24, None, 0.12, 0.28, 0.12]):
        wf.add(visible_record(i * 100, ear_avg=ear))
    # One completed open-closed-open blink; the trailing closure never reopens.
    assert wf.compute()["blink_rate"] == approx(20)

    unfinished = window_from_case(personal={**CASE["setup"], "ear_threshold": 0.24})
    for i, ear in enumerate([0.28, 0.12, 0.11, 0.10]):
        unfinished.add(visible_record(i * 100, ear_avg=ear))
    assert unfinished.compute()["blink_rate"] == approx(0)


def test_drowsiness_window_prunes_at_model_tick_with_uneven_frame_times():
    wf = window_from_case(personal={**CASE["setup"], "ear_threshold": 0.24})
    for t_ms, ear in [(0, 0.30), (200, 0.10), (400, 0.30), (600, 0.30), (800, 0.30), (2950, 0.30)]:
        wf.add(visible_record(t_ms, ear_avg=ear))
    # At t=2950 ms the 0 ms sample is inside the 3000 ms memory, so 0->200->400 is one blink.
    assert wf.compute(2950)["blink_rate"] == approx(20)
    # At t=3000 ms without a new saved frame, t=0 must be pruned to match R's (0, 3000] window.
    assert wf.compute(3000)["blink_rate"] == approx(0)
