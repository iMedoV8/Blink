"""The shipped model on hand-made scenes (specs/031): the actions that used to be missed must open
an event, and the look-alikes next to them must not. Distances are in eye-distances."""

import copy
from datetime import UTC, datetime

import pytest

from python_app.detector import Pipeline, load_params
from python_app.main import PARAMS_FILE
from python_app.vision import FrameFeatures

PARAMS, STATUS = load_params(PARAMS_FILE)
ME = {  # one person's accepted set-up, so the scenes do not depend on the population values
    "ear_threshold": 0.16,
    "ear_open_mu": 0.29,
    "ear_open_sd": 0.05,
    "yaw_mu": 0.0,
    "yaw_sd": 4.0,
    "pitch_mu": -6.0,
    "pitch_sd": 4.0,
}
REST = {
    "visibility": 1.0,
    "ear_avg": 0.29,
    "mar": 0.006,
    "yaw_deg": 1.0,
    "pitch_deg": -6.0,
    "roll_deg": 0.0,
    "gaze_down": 0.12,
    "gaze_side": 0.2,
    "jaw_open": 0.02,
    "mouth_pucker": 0.1,
}
NONE = {name: None for name in FrameFeatures.__dataclass_fields__}


def play(scene, seconds=6.0, params=PARAMS):
    """Four seconds of rest, then the scene. Returns the pipeline and the results."""
    pipe = Pipeline(copy.deepcopy(params), "S1", datetime(2026, 12, 13, tzinfo=UTC), personal=ME)
    results = []
    for i in range(int((4.0 + seconds) * 10)):
        values = {**NONE, **REST, "face_visible": True, "t_ms": i * 100}
        if i >= 40:
            values.update(scene(i - 40))
        values["ear_l"] = values["ear_r"] = values["ear_avg"]
        results.append(pipe.step(FrameFeatures(**values)))
    return pipe, results


def opened(scene, **kw):
    return {state for r in play(scene, **kw)[1] for state in r.opened}


ACTIONS = {
    "Drinking": lambda i: {
        "cup_score": 0.8,
        "cup_mouth_d": 0.05,
        "hand_mouth_d": 0.3,
        "hand_ear_d": 1.2,
        "pitch_deg": 4.0,
        "mar": 0.04,
    },
    "Eating": lambda i: {
        "food_score": 0.5,
        "food_mouth_d": 0.1,
        "hand_mouth_d": 0.1,
        "hand_ear_d": 1.4,
        "mar": 0.25 if i % 6 < 3 else 0.02,
    },
    "Using Phone": lambda i: {
        "phone_score": 0.7,
        "phone_face_d": 0.05,
        "phone_hand_d": 0.0,
        "hand_ear_d": 0.15,
        "hand_mouth_d": 0.8,
    },
}


@pytest.mark.parametrize("state", ACTIONS)
def test_classify_a_clear_action_opens_its_event(state):
    assert opened(ACTIONS[state]) == {state}


def test_phone_texting_low_in_the_hand_opens_using_phone():
    def texting(i):
        return {
            "phone_score": 0.7,
            "phone_face_d": 1.8,
            "phone_hand_d": 0.0,
            "hand_mouth_d": 2.0,
            "hand_ear_d": 2.2,
            "pitch_deg": -16.0,
            "gaze_down": 0.5,
        }

    assert opened(texting) == {"Using Phone"}


LOOK_ALIKES = {
    "phone on the desk": lambda i: {"phone_score": 0.8, "phone_face_d": 3.5},
    "bottle on the desk": lambda i: {"cup_score": 0.9, "cup_mouth_d": 3.5},
    "talking": lambda i: {"mar": 0.12 if i % 5 < 2 else 0.02, "jaw_open": 0.1},
    "sitting still": lambda i: {},
    "a normal blink": lambda i: {"ear_avg": 0.08} if i % 35 < 2 else {},
}


@pytest.mark.parametrize("name", LOOK_ALIKES)
def test_classify_look_alikes_stay_normal(name):
    assert opened(LOOK_ALIKES[name], seconds=10) == set()


