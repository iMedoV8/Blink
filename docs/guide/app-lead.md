# Build Guide — App Lead

You build **Blink Live**, the app the driver sees: the database writer, the **detector** that applies R's model, **events** and **warnings**, the **window**, and the **study tools** (personal set-up, trial prompts, sleepiness ratings, Challenge Mode).

**Your files:** `python_app/storage/db.py`, `detector.py`, `window.py`, `study.py`, `main.py`, `replay.py` and their tests.

**Read first (about an hour):** [Start here](start-here.md) §1–6 (§4.4 if you know Java); [design.md](../design.md) §2–7 (the app, the database, the params file, the detection steps, the set-up call, the screens).

> ⚠️ **Your rule.** Your code **applies** numbers; it never **invents** them. Every cut-off, weight and duration comes from `models/params_vN.json`. If the file is missing or broken, the app says `UNCALIBRATED`. (Numbers that are not decisions are fine: a file-size limit, a timeout, a list position, "once a second" for saving.)

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Set-up | 1 | 1 | [ ] |
| 1 Live app v1 | 1–8 | 1–5 | [ ] |
| 3 Set-up and study tools | 1–3 | 6 | [ ] |
| 5 Freeze and study | 1 | 7–9 | [ ] |
| 7 Challenge and demo | 1–2 | 10–11 | [ ] |

> 💡 **How to read the code blocks.** The first line names the file. `# python_app/detector.py` means "create this file"; `# add to python_app/detector.py` means "add this to the end of that file" (move its `import` lines up to the top); `# add inside class Pipeline (python_app/detector.py)` means "add these methods inside that class". Blocks without such a line show a piece to fit into existing code. Every block with a file name was run and its tests pass.

---

## Phase 0 — Set-up

### Phase 0 · Step 1 — Set up and look at the database

Do [Start here §3](start-here.md#3-set-up-your-laptop-everyone-about-half-a-day). Then create the database and look inside:

```bash
python python_app/storage/db.py
```

> 💡 **New idea: a database and SQL.** A database stores tables, like spreadsheets with strict columns. **SQL** is the language to use it: `INSERT` adds a row, `SELECT` reads rows, `UPDATE` changes them. **SQLite** keeps everything in one file that Python and R can both open. In **WAL mode** (already on), R can read while Python writes.

Look at the tables from Python (works on Mac and Windows):

```python
# scratch/peek.py — run with: python scratch/peek.py
import sqlite3

conn = sqlite3.connect("data/blink.sqlite")
for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')"):
    print(name)
for column in conn.execute("PRAGMA table_info(events)"):    # the columns of one table
    print(column[1], column[2])                              # name, type
print(conn.execute("SELECT * FROM brief_export").fetchall())  # empty for now
```

> ☕ **In Java terms.** `sqlite3` is JDBC with a SQLite driver built into Python: `conn.execute(sql, values)` is a `PreparedStatement`, and rows come back as tuples instead of a `ResultSet`. `schema.sql`, run by `init_db()`, is what `schema.sql` or a Flyway `V1__init.sql` does in Spring Boot. There is **no ORM** (no JPA, no Hibernate, no entities): we write the SQL by hand, on purpose, because the tables are few and fixed.

- [ ] Set-up done; tables seen

---

## Phase 1 — Live app v1

Goal: sit in front of the laptop, act out each behaviour, see a warning, and export the brief's CSV. The numbers come from `params_v0` (R, simulated data), and the window says `UNCALIBRATED`.

### Phase 1 · Step 1 — Saving rows and the CSV export

**Branch:** `task/app-storage` · **Builds:** EVENT-LOG · **About:** 1–2 days

> 💡 **New idea: batches.** Writing 10 rows a second one by one is slow. Collect them in a list and write them together once a second with `executemany`, inside the worker thread (Step 8).

> 💡 **New idea: `?` placeholders.** Never paste values into SQL text. With `?`, SQLite inserts them safely, and Python's `None` becomes `NULL`. Table and column **names** cannot be `?`, so we check them against a fixed list first.

```python
# add to python_app/storage/db.py
import csv
from datetime import UTC, datetime

ALLOWED_TABLES = {"observations", "events", "trials", "kss", "challenge"}
EVENT_FIELDS = {"end_t_ms", "duration_ms", "peak_prob", "ear_min", "head_pose", "reason",
                "alert_level", "alert_acknowledged", "sound_played", "incomplete"}


def utc_now() -> str:
    """Wall-clock time as ISO-8601 UTC text, e.g. 2027-03-01T10:00:00Z."""
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def start_session(conn, session_id, session_type, participant_code=None, lighting=None,
                  camera_angle=None, params_version=None) -> None:
    conn.execute(
        "INSERT INTO sessions (session_id, participant_code, session_type, lighting,"
        " camera_angle, started_utc, params_version) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (session_id, participant_code, session_type, lighting, camera_angle, utc_now(),
         params_version))
    conn.commit()


def end_session(conn, session_id, valid_seconds: float) -> None:
    conn.execute("UPDATE sessions SET ended_utc = ?, valid_seconds = ? WHERE session_id = ?",
                 (utc_now(), valid_seconds, session_id))
    conn.commit()


def write_rows(conn, table: str, rows: list[dict]) -> None:
    """Write many rows to one table at once. `table` must be one of ours."""
    if table not in ALLOWED_TABLES:
        raise ValueError(f"unknown table {table}")
    if not rows:
        return
    cols = list(rows[0])
    sql = f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})"  # noqa: S608 (table checked above)
    conn.executemany(sql, [tuple(r[c] for c in cols) for r in rows])
    conn.commit()


def update_event(conn, event_id: str, **fields) -> None:
    """Change some columns of one event: update_event(conn, "S1-E0001", alert_level="WARNING")."""
    unknown = set(fields) - EVENT_FIELDS
    if unknown:
        raise ValueError(f"unknown event fields {unknown}")
    sets = ", ".join(f"{name} = ?" for name in fields)
    conn.execute(f"UPDATE events SET {sets} WHERE event_id = ?", (*fields.values(), event_id))  # noqa: S608
    conn.commit()


def export_brief_csv(conn, path) -> int:
    """Write the brief's CSV from the brief_export view; returns the number of rows."""
    cur = conn.execute("SELECT * FROM brief_export")
    header = [c[0] for c in cur.description]
    rows = cur.fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(header)
        out.writerows(["" if v is None else v for v in r] for r in rows)   # NULL -> empty cell
    return len(rows)
```

```python
# python_app/tests/test_storage.py
import pytest

from python_app.storage.db import (connect, end_session, export_brief_csv, init_db,
                                   start_session, update_event, write_rows)


def fresh_db(tmp_path):
    """A new, empty database in a temporary folder that pytest deletes afterwards."""
    return connect(init_db(tmp_path / "test.sqlite"))


def test_event_log_1000_rows_in_one_batch_keep_their_nulls(tmp_path):
    conn = fresh_db(tmp_path)
    start_session(conn, "S0001", "demo")
    rows = [{"session_id": "S0001", "t_ms": i * 100, "ear_avg": None if i % 10 == 0 else 0.3}
            for i in range(1000)]
    write_rows(conn, "observations", rows)
    n, nulls = conn.execute("SELECT COUNT(*), SUM(ear_avg IS NULL) FROM observations").fetchone()
    assert (n, nulls) == (1000, 100)


def test_event_log_unknown_table_is_refused(tmp_path):
    with pytest.raises(ValueError):
        write_rows(fresh_db(tmp_path), "sessions; DROP TABLE events", [{"a": 1}])


def test_event_log_brief_csv_has_an_empty_cell_for_missing_ear(tmp_path):
    conn = fresh_db(tmp_path)
    start_session(conn, "S0001", "demo")
    write_rows(conn, "events", [{"event_id": "S0001-E0001", "session_id": "S0001",
                                 "behavior": "Drowsy", "start_t_ms": 0,
                                 "start_utc": "2027-03-01T10:00:00Z"}])
    update_event(conn, "S0001-E0001", end_t_ms=3000, duration_ms=3000, peak_prob=0.9,
                 alert_level="WARNING")
    end_session(conn, "S0001", valid_seconds=60)
    out = tmp_path / "brief.csv"
    assert export_brief_csv(conn, out) == 1
    lines = out.read_text().splitlines()
    assert lines[0] == "Session_ID,Timestamp,Behavior,EAR,Head_Pose,Confidence,Alert"
    assert lines[1] == "S0001,2027-03-01T10:00:00Z,Drowsy,,,0.9,ON"
```

> ⚠️ Two open questions change the export: Normal rows ([OQ-03](../00-open-questions.md)) and the time format ([OQ-04](../00-open-questions.md)). Get the team's answer first, then change `export_brief_csv` and its test.

> ☕ **In Java terms.** `executemany` is `JdbcTemplate.batchUpdate`; `conn.commit()` ends the transaction, like the end of a `@Transactional` method. `tmp_path` is JUnit 5's `@TempDir`: pytest hands it to any test that names it as a parameter (a **fixture**, pytest's dependency injection). `pytest.raises(ValueError)` is `assertThrows(IllegalArgumentException.class, ...)`. `with open(...) as f:` is try-with-resources: the file closes even on an error. `**fields` collects named arguments into a dictionary, so `update_event(conn, id, alert_level="WARNING")` arrives as `{"alert_level": "WARNING"}`; Java has no named arguments, so you would pass a `Map`.

**Task description:**

```text
Extend python_app/storage/db.py for EVENT-LOG (TEST-EVENT-LOG-5) as in Phase 1 Step 1 of
docs/guide/app-lead.md: start_session(), end_session() (ended_utc and valid_seconds), write_rows()
in batches with ? placeholders and an allowed-table check, update_event() with an allowed-column
check, and export_brief_csv() following docs/design.md section 10 and the team's answers to OQ-03
and OQ-04. None is stored as NULL, never 0. Tests use a temporary database.
```

