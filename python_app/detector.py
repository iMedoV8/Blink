"""The detector: applies R's numbers (params file) to the measurements. It invents no numbers."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

REQUIRED = [
    "params_version",
    "calibrated",
    "states",
    "population",
    "features",
    "model",
    "events",
    "alerts",
    "timing",
    "head_pose_z",
]
PRIORITY = ["Drowsy", "Using Phone", "Distracted", "Drinking", "Eating", "Normal"]


def load_params(path: Path | str) -> tuple[dict | None, str]:
    """Return (params, status). params is None when the file cannot be trusted."""
    path = Path(path)
    if not path.exists():
        return None, "UNCALIBRATED: no params file"
    if path.stat().st_size > 1_000_000:  # a safety limit, not a decision
        return None, "UNCALIBRATED: params file too large"
    try:
        p = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, "UNCALIBRATED: params file is not valid JSON"
    if not isinstance(p, dict):
        return None, "UNCALIBRATED: params file must be a JSON object"
    missing = [k for k in REQUIRED if k not in p]
    if missing:
        return None, f"UNCALIBRATED: missing {missing}"
    n_states, n_feat = len(p["states"]), len(p["features"]["names"])
    coef = p["model"]["coefficients"]
    intercept = p["model"].get("intercept")
    if (
        len(coef) != n_states
        or any(len(row) != n_feat for row in coef)
        or (intercept is not None and len(intercept) != n_states)
    ):
        return None, "UNCALIBRATED: model shape does not match"
    status = "CALIBRATED" if p["calibrated"] else "UNCALIBRATED: trained on simulated data"
    return p, f"{status} ({p['params_version']})"


def probabilities(x, center, scale, intercept, coefficients) -> np.ndarray:
    """State probabilities from one feature vector, with R's fitted numbers."""
    z = (np.asarray(x, dtype=float) - np.asarray(center, dtype=float)) / np.asarray(
        scale, dtype=float
    )
    scores = np.asarray(intercept, dtype=float) + np.asarray(coefficients, dtype=float) @ z
    scores = scores - scores.max()  # avoids overflow in exp
    exp_scores = np.exp(scores)
    return exp_scores / exp_scores.sum()


def primary_state(probs, states: list[str]) -> str:
    """The most probable state; a tie goes to the riskier state; Unknown without probabilities."""
    if probs is None:
        return "Unknown"
    best = max(probs)
    tied = [s for s, p in zip(states, probs, strict=True) if math.isclose(p, best)]
    return min(tied, key=PRIORITY.index)


class EventTracker:
    """Opens and closes events for one risky state, with two cut-offs (hysteresis)."""

    def __init__(self, enter_prob: float, exit_prob: float, min_event_ms: int):
        self.enter_prob = enter_prob
        self.exit_prob = exit_prob
        self.min_event_ms = min_event_ms
        self.above_since: int | None = None
        self.open_since: int | None = None

    def update(self, t_ms: int, prob: float | None) -> str | None:
        """Return 'opened', 'closed' or None. prob None = not visible: change nothing."""
        if prob is None:
            return None
        if self.open_since is None:
            if prob >= self.enter_prob:
                if self.above_since is None:
                    self.above_since = t_ms
                if t_ms - self.above_since >= self.min_event_ms:
                    self.open_since = self.above_since  # backdate to the real start
                    return "opened"
            else:
                self.above_since = None
        elif prob < self.exit_prob:
            self.open_since, self.above_since = None, None
            return "closed"
        return None

    def stop(self) -> bool:
        """The session ended. Return True if an event was open (it is saved as incomplete)."""
        was_open = self.open_since is not None
        self.open_since, self.above_since = None, None
        return was_open


class AlertPolicy:
    """How loud the warning for one open event is: OFF, INFO, WARNING or CRITICAL."""

    def __init__(self, alerts: dict):
        self.a = alerts
        self.last_closed: dict[str, int] = {}

    def level(self, state: str, opened_ms: int, now_ms: int, acknowledged: bool = False) -> str:
        """Return the alert level for an open event at now_ms."""
        cleared = self.last_closed.get(state)
        if cleared is not None and opened_ms - cleared < self.a["cooldown_ms"]:
            return "OFF"
        age = now_ms - opened_ms
        if (
            state in self.a["critical_states"]
            and age >= self.a["critical_after_ms"]
            and not acknowledged
        ):
            return "CRITICAL"
        if age >= self.a["warning_after_ms"]:
            return "WARNING"
        return "INFO"

    def closed(self, state: str, t_ms: int) -> None:
        """Record when an event closed so cooldown can apply."""
        self.last_closed[state] = t_ms
