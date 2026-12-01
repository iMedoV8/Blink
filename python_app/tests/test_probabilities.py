import math

from pytest import approx

from python_app.detector import primary_state, probabilities

STATES = ["Normal", "Drowsy"]


def test_classify_probabilities_add_up_to_one():
    p = probabilities([1.0, 2.0], [0, 0], [1, 1], [0.1, -0.3], [[0.5, 0.1], [-0.2, 0.7]])
    assert p.sum() == approx(1)


def test_classify_hand_computed_softmax():
    # scores 0 and ln 3 -> probabilities 1/4 and 3/4
    p = probabilities([0.0], [0], [1], [0, math.log(3)], [[0], [0]])
    assert p.tolist() == approx([0.25, 0.75])


def test_classify_standardises_with_center_and_scale():
    # x = 5, center 3, scale 2 -> z = 1; Drowsy score = 1 * ln 3
    p = probabilities([5.0], [3], [2], [0, 0], [[0], [math.log(3)]])
    assert p.tolist() == approx([0.25, 0.75])


def test_classify_no_features_is_unknown_and_ties_go_to_the_riskier_state():
    assert primary_state(None, STATES) == "Unknown"
    assert primary_state([0.5, 0.5], STATES) == "Drowsy"
    assert primary_state([0.7, 0.3], STATES) == "Normal"