✅ **Done when** tests pass, including 1,000 observation rows written in one batch with their NULLs kept.

🤝 Tell the Statistics and Research leads: they can test R on a database written by Python.

- [ ] Step 1 merged

### Phase 1 · Step 2 — Load the params file (fail closed)

**Branch:** `task/app-params` · **Builds:** STAT-MODELS · **Needs:** `params_v0.json` from the Statistics lead (until then, the test files below) · **About:** 1 day

> 💡 **New idea: JSON.** A text format for structured data that every language reads: `{"enter_prob": 0.6}`. R writes the params file in JSON; Python reads it with the built-in `json` module into dictionaries and lists.

> 💡 **New idea: fail closed.** When a safety check fails, choose the safe side: load **nothing**, show `UNCALIBRATED`, and say why. Never fall back to a guessed number.

```python
# python_app/detector.py
"""The detector: applies R's numbers (params file) to the measurements. It invents no numbers."""
import json
from pathlib import Path

REQUIRED = ["params_version", "calibrated", "states", "population", "features", "model",
            "events", "alerts", "timing", "head_pose_z"]


def load_params(path) -> tuple[dict | None, str]:
    """Returns (params, status). params is None when the file cannot be trusted."""
    path = Path(path)
    if not path.exists():
        return None, "UNCALIBRATED: no params file"
    if path.stat().st_size > 1_000_000:                       # a safety limit, not a decision
        return None, "UNCALIBRATED: params file too large"
    try:
        p = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None, "UNCALIBRATED: params file is not valid JSON"
    missing = [k for k in REQUIRED if k not in p]
    if missing:
        return None, f"UNCALIBRATED: missing {missing}"
    n_states, n_feat = len(p["states"]), len(p["features"]["names"])
    coef = p["model"]["coefficients"]
    if len(coef) != n_states or any(len(row) != n_feat for row in coef):
        return None, "UNCALIBRATED: model shape does not match"
    status = "CALIBRATED" if p["calibrated"] else "UNCALIBRATED: trained on simulated data"
    return p, f"{status} ({p['params_version']})"
```

```python
# python_app/tests/test_params.py
import json

import pytest

from python_app.detector import load_params


def small_params(calibrated=False):
    """The smallest params file that passes every check: 2 states, 1 feature."""
    return {"params_version": "v1" if calibrated else "v0", "calibrated": calibrated,
            "states": ["Normal", "Drowsy"], "population": {}, "features": {"names": ["ear_z"]},
            "model": {"intercept": [0, 0], "coefficients": [[0], [1]]},
            "events": {}, "alerts": {}, "timing": {}, "head_pose_z": 2.58}


def write(tmp_path, content):
    path = tmp_path / "params.json"
    path.write_text(content if isinstance(content, str) else json.dumps(content))
    return path


def test_stat_models_missing_file_is_uncalibrated(tmp_path):
    assert load_params(tmp_path / "nope.json") == (None, "UNCALIBRATED: no params file")


def test_stat_models_too_large_or_broken_json_is_refused(tmp_path):
    assert load_params(write(tmp_path, "x" * 1_000_001))[0] is None
    assert "not valid JSON" in load_params(write(tmp_path, "{oops"))[1]


@pytest.mark.parametrize("break_it, reason", [
    (lambda p: p.pop("model"), "missing"),
    (lambda p: p["model"]["coefficients"].pop(), "shape"),
    (lambda p: p["model"]["coefficients"][0].append(5), "shape"),
])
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
```

> ☕ **In Java terms.** This is binding `application.yml` to a `@ConfigurationProperties` class with `@Validated`, with one difference: Spring refuses to **start** on bad config, while Blink starts in a safe `UNCALIBRATED` mode and says why. Returning `(params, status)` returns two values at once; in Java you would return a `record LoadResult(Params params, String status)`. `json.loads` is Jackson's `objectMapper.readValue(text, Map.class)`: you get dictionaries and lists, not typed objects, so `p["model"]["coefficients"]` is `((Map) p.get("model")).get("coefficients")`. `@pytest.mark.parametrize` is `@ParameterizedTest`; `lambda p: p.pop("model")` is `p -> p.remove("model")`.

**Task description:**

```text
Build load_params() in python_app/detector.py for STAT-MODELS (TEST-STAT-MODELS-2) as in Phase 1
Step 2 of docs/guide/app-lead.md and docs/design.md section 4. Tests with hand-written params
files: missing, too large, invalid JSON, a missing key, wrong model shapes, a valid v0
(calibrated false) and a valid v1.
```

✅ **Done when** all tests pass and `params_v0.json` loads as "UNCALIBRATED: trained on simulated data (v0)".

- [ ] Step 2 merged

### Phase 1 · Step 3 — The ten features per second

**Branch:** `task/app-window-features` · **Builds:** DROWSINESS, DISTRACTION, PHONE, EATING, DRINKING · **About:** 2 days

