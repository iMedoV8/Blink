"""The detector: applies R's numbers (params file) to the measurements. It invents no numbers."""

from __future__ import annotations

import json
import math
import threading
from collections import deque
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from python_app.storage.db import update_event, write_rows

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
FEATURE_NAMES = (
    "ear_z",
    "closed_frac",
    "blink_rate",
    "yaw_z",
    "pitch_z",
    "gaze_down",
    "mouth_open",
    "mouth_motion",
    "hand_mouth_near",
    "hand_ear_near",
    "phone_near",
    "cup_near",
    "food_near",
)
PRIORITY = ["Drowsy", "Using Phone", "Distracted", "Drinking", "Eating", "Normal"]


def load_params(path: Path | str) -> tuple[dict | None, str]:
    """Return (params, status). params is None when the file cannot be trusted."""
    path = Path(path)
    try:
        if path.stat().st_size > 1_000_000:  # file-size guard
            return None, "UNCALIBRATED: params file too large"
        p = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None, "UNCALIBRATED: no params file"
    except (json.JSONDecodeError, UnicodeDecodeError, OSError, RecursionError):
        return None, "UNCALIBRATED: params file is not valid JSON"
    if not isinstance(p, dict):
        return None, "UNCALIBRATED: params file must be a JSON object"
    missing = [key for key in REQUIRED if key not in p]
    if missing:
        return None, f"UNCALIBRATED: missing {missing}"
    try:
        problem = _params_problem(p)
    except (KeyError, TypeError, ValueError, OverflowError):
        problem = "invalid or incomplete runtime fields"
    if problem:
        return None, f"UNCALIBRATED: {problem}"
    if p["calibrated"]:
        status = "CALIBRATED"
    elif "simulat" in str(p.get("trained_on", "simulated")).lower():
        status = "UNCALIBRATED: trained on simulated data"
    else:  # real data, but the reliability check did not pass (statistics.md section 6)
        status = "UNCALIBRATED: reliability check not passed"
    return p, f"{status} ({p['params_version']})"