def test_drowsiness_three_seconds_of_closed_eyes_is_sleeping_and_critical():
    pipe, results = play(
        lambda i: {"ear_avg": 0.05, "gaze_down": 0.7}, seconds=5
    )  # closed eyes read as down
    asleep = [r for r in results if r.detail == "Sleeping"]
    after = PARAMS["alerts"]["sleeping_after_ms"]
    assert asleep and asleep[0].t_ms - 4000 >= after
    assert asleep[0].t_ms - 4000 <= after + 2 * PARAMS["timing"]["step_ms"]
    assert asleep[0].state == "Drowsy"  # the brief's category is unchanged
    assert asleep[0].alert_level == "CRITICAL"
    assert sum(r.play_sound for r in results) == 1
    assert pipe.open["Drowsy"]["reason"] == "Sleeping"


def test_drowsiness_a_yawn_is_not_eating_and_never_critical():
    pipe, results = play(lambda i: {"mar": 0.75, "jaw_open": 0.7, "ear_avg": 0.22}, seconds=8)
    seen = {r.detail for r in results}
    assert "Yawning" in seen
    assert {s for r in results for s in r.opened} == {"Drowsy"}
    assert "CRITICAL" not in {r.alert_level for r in results}
    assert pipe.open["Drowsy"]["reason"] == "Yawning"


def test_drowsiness_a_yawn_that_ends_with_closed_eyes_does_not_count_as_drowsy_time():
    def scene(i):  # four seconds of yawning, then one second with the eyes still shut
        if i < 40:
            return {"mar": 0.8, "ear_avg": 0.12, "gaze_down": 0.5}
        return {"ear_avg": 0.06, "gaze_down": 0.7} if i < 50 else {}

    assert "CRITICAL" not in {r.alert_level for r in play(scene, seconds=8)[1]}


def test_drowsiness_a_long_yawn_with_squeezed_eyes_is_not_sleeping():
    _, results = play(lambda i: {"mar": 0.8, "jaw_open": 0.7, "ear_avg": 0.12}, seconds=6)
    assert "Sleeping" not in {r.detail for r in results}
    assert "CRITICAL" not in {r.alert_level for r in results}


def snack(i, food_score=None):
    """The live test of 2026-12-13: hand at the mouth, eyes lowered to the food, chewing."""
    values = {
        "hand_mouth_d": 0.02,
        "hand_ear_d": 0.9,
        "ear_avg": 0.18,
        "gaze_down": 0.45,
        "pitch_deg": -2.0,
        "mar": 0.16 if i % 6 < 3 else 0.03,
    }
    if food_score is not None:
        values.update(food_score=food_score, food_mouth_d=0.05)
    return values


def test_eating_with_lowered_eyes_is_not_drowsy():
    assert "Drowsy" not in opened(snack)


def test_eating_food_seen_only_faintly_opens_eating():
    assert opened(lambda i: snack(i, food_score=0.3)) == {"Eating"}


def test_distraction_looking_down_is_not_sleeping():
    looking_down = play(lambda i: {"ear_avg": 0.19, "gaze_down": 0.45, "pitch_deg": -12.0})[1]
    assert "Sleeping" not in {r.detail for r in looking_down}


def test_stat_models_a_state_can_have_its_own_opening_cut_off(tmp_path):
    import json

    params = copy.deepcopy(PARAMS)
    params["events"]["enter_by_state"] = {"Eating": 0.55}
    pipe = Pipeline(params, "S1", datetime(2026, 12, 13, tzinfo=UTC))
    assert pipe.trackers["Eating"].enter_prob == 0.55
    assert pipe.trackers["Drowsy"].enter_prob == params["events"]["enter_prob"]
    path = tmp_path / "params.json"
    for bad in ({"Eating": 0.1}, {"Reading": 0.6}):  # below the closing cut-off; unknown state
        params["events"]["enter_by_state"] = bad
        path.write_text(json.dumps(params))
        assert load_params(path)[0] is None


def test_stat_models_params_with_a_wrong_class_map_are_rejected(tmp_path):
    import json

    broken = copy.deepcopy(PARAMS)
    broken["model"]["class_state"][-1] = "Asleep"
    path = tmp_path / "params.json"
    path.write_text(json.dumps(broken))
    assert load_params(path)[0] is None
