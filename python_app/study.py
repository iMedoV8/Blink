"""Personal set-up, acted-trial prompts and sleepiness ratings."""

import csv
import json
import subprocess

from python_app.detector import Prompt

SETUP_PROMPTS = {
    "forward": "Look straight ahead at the road",
    "blink": "Blink normally",
    "closed": "Close your eyes",
}
PERSONAL_KEYS = [
    "ear_threshold",
    "ear_open_mu",
    "ear_open_sd",
    "yaw_mu",
    "yaw_sd",
    "pitch_mu",
    "pitch_sd",
]
CALIBRATION_TIMEOUT_S = 30  # safety limit for the R process


def setup_step_at(params: dict, elapsed_ms: int) -> tuple[str, str, int] | None:
    """(Step, instruction, ms left) since set-up began, or None when it is over."""
    for step, instruction in SETUP_PROMPTS.items():
        duration_ms = params["timing"]["setup_ms"][step]
        if elapsed_ms < duration_ms:
            return step, instruction, duration_ms - elapsed_ms
        elapsed_ms -= duration_ms
    return None


def timed_prompt(context: str, text: str, left_ms: int, duration_ms: int) -> Prompt:
    """Show whole seconds rounded up and the share of the step that has elapsed."""
    seconds_left = -(-left_ms // 1000)
    return Prompt(context, text, f"{seconds_left} s", (duration_ms - left_ms) / duration_ms)


def run_calibration(db_path, session_id: str, run=subprocess.run) -> tuple[str, int | None]:
    """Ask R to fit this person's set-up. Return the outcome and accepted calibration ID."""
    command = [
        "Rscript",
        "r/blinkstats/inst/scripts/calibrate.R",
        "--db",
        str(db_path),
        "--session",
        session_id,
    ]
    try:
        done = run(  # noqa: S603 (fixed command, separate arguments)
            command, capture_output=True, text=True, timeout=CALIBRATION_TIMEOUT_S
        )
    except subprocess.TimeoutExpired:
        return "error: R took too long; using population values", None
    except FileNotFoundError:
        return "error: Rscript not found; using population values", None
    except OSError as error:
        return f"error: {error}; using population values", None
    if done.returncode == 0:
        lines = done.stdout.strip().splitlines()
        try:
            calibration_id = json.loads(lines[-1])["calibration_id"]
        except (IndexError, KeyError, TypeError, ValueError):
            calibration_id = None
        if type(calibration_id) is int and calibration_id > 0:
            return "accepted", calibration_id
        return "error: R did not return a calibration ID; using population values", None
    if done.returncode == 2:
        return "insufficient: using population values", None
    detail = done.stderr.strip()[-200:] or f"R exited with code {done.returncode}"
    return f"error: {detail}; using population values", None


def load_personal(conn, calibration_id: int) -> dict:
    """Read accepted set-up values in the shape WindowFeatures expects."""
    sql = f"SELECT {', '.join(PERSONAL_KEYS)} FROM calibrations WHERE calibration_id = ?"  # noqa: S608
    row = conn.execute(sql + " AND quality = 'accepted'", (calibration_id,)).fetchone()
    if row is None or None in row:
        raise ValueError("Accepted calibration values are unavailable")
    return dict(zip(PERSONAL_KEYS, row, strict=True))


TRIAL_PROMPTS = {
    "Normal": "Look at the road",
    "Drowsy": "Act tired: let your eyes close slowly",
    "Distracted": "Look at the side marker",
    "Using Phone": "Use the phone",
    "Eating": "Take a bite of the snack",
    "Drinking": "Take a sip from the bottle",
}


def read_order(path) -> list[dict]:
    """Read this participant's trial order from the CSV written by make_orders.R."""
    with open(path, newline="", encoding="utf-8") as f:
        order = [
            {
                "order_index": int(row["order_index"]),
                "instructed": row["instructed"],
                "lighting": row["lighting"],
                "duration_ms": int(row["duration_ms"]),
                "rest_ms": int(row["rest_ms"]),
                "note": row.get("note") or None,
            }
            for row in csv.DictReader(f)
        ]
    if len({row["order_index"] for row in order}) != len(order) or any(
        row["instructed"] not in TRIAL_PROMPTS or row["duration_ms"] <= 0 or row["rest_ms"] < 0
        for row in order
    ):
        raise ValueError("Trial orders need unique indices, known behaviours and valid durations")
    return order


class TrialRunner:
    """Walk through the trial order, saving each row after its rest."""

    def __init__(self, session_id: str, order: list[dict]):
        self.session_id = session_id
        self.order = order
        self.index = 0
        self.acted_index = 0
        self.acted_total = sum(trial.get("note") != "normal block" for trial in order)
        self.start_ms: int | None = None
        self.excluded = False
        self.rows: list[dict] = []

    def prompt(self, t_ms: int) -> Prompt | None:
        """Show the current instruction or rest, or None when all trials are done."""
        if self.index >= len(self.order):
            return None
        trial = self.order[self.index]
        if self.start_ms is None:
            self.start_ms = t_ms
        elapsed = t_ms - self.start_ms
        duration, rest = trial["duration_ms"], trial["rest_ms"]
        normal_block = trial.get("note") == "normal block"
        label = (
            "Normal block"
            if normal_block
            else f"Acted trial {self.acted_index + 1} of {self.acted_total}"
        )
        context = f"{label} · {trial['lighting']} light"
        context += " · flagged with X · excluded" if self.excluded else " · X flags this trial"
        if elapsed < duration:
            return timed_prompt(
                context, TRIAL_PROMPTS[trial["instructed"]], duration - elapsed, duration
            )
        if elapsed < duration + rest:
            return timed_prompt(context, "Rest", duration + rest - elapsed, rest)
        self._finish(trial, self.start_ms)
        self.index += 1
        if not normal_block:
            self.acted_index += 1
        self.start_ms, self.excluded = None, False
        return self.prompt(t_ms)

    def exclude_current(self) -> None:
        """Key X flags the current trial, including while its rest is running."""
        if self.start_ms is not None:
            self.excluded = True

    def finish_if_completed(self, t_ms: int) -> None:
        """Save the active trial if its action finished and only its rest remained."""
        if self.index >= len(self.order) or self.start_ms is None:
            return
        trial = self.order[self.index]
        if t_ms - self.start_ms >= trial["duration_ms"]:
            self._finish(trial, self.start_ms)
            self.index += 1
            if trial.get("note") != "normal block":
                self.acted_index += 1
            self.start_ms, self.excluded = None, False

    def _finish(self, trial: dict, start_ms: int) -> None:
        self.rows.append(
            {
                "trial_id": f"{self.session_id}-T{trial['order_index']:02d}",
                "session_id": self.session_id,
                "instructed": trial["instructed"],
                "lighting": trial["lighting"],
                "start_t_ms": start_ms,
                "end_t_ms": start_ms + trial["duration_ms"],
                "order_index": trial["order_index"],
                "excluded": int(self.excluded),
                "note": trial.get("note"),
            }
        )


def kss_row(session_id: str, t_ms: int, score) -> dict:
    """Build a sleepiness rating from a whole-number score on the KSS scale."""
    if type(score) is not int or not 1 <= score <= 9:
        raise ValueError("KSS must be a whole number from 1 to 9")
    return {"session_id": session_id, "t_min": t_ms / 60_000, "score": score}


def kss_due_times(drive_start_ms: int, interval_ms: int) -> tuple[int, ...]:
    """The baseline and three follow-ups, on the session clock."""
    return tuple(drive_start_ms + i * interval_ms for i in range(4))


class ChallengeTry:
    def __init__(self, states: list[str]):
        self.sums = dict.fromkeys(states, 0.0)
        self.has_windows = False

    def add(self, probs: dict | None) -> None:
        if probs is not None:
            for state in self.sums:
                self.sums[state] += probs[state]
            self.has_windows = True

    def predicted(self) -> str:
        # Every state has the same denominator, so the sums give the same winner.
        return max(self.sums, key=self.sums.__getitem__) if self.has_windows else "Unknown"