def _params_problem(params: dict) -> str | None:
    """Validate the fields that the live detector will read."""

    def finite(value):
        return type(value) in (int, float) and math.isfinite(value)

    def vector(values, size):
        return isinstance(values, list) and len(values) == size and all(map(finite, values))

    def numbers(fields, keys, minimum=None, *, strict=False):
        for key in keys:
            value = fields[key]
            if not finite(value):
                return False
            if minimum is not None and (value < minimum or (strict and value == minimum)):
                return False
        return True

    states = params["states"]
    features, model = params["features"], params["model"]
    feature_names = features["names"]
    if not isinstance(states, list) or sorted(states) != sorted(PRIORITY):
        return "invalid behaviour labels"
    if not isinstance(feature_names, list) or sorted(feature_names) != sorted(FEATURE_NAMES):
        return "invalid feature names"
    coefficients = model["coefficients"]
    classes = model.get("classes", states)  # the model may also learn parts of a state (Yawning)
    class_state = model.get("class_state", classes)  # the state each class counts as
    if not isinstance(classes, list) or not isinstance(class_state, list):
        return "invalid model classes"
    if len(class_state) != len(classes):
        return "invalid model classes"
    if (
        not isinstance(coefficients, list)
        or len(coefficients) != len(classes)
        or not all(vector(row, len(feature_names)) for row in coefficients)
        or not vector(model["intercept"], len(classes))
        or sorted(set(class_state)) != sorted(states)
    ):
        return "model shape does not match"
    if not all(vector(features[key], len(feature_names)) for key in ("center", "scale")):
        return "invalid feature centre or scale"
    if any(value <= 0 for value in features["scale"]):
        return "feature scales must be positive"

    population, timing, alerts, events = (
        params[key] for key in ("population", "timing", "alerts", "events")
    )
    if (
        not numbers(population, ("ear_threshold", "ear_open_mu", "yaw_mu", "pitch_mu"))
        or not numbers(population, ("ear_open_sd", "yaw_sd", "pitch_sd"), 0, strict=True)
        or not numbers(features["fill"], ("hand_mouth_near", "hand_ear_near"))
        or not numbers(params, ("head_pose_z",), 0, strict=True)
        or type(params["calibrated"]) is not bool
        or not isinstance(params["params_version"], str)
        or not params["params_version"]
    ):
        return "invalid set-up or model metadata"
    if (
        not numbers(
            timing,
            ("window_ms", "memory_ms", "step_ms", "observation_hz", "yolo_conf", "hand_conf"),
            0,
            strict=True,
        )
        or timing["memory_ms"] < timing["window_ms"]
        or max(timing["yolo_conf"], timing["hand_conf"]) > 1
        or not numbers(timing, ("visibility_floor",))
        or not 0 <= timing["visibility_floor"] <= 1
        or any(
            type(timing[k]) is not int or timing[k] <= 0
            for k in ("kss_every_ms", "yolo_every_n_frames")
        )
        or not numbers(timing["setup_ms"], ("forward", "blink", "closed"), 0, strict=True)
    ):
        return "invalid timing"
    by_state = events.get("enter_by_state", {})  # R may give a state its own opening cut-off
    if (
        set(events) - {"enter_by_state"} != {"enter_prob", "exit_prob", "min_event_ms"}
        or not numbers(events, ("enter_prob", "exit_prob", "min_event_ms"), 0)
        or not set(by_state) <= set(states)
        or not numbers(by_state, by_state)
        or any(not events["exit_prob"] < value <= 1 for value in by_state.values())
        or not 0 <= events["exit_prob"] < events["enter_prob"] <= 1
        or not numbers(alerts, ("warning_after_ms", "critical_after_ms", "cooldown_ms"), 0)
        or not numbers(alerts, ("sleeping_after_ms",), 0, strict=True)
        or alerts["critical_after_ms"] < alerts["warning_after_ms"]
        or not isinstance(alerts["critical_states"], list)
        or not set(alerts["critical_states"]) <= set(states)
    ):
        return "invalid event or alert settings"
    return None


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

    def level(
        self,
        state: str,
        opened_ms: int,
        now_ms: int,
        acknowledged: bool = False,
        detail: str | None = None,
        yawned_ms: int | None = None,
    ) -> str:
        """Return the alert level for an open event at now_ms.

        Sleeping is critical at once, even in the cooldown. A yawn is never critical, and the
        time up to its end (yawned_ms) does not count toward critical.
        """
        if detail == "Sleeping" and not acknowledged:
            return "CRITICAL"
        cleared = self.last_closed.get(state)
        if cleared is not None and opened_ms - cleared < self.a["cooldown_ms"]:
            return "OFF"
        age = now_ms - opened_ms
        if (
            state in self.a["critical_states"]
            and now_ms - max(opened_ms, yawned_ms or 0) >= self.a["critical_after_ms"]
            and not acknowledged
            and detail != "Yawning"
        ):
            return "CRITICAL"
        if age >= self.a["warning_after_ms"]:
            return "WARNING"
        return "INFO"

    def closed(self, state: str, t_ms: int) -> None:
        """Record when an event closed so cooldown can apply."""
        self.last_closed[state] = t_ms


def mean_or_none(values) -> float | None:
    valid = [v for v in values if v is not None]
    return sum(valid) / len(valid) if valid else None


def closed_frac(ears: list[float | None], threshold: float) -> float | None:
    """Share of valid frames with the eyes below this person's cut-off."""
    valid = [e for e in ears if e is not None]
    if not valid:
        return None
    return sum(e < threshold for e in valid) / len(valid)


def mean_abs_z(values: list[float | None], mu: float, sd: float) -> float | None:
    """Average distance from the person's normal, in their own spreads (for yaw_z)."""
    valid = [v for v in values if v is not None]
    if not valid:
        return None
    return sum(abs(v - mu) / sd for v in valid) / len(valid)


def near(distance: float | None) -> float | None:
    """exp(-distance in eye-distances): 1 when touching, about 0 across the desk."""
    return None if distance is None else math.exp(-distance)


