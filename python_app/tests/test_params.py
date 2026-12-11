import json
from pathlib import Path

import pytest

from python_app.detector import load_params


def small_params(calibrated=False):
    params = json.loads(Path("models/params_v0.json").read_text())
    params.update(params_version="v1" if calibrated else "v0", calibrated=calibrated)
    return params


def write(tmp_path, content):
    path = tmp_path / "params.json"
    path.write_text(content if isinstance(content, str) else json.dumps(content))
    return path


def test_stat_models_missing_file_is_uncalibrated(tmp_path):
    assert load_params(tmp_path / "nope.json") == (None, "UNCALIBRATED: no params file")


def test_stat_models_too_large_or_broken_json_is_refused(tmp_path):
    assert load_params(write(tmp_path, "x" * 1_000_001))[0] is None
    assert "not valid JSON" in load_params(write(tmp_path, "{oops"))[1]


@pytest.mark.parametrize(
    "break_it, reason",
    [
        (lambda p: p.pop("model"), "missing"),
        (lambda p: p["model"]["coefficients"].pop(), "shape"),
        (lambda p: p["model"]["coefficients"][0].append(5), "shape"),
    ],
)
def test_stat_models_broken_params_are_refused(tmp_path, break_it, reason):
    p = small_params()
    break_it(p)
    params, status = load_params(write(tmp_path, p))
    assert params is None and reason in status


def test_stat_models_v0_loads_but_says_uncalibrated(tmp_path):
    params, status = load_params(write(tmp_path, small_params(calibrated=False)))
    assert params is not None
    assert status == "UNCALIBRATED: trained on simulated data (v0)"


def test_stat_models_v1_is_calibrated(tmp_path):
    assert load_params(write(tmp_path, small_params(calibrated=True)))[1] == "CALIBRATED (v1)"


@pytest.mark.parametrize(
    "section, field, value",
    [
        ("timing", "observation_hz", 0),
        ("timing", "kss_every_ms", None),
        ("model", "intercept", None),
        ("features", "scale", [0.0] * 10),
        ("events", "enter_prob", float("nan")),
    ],
)
def test_stat_models_rejects_unusable_runtime_values(tmp_path, section, field, value):
    p = small_params()
    p[section][field] = value
    params, status = load_params(write(tmp_path, p))
    assert params is None
    assert status.startswith("UNCALIBRATED")


def test_confidence_real_params_that_fail_the_reliability_check_are_not_called_simulated(tmp_path):
    import json

    p = json.loads(Path("models/params_v0.json").read_text())
    p.update(trained_on="study, 10 people", calibrated=False, params_version="v1")
    path = tmp_path / "params_v1.json"
    path.write_text(json.dumps(p))
    params, status = load_params(path)
    assert params is not None
    assert status == "UNCALIBRATED: reliability check not passed (v1)"