Every `timing.step_ms`, a `WindowFeatures` object looks at the last `timing.window_ms` of `FrameFeatures` and computes the ten features in [design.md §5](../design.md#5-detection-step-by-step), using the person's set-up values (or the population ones). Until the Vision lead's `FrameFeatures` is merged, copy its dataclass into your branch so your tests can build records.

> 💡 **New idea: a z-score.** How far a value is from *your* normal, in units of *your* usual spread: (value − your mean) ÷ your SD. A yaw z of 3 means your head is turned three times further than you normally move.

```python
# add to python_app/detector.py
from collections import deque

from python_app.vision import OBJECT_GROUPS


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


class WindowFeatures:
    """Keeps the last timing.window_ms of FrameFeatures and turns them into the model features."""

    def __init__(self, params: dict, personal: dict | None = None):
        self.timing, self.fill = params["timing"], params["features"]["fill"]
        self.me = personal or params["population"]   # this person's set-up values, else population
        self.frames = deque()

    def add(self, f) -> None:
        self.frames.append(f)
        while f.t_ms - self.frames[0].t_ms >= self.timing["window_ms"]:
            self.frames.popleft()

    def compute(self) -> dict | None:
        """The ten features, or None when too little of the window shows a face (Unknown)."""
        frames = list(self.frames)
        visible = [f for f in frames if f.visibility > 0]
        if not frames or len(visible) / len(frames) < self.timing["visibility_floor"]:
            return None
        me = self.me
        ear_mean = mean_or_none([f.ear_avg for f in visible])
        pitch_mean = mean_or_none([f.pitch_deg for f in visible])
        mars = [f.mar for f in visible if f.mar is not None]
        mouth = [f.hand_mouth_d for f in frames if f.hand_mouth_d is not None]
        ear_side = [f.hand_ear_d for f in frames if f.hand_ear_d is not None]

        def best(group):                     # highest YOLO score for this group; 0 if none seen
            return max((f.obj_score for f in frames if OBJECT_GROUPS.get(f.obj_class) == group),
                       default=0.0)

        ear_z = None if ear_mean is None else (ear_mean - me["ear_open_mu"]) / me["ear_open_sd"]
        pitch_z = None if pitch_mean is None else (pitch_mean - me["pitch_mu"]) / me["pitch_sd"]
        feats = {
            "ear_z": ear_z,
            "closed_frac": closed_frac([f.ear_avg for f in visible], me["ear_threshold"]),
            "yaw_z": mean_abs_z([f.yaw_deg for f in visible], me["yaw_mu"], me["yaw_sd"]),
            "pitch_z": pitch_z,
            "mar_max": max(mars, default=None),
            "hand_mouth_min": min(mouth, default=self.fill["hand_mouth_min"]),
            "hand_ear_min": min(ear_side, default=self.fill["hand_ear_min"]),
            "phone_score": best("phone"), "cup_score": best("cup"), "food_score": best("food"),
        }
        return None if any(v is None for v in feats.values()) else feats
```

> ⚠️ **The Statistics lead computes the same ten features in R** for training (TEST-STAT-MODELS-3). Agree the formulas together, and both test against one shared file. Save it as `python_app/tests/fixtures/window_case.json` (the numbers are worked out by hand: mean eye openness 0.2 gives ear_z = (0.2 − 0.3) ÷ 0.05 = −2, two of four eyes below 0.2 gives closed_frac 0.5, and so on):

```json
{
  "setup": {"ear_threshold": 0.2, "ear_open_mu": 0.3, "ear_open_sd": 0.05,
            "yaw_mu": 0, "yaw_sd": 5, "pitch_mu": 0, "pitch_sd": 4},
  "fill": {"hand_mouth_min": 3.0, "hand_ear_min": 3.0},
  "visibility_floor": 0.5,
  "frames": [
    {"t_ms": 0, "visibility": 1, "ear_avg": 0.3, "yaw_deg": 10, "pitch_deg": -8, "mar": 0.1,
     "hand_mouth_d": null, "hand_ear_d": null, "obj_class": null, "obj_score": null},
    {"t_ms": 250, "visibility": 1, "ear_avg": 0.1, "yaw_deg": -10, "pitch_deg": -8, "mar": 0.4,
     "hand_mouth_d": 0.5, "hand_ear_d": null, "obj_class": "cell phone", "obj_score": 0.7},
    {"t_ms": 500, "visibility": 1, "ear_avg": 0.3, "yaw_deg": 0, "pitch_deg": 0, "mar": 0.2,
     "hand_mouth_d": null, "hand_ear_d": null, "obj_class": "cup", "obj_score": 0.4},
    {"t_ms": 750, "visibility": 1, "ear_avg": 0.1, "yaw_deg": 0, "pitch_deg": 0, "mar": 0.1,
     "hand_mouth_d": null, "hand_ear_d": null, "obj_class": null, "obj_score": null},
    {"t_ms": 900, "visibility": 0, "ear_avg": null, "yaw_deg": null, "pitch_deg": null, "mar": null,
     "hand_mouth_d": null, "hand_ear_d": null, "obj_class": null, "obj_score": null}
  ],
  "expected": {"ear_z": -2, "closed_frac": 0.5, "yaw_z": 1, "pitch_z": -1, "mar_max": 0.4,
               "hand_mouth_min": 0.5, "hand_ear_min": 3, "phone_score": 0.7, "cup_score": 0.4,
               "food_score": 0}
}
```

```python
# python_app/tests/test_window_features.py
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


def window_from_case() -> WindowFeatures:
    params = {"timing": {"window_ms": 1000, "visibility_floor": CASE["visibility_floor"]},
              "features": {"fill": CASE["fill"]}, "population": CASE["setup"]}
    return WindowFeatures(params)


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
        wf.add(record(t_ms=t, visibility=1 if t < 400 else 0, ear_avg=0.3 if t < 400 else None))
    assert wf.compute() is None                        # 4 of 10 frames visible: Unknown
```

> ☕ **In Java terms.** `deque` is `ArrayDeque`, used here as a sliding window. A list comprehension `[f.ear_avg for f in visible]` is `visible.stream().map(FrameFeatures::earAvg).toList()`. `max(values, default=0.0)` is `stream.max().orElse(0.0)`. `personal or params["population"]` is `Optional.ofNullable(personal).orElse(population)`. `def best(group):` inside a method is a **local function** that can read the method's variables, like a lambda stored in a variable. `{**a, **b}` merges two dictionaries (the second wins), like `new HashMap<>(a)` then `putAll(b)`.

**Task description:**

```text
Build WindowFeatures in python_app/detector.py for DROWSINESS, DISTRACTION, PHONE, EATING and
DRINKING (TEST-DISTRACTION-2, TEST-PHONE-2, TEST-EATING-1, TEST-DRINKING-1, TEST-CLASSIFY-2,
TEST-STAT-MODELS-3) as in Phase 1 Step 3 of docs/guide/app-lead.md: keep the last timing.window_ms
of FrameFeatures and compute the ten features of docs/design.md section 5 with the person's set-up
values, the fill values for missing hands, and None when the visible share is below
timing.visibility_floor. Hand-computed tests; one test against the shared fixture file.
```

✅ **Done when** every feature has a passing hand-computed test and the shared fixture matches.

- [ ] Step 3 merged

### Phase 1 · Step 4 — Six probabilities (softmax)

**Branch:** `task/app-probabilities` · **Builds:** CLASSIFY, STAT-MODELS · **About:** 1 day

> 💡 **New idea: the model and softmax.** R's model gives each state a **score**: an intercept plus a weighted sum of the (standardised) features. **Softmax** turns the six scores into six probabilities that are positive and add up to 1: P(state k) = exp(score_k) ÷ sum of exp(all scores). R chooses the weights; Python just does this arithmetic.

```python
# add to python_app/detector.py
import math

import numpy as np

PRIORITY = ["Drowsy", "Using Phone", "Distracted", "Drinking", "Eating", "Normal"]


def probabilities(x, center, scale, intercept, coefficients) -> np.ndarray:
    """State probabilities from one feature vector, with R's fitted numbers."""
    z = (np.asarray(x) - np.asarray(center)) / np.asarray(scale)    # standardise like R did
    scores = np.asarray(intercept) + np.asarray(coefficients) @ z  # one score per state
    scores = scores - scores.max()                                # avoids overflow in exp
    e = np.exp(scores)
    return e / e.sum()


def primary_state(probs, states) -> str:
    """The most probable state; a tie goes to the riskier state; Unknown without probabilities."""
    if probs is None:
        return "Unknown"
    best = max(probs)
    tied = [s for s, p in zip(states, probs, strict=True) if math.isclose(p, best)]
    return min(tied, key=PRIORITY.index)
```

```python
# python_app/tests/test_probabilities.py
import math

from pytest import approx

from python_app.detector import primary_state, probabilities

STATES = ["Normal", "Drowsy"]


def test_classify_probabilities_add_up_to_one():
    p = probabilities([1.0, 2.0], [0, 0], [1, 1], [0.1, -0.3], [[0.5, 0.1], [-0.2, 0.7]])
    assert p.sum() == approx(1)


def test_classify_hand_computed_softmax():
    # scores 0 and ln 3  ->  probabilities 1/4 and 3/4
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
```

> ☕ **In Java terms.** `coefficients @ z` is a matrix–vector product; NumPy does in one line what Java does in two loops:
>
> ```java
> double[] scores = new double[nStates];
> for (int s = 0; s < nStates; s++) {
>     scores[s] = intercept[s];
>     for (int j = 0; j < nFeatures; j++) scores[s] += coefficients[s][j] * z[j];
> }
> ```
>
> `min(tied, key=PRIORITY.index)` is `tied.stream().min(Comparator.comparing(PRIORITY::indexOf))`. `math.isclose` compares two decimals allowing for rounding (a tolerance, not a decision).

**Task description:**

```text
Add probabilities() and primary_state() to python_app/detector.py for CLASSIFY and STAT-MODELS
(TEST-CLASSIFY-1, -2), as in Phase 1 Step 4 of docs/guide/app-lead.md. Tests: probabilities sum to
1, hand-computed examples (with and without standardising), Unknown without features, the
priority order on a tie.
```

- [ ] Step 4 merged

### Phase 1 · Step 5 — Events: one row per episode

**Branch:** `task/app-events` · **Builds:** CLASSIFY, DROWSINESS, EVENT-LOG · **About:** 1–2 days

> 💡 **New ideas: an event, and hysteresis.** "Drowsy from 12:03:10 to 12:03:16" is **one** event, though it covers 60 saved rows. An event **opens** when a risky state's probability stays above `enter_prob` for `min_event_ms`, and **closes** when it drops below the lower `exit_prob`. Two cut-offs stop a wobbling probability from opening dozens of tiny events, like a thermostat.

```python
# add to python_app/detector.py
class EventTracker:
    """Opens and closes events for one risky state, with two cut-offs (hysteresis)."""

    def __init__(self, enter_prob: float, exit_prob: float, min_event_ms: int):
        self.enter_prob, self.exit_prob, self.min_event_ms = enter_prob, exit_prob, min_event_ms
        self.above_since = None        # when the probability first went above enter_prob
        self.open_since = None         # start time of the open event, or None

    def update(self, t_ms: int, prob: float | None) -> str | None:
        """Returns 'opened', 'closed' or None. prob None = not visible: change nothing."""
        if prob is None:
            return None
        if self.open_since is None:
            if prob >= self.enter_prob:
                if self.above_since is None:
                    self.above_since = t_ms
                if t_ms - self.above_since >= self.min_event_ms:
                    self.open_since = self.above_since          # backdate to the real start
                    return "opened"
            else:
                self.above_since = None
        elif prob < self.exit_prob:
            self.open_since, self.above_since = None, None
            return "closed"
        return None

    def stop(self) -> bool:
        """The session ended. Returns True if an event was open (it is saved as incomplete)."""
        was_open = self.open_since is not None
        self.open_since, self.above_since = None, None
        return was_open
```

```python
# python_app/tests/test_events.py
from python_app.detector import EventTracker


def run(probs, step_ms=500):
    """Feed a list of probabilities, one every step_ms; return the tracker and what happened."""
    tracker = EventTracker(enter_prob=0.6, exit_prob=0.4, min_event_ms=1000)
    changes = [tracker.update(i * step_ms, p) for i, p in enumerate(probs)]
    return tracker, changes


def test_drowsiness_three_seconds_high_opens_one_event_with_the_right_start():
    tracker, changes = run([0.1, 0.9, 0.9, 0.9])
    assert changes == [None, None, None, "opened"]
    assert tracker.open_since == 500                 # backdated to when it first went high


def test_drowsiness_a_short_blink_opens_nothing():
    assert "opened" not in run([0.1, 0.9, 0.1, 0.1])[1]


def test_classify_wobbling_between_the_cut_offs_makes_no_extra_events():
    _, changes = run([0.9, 0.9, 0.9, 0.5, 0.65, 0.45, 0.55, 0.3])
    assert changes.count("opened") == 1 and changes.count("closed") == 1


def test_event_log_hidden_face_changes_nothing_and_stop_reports_the_open_event():
    tracker, changes = run([0.9, 0.9, 0.9, None, None])
    assert changes.count("opened") == 1 and "closed" not in changes
    assert tracker.stop() is True and tracker.open_since is None
```

**One tracker per risky state**, so two can be open at once (distracted *and* on the phone). R's params give their settings, and `**` passes a dictionary as named arguments:

```python
trackers = {s: EventTracker(**params["events"]) for s in params["states"] if s != "Normal"}
```

> ☕ **In Java terms.** `EventTracker` is a small **state machine**. In Java you might write `enum Phase { IDLE, RISING, OPEN }` and a `switch`; here two nullable fields say the same: both `None` = idle, `above_since` set = rising, `open_since` set = open. `EventTracker(**params["events"])` is like calling `new EventTracker(e.get("enter_prob"), e.get("exit_prob"), e.get("min_event_ms"))`, matched by name. `{s: ... for s in ...}` is a **dict comprehension**: `states.stream().filter(...).collect(toMap(s -> s, s -> new EventTracker(...)))`.

**Task description:**

```text
Add EventTracker to python_app/detector.py for CLASSIFY, DROWSINESS and EVENT-LOG
(TEST-DROWSINESS-2, TEST-CLASSIFY-3) as in Phase 1 Step 5 of docs/guide/app-lead.md, with
enter_prob, exit_prob and min_event_ms from params. Tests on hand-made probability sequences:
high Drowsy opens one event with the backdated start; a short blink opens none; wobbling between
exit_prob and enter_prob creates no extra events; stop() reports an open event.
```

- [ ] Step 5 merged

### Phase 1 · Step 6 — Warnings that escalate calmly, and sound

**Branch:** `task/app-alerts` · **Builds:** SCREEN-WARNING, SOUND-ALERT · **About:** 1 day

An open event starts as **INFO**, becomes **WARNING** after `alerts.warning_after_ms`, and **CRITICAL** after `alerts.critical_after_ms` for `alerts.critical_states`. After it clears, the same state cannot warn again for `alerts.cooldown_ms`. An acknowledged warning stops at WARNING (no sound).

> 💡 **New idea: why escalate?** A warning that beeps all the time gets ignored or switched off. Starting quietly and getting louder only if the behaviour continues keeps warnings meaningful.

> 💡 **New idea: pass the time in.** `AlertPolicy` never reads the clock; the caller gives it `now_ms`. Then a test can say "4 seconds later" without waiting 4 seconds.

```python
# add to python_app/detector.py
class AlertPolicy:
    """How loud the warning for one open event is: OFF, INFO, WARNING or CRITICAL."""

    def __init__(self, alerts: dict):
        self.a = alerts                  # params["alerts"]
        self.last_closed = {}            # state -> t_ms its last event closed

    def level(self, state: str, opened_ms: int, now_ms: int, acknowledged=False) -> str:
        cleared = self.last_closed.get(state)
        if cleared is not None and opened_ms - cleared < self.a["cooldown_ms"]:
            return "OFF"                 # we warned about this a moment ago: stay quiet
        age = now_ms - opened_ms
        if (state in self.a["critical_states"] and age >= self.a["critical_after_ms"]
                and not acknowledged):
            return "CRITICAL"
        if age >= self.a["warning_after_ms"]:
            return "WARNING"
        return "INFO"

    def closed(self, state: str, t_ms: int) -> None:
        self.last_closed[state] = t_ms
```

```python
# python_app/tests/test_alerts.py
from python_app.detector import AlertPolicy

ALERTS = {"warning_after_ms": 1500, "critical_after_ms": 4000,
          "critical_states": ["Drowsy"], "cooldown_ms": 10000}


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
    assert policy.level("Drowsy", opened_ms=8000, now_ms=12_000) == "OFF"      # 3 s later
    assert policy.level("Drowsy", opened_ms=20_000, now_ms=20_000) == "INFO"   # 15 s later
```

**Sound** with PySide6 (no extra package, [D-012](../decisions.md)). Put a short `alert.wav` in `python_app/sounds/` (any free beep you are allowed to use). The window (Step 7) plays it only when the result says `play_sound`:

```python
from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QSoundEffect

beep = QSoundEffect()
beep.setSource(QUrl.fromLocalFile("python_app/sounds/alert.wav"))
beep.play()        # returns at once; the sound plays in the background
```

> ☕ **In Java terms.** Passing `now_ms` in is the same trick as injecting a `java.time.Clock` and using `Clock.fixed(...)` in tests: code that reads the real clock is hard to test. `self.last_closed.get(state)` is `map.get(state)` (returns `None` when missing, no exception).

**Task description:**

```text
Add AlertPolicy to python_app/detector.py for SCREEN-WARNING and SOUND-ALERT (TEST-SCREEN-WARNING-1,
TEST-SOUND-ALERT-1) as in Phase 1 Step 6 of docs/guide/app-lead.md: INFO -> WARNING -> CRITICAL
with the timings in params.alerts, cooldown and acknowledgement. The caller passes the time in;
tests never wait and never play real sound.
```

- [ ] Step 6 merged

### Phase 1 · Step 7 — The window

**Branch:** `task/app-window` · **Builds:** SCREEN-WARNING, DASHBOARD, SAFETY · **About:** 2–3 days

> ⚠️ **Design first** ([RULES.md §8](../../RULES.md#8-design)): sketch the window from [design.md §7](../design.md#7-the-screens), show the team still images, agree, then code. Use the colours and fonts the Research lead puts in `DESIGN.md`.

> 💡 **New ideas: the event loop and signals.** A window program waits for things to happen (a key press, a new result) and reacts. Never do slow work in the window's code: it freezes. Slow work runs on the worker thread (Step 8), which **emits a signal** with each result; the window has a function connected to it (a **slot**) that updates the screen.

This skeleton has every area of [design.md §7](../design.md#7-the-screens); make it look like the approved stills.

```python
# python_app/window.py
"""Blink Live's window. It only shows what the worker sends; it computes nothing."""
from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QImage, QKeySequence, QPixmap, QShortcut
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QListWidget, QMainWindow, QProgressBar,
                               QPushButton, QVBoxLayout, QWidget)

DISCLAIMER = "Student prototype. Not a safety device. Never use while driving."
KEYS = {"S": "session", "C": "setup", "T": "trials", "K": "kss", "X": "exclude", "M": "mute",
        **{str(i): f"challenge_{i}" for i in range(1, 7)}}     # design.md section 7


class BlinkWindow(QMainWindow):
    action = Signal(str)            # the operator pressed a key or button, e.g. "acknowledge"

    def __init__(self, states: list[str], status: str):
        super().__init__()
        self.setWindowTitle("Blink Live")
        self.status = status
        self.video = QLabel("camera starting")
        self.state_card = QLabel("Unknown")
        self.badge = QLabel(status)                  # "UNCALIBRATED: ..." or "CALIBRATED (v1)"
        self.banner = QLabel("")
        self.events = QListWidget()
        self.ack_button = QPushButton("Acknowledge")
        self.ack_button.clicked.connect(lambda: self.action.emit("acknowledge"))

        side = QVBoxLayout()
        for widget in (self.state_card, self.badge, self.banner, self.ack_button):
            side.addWidget(widget)
        self.bars = {}
        for s in states:                             # one bar per state, 0-100 %
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setFormat(f"{s}  %p%")
            self.bars[s] = bar
            side.addWidget(bar)
        side.addWidget(self.events)
        row = QHBoxLayout()
        row.addWidget(self.video, stretch=3)
        row.addLayout(side, stretch=1)
        central = QWidget()
        central.setLayout(row)
        self.setCentralWidget(central)

        for key, name in KEYS.items():
            QShortcut(QKeySequence(key), self).activated.connect(
                lambda name=name: self.action.emit(name))      # name=name: see the Java note
        self.beep = QSoundEffect()
        self.beep.setSource(QUrl.fromLocalFile("python_app/sounds/alert.wav"))

    def show_result(self, r) -> None:
        """Slot: runs on the window's thread each time the worker emits a result."""
        if r is None:
            self.state_card.setText("Camera lost")
            return
        self.state_card.setText(r.state)
        for s, bar in self.bars.items():
            p = None if r.probs is None else r.probs.get(s)
            bar.setValue(0 if p is None else round(100 * p))
        warning = r.alert_level in ("WARNING", "CRITICAL")
        self.banner.setText(f"{r.alert_level}: {r.state}" if warning else "")
        for behaviour in r.opened:
            self.events.insertItem(0, f"{r.t_ms / 1000:8.1f} s   {behaviour}")
        if r.play_sound:
            self.beep.play()
        if r.image is not None:
            self.show_image(r.image)
        self.statusBar().showMessage(f"{self.status}    {r.fps:.0f} FPS")

    def show_image(self, bgr) -> None:
        h, w = bgr.shape[:2]
        rgb = bgr[:, :, ::-1].copy()                 # BGR -> RGB
        image = QImage(rgb.data, w, h, 3 * w, QImage.Format.Format_RGB888)
        self.video.setPixmap(QPixmap.fromImage(image))
```

Tests need no real screen: a `conftest.py` (pytest reads it before the tests) tells Qt to draw off-screen.

```python
# python_app/tests/conftest.py
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")    # Qt draws into memory, not a screen
```

```python
# python_app/tests/test_window.py
from types import SimpleNamespace

from PySide6.QtWidgets import QApplication

from python_app.window import DISCLAIMER, BlinkWindow

app = QApplication.instance() or QApplication([])       # Qt needs one application object


def result(**changes):
    r = dict(t_ms=12_000, state="Drowsy", probs={"Normal": 0.2, "Drowsy": 0.8},
             alert_level="WARNING", play_sound=False, image=None, fps=17.0, opened=["Drowsy"])
    return SimpleNamespace(**{**r, **changes})


def test_screen_warning_window_shows_state_bars_banner_and_event():
    w = BlinkWindow(["Normal", "Drowsy"], "UNCALIBRATED: trained on simulated data (v0)")
    w.show_result(result())
    assert w.state_card.text() == "Drowsy"
    assert w.bars["Drowsy"].value() == 80
    assert w.banner.text() == "WARNING: Drowsy"
    assert w.events.count() == 1


def test_screen_warning_unknown_and_camera_loss():
    w = BlinkWindow(["Normal", "Drowsy"], "UNCALIBRATED: no params file")
    w.show_result(result(state="Unknown", probs=None, alert_level="OFF", opened=[]))
    assert w.bars["Drowsy"].value() == 0 and w.banner.text() == ""
    w.show_result(None)
    assert w.state_card.text() == "Camera lost"


def test_screen_warning_acknowledge_button_sends_an_action():
    w = BlinkWindow(["Normal"], "x")
    seen = []
    w.action.connect(seen.append)
    w.ack_button.click()
    assert seen == ["acknowledge"]


def test_safety_disclaimer_says_not_a_safety_device():
    assert "Not a safety device" in DISCLAIMER and "Never use while driving" in DISCLAIMER
```

`main.py` (Step 8) shows `DISCLAIMER` in a dialog at start-up.

> ☕ **In Java terms.** Qt's event loop is Swing's **Event Dispatch Thread**: one thread draws the window, and if you block it the window freezes. A **signal** is an event you publish (`applicationEventPublisher.publishEvent(...)`) and a **slot** is the listener (`@EventListener`); `button.clicked.connect(f)` is `button.addActionListener(e -> f())`. `super().__init__()` is the `super()` call in a constructor. **Watch out:** a Python lambda in a loop sees the loop variable's **last** value when it runs later (Java forbids this with "effectively final"); `lambda name=name: ...` freezes the current value, which is why it is written that way.

**Task description:**

```text
Build python_app/window.py for SCREEN-WARNING, DASHBOARD and SAFETY (TEST-SAFETY-1), following the
approved stills and docs/design.md section 7: video, state card with an UNCALIBRATED badge, six
probability bars, warning banner with Acknowledge, event list, status bar with FPS, the keyboard
shortcuts emitted as actions, and a start-up disclaimer. It only displays results received by a Qt
signal; it computes nothing. Off-screen widget tests with fake results; screenshots (light and
dark) in the pull request.
```

- [ ] Step 7 merged

### Phase 1 · Step 8 — The pipeline, the worker thread and wiring

**Branch:** `task/app-wiring` · **Builds:** MONITORING, CLASSIFY, EVENT-LOG · **Needs:** Steps 1–7 and the Vision lead's `FrameFeatures` · **About:** 2–3 days

> 💡 **New idea: a worker thread.** A second line of work running at the same time as the window. Ours loops: frame → measurements → features → probabilities → events and warnings → rows saved once a second → result sent to the window.

First the **pipeline**: everything from one `FrameFeatures` to "what to show and what to save". It never touches the camera, the window or the clock, so the smoke test can drive it with scripted frames.

```python
# add to python_app/detector.py
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta

from python_app.storage.db import update_event, write_rows

LEVELS = ["OFF", "INFO", "WARNING", "CRITICAL"]
P_COLUMNS = {"Normal": "p_normal", "Drowsy": "p_drowsy", "Distracted": "p_distracted",
             "Using Phone": "p_phone", "Eating": "p_eating", "Drinking": "p_drinking"}


@dataclass
class StepResult:
    """What the window shows after each frame."""
    t_ms: int
    state: str                              # the primary state, or "Unknown"
    probs: dict[str, float] | None          # None when there are no features
    alert_level: str = "OFF"
    play_sound: bool = False
    opened: list[str] = field(default_factory=list)    # events opened at this step
    image: object = None                    # the camera picture (set by the worker)
    fps: float = 0.0                        # set by the worker


class Pipeline:
    """FrameFeatures in -> probabilities, events and warnings out; rows queued for the database."""

    def __init__(self, params: dict, session_id: str, started_utc: datetime, personal=None):
        self.p, self.session_id, self.started_utc = params, session_id, started_utc
        self.window = WindowFeatures(params, personal)
        risky = [s for s in params["states"] if s != "Normal"]
        self.trackers = {s: EventTracker(**params["events"]) for s in risky}
        self.policy = AlertPolicy(params["alerts"])
        self.open, self.live = {}, {}       # per open event: its row, and its live values
        self.n_events, self.valid_ms, self.sound_on = 0, 0, True
        self.setup_step = None              # "forward" / "blink" / "closed" during the set-up
        self.last = StepResult(0, "Unknown", None)
        self.last_step_ms = self.last_obs_ms = self.prev_t_ms = None
        self.rows = {"observations": [], "events": [], "trials": [], "kss": [], "challenge": []}
        self.updates = []                   # (event_id, {column: value}) for closed events

    def step(self, f) -> StepResult:
        """One frame in. Returns what the window should show now."""
        if self.prev_t_ms is not None and f.visibility > 0:
            self.valid_ms += f.t_ms - self.prev_t_ms        # time with a visible face
        self.prev_t_ms = f.t_ms
        self.window.add(f)
        timing, out = self.p["timing"], self.last
        if self.last_step_ms is None or f.t_ms - self.last_step_ms >= timing["step_ms"]:
            self.last_step_ms = f.t_ms
            out = self._model_step(f)
            self.last = replace(out, play_sound=False, opened=[])   # say each thing once
        if self.last_obs_ms is None or f.t_ms - self.last_obs_ms >= 1000 / timing["observation_hz"]:
            self.last_obs_ms = f.t_ms
            self._queue_observation(f)
        return out

    def _model_step(self, f) -> StepResult:
        feats, probs = self.window.compute(), None
        if feats is not None:
            fp, m = self.p["features"], self.p["model"]
            x = [feats[name] for name in fp["names"]]
            values = probabilities(x, fp["center"], fp["scale"], m["intercept"], m["coefficients"])
            probs = dict(zip(self.p["states"], values.tolist(), strict=True))
        state = primary_state(None if probs is None else list(probs.values()), self.p["states"])
        sound, opened = False, []
        for s, tracker in self.trackers.items():
            change = tracker.update(f.t_ms, None if probs is None else probs[s])
            if change == "opened":
                self._open(s, tracker.open_since)
                opened.append(s)
            if s in self.open:
                sound = self._follow(s, f, feats, probs) or sound
            if change == "closed":
                self._close(s, f.t_ms)
        levels = [live["level"] for live in self.live.values()]
        level = max(levels, key=LEVELS.index, default="OFF")
        return StepResult(f.t_ms, state, probs, level, sound, opened)
```

Then what happens to an **event** while it is open, and at the end:

```python
# add inside class Pipeline (python_app/detector.py)
    def _open(self, state: str, start_ms: int) -> None:
        self.n_events += 1
        start = self.started_utc + timedelta(milliseconds=start_ms)
        level = self.policy.level(state, start_ms, start_ms)          # INFO, or OFF in cooldown
        self.open[state] = {
            "event_id": f"{self.session_id}-E{self.n_events:04d}", "session_id": self.session_id,
            "behavior": state, "start_t_ms": start_ms,
            "start_utc": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "peak_prob": 0.0, "ear_min": None,
            "alert_level": level, "alert_acknowledged": 0, "sound_played": 0,
            "params_version": self.p["params_version"]}
        self.live[state] = {"yaw_z": 0.0, "pitch_z": 0.0, "level": level}
        self.rows["events"].append(dict(self.open[state]))   # saved now; end_t_ms still NULL

    def _follow(self, state: str, f, feats, probs) -> bool:
        """Update an open event. Returns True when the sound should play now."""
        e, live = self.open[state], self.live[state]
        if probs is not None:
            e["peak_prob"] = max(e["peak_prob"], probs[state])
        if f.ear_avg is not None:
            e["ear_min"] = f.ear_avg if e["ear_min"] is None else min(e["ear_min"], f.ear_avg)
        if feats is not None:                                 # for the brief's Head_Pose column
            live["yaw_z"] = max(live["yaw_z"], feats["yaw_z"])
            live["pitch_z"] = min(live["pitch_z"], feats["pitch_z"])
        live["level"] = self.policy.level(state, e["start_t_ms"], f.t_ms,
                                          bool(e["alert_acknowledged"]))
        e["alert_level"] = max(e["alert_level"], live["level"], key=LEVELS.index)  # highest
        if live["level"] == "CRITICAL" and self.sound_on and not e["sound_played"]:
            e["sound_played"] = 1
            return True
        return False

    def _close(self, state: str, end_ms: int, incomplete=False) -> None:
        e, live = self.open.pop(state), self.live.pop(state)
        z = self.p["head_pose_z"]
        pose = {(False, False): "Forward", (False, True): "Down", (True, False): "Side",
                (True, True): "Down/Side"}[(live["yaw_z"] > z, live["pitch_z"] < -z)]
        self.policy.closed(state, end_ms)
        self.updates.append((e["event_id"], {
            "end_t_ms": end_ms, "duration_ms": end_ms - e["start_t_ms"],
            "peak_prob": e["peak_prob"], "ear_min": e["ear_min"], "head_pose": pose,
            "alert_level": e["alert_level"], "alert_acknowledged": e["alert_acknowledged"],
            "sound_played": e["sound_played"], "incomplete": int(incomplete)}))

    def acknowledge(self) -> None:
        """The operator pressed Acknowledge: open warnings stop escalating."""
        for e in self.open.values():
            e["alert_acknowledged"] = 1

    def stop(self, t_ms: int) -> None:
        """The session ended: open events are closed and marked incomplete."""
        for s in list(self.open):
            self._close(s, t_ms, incomplete=True)
        for tracker in self.trackers.values():
            tracker.stop()
```

And **saving**: one observation row about 10 times a second, written in a batch once a second:

```python
# add inside class Pipeline (python_app/detector.py)
    def _queue_observation(self, f) -> None:
        row = asdict(f)
        del row["face_visible"]                  # not a column: visibility says the same
        row.update(session_id=self.session_id, setup_step=self.setup_step,
                   primary_state=self.last.state, alert_level=self.last.alert_level)
        for state, column in P_COLUMNS.items():
            row[column] = None if self.last.probs is None else self.last.probs.get(state)
        self.rows["observations"].append(row)

    def flush(self, conn) -> None:
        """Write everything queued since the last flush. The worker calls it once a second."""
        for table, rows in self.rows.items():   # events are inserted before they are updated
            write_rows(conn, table, rows)
            rows.clear()
        for event_id, fields in self.updates:
            update_event(conn, event_id, **fields)
        self.updates.clear()
```

> 💡 **New idea: a smoke test.** Push fake input through the **whole** chain (scripted `FrameFeatures` in, rows in a temporary database out) to check the pieces fit.

```python
# python_app/tests/test_pipeline.py
from datetime import UTC, datetime

from python_app.detector import Pipeline
from python_app.storage.db import connect, export_brief_csv, init_db, start_session
from python_app.vision import FrameFeatures

PARAMS = {  # hand-made for the test: the share of closed-eye frames pushes Drowsy up
    "params_version": "test", "calibrated": False, "states": ["Normal", "Drowsy"],
    "population": {"ear_threshold": 0.2, "ear_open_mu": 0.3, "ear_open_sd": 0.05,
                   "yaw_mu": 0, "yaw_sd": 5, "pitch_mu": 0, "pitch_sd": 5},
    "features": {"names": ["closed_frac"], "center": [0], "scale": [1],
                 "fill": {"hand_mouth_min": 3, "hand_ear_min": 3}},
    "model": {"intercept": [0, -5], "coefficients": [[0], [10]]},
    "events": {"enter_prob": 0.6, "exit_prob": 0.4, "min_event_ms": 1000},
    "alerts": {"warning_after_ms": 1500, "critical_after_ms": 4000,
               "critical_states": ["Drowsy"], "cooldown_ms": 10000},
    "timing": {"window_ms": 1000, "step_ms": 500, "observation_hz": 10,
               "yolo_every_n_frames": 6, "visibility_floor": 0.5},
    "head_pose_z": 2.58}


def frame(t_ms, ear=None):
    """A scripted frame with the eyes at `ear`, or no face at all when ear is None."""
    if ear is None:
        return FrameFeatures(t_ms, False, 0.0, *[None] * 11)
    return FrameFeatures(t_ms, True, 1.0, ear, ear, ear, 0.1, 0.0, 0.0, 0.0,
                         None, None, None, None)


def script():
    for t in range(0, 8000, 100):                  # 8 seconds at 10 frames per second
        if t < 1000 or 4000 <= t < 6000:
            yield frame(t, ear=0.3)                # eyes open
        elif t < 4000:
            yield frame(t, ear=0.1)                # eyes closed for 3 seconds
        else:
            yield frame(t)                         # no face for 2 seconds


def test_monitoring_smoke_closed_eyes_then_no_face(tmp_path):
    conn = connect(init_db(tmp_path / "smoke.sqlite"))
    start_session(conn, "S0001", "demo", params_version="test")
    pipe = Pipeline(PARAMS, "S0001", datetime(2027, 3, 1, 10, 0, tzinfo=UTC))
    for f in script():
        pipe.step(f)
    pipe.stop(8000)
    pipe.flush(conn)
    events = conn.execute("SELECT behavior, end_t_ms, incomplete FROM events").fetchall()
    assert len(events) == 1
    assert events[0][0] == "Drowsy" and events[0][1] is not None and events[0][2] == 0
    n, nulls = conn.execute("SELECT COUNT(*), SUM(ear_avg IS NULL) FROM observations"
                            " WHERE primary_state = 'Unknown' AND t_ms >= 6500").fetchone()
    assert n > 0 and n == nulls                    # Unknown rows keep NULL, never 0
    assert export_brief_csv(conn, tmp_path / "brief.csv") == 1
```

Then the **worker thread** and `main.py`, which start everything:

```python
# python_app/main.py
"""Blink Live. Run from the project folder: python -m python_app.main"""
import argparse
import sys
from datetime import UTC, datetime

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import QApplication, QMessageBox

from python_app.camera import FpsCounter
from python_app.detector import Pipeline, load_params
from python_app.storage.db import DEFAULT_DB, connect, end_session, init_db, start_session
from python_app.window import DISCLAIMER, BlinkWindow

PARAMS_FILE = "models/params_v0.json"          # change to the newest version when it exists


class Worker(QThread):
    """The second line of work: camera -> measurements -> model -> rows. Never touches widgets."""

    result = Signal(object)                    # a StepResult, or None when the camera is lost

    def __init__(self, camera, vision, pipeline, db_path):
        super().__init__()
        self.camera, self.vision, self.pipeline, self.db_path = camera, vision, pipeline, db_path

    def run(self):                             # this method runs on the worker thread
        conn = connect(self.db_path)           # opened here: a connection belongs to one thread
        fps, last_flush, t_ms = FpsCounter(), 0, 0
        while not self.isInterruptionRequested():
            frame = self.camera.read()
            if frame is None:
                self.result.emit(None)         # the window shows "Camera lost"
                self.msleep(100)
                continue
            t_ms = frame.t_ms
            out = self.pipeline.step(self.vision.process(frame))
            out.image, out.fps = frame.image, fps.tick(t_ms)
            self.result.emit(out)
            if t_ms - last_flush >= 1000:      # write a batch once a second
                self.pipeline.flush(conn)
                last_flush = t_ms
        self.pipeline.stop(t_ms)
        self.pipeline.flush(conn)
        end_session(conn, self.pipeline.session_id, self.pipeline.valid_ms / 1000)
        conn.close()
        self.camera.close()


def on_action(name: str, pipeline: Pipeline) -> None:
    """Keys and buttons from the window. Phase 3 adds set-up, trials and ratings here."""
    if name == "acknowledge":
        pipeline.acknowledge()
    elif name == "mute":
        pipeline.sound_on = not pipeline.sound_on


def main() -> int:
    parser = argparse.ArgumentParser(description="Blink Live")
    parser.add_argument("--session-type", default="demo",
                        choices=["setup", "study", "challenge", "demo"])
    parser.add_argument("--participant")       # P01, P02, ... never a name
    parser.add_argument("--lighting")          # bright / dim
    parser.add_argument("--camera", dest="camera_angle")    # center / side
    args = parser.parse_args()

    app = QApplication(sys.argv)
    params, status = load_params(PARAMS_FILE)
    window = BlinkWindow(params["states"] if params else [], status)
    window.show()
    QMessageBox.information(window, "Blink", DISCLAIMER)    # the start-up disclaimer (SAFETY)
    if params is None:
        return app.exec()                      # UNCALIBRATED: show why, detect nothing

    import cv2

    from python_app.camera import Camera
    from python_app.vision import Vision

    init_db(DEFAULT_DB)
    started = datetime.now(UTC)
    session_id = f"S{started:%Y%m%d%H%M%S}"
    conn = connect(DEFAULT_DB)
    start_session(conn, session_id, args.session_type, args.participant, args.lighting,
                  args.camera_angle, params["params_version"])
    conn.close()
    pipeline = Pipeline(params, session_id, started)
    vision = Vision.create(yolo_every_n=params["timing"]["yolo_every_n_frames"])
    worker = Worker(Camera(cv2.VideoCapture(0)), vision, pipeline, DEFAULT_DB)
    worker.result.connect(window.show_result)  # signal -> slot, delivered on the window's thread
    window.action.connect(lambda name: on_action(name, pipeline))
    app.aboutToQuit.connect(worker.requestInterruption)
    app.aboutToQuit.connect(worker.wait)       # let the worker save its last rows
    worker.start()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
```

> ☕ **In Java terms.** `QThread.run()` is `Thread.run()`; `worker.start()` starts it, `requestInterruption()` / `isInterruptionRequested()` are `thread.interrupt()` / `Thread.interrupted()`, and `worker.wait()` is `thread.join()`. Emitting a signal from the worker to a window slot is like `SwingUtilities.invokeLater(...)`: Qt delivers it on the window's thread for you. A SQLite connection, like a JDBC `Connection`, must not be shared between threads, so the worker opens its own inside `run()`. `on_action` changes two small flags from the window's thread; that is safe enough here, but never share bigger objects between threads without a lock.

**Task description:**

```text
Wire Blink Live for MONITORING, CLASSIFY and EVENT-LOG (TEST-MONITORING-2) as in Phase 1 Step 8 of
docs/guide/app-lead.md: the Pipeline in python_app/detector.py (WindowFeatures -> probabilities ->
EventTracker -> AlertPolicy -> queued rows, flush once a second), the Worker QThread and main.py
loading params and starting window and worker; params_version saved on the session and every
event. Smoke test: scripted FrameFeatures (eyes closed 3 s, then no face) into a temporary database
give one Drowsy event, Unknown rows with NULL measurements, and a brief CSV with one row.
```

✅ **Done when** the smoke test passes and `python -m python_app.main` works with your camera: act out each behaviour, quit, then export the CSV:

```bash
python -c "from python_app.storage.db import connect, export_brief_csv; print(export_brief_csv(connect(), 'data/brief.csv'), 'rows')"
```

🤝 The Research lead can now plan the pilot sessions.

- [ ] Step 8 merged — **Phase 1 complete**

---

## Phase 3 — Set-up and study tools

### Phase 3 · Step 1 — The personal set-up

**Branch:** `task/app-setup` · **Builds:** CALIBRATION · **Needs:** the Statistics lead's `calibrate.R` · **About:** 2 days

Key **C**: the window guides the person (look forward, blink normally, close your eyes; the durations are in `timing.setup_ms` of the params file), while `pipeline.setup_step` tags the saved observations. Then the app runs R and waits, on the worker thread ([design.md §6](../design.md#6-the-personal-set-up-call)).

```python
# python_app/study.py
"""Study tools: the personal set-up, the trial prompts, sleepiness ratings, Challenge tries."""
import json
import subprocess

SETUP_PROMPTS = {"forward": "Look straight ahead at the road", "blink": "Blink normally",
                 "closed": "Close your eyes"}
PERSONAL_KEYS = ["ear_threshold", "ear_open_mu", "ear_open_sd", "yaw_mu", "yaw_sd",
                 "pitch_mu", "pitch_sd"]


def setup_step_at(params: dict, elapsed_ms: int) -> tuple[str, str, int] | None:
    """(step, prompt, ms left) at elapsed_ms since the set-up began; None when it is over."""
    for step, ms in params["timing"]["setup_ms"].items():
        if elapsed_ms < ms:
            return step, SETUP_PROMPTS[step], ms - elapsed_ms
        elapsed_ms -= ms
    return None


def run_calibration(db_path, session_id: str, run=subprocess.run) -> tuple[str, int | None]:
    """Ask R to fit this person's set-up. Returns (what happened, calibration_id or None)."""
    command = ["Rscript", "r/blinkstats/inst/scripts/calibrate.R",
               "--db", str(db_path), "--session", session_id]
    try:
        done = run(command, capture_output=True, text=True, timeout=30)  # noqa: S603 (fixed command)
    except subprocess.TimeoutExpired:            # 30 s: a safety limit, not a decision
        return "error: R took too long; using population values", None
    except FileNotFoundError:
        return "error: Rscript not found; using population values", None
    if done.returncode == 0:
        answer = json.loads(done.stdout.strip().splitlines()[-1])   # {"calibration_id": 12, ...}
        return "accepted", answer["calibration_id"]
    if done.returncode == 2:
        return "insufficient: using population values", None
    return f"error: {done.stderr.strip()[-200:]}; using population values", None


def load_personal(conn, calibration_id: int) -> dict:
    """This person's set-up values, in the shape WindowFeatures expects."""
    sql = f"SELECT {', '.join(PERSONAL_KEYS)} FROM calibrations WHERE calibration_id = ?"  # noqa: S608
    return dict(zip(PERSONAL_KEYS, conn.execute(sql, (calibration_id,)).fetchone(), strict=True))
```

```python
# python_app/tests/test_study.py
import subprocess
from types import SimpleNamespace

from python_app.storage.db import connect, init_db
from python_app.study import load_personal, run_calibration, setup_step_at

PARAMS = {"timing": {"setup_ms": {"forward": 10_000, "blink": 10_000, "closed": 3000}}}


def fake_r(returncode, stdout="", stderr=""):
    """Stands in for subprocess.run: no R is started."""
    return lambda *args, **kwargs: SimpleNamespace(returncode=returncode, stdout=stdout,
                                                   stderr=stderr)


def test_calibration_set_up_steps_follow_the_params_durations():
    assert setup_step_at(PARAMS, 0)[0] == "forward"
    assert setup_step_at(PARAMS, 15_000)[:1] == ("blink",)
    assert setup_step_at(PARAMS, 21_000)[2] == 2000              # 2 s of eyes closed left
    assert setup_step_at(PARAMS, 23_000) is None


def test_calibration_exit_codes_0_2_1_and_timeout():
    ok = fake_r(0, stdout='{"calibration_id": 12, "quality": "accepted"}\n')
    assert run_calibration("db", "S1", run=ok) == ("accepted", 12)
    assert run_calibration("db", "S1", run=fake_r(2))[0].startswith("insufficient")
    assert run_calibration("db", "S1", run=fake_r(1, stderr="boom"))[0].startswith("error: boom")

    def too_slow(*args, **kwargs):
        raise subprocess.TimeoutExpired("Rscript", 30)

    assert run_calibration("db", "S1", run=too_slow) == (
        "error: R took too long; using population values", None)


def test_calibration_personal_values_are_read_back(tmp_path):
    conn = connect(init_db(tmp_path / "t.sqlite"))
    conn.execute("INSERT INTO calibrations (created_utc, ear_threshold, ear_open_mu, ear_open_sd,"
                 " yaw_mu, yaw_sd, pitch_mu, pitch_sd, quality)"
                 " VALUES ('2027-03-01T10:00:00Z', 0.2, 0.3, 0.03, 1, 4, -3, 3, 'accepted')")
    me = load_personal(conn, 1)
    assert me["ear_threshold"] == 0.2 and me["pitch_sd"] == 3
```

In the worker, run the calibration **after** the set-up rows are saved, then switch the pipeline to the new values (add a `calibrate_now = False` attribute and a `setup_done = Signal(str)` to `Worker`; the window sets `calibrate_now` when the set-up countdown ends):

```python
            if self.calibrate_now:                       # inside the while loop of Worker.run
                self.calibrate_now = False
                self.pipeline.setup_step = None
                self.pipeline.flush(conn)                # every set-up row is in the database
                outcome, cal_id = run_calibration(self.db_path, self.pipeline.session_id)
                if cal_id is not None:
                    self.pipeline.window.me = load_personal(conn, cal_id)
                self.setup_done.emit(outcome)            # the window shows what happened
```

Exit code 0 = accepted (use the new values), 2 = insufficient (keep population values), 1 or a timeout = error (show it; keep population values).

> ☕ **In Java terms.** `subprocess.run([...], timeout=30)` is `new ProcessBuilder("Rscript", ...).start()` followed by `process.waitFor(30, SECONDS)`; `returncode` is `exitValue()`, the number R passes to `quit(status = ...)` (Java's `System.exit`). The `run=subprocess.run` parameter lets the test pass a fake, like injecting a `ProcessRunner` interface that Mockito would mock. `raise` is `throw`; `except subprocess.TimeoutExpired:` is `catch (TimeoutException e)`.

**Task description:**

```text
Build the personal set-up in python_app/study.py for CALIBRATION (TEST-CALIBRATION-3 on the Python
side) as in Phase 3 Step 1 of docs/guide/app-lead.md: setup_step_at() from params timing.setup_ms,
run_calibration() calling calibrate.R (docs/design.md section 6) and handling exit codes 0, 2, 1
and the timeout, load_personal(), and the worker change that runs it after the set-up rows are
saved. Tests use a fake subprocess for each case and a temporary database.
```

- [ ] Step 1 merged

### Phase 3 · Step 2 — The acted-trial prompts

**Branch:** `task/app-trials` · **Builds:** EXPERIMENT, CONDITIONS · **About:** 2 days

Key **T**: read this participant's trial order from the CSV made in R (`data/orders/P07.csv`: `order_index, instructed, lighting, duration_ms, rest_ms`), show each prompt big with a countdown, and save a `trials` row per trial. Key **X** flags the current trial as not acted properly (`excluded = 1`). The procedure is in [study.md §2](../study.md#2-the-session-35-minutes-seated-no-driving).

```python
# add to python_app/study.py
import csv

TRIAL_PROMPTS = {"Normal": "Look at the road", "Drowsy": "Act tired: let your eyes close slowly",
                 "Distracted": "Look at the side marker", "Using Phone": "Use the phone",
                 "Eating": "Take a bite of the snack", "Drinking": "Take a sip from the bottle"}


def read_order(path) -> list[dict]:
    """This participant's trials, in order, from the CSV written by R (make_orders.R)."""
    with open(path, newline="", encoding="utf-8") as f:
        return [{"order_index": int(r["order_index"]), "instructed": r["instructed"],
                 "lighting": r["lighting"], "duration_ms": int(r["duration_ms"]),
                 "rest_ms": int(r["rest_ms"])} for r in csv.DictReader(f)]


class TrialRunner:
    """Walks through the trials: a prompt, then a rest. Give it the time; it does the rest."""

    def __init__(self, session_id: str, order: list[dict]):
        self.session_id, self.order = session_id, order
        self.index, self.start_ms, self.excluded = 0, None, False
        self.rows = []                       # finished trials, for the trials table

    def prompt(self, t_ms: int) -> str | None:
        """What to show now ("Now: ...", "Rest"), or None when every trial is done."""
        if self.index >= len(self.order):
            return None
        trial = self.order[self.index]
        if self.start_ms is None:
            self.start_ms = t_ms             # this trial starts now
        elapsed = t_ms - self.start_ms
        if elapsed < trial["duration_ms"]:
            seconds_left = -(-(trial["duration_ms"] - elapsed) // 1000)     # rounded up
            return f"Now: {TRIAL_PROMPTS[trial['instructed']]} ({seconds_left} s)"
        self._finish(trial)
        if elapsed < trial["duration_ms"] + trial["rest_ms"]:
            return "Rest"
        self.index, self.start_ms, self.excluded = self.index + 1, None, False
        return self.prompt(t_ms)

    def exclude_current(self) -> None:
        """Key X: the current trial was not acted properly."""
        self.excluded = True

    def _finish(self, trial: dict) -> None:
        if len(self.rows) > self.index:      # already saved
            return
        self.rows.append({
            "trial_id": f"{self.session_id}-T{trial['order_index']:02d}",
            "session_id": self.session_id, "instructed": trial["instructed"],
            "lighting": trial["lighting"], "start_t_ms": self.start_ms,
            "end_t_ms": self.start_ms + trial["duration_ms"],
            "order_index": trial["order_index"], "excluded": int(self.excluded)})
```

```python
# add to python_app/tests/test_study.py
from python_app.study import TrialRunner, read_order


def test_experiment_order_file_is_read_with_numbers(tmp_path):
    path = tmp_path / "P07.csv"
    path.write_text("order_index,instructed,lighting,duration_ms,rest_ms\n"
                    "1,Drinking,bright,10000,5000\n2,Normal,bright,10000,5000\n")
    order = read_order(path)
    assert order[0] == {"order_index": 1, "instructed": "Drinking", "lighting": "bright",
                        "duration_ms": 10000, "rest_ms": 5000}


def test_experiment_trials_run_in_order_and_x_flags_the_current_one():
    order = [{"order_index": 1, "instructed": "Drinking", "lighting": "bright",
              "duration_ms": 1000, "rest_ms": 500},
             {"order_index": 2, "instructed": "Eating", "lighting": "bright",
              "duration_ms": 1000, "rest_ms": 500}]
    runner = TrialRunner("S0007", order)
    assert runner.prompt(0) == "Now: Take a sip from the bottle (1 s)"
    assert runner.prompt(1200) == "Rest"
    assert runner.prompt(1600).startswith("Now: Take a bite")      # trial 2 starts at 1600
    runner.exclude_current()
    assert runner.prompt(3000) == "Rest"
    assert runner.prompt(4000) is None                              # all done
    assert [(r["start_t_ms"], r["end_t_ms"], r["excluded"]) for r in runner.rows] == [
        (0, 1000, 0), (1600, 2600, 1)]
```

The worker calls `runner.prompt(frame.t_ms)` every frame, puts the text in the result for the window, and moves finished rows to the pipeline so they are saved with the next batch:

```python
                text = self.trials.prompt(frame.t_ms) if self.trials else None
                self.pipeline.rows["trials"].extend(self.trials.rows[self.saved:])
                self.saved = len(self.trials.rows)
```

> ☕ **In Java terms.** `csv.DictReader` gives each CSV row as a `Map<String, String>` (like OpenCSV or Jackson's CSV mapper), so every value arrives as text: convert with `int(...)`. `-(-a // b)` rounds a division **up** (Python's `//` rounds down, also for negatives, unlike Java's `/`). `self.rows[self.saved:]` is `rows.subList(saved, rows.size())`.

**Task description:**

```text
Build the trial prompts in python_app/study.py for EXPERIMENT and CONDITIONS as in Phase 3 Step 2 of
docs/guide/app-lead.md: read_order() for the CSV written by R, a TrialRunner giving each prompt
with a countdown and a rest (durations from the file), trials rows, and key X setting excluded = 1
on the current trial. Tests with given times and a small order file.
```

- [ ] Step 2 merged

### Phase 3 · Step 3 — Sleepiness ratings

**Branch:** `task/app-kss` · **Builds:** FATIGUE-STUDY · **About:** half a day

> 💡 **New idea: the KSS.** A 1–9 sleepiness scale (1 = extremely alert, 9 = fighting sleep). During the boring drive the operator asks it out loud every 5 minutes.

```python
# add to python_app/study.py
def kss_row(session_id: str, t_ms: int, score) -> dict:
    """One sleepiness rating. Refuses anything that is not a whole number from 1 to 9."""
    if not isinstance(score, int) or not 1 <= score <= 9:
        raise ValueError("KSS must be a whole number from 1 to 9")
    return {"session_id": session_id, "t_min": t_ms / 60_000, "score": score}
```

```python
# add to python_app/tests/test_study.py
import pytest

from python_app.study import kss_row


def test_fatigue_study_kss_row_and_refusals():
    assert kss_row("S0007", 300_000, 6) == {"session_id": "S0007", "t_min": 5.0, "score": 6}
    for bad in (0, 10, 5.5, "7"):
        with pytest.raises(ValueError):
            kss_row("S0007", 0, bad)
```

Key **K** opens the entry; the dialog itself only allows 1–9. A reminder appears every `timing.kss_every_ms`:

```python
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QInputDialog

score, ok = QInputDialog.getInt(window, "Sleepiness", "KSS (1 = very alert, 9 = fighting sleep)",
                                1, 1, 9)        # start value, lowest, highest
if ok:
    pipeline.rows["kss"].append(kss_row(session_id, last_t_ms, score))

reminder = QTimer(window)
reminder.timeout.connect(lambda: window.banner.setText("Ask: how sleepy, 1 to 9? Then press K"))
reminder.start(params["timing"]["kss_every_ms"])
```

> ☕ **In Java terms.** `kss_row` is the hand-written version of Bean Validation's `@Min(1) @Max(9) int score`; `raise ValueError(...)` is `throw new IllegalArgumentException(...)`. Python can chain comparisons: `1 <= score <= 9` means `1 <= score && score <= 9`. `QTimer` is a Swing `Timer`: it calls the function on the window's thread.

- [ ] Step 3 merged (TEST-FATIGUE-STUDY-1)

---

## Phase 5 — Freeze and study

### Phase 5 · Step 1 — Freeze the app

Before the first volunteer: confirm the app runs the pilot without problems, then tag the version used for the study. Check nothing is left uncommitted first (the first command must print nothing):

```bash
git status --short
```

```bash
git switch main && git pull && git tag v0.9-study && git push origin v0.9-study
```

During the sessions, only bug fixes the team agrees. Be on call during sessions.

> 💡 **New idea: a tag.** A permanent name for one commit. "The study ran on `v0.9-study`" lets anyone rebuild exactly that version.

> ☕ **In Java terms.** Like releasing version `0.9` of a Maven artifact: that version never changes again; fixes go into a new version.

- [ ] App frozen; sessions supported

---

## Phase 7 — Challenge and demo

### Phase 7 · Step 1 — Challenge Mode

**Branch:** `task/app-challenge` · **Builds:** CHALLENGE · **About:** 1 day

During a `challenge` session, after each try the operator presses **1–6** for what the professor really did (1 = the first state in the params file, and so on). Blink's answer is the state with the highest average probability during the try (the same rule as the study's trials). The **statistics** (exact interval, Bayesian curve) are computed in R and shown in the Shiny Results tab.

```python
# add to python_app/study.py
class ChallengeTry:
    """Adds up the model's probabilities during one try."""

    def __init__(self):
        self.sums, self.n = {}, 0

    def add(self, probs: dict | None) -> None:
        if probs is None:                       # no face: this step does not count
            return
        for state, p in probs.items():
            self.sums[state] = self.sums.get(state, 0.0) + p
        self.n += 1

    def predicted(self) -> str:
        """The state with the highest average probability; Unknown if nothing was seen."""
        return max(self.sums, key=self.sums.get) if self.n else "Unknown"


def challenge_row(session_id: str, t_ms: int, key: int, states: list[str], predicted: str) -> dict:
    """The operator pressed `key` (1-6): what the professor really did."""
    return {"session_id": session_id, "t_ms": t_ms, "instructed": states[key - 1],
            "predicted": predicted}
```

```python
# add to python_app/tests/test_study.py
from python_app.study import ChallengeTry, challenge_row


def test_challenge_prediction_is_the_highest_average_probability():
    attempt = ChallengeTry()
    for probs in ({"Normal": 0.6, "Drinking": 0.4}, None, {"Normal": 0.2, "Drinking": 0.8}):
        attempt.add(probs)
    assert attempt.predicted() == "Drinking"            # averages 0.4 and 0.6
    assert ChallengeTry().predicted() == "Unknown"


def test_challenge_row_maps_key_to_state():
    states = ["Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"]
    row = challenge_row("S0100", 5000, 6, states, "Drinking")
    assert row["instructed"] == "Drinking" and row["predicted"] == "Drinking"
```

In `on_action`, a `challenge_N` action appends `challenge_row(...)` to `pipeline.rows["challenge"]` and starts a new `ChallengeTry`; the worker calls `attempt.add(out.probs)` at every step.

- [ ] Step 1 merged

### Phase 7 · Step 2 — Replay mode (demo backup)

**Branch:** `task/app-replay` · **Builds:** CHALLENGE, BLACK-BOX · **About:** 1–2 days

If the camera fails in the demo: replay a recorded session's measurements from the database through the same pipeline and window, clearly labelled **REPLAY**. Use a session recorded by a team member who agreed (numbers only).

```python
# python_app/replay.py
"""Demo backup: a recorded session's measurements, played back as FrameFeatures (REPLAY)."""
import dataclasses

from python_app.vision import FrameFeatures

COLUMNS = [f.name for f in dataclasses.fields(FrameFeatures) if f.name != "face_visible"]


def replay_frames(conn, session_id: str):
    """The session's saved measurements, in time order, as FrameFeatures (one at a time)."""
    sql = f"SELECT {', '.join(COLUMNS)} FROM observations WHERE session_id = ? ORDER BY t_ms"  # noqa: S608
    for row in conn.execute(sql, (session_id,)):
        values = dict(zip(COLUMNS, row, strict=True))
        yield FrameFeatures(face_visible=(values["visibility"] or 0) > 0, **values)
```

```python
# python_app/tests/test_replay.py
from python_app.replay import replay_frames
from python_app.storage.db import connect, init_db, start_session, write_rows


def test_black_box_replay_gives_back_the_saved_measurements(tmp_path):
    conn = connect(init_db(tmp_path / "t.sqlite"))
    start_session(conn, "S0001", "demo")
    write_rows(conn, "observations", [
        {"session_id": "S0001", "t_ms": t, "ear_avg": ear, "visibility": vis}
        for t, ear, vis in [(0, 0.3, 1.0), (100, None, 0.0), (200, 0.1, 1.0)]])
    frames = list(replay_frames(conn, "S0001"))
    assert [f.t_ms for f in frames] == [0, 100, 200]
    assert [f.face_visible for f in frames] == [True, False, True]
    assert frames[1].ear_avg is None
```

A `ReplayWorker` is the `Worker` of Step 8 with the camera and `vision.process` replaced by `replay_frames`, waiting between frames so it plays at the recorded speed (`self.msleep(next.t_ms - previous.t_ms)`), and the window title set to "Blink Live — REPLAY". It writes nothing to the database.

> ☕ **In Java terms.** `yield` makes `replay_frames` a **generator**: it hands out one `FrameFeatures` at a time, like an `Iterator` whose `next()` runs the loop one more step. Swapping the camera for a replay source behind the same pipeline is the Strategy pattern (in Spring you might choose the bean with `@Profile("replay")`).

- [ ] Step 2 merged

Sources: [Python sqlite3](https://docs.python.org/3.11/library/sqlite3.html), [Qt for Python](https://doc.qt.io/qtforpython-6/), [QThread](https://doc.qt.io/qtforpython-6/PySide6/QtCore/QThread.html), [QSoundEffect](https://doc.qt.io/qtforpython-6/PySide6/QtMultimedia/QSoundEffect.html), [Python subprocess](https://docs.python.org/3.11/library/subprocess.html), [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html), [Åkerstedt & Gillberg 1990, KSS](https://doi.org/10.3109/00207459008994241).