class WindowFeatures:
    """Keeps the last timing.memory_ms of FrameFeatures and turns them into the model features.

    Most features use only the last timing.window_ms. Chewing, blinks and "was a hand or an
    object just at the mouth?" use the whole memory. R computes the same numbers (model.R).
    """

    def __init__(self, params: dict, personal: dict | None = None):
        self.timing, self.fill = params["timing"], params["features"]["fill"]
        self.me = personal or params["population"]  # this person's set-up values, else population
        self.frames = deque()

    def prune(self, now_ms: int) -> None:
        while self.frames and now_ms - self.frames[0].t_ms >= self.timing["memory_ms"]:
            self.frames.popleft()

    def add(self, f) -> None:
        self.frames.append(f)
        self.prune(f.t_ms)

    def compute(self, now_ms: int | None = None) -> dict | None:
        """The features, or None when too little of the window shows a face (Unknown)."""
        if not self.frames:
            return None
        end_ms = self.frames[-1].t_ms if now_ms is None else now_ms
        self.prune(end_ms)
        long = sorted(self.frames, key=lambda f: f.t_ms)
        window = [f for f in long if end_ms - f.t_ms < self.timing["window_ms"]]
        visible = [f for f in window if f.visibility > 0]
        if not window or len(visible) / len(window) < self.timing["visibility_floor"]:
            return None
        me, threshold = self.me, self.me["ear_threshold"]
        long_visible = [f for f in long if f.visibility > 0]
        runs = []
        for f in long_visible:
            if f.ear_avg is not None and (not runs or runs[-1] != (f.ear_avg < threshold)):
                runs.append(f.ear_avg < threshold)
        blinks = sum(runs[1:-1]) if len(runs) >= 3 else 0
        mars = [f.mar for f in long_visible if f.mar is not None]
        steps = [abs(b - a) for a, b in zip(mars, mars[1:], strict=False)]

        def nearest(frames, name, if_none):
            return max(
                (near(getattr(f, name)) or 0.0 for f in frames if getattr(f, name) is not None),
                default=if_none,
            )

        def held(score, *distances):  # best score x nearness in the memory; 0 if never seen
            best = 0.0
            for f in long:
                known = [d for d in (getattr(f, n) for n in distances) if d is not None]
                if getattr(f, score) is not None and known:
                    best = max(best, getattr(f, score) * near(min(known)))
            return best

        ear_mean = mean_or_none([f.ear_avg for f in visible])
        pitch_mean = mean_or_none([f.pitch_deg for f in visible])
        feats = {
            "ear_z": None
            if ear_mean is None
            else (ear_mean - me["ear_open_mu"]) / me["ear_open_sd"],
            "closed_frac": closed_frac([f.ear_avg for f in visible], threshold),
            "blink_rate": blinks * 60_000 / self.timing["memory_ms"],
            "yaw_z": mean_abs_z([f.yaw_deg for f in visible], me["yaw_mu"], me["yaw_sd"]),
            "pitch_z": None
            if pitch_mean is None
            else (pitch_mean - me["pitch_mu"]) / me["pitch_sd"],
            "gaze_down": mean_or_none([f.gaze_down for f in visible]),
            "mouth_open": mean_or_none([f.mar for f in visible]),
            "mouth_motion": sum(steps) / len(steps) if steps else 0.0,
            "hand_mouth_near": nearest(long, "hand_mouth_d", self.fill["hand_mouth_near"]),
            "hand_ear_near": nearest(window, "hand_ear_d", self.fill["hand_ear_near"]),
            "phone_near": held("phone_score", "phone_face_d", "phone_hand_d"),
            "cup_near": held("cup_score", "cup_mouth_d"),
            "food_near": held("food_score", "food_mouth_d"),
        }
        return None if any(v is None for v in feats.values()) else feats


LEVELS = ["OFF", "INFO", "WARNING", "CRITICAL"]
P_COLUMNS = {
    "Normal": "p_normal",
    "Drowsy": "p_drowsy",
    "Distracted": "p_distracted",
    "Using Phone": "p_phone",
    "Eating": "p_eating",
    "Drinking": "p_drinking",
}


@dataclass
class Prompt:
    """The instruction and timing shown in the study band."""

    context: str
    text: str
    timer: str
    progress: float


@dataclass
class StepResult:
    """What the window shows after each frame."""

    t_ms: int
    state: str  # the primary state, or "Unknown"
    probs: dict[str, float] | None  # None when there are no features
    alert_level: str = "OFF"
    play_sound: bool = False
    opened: list[str] = field(default_factory=list)  # events opened at this step
    image: object = None  # the camera picture (set by the worker)
    fps: float = 0.0  # set by the worker
    prompt: Prompt | None = None
    measurements: tuple[float | None, ...] = (None, None, None)
    alert_state: str | None = None
    alert_ms: int | None = None
    sound_on: bool = True
    face_points: tuple[tuple[float, float], ...] | None = None
    sound_event_ids: tuple[str, ...] = ()
    blink_rate: float | None = None
    hud_bounds: dict | None = None
    detail: str | None = None  # what kind of Drowsy this is now: "Sleeping", "Yawning" or None


class Pipeline:
    """FrameFeatures in -> probabilities, events and warnings out; rows queued for the database."""

    def __init__(
        self,
        params: dict,
        session_id: str,
        started_utc: datetime,
        personal=None,
        *,
        record=True,
        defer_sound_record=False,
    ):
        self.p, self.session_id, self.started_utc = params, session_id, started_utc
        self.record = record
        self.defer_sound_record = defer_sound_record
        self.window = WindowFeatures(params, personal)
        risky = [s for s in params["states"] if s != "Normal"]
        ev = params["events"]
        enter = ev.get("enter_by_state", {})
        self.trackers = {
            s: EventTracker(enter.get(s, ev["enter_prob"]), ev["exit_prob"], ev["min_event_ms"])
            for s in risky
        }
        self.policy = AlertPolicy(params["alerts"])
        self.open, self.live = {}, {}  # per open event: its row, and its live values
        self.n_events, self.valid_ms, self.sound_on = 0, 0, True
        self.closed_since = None  # t_ms when the eyes closed without opening again
        self.setup_step = None  # "forward" / "blink" / "closed" during the set-up
        self.last = StepResult(0, "Unknown", None)
        self.last_step_ms = self.last_obs_ms = self.prev_t_ms = None
        self.rows = {"observations": [], "events": [], "trials": [], "kss": [], "challenge": []}
        self.updates = []  # (event_id, {column: value}) for closed events
        self.lock = threading.Lock()  # the window's thread also queues rows (see queue())

    def hud_bounds(self) -> dict:
        """Active R-fitted thresholds for the live Instrument HUD (D-002: never guessed)."""
        me = self.window.me
        pop = self.p["population"]
        source = "population" if me is pop or me == pop else "personal"
        return {
            "source": source,
            "ear_threshold": float(me["ear_threshold"]),
            "ear_open_mu": float(me["ear_open_mu"]),
            "ear_open_sd": float(me["ear_open_sd"]),
            "yaw_mu": float(me["yaw_mu"]),
            "yaw_sd": float(me["yaw_sd"]),
            "pitch_mu": float(me["pitch_mu"]),
            "pitch_sd": float(me["pitch_sd"]),
            "head_pose_z": float(self.p["head_pose_z"]),
        }

    def step(self, f) -> StepResult:
        """One frame in. Returns what the window should show now."""
        if self.prev_t_ms is not None and f.visibility > 0:
            self.valid_ms += f.t_ms - self.prev_t_ms  # time with a visible face
        self.prev_t_ms = f.t_ms
        timing, out = self.p["timing"], self.last
        save = (
            self.last_obs_ms is None or f.t_ms - self.last_obs_ms >= 1000 / timing["observation_hz"]
        )
        if save:
            self.window.add(f)  # the model sees only the saved frames, exactly what R trains on
            shut = f.ear_avg is not None and f.ear_avg < self.window.me["ear_threshold"]
            if not shut:
                self.closed_since = None
            elif self.closed_since is None:
                self.closed_since = f.t_ms
        if self.last_step_ms is None or f.t_ms - self.last_step_ms >= timing["step_ms"]:
            self.last_step_ms = f.t_ms
            out = self._model_step(f)
            self.last = replace(out, play_sound=False, opened=[], sound_event_ids=())
        if save:
            self.last_obs_ms = f.t_ms
            if self.record:
                self._queue_observation(f)
        alert_ms = f.t_ms - self.open[out.alert_state]["start_t_ms"] if out.alert_state else None
        visible = f.visibility != 0
        return replace(
            out,
            t_ms=f.t_ms,
            state=out.state if visible else "Unknown",
            probs=out.probs if visible else None,
            measurements=(f.ear_avg, f.yaw_deg, f.pitch_deg) if visible else (None, None, None),
            alert_ms=alert_ms,
            sound_on=self.sound_on,
            blink_rate=out.blink_rate if visible else None,
            detail=out.detail if visible else None,
            hud_bounds=self.hud_bounds(),
        )

    def _model_step(self, f) -> StepResult:
        feats, probs = self.window.compute(f.t_ms), None
        if feats is not None:
            fp, m = self.p["features"], self.p["model"]
            x = [feats[name] for name in fp["names"]]
            values = probabilities(x, fp["center"], fp["scale"], m["intercept"], m["coefficients"])
            classes = m.get("classes", self.p["states"])
            probs = dict.fromkeys(self.p["states"], 0.0)
            for s, value in zip(m.get("class_state", classes), values.tolist(), strict=True):
                probs[s] += value  # Yawning counts as Drowsy
        state = primary_state(None if probs is None else list(probs.values()), self.p["states"])
        detail = None
        if state == "Drowsy":
            closed_ms = 0 if self.closed_since is None else f.t_ms - self.closed_since
            by_class = dict(zip(classes, values.tolist(), strict=True))
            if by_class.get("Yawning", 0.0) > by_class["Drowsy"]:
                self.closed_since = f.t_ms  # eyes squeezed in a yawn are not sleep: start again
                detail = "Yawning"  # checked first: people squeeze their eyes shut in a yawn
            elif closed_ms >= self.p["alerts"]["sleeping_after_ms"]:
                detail = "Sleeping"
        sound_ids, opened = [], []
        for s, tracker in self.trackers.items():
            change = tracker.update(f.t_ms, None if probs is None else probs[s])
            if change == "opened":
                self._open(s, tracker.open_since)
                opened.append(s)
            if s in self.open and self._follow(
                s, f, feats, probs, detail if s == "Drowsy" else None
            ):
                sound_ids.append(self.open[s]["event_id"])
            if change == "closed":
                self._close(s, f.t_ms)
        alert_state = max(
            (s for s in PRIORITY if s in self.live and self.live[s]["level"] != "OFF"),
            key=lambda s: LEVELS.index(self.live[s]["level"]),
            default=None,
        )
        level = self.live[alert_state]["level"] if alert_state else "OFF"
        return StepResult(
            f.t_ms,
            state,
            probs,
            level,
            bool(sound_ids),
            opened,
            alert_state=alert_state,
            sound_event_ids=tuple(sound_ids),
            blink_rate=None if feats is None else float(feats["blink_rate"]),
            detail=detail,
        )

    def _open(self, state: str, start_ms: int) -> None:
        self.n_events += 1
        start = self.started_utc + timedelta(milliseconds=start_ms)
        level = self.policy.level(state, start_ms, start_ms)  # INFO, or OFF in cooldown
        self.open[state] = {
            "event_id": f"{self.session_id}-E{self.n_events:04d}",
            "session_id": self.session_id,
            "behavior": state,
            "start_t_ms": start_ms,
            "start_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "peak_prob": 0.0,
            "ear_min": None,
            "reason": None,
            "alert_level": level,
            "alert_acknowledged": 0,
            "sound_played": 0,
            "params_version": self.p["params_version"],
        }
        self.live[state] = {
            "yaw_z": 0.0,
            "pitch_z": 0.0,
            "level": level,
            "sound_requested": False,
            "yawned_ms": None,
        }
        if self.record:
            self.rows["events"].append(dict(self.open[state]))  # end_t_ms still NULL

    def _follow(self, state: str, f, feats, probs, detail=None) -> bool:
        """Update an open event. Returns True when the sound should play now."""
        e, live = self.open[state], self.live[state]
        if detail is not None and e["reason"] != "Sleeping":  # the log keeps the more serious one
            e["reason"] = detail
        if probs is not None:
            e["peak_prob"] = max(e["peak_prob"], probs[state])
        if f.ear_avg is not None:
            e["ear_min"] = f.ear_avg if e["ear_min"] is None else min(e["ear_min"], f.ear_avg)
        if feats is not None:  # for the brief's Head_Pose column
            live["yaw_z"] = max(live["yaw_z"], feats["yaw_z"])
            live["pitch_z"] = min(live["pitch_z"], feats["pitch_z"])
        if detail == "Yawning":
            live["yawned_ms"] = f.t_ms
        before = live["level"]
        live["level"] = self.policy.level(
            state, e["start_t_ms"], f.t_ms, bool(e["alert_acknowledged"]), detail, live["yawned_ms"]
        )
        e["alert_level"] = max(e["alert_level"], live["level"], key=LEVELS.index)  # highest
        if (
            before != "CRITICAL"
            and live["level"] == "CRITICAL"
            and self.sound_on
            and not live["sound_requested"]
        ):
            live["sound_requested"] = True
            if not self.defer_sound_record:
                e["sound_played"] = 1
            return True
        return False

    def mark_sound_played(self, event_ids) -> None:
        """Record sound_played=1 after the UI actually dispatched playback."""
        for event_id in event_ids:
            for e in self.open.values():
                if e["event_id"] == event_id:
                    e["sound_played"] = 1
                    break
            if self.record:
                self.updates.append((event_id, {"sound_played": 1}))

    def _close(self, state: str, end_ms: int, incomplete=False) -> None:
        e, live = self.open.pop(state), self.live.pop(state)
        z = self.p["head_pose_z"]
        pose = {
            (False, False): "Forward",
            (False, True): "Down",
            (True, False): "Side",
            (True, True): "Down/Side",
        }[(live["yaw_z"] > z, live["pitch_z"] < -z)]
        self.policy.closed(state, end_ms)
        if not self.record:
            return
        self.updates.append(
            (
                e["event_id"],
                {
                    "end_t_ms": end_ms,
                    "duration_ms": end_ms - e["start_t_ms"],
                    "peak_prob": e["peak_prob"],
                    "ear_min": e["ear_min"],
                    "head_pose": pose,
                    "reason": e["reason"],
                    "alert_level": e["alert_level"],
                    "alert_acknowledged": e["alert_acknowledged"],
                    "sound_played": e["sound_played"],
                    "incomplete": int(incomplete),
                },
            )
        )

    def acknowledge(self) -> bool:
        """The operator pressed Acknowledge: open warnings stop escalating."""
        pending = [
            event
            for state, event in self.open.items()
            if self.live[state]["level"] != "OFF" and not event["alert_acknowledged"]
        ]
        for event in pending:
            event["alert_acknowledged"] = 1
        return bool(pending)

    def stop(self, t_ms: int) -> None:
        """The session ended: open events are closed and marked incomplete."""
        for s in list(self.open):
            self._close(s, t_ms, incomplete=True)
        for tracker in self.trackers.values():
            tracker.stop()

    def _queue_observation(self, f) -> None:
        row = asdict(f)
        del row["face_visible"]  # not a column: visibility says the same
        has_face = f.visibility != 0
        row.update(
            session_id=self.session_id,
            setup_step=self.setup_step,
            primary_state=self.last.state if has_face else "Unknown",
            alert_level=self.last.alert_level,
        )
        probs = self.last.probs if has_face else None
        for state, column in P_COLUMNS.items():
            row[column] = None if probs is None else probs.get(state)
        self.rows["observations"].append(row)

    def queue(self, table: str, row: dict) -> None:
        """Queue one row from the window's thread (a sleepiness rating, a Challenge try)."""
        with self.lock:
            self.rows[table].append(row)

    def flush(self, conn) -> None:
        """Write everything queued since the last flush. The worker calls it once a second."""
        with self.lock:  # take what is queued now; new rows go to new lists
            batches, self.rows = self.rows, {table: [] for table in self.rows}
            updates, self.updates = self.updates, []
        for table, rows in batches.items():  # events are inserted before they are updated
            write_rows(conn, table, rows)
        for event_id, fields in updates:
            update_event(conn, event_id, **fields)
