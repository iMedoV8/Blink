# Implementation Guide — App Lead

| | |
|---|---|
| Document ID | BLK-DOC-42 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Vision lead, Statistics lead |
| Related | [Start here](40-implementation-guide.md), [Vision lead guide](41-vision-lead.md), [Statistics lead guide](43-statistics-lead.md), [Interface Control Document](../04-design/22-interface-control-document.md), [Database Design](../04-design/20-database-design.md), [Software Design](../04-design/19-software-design-description.md), [UI/UX Design](../04-design/24-ui-ux-design-specification.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First version |

---

## What you own

You build **Blink Live**, the Python app the driver sees:

- the **database writer** that saves everything
- the **engine** that turns measurements into the probability of each of the six states, using R's numbers
- **events** (one row per episode) and **warnings** (on screen and with sound)
- the **window** (PySide6)
- the **study tools**: Study Runner, sleepiness prompt (KSS), reaction test (PVT), personal set-up wizard, Challenge Mode

**Your folders:** `python_app/storage/`, `python_app/engine/`, `python_app/ui/`, `python_app/study/`, `python_app/main.py`, and their tests.

**Read first (about 2 hours):**
1. [Start here](40-implementation-guide.md), sections 0–7.
2. [Interface Control Document](../04-design/22-interface-control-document.md): §2 (the params file), §3 (who writes which table), §6 (reason codes), §8 (your Python interfaces).
3. [Database Design](../04-design/20-database-design.md) and `python_app/storage/schema.sql`.
4. [Statistical Methods §5–§9](../04-design/23-statistical-methods-specification.md#5-level-2--emission-model): the maths your engine applies.
5. [Software Design §6](../04-design/19-software-design-description.md#6-state-dynamics-viewpoint): the state diagrams for sessions, events and alerts.

> ⚠️ **Your rule.** Your code **applies** numbers; it never **invents** them. Every cut-off, weight, probability, duration or rate you use is read from `models/params_vN.json`. If the file is missing or broken, the app says `UNCALIBRATED` and does not pretend its labels are calibrated. This is the boundary rule [D-002](../decisions.md), and you are its guard.

## Your phases at a glance

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Setup | 1 | 1 | [ ] |
| 1 First working app | 1–8 | 2–6 | [ ] |
| 3 Study tools for training sessions | 1–3 | 7 | [ ] |
| 4 Statistical engine | 1–9 | 8–11 | [ ] |
| 5 Freeze for the study | 1 | 11 | [ ] |
| 6 Main study | 1 | 12–13 | [ ] |
| 8 Challenge Mode and demo | 1–2 | 14–16 | [ ] |

---

## Phase 0 — Setup

### Phase 0 · Step 1 — Set up and read

1. Do [Start here §3](40-implementation-guide.md#3-phase-0-for-everyone-set-up-your-laptop) completely.
2. Read the documents listed above.
3. Create the database once and look inside it:
   ```bash
   python python_app/storage/db.py
   ```
   ```bash
   sqlite3 data/blink.sqlite ".tables"
   ```
   You should see the tables `participants`, `sessions`, `observations`, `events`, `alerts`, `trials`, `predictions`, `kss`, `pvt`, `calibrations`.

> 💡 **New idea: a database, tables and SQL.** A database is a file that stores tables, like spreadsheets with strict columns. **SQL** is the language to talk to it: `INSERT` adds a row, `SELECT` reads rows. **SQLite** keeps the whole database in one file (`data/blink.sqlite`), which both Python and R can open.

> 💡 **New idea: WAL mode.** Normally only one program can use a SQLite file at a time. In **WAL** ("write-ahead log") mode, one program can write while others read. That lets Python save data while R and the Shiny dashboard read it live. `schema.sql` already turns it on.

- [ ] Setup done; database created and inspected

---

## Phase 1 — The first working app

The goal of Phase 1: sit in front of the laptop, act out each behaviour, see a warning, and get the brief's CSV at the end. The rules are still simple (from `params_v0`, made by R on simulated data), and the app says so on screen.

### Phase 1 · Step 1 — The database writer

**Branch:** `task/app-database-writer` · **Builds:** EVENT-LOG · **About:** 2 days

> 💡 **New idea: why a writer thread?** Saving to disk can take a few milliseconds, sometimes more. If the camera loop waited for every save, the video would stutter. So one **writer thread** owns the database connection: the rest of the app drops records in a **queue** and moves on, and the writer saves them in batches of many rows at once (much faster than one at a time).

> ⚠️ **First, schema v2?** The Database Design found 13 gaps in the current schema ([OQ-17](../00-open-questions.md)). If the team accepts schema v2, implement it **in this step, before any real session is recorded**: changing the database after data exists is much harder.

**Starter code:**

```python
# python_app/storage/db.py (add to the existing file)
import queue
import sqlite3
import threading


class Writer:
    """Owns the only write connection to the database, on its own thread."""

    def __init__(self, path: str):
        self._q: queue.Queue = queue.Queue()
        self._thread = threading.Thread(target=self._run, args=(path,), daemon=True)
        self._thread.start()

    def submit(self, table: str, row: dict) -> None:
        """Called from any thread. Never blocks the camera loop."""
        self._q.put((table, row))

    def close(self) -> None:
        self._q.put(None)              # None = "stop" signal
        self._thread.join()

    def _run(self, path: str) -> None:
        con = sqlite3.connect(path)    # created on this thread, used only here
        con.execute("PRAGMA journal_mode = WAL")
        while True:
            batch = [self._q.get()]
            while not self._q.empty() and len(batch) < 200:
                batch.append(self._q.get())
            stop = None in batch
            for table, row in (b for b in batch if b is not None):
                cols = ", ".join(row)
                marks = ", ".join("?" for _ in row)    # ? placeholders: never paste values into SQL
                con.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", tuple(row.values()))
            con.commit()
            if stop:
                con.close()
                return
```

> 💡 **New idea: `?` placeholders.** Never build SQL by pasting values into the text (`"... VALUES (" + value + ")"`). A strange value could break or attack the database (SQL injection). With `?`, SQLite inserts the values safely. Table names cannot use `?`, so the real code checks `table` against the list of allowed tables first.

**Task description:**

```text
Build the Writer class in python_app/storage/db.py for EVENT-LOG, following
Phase 1 Step 1 of docs/08-implementation/42-app-lead.md and IF-2 in
docs/04-design/22-interface-control-document.md: one writer thread owning the only write
connection, a queue, batched inserts with ? placeholders, table names checked against an
allow-list, a clean close() that flushes everything, and helper methods start_session(),
end_session() (sets ended_utc and valid_seconds) and add_observation(). Python None is stored as
NULL, never 0. Tests use a temporary database file and check rows, NULLs and the flush on close.
```

✅ **Done when** tests pass and a test writes 1,000 observation rows from another thread without errors.

🤝 **Hand-off:** tell the Statistics and Research leads; they can now test `load_blink()` on a real file written by Python.

- [ ] Step 1 merged

### Phase 1 · Step 2 — The params loader (fail closed)

**Branch:** `task/app-params-loader` · **Builds:** STAT-MODELS · **Needs:** `params_v0.json` from the Statistics lead · **About:** 1–2 days

> 💡 **New idea: JSON.** A text format for structured data, readable by every language: `{"threshold": 0.18, "states": ["Normal", "Drowsy"]}`. R writes the params file in JSON; Python reads it with the built-in `json` module.

> 💡 **New idea: JSON Schema.** A second JSON file that describes what a valid params file must look like: which fields exist, their types, allowed ranges. Our schema is [params.schema.json](../04-design/params.schema.json). Python checks every params file against it **before** using it, with the `jsonschema` package. A file that does not match is rejected.

> 💡 **New idea: fail closed.** When a safety check cannot pass, choose the safe side. A missing, too-large, broken or wrong-version params file means: load **nothing** from it, show `UNCALIBRATED`, and log why. Never guess a "default" number.

**What you will build:** `python_app/engine/params.py` with `load_params(path) -> Params | Uncalibrated`:
1. File missing → `Uncalibrated(reason="missing")`.
2. File over 1 MB → `Uncalibrated(reason="too large")` (check the size before reading it).
3. Not valid JSON, or fails the schema, or unknown `schema_version` → `Uncalibrated(reason=...)`.
4. Otherwise → a `Params` object.
5. A `v0` file (trained on simulated data, [OQ-19](../00-open-questions.md)) loads, but `Params.calibrated` is `False`, so the window still shows `UNCALIBRATED`.

Add `jsonschema` to `python_app/requirements.txt` in this pull request.

**Task description:**

```text
Build python_app/engine/params.py for STAT-MODELS per IF-1 in
docs/04-design/22-interface-control-document.md and Phase 1 Step 2 of
docs/08-implementation/42-app-lead.md: load_params(path) returns Params or Uncalibrated(reason);
size check before parsing (1 MB), JSON Schema validation with the jsonschema package against
docs/04-design/params.schema.json, unknown schema_version rejected, v0 files load with
calibrated=False. Add jsonschema to python_app/requirements.txt. Tests: missing, too big,
malformed JSON, schema violation, wrong version, valid v0, valid v1 (fixtures written by hand
under python_app/tests/fixtures/).
```

✅ **Done when** all seven tests pass.

- [ ] Step 2 merged

### Phase 1 · Step 3 — The first engine: probabilities from the params file

**Branch:** `task/app-first-engine` · **Builds:** CLASSIFY · **Needs:** Step 2 · **About:** 2 days

> 💡 **New idea: a multinomial logistic model and softmax.** R's model gives, for each of the six states, a **score**: an intercept plus a weighted sum of the measurements. **Softmax** turns six scores into six probabilities that are all positive and add up to 1:
>
> P(state k) = exp(score_k) / (exp(score_1) + … + exp(score_6))
>
> A bigger score means a bigger probability. R chooses the weights; Python only does this arithmetic.

**Starter code:**

```python
# python_app/engine/detectors.py
import numpy as np


def emission_probs(x: np.ndarray, center, scale, intercept, coefficients) -> np.ndarray:
    """Six state probabilities from one feature vector, with R's fitted numbers."""
    z = (x - np.asarray(center)) / np.asarray(scale)              # standardise like R did
    scores = np.asarray(intercept) + np.asarray(coefficients) @ z  # one score per state
    scores = scores - scores.max()                                # avoids overflow in exp
    e = np.exp(scores)
    return e / e.sum()
```

**How the feature vector is built:** the params file lists the feature names (`emission_model.features`). The engine looks each name up in the measurements (for v0, the `FrameFeatures` fields; in Phase 4, the window features). If any needed value is `None`, there is **no** vector, and the state is `Unknown`.

> 💡 **New idea: the primary state.** The screen shows one main state, by this fixed priority when several are likely: Drowsy > Using Phone > Distracted > Drinking > Eating > Normal ([Project Plan §3](../PROJECT_PLAN.md#3-how-each-behaviour-is-detected)). But **every** probability is saved, so two behaviours at once are not lost.

**Task description:**

```text
Build python_app/engine/detectors.py for CLASSIFY: emission_probs() as in Phase
1 Step 3 of docs/08-implementation/42-app-lead.md and section 5.2 of
docs/04-design/23-statistical-methods-specification.md; build_vector(names, values) returning
None if any value is missing; primary_state(probs, valid) using the fixed priority, returning
"Unknown" when not valid. Tests: probabilities sum to 1, a hand-computed 3-state example, missing
value gives None and Unknown, and the priority order.
```

✅ **Done when** tests pass.

- [ ] Step 3 merged

### Phase 1 · Step 4 — Events: one row per episode

**Branch:** `task/app-events` · **Builds:** EVENT-LOG, CLASSIFY · **Needs:** Step 3 · **About:** 2 days

> 💡 **New idea: an event (episode).** "Drowsy from 12:03:10 to 12:03:16" is **one** event lasting 6 seconds, even though it covers 60 saved rows. Counting rows would say "60 drowsy things", which is wrong (rule 3). So the engine opens an event when a state starts and closes it when it ends, and saves one row.

> 💡 **New idea: hysteresis.** If one cut-off both opened and closed an event, a probability wobbling around it would open and close dozens of tiny events. So there are **two** cut-offs: a higher one to **open** (`enter_prob`) and a lower one to **close** (`exit_prob`), plus minimum durations. A thermostat works the same way. All four numbers come from the params file (`events` section).

The full rules are in [Statistical Methods §8](../04-design/23-statistical-methods-specification.md#8-level-5--event-segmentation) and the state diagram in [Software Design §6.2](../04-design/19-software-design-description.md#62-event-for-one-state-hysteresis).

**Task description:**

```text
Build python_app/engine/events.py for EVENT-LOG and CLASSIFY: an
EventSegmenter per section 8 of docs/04-design/23-statistical-methods-specification.md and the
state diagram in section 6.2 of docs/04-design/19-software-design-description.md, with
enter_prob, exit_prob, min_event_ms and min_gap_ms read from params. One segmenter per risky
state; overlapping events allowed; invalid steps neither open nor close; stopping the session
closes open events with incomplete=1. Tests on hand-made probability sequences check that each
episode is counted once, durations are exact, and wobbling around one threshold does not create
extra events.
```

✅ **Done when** tests pass, including the "wobble" test.

- [ ] Step 4 merged

### Phase 1 · Step 5 — Warnings that escalate calmly

**Branch:** `task/app-alerts` · **Builds:** SCREEN-WARNING, SOUND-ALERT · **Needs:** Step 4 · **About:** 1–2 days

> 💡 **New idea: escalation and cooldown.** A warning that beeps constantly gets ignored or switched off. So a warning starts as **INFO**, becomes **WARNING** if the event lasts longer than `warning_after_ms`, and **CRITICAL** (with sound) after `critical_after_ms` for the most serious states. After it clears, the same state cannot alert again for `cooldown_ms`. All four are in the params file's `policy` section: they are **design choices**, written down and versioned, not estimates ([Methods Spec §9](../04-design/23-statistical-methods-specification.md#9-policy-parameters-design-choices-not-estimates)).

**Sound:** use PySide6's `QSoundEffect` with a short `.wav` file in `python_app/ui/sounds/`. It needs no extra library. This replaces `simpleaudio`, which no longer installs easily on Python 3.11 ([OQ-20](../00-open-questions.md)); remove it from `requirements.txt` in this pull request once the team agrees.

```python
from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QSoundEffect

beep = QSoundEffect()
beep.setSource(QUrl.fromLocalFile("python_app/ui/sounds/alert.wav"))
beep.play()        # returns at once; the sound plays in the background
```

**Task description:**

```text
Build python_app/engine/alerts.py for SCREEN-WARNING and SOUND-ALERT: an
AlertPolicy following the state diagram in section 6.3 of
docs/04-design/19-software-design-description.md, with every timing read from params.policy; a
SoundPlayer wrapping QSoundEffect that can be muted from the settings; and alert rows written
through the Writer (severity, on/off times, acknowledged, sound_played). Tests drive the policy
with a fake clock and check INFO -> WARNING -> CRITICAL, cooldown, acknowledgement, and that the
sound player is called only at CRITICAL when sound is on. Tests never play real sound.
```

✅ **Done when** tests pass.

- [ ] Step 5 merged

### Phase 1 · Step 6 — The live window

**Branch:** `task/app-live-window` · **Builds:** SCREEN-WARNING, DASHBOARD · **Needs:** Step 5 · **About:** 3 days

> ⚠️ **Design comes first** ([RULES.md §8](../../RULES.md#8-design)). Before writing window code, design the screen, starting from the wireframes in the [UI/UX Design Spec](../04-design/24-ui-ux-design-specification.md). Show the team **still images** (a drawing, a mock-up or a screenshot of a sketch) and get agreement. The Research lead may already have started `DESIGN.md`; reuse its colours and fonts so the two apps look like one product.

> 💡 **New idea: an event loop (Qt).** A window program waits for things to happen (a click, a timer, a new frame) and reacts. Qt's event loop does the waiting. Never do slow work (YOLO, database, R) inside a click or timer handler: it freezes the window. Slow work runs on threads; results come back with **signals**.

> 💡 **New idea: signals and slots.** Qt's way for threads to talk safely: a worker thread **emits** a signal ("new result ready, here it is"); the window has a **slot** (a function) connected to it that updates the screen.

**Phase 1 window (MVP):** the camera picture, a big state card (colour + state name + `UNCALIBRATED` badge when not calibrated), the warning banner with an acknowledge button, and a Start/Stop session button. Probability bars, sparklines and the Black Box come in Phase 4.

**Task description:**

```text
Build the first version of python_app/ui/live_window.py for SCREEN-WARNING and
DASHBOARD, following the approved stills and docs/04-design/24-ui-ux-design-specification.md:
camera image, state card with the primary state, an UNCALIBRATED badge whenever params are
Uncalibrated or not calibrated, the warning banner with an acknowledge button, and start/stop
session. The processing runs on a worker QThread and sends results to the window by signals.
All user-facing text lives in python_app/ui/strings.py. Tests use pytest-qt style checks on the
widgets with fake results; include light and dark screenshots in the pull request.
```

✅ **Done when** the window runs with your camera, the state card changes when you close your eyes for a few seconds, and screenshots are in the pull request.

- [ ] Step 6 merged

### Phase 1 · Step 7 — The brief's CSV export

**Branch:** `task/app-brief-export` · **Builds:** EVENT-LOG · **Needs:** Step 4 · **About:** 1 day

The brief asks for a table with 7 columns: `Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert`. The database view `brief_export` already produces it; your job is to write it to a CSV file, in the exact format of [ICD §7](../04-design/22-interface-control-document.md#7-if-4--brief-csv-export).

> ⚠️ Two open questions change this export: Normal rows ([OQ-03](../00-open-questions.md)) and the time format ([OQ-04](../00-open-questions.md)). Make sure the team has decided them before you start.

**Task description:**

```text
Build python_app/storage/export.py for EVENT-LOG: export_brief_csv(db_path,
out_path, session_id=None) writing the brief's 7 columns plus Timestamp_UTC, exactly as IF-4 in
docs/04-design/22-interface-control-document.md section 7, with the team's decisions on OQ-03
and OQ-04. Add a menu item in the live window to export the current session. Tests check the
header, column order, ON/OFF alerts, NULL EAR written as an empty cell (never 0), and ordering.
```

✅ **Done when** tests pass and you can open the exported CSV in a spreadsheet.

- [ ] Step 7 merged

### Phase 1 · Step 8 — Wire it all together

**Branch:** `task/app-main-wiring` · **Builds:** MONITORING, CLASSIFY, EVENT-LOG · **Needs:** Steps 1–7 and the Vision lead's `FrameFeatures` · **About:** 2 days

**What you will build:**
- `python_app/engine/pipeline.py`: the **one place** where the order of work lives: `FrameFeatures` → feature vector → probabilities → events → alerts → writer.
- `python_app/main.py`: starts Qt, loads the params, opens the camera, and runs the pipeline.

> 💡 **New idea: an end-to-end smoke test.** A test that pushes fake input through the **whole** chain (fake features in, rows in a temporary database out) to check the pieces fit. "Smoke test" comes from electronics: switch it on and check nothing catches fire.

**Task description:**

```text
Build python_app/engine/pipeline.py and python_app/main.py for MONITORING,
CLASSIFY and EVENT-LOG: the Pipeline runs FrameFeatures -> feature vector -> emission_probs ->
EventSegmenter -> AlertPolicy -> Writer, saving observations at params.policy.observation_hz and
recording params_version on the session and on every event. main.py wires the camera,
FeatureExtractor, pipeline and live window. Add an end-to-end smoke test that feeds a scripted
list of FrameFeatures (eyes closed for 3 seconds, then a missing face) through the pipeline into
a temporary database and checks: one Drowsy event, Unknown rows while the face is missing, NULL
measurements, and the brief export.
```

✅ **Done when** the smoke test passes and you can run `python -m python_app.main`, act out each behaviour, and export the CSV.

🤝 **Hand-off:** the Research lead can now plan Group T sessions with the real app.

- [ ] Step 8 merged — **Phase 1 complete: all six behaviours tried live, brief CSV produced**

---

## Phase 3 — Study tools for training sessions

### Phase 3 · Step 1 — The Study Runner

**Branch:** `task/app-study-runner` · **Builds:** EXPERIMENT, CONDITIONS · **About:** 3 days

> 💡 **New idea: a Latin square.** If every volunteer acted the behaviours in the same order, "drinking" would always come after "eating", and tiredness or practice could be mistaken for a behaviour effect. A **Latin square** is a table of orders where each behaviour appears in each position equally often. The Statistics lead generates the order table in R; your app reads it and follows it.

**What you will build:** `python_app/study/runner.py`, an operator screen that:
1. Takes the participant code (`P07`) and loads that participant's order of trials from the order file made in R.
2. Shows each prompt big on screen ("Now: drink from the bottle"), with a countdown.
3. Saves a `trials` row with the instructed behaviour, exact start and end `t_ms`, and the position in the order.
4. Records the lighting and camera angle of each block on the session.

The procedure is in the [Study Protocol](../05-research/27-study-protocol.md).

**Task description:**

```text
Build python_app/study/runner.py for EXPERIMENT and CONDITIONS: a StudyRunner
screen that reads the participant's trial order from the CSV written by R (path from the
config), shows each prompt with a countdown, and writes trials rows (instructed, start_t_ms,
end_t_ms, order_index) through the Writer, following docs/05-research/27-study-protocol.md. Trial
durations come from the order file, not constants. Tests drive the runner with a fake clock and
a small order file and check the rows written.
```

✅ **Done when** a test session with a 6-trial order file writes 6 correct `trials` rows.

- [ ] Step 1 merged

### Phase 3 · Step 2 — The sleepiness prompt (KSS)

**Branch:** `task/app-kss-prompt` · **Builds:** FATIGUE-STUDY · **About:** 1 day

> 💡 **New idea: the Karolinska Sleepiness Scale (KSS).** A 9-point scale from 1 ("extremely alert") to 9 ("very sleepy, fighting sleep"), widely used in fatigue research. During the boring drive, the operator asks the participant every 5 minutes and types in the answer ([OQ-07](../00-open-questions.md): asked out loud, so the participant keeps watching the video).

**What you will build:** `python_app/study/fatigue.py`: a timer that reminds the operator, a 1–9 entry, and a `kss` row (session, minute, score).

✅ **Done when** a test with a fake clock writes KSS rows at the right minutes and refuses scores outside 1–9.

- [ ] Step 2 merged

### Phase 3 · Step 3 — The annotation form

**Branch:** `task/app-annotation-form` · **Builds:** EXPERIMENT, ACCURACY · **About:** 1–2 days

The two annotators (Research lead guide, Phase 3 Step 3) label what really happened in each trial. Only Python writes the `trials` table ([ICD §3](../04-design/22-interface-control-document.md#3-if-2--database-ownership-contract)), so the form is yours: `python_app/study/annotation.py`.

- The annotator chooses who they are (A or B) and a session; the form lists its trials with the instruction and times.
- For each trial they pick a label (the six behaviours, or `Unknown`) per the [Annotation Guidelines](../05-research/31-annotation-guidelines.md).
- ⚠️ The form **never shows Blink's predictions** (labels must be blind), and annotator A never sees B's labels.
- An adjudication view shows only the disagreements and writes `true_label`.

✅ **Done when** tests check that A and B labels go to the right columns, predictions are never displayed, and adjudication writes `true_label`.

- [ ] Step 3 merged

---

## Phase 4 — The statistical engine

Now R's real models arrive (`params_v1.json`, trained on Group T). This phase upgrades the engine from "one probability per frame" to the full layered pipeline: **evidence → probabilities → smoothing over time → calibrated confidence → events**.

### Phase 4 · Step 1 — The full params loader

**Branch:** `task/app-params-v1` · **Builds:** STAT-MODELS · **About:** 1 day

Extend `load_params` so `Params` exposes every section of the schema (population, emission model, HMM, calibration map, events, policy) as typed objects, plus **personal parameters**: at session start, if the participant has an `accepted` row in `calibrations`, its `ear` and `forward_pose` replace the population ones ([ICD §2.3](../04-design/22-interface-control-document.md#23-personal-parameters)). Log which one was used.

✅ **Done when** tests cover a valid v1 file, personal override, and fallback to population when the calibration is `insufficient`.

- [ ] Step 1 merged

### Phase 4 · Step 2 — Window evidence

**Branch:** `task/app-window-evidence` · **Builds:** DROWSINESS, DISTRACTION, STAT-MODELS · **About:** 4 days · **Do it with:** the Vision lead (pair on it)

The v1 model does not look at single frames: every 100 ms it looks at the **last second** of measurements and computes evidence features ([Methods Spec §5.1](../04-design/23-statistical-methods-specification.md#51-window-features)). Each feature uses R's numbers:

> 💡 **New idea: PERCLOS.** The share of the last minute during which the eyes were at least 80% closed. A classic, well-studied sign of drowsiness. "Closed" is defined from the person's own open and closed eye levels (from R).

> 💡 **New idea: CUSUM (a running-total alarm).** Add up, frame by frame, how much more closed the eyes are than usual, minus a small allowance `k`; never let the total drop below 0. A slow drift towards sleepiness makes the total grow until it passes a limit `h`. R chooses `k` and `h` so false alarms are rare (about one per hour).
>
> C_t = max(0, C_(t−1) + z_t − k)

> 💡 **New idea: Mahalanobis distance.** "How unusual is this head position **for you**?" It measures the distance from your normal forward-looking position, taking into account that you naturally move your head more side to side than up and down. R gives the mean and the spread (covariance); Python computes the distance:
>
> D² = (x − μ)ᵀ Σ⁻¹ (x − μ)

**Starter code** (the two formulas; R supplies `k`, `mean`, `cov`):

```python
import numpy as np


def cusum_step(c_prev: float, z: float, k: float) -> float:
    return max(0.0, c_prev + z - k)


def mahalanobis_sq(x, mean, cov) -> float:
    d = np.asarray(x) - np.asarray(mean)
    return float(d @ np.linalg.solve(np.asarray(cov), d))   # solve() is safer than inverting
```

**Task description:**

```text
Build python_app/vision/features.py FeatureWindow for DROWSINESS, DISTRACTION
and STAT-MODELS: every hmm.step_ms, compute the window features named in section 5.1 of
docs/04-design/23-statistical-methods-specification.md over the last emission_model.window_ms
(PERCLOS per 3.2, blinks per 3.3, yawn per 3.4, CUSUM per 3.5, Mahalanobis D^2 and look-away run
per 4.1-4.2, hand and object features per 5.1), using only numbers from Params. Return None when
less than half the window is valid. Each feature has a test on a synthetic sequence with a
hand-computed answer, including missing frames.
```

✅ **Done when** every feature has a passing hand-computed test.

- [ ] Step 2 merged

### Phase 4 · Step 3 — Smoothing over time: the HMM forward filter

**Branch:** `task/app-hmm-filter` · **Builds:** CLASSIFY, STAT-MODELS · **About:** 2 days

> 💡 **New idea: a hidden Markov model (HMM) and the forward filter.** Behaviours last seconds, not single frames. If one frame looks "phone" in the middle of a minute of "normal", it is probably noise. An HMM knows how likely each state is to follow another (the **transition matrix** `A`, estimated by R: "Normal usually stays Normal"). The **forward filter** combines yesterday's belief with today's evidence, at every step:
> 1. **Predict:** where could the driver be now, given where they probably were? (`belief @ A`)
> 2. **Update:** multiply by how well each state explains the new evidence, then rescale to sum to 1.
>
> The result is a smooth, stable probability for each state.

**Starter code** ([Methods Spec §6](../04-design/23-statistical-methods-specification.md#6-level-3--hmm-forward-filter)):

```python
# python_app/engine/hmm_filter.py
import numpy as np


class HmmFilter:
    def __init__(self, initial, transition, class_priors):
        self.alpha = np.asarray(initial, dtype=float)    # current belief, sums to 1
        self.A = np.asarray(transition, dtype=float)     # A[i, j] = P(next = j | now = i)
        self.priors = np.asarray(class_priors, dtype=float)

    def step(self, probs: np.ndarray | None) -> np.ndarray:
        predicted = self.alpha @ self.A                  # 1. predict
        if probs is None:                                # invalid window: predict only
            self.alpha = predicted
            return self.alpha
        likelihood = np.asarray(probs) / self.priors     # posterior -> scaled likelihood
        updated = predicted * likelihood                 # 2. update
        self.alpha = updated / updated.sum()
        return self.alpha
```

> ⚠️ **The agreement test (required by RULES §2).** The same filter exists in R. A test runs **both** on the same input (written by R to a fixture file) and requires the answers to agree within 0.000001. Coordinate with the Statistics lead: they produce the fixture (`python_app/tests/fixtures/hmm_reference.json`) from simulated data.

**Task description:**

```text
Build python_app/engine/hmm_filter.py for CLASSIFY and STAT-MODELS: HmmFilter
per section 6 of docs/04-design/23-statistical-methods-specification.md and the starter code in
Phase 4 Step 3 of docs/08-implementation/42-app-lead.md. Tests: a hand-computed 2-state example,
predict-only steps for None, belief always sums to 1, and TEST-PYTHON-R-MATCH-1: agreement within
1e-6 with python_app/tests/fixtures/hmm_reference.json produced by blinkstats.
```

✅ **Done when** the agreement test passes.

- [ ] Step 3 merged

### Phase 4 · Step 4 — Trustworthy confidence: the calibration map

**Branch:** `task/app-calibration-map` · **Builds:** CONFIDENCE · **About:** 1 day

> 💡 **New idea: probability calibration.** A model can say "90% sure" and be right only 70% of the time. R measures this on training data and fits a correction curve per state (**Platt scaling**: a stretched S-curve; or **isotonic regression**: a staircase). Python applies the curve, then rescales the six numbers to sum to 1. After this, "80%" really means right about 80% of the time.

Platt: `g(p) = 1 / (1 + exp(-(a × logit(p) + b)))`, where `logit(p) = log(p / (1 − p))`. Isotonic: look up `p` between the stored knots and interpolate linearly (`numpy.interp`).

✅ **Done when** TEST-CONFIDENCE-1 passes: Python's calibrated values equal R's on a grid of inputs (fixture from the Statistics lead).

- [ ] Step 4 merged

### Phase 4 · Step 5 — The personal set-up wizard

**Branch:** `task/app-calibration-wizard` · **Builds:** CALIBRATION · **About:** 3 days

A 30-second guided set-up ([Project Plan §3](../PROJECT_PLAN.md#3-how-each-behaviour-is-detected)): look forward, blink normally, close your eyes for 3 seconds, look at the left mirror, the right mirror, and down at a "phone". Then the app calls R to fit this person's parameters.

> 💡 **New idea: calling another program.** Python can start an R script and wait for its answer with `subprocess.run([...], capture_output=True, timeout=30)`. The contract is fixed in [ICD §4](../04-design/22-interface-control-document.md#4-if-3--calibration-call): the command, the one-line JSON answer, the exit codes (0 accepted, 2 insufficient, 1 error) and the 30-second timeout. Run it on a worker thread so the window does not freeze.

The state diagram is in [Software Design §6.4](../04-design/19-software-design-description.md#64-calibration-wizard).

**Task description:**

```text
Build python_app/study/calibration.py for CALIBRATION: a CalibrationWizard
following section 6.4 of docs/04-design/19-software-design-description.md (each step tagged in
the saved observations), then run_r_calibration() calling the IF-3 command in section 4 of
docs/04-design/22-interface-control-document.md on a worker thread with a 30 s timeout, handling
exit codes 0, 2 and 1 and showing the result. Step durations come from params.policy. Tests use
a fake subprocess for each exit code and the timeout.
```

✅ **Done when** tests pass, and with the Statistics lead's real `calibrate.R` you can do the set-up yourself and see "accepted".

- [ ] Step 5 merged

### Phase 4 · Step 6 — The reaction test (PVT-B)

**Branch:** `task/app-pvt` · **Builds:** FATIGUE-STUDY · **About:** 2 days

> 💡 **New idea: the Psychomotor Vigilance Task (PVT).** A dot appears at random moments; you press a key as fast as you can. Tired people react more slowly and sometimes miss. The **brief PVT** lasts 3 minutes (Basner et al., 2011). We save **only the raw reaction times**; R computes lapses and averages ([OQ-01](../00-open-questions.md)).

Timing matters: use Qt's high-resolution timer (`QElapsedTimer`), measure from the moment the dot is drawn, record a false start if a key is pressed before the dot, and save `pvt` rows (phase `pre`/`post`, trial, reaction_ms, false_start). The random waits between dots come from params `policy` (or the protocol file), not constants in the code.

✅ **Done when** tests with a fake clock check reaction times, false starts and the number of rows.

- [ ] Step 6 merged

### Phase 4 · Step 7 — Probability bars and live charts

**Branch:** `task/app-live-charts` · **Builds:** DASHBOARD, CONFIDENCE · **About:** 2 days

Add to the live window (after updating the stills and getting the team's agreement): six probability bars (calibrated, from Step 4), and two small live charts (sparklines) of eye openness and head yaw for the last 30 seconds.

✅ **Done when** screenshots in light and dark are in the pull request, and the bars move smoothly (no flicker) thanks to the HMM.

- [ ] Step 7 merged

### Phase 4 · Step 8 — The Black Box view

**Branch:** `task/app-black-box` · **Builds:** BLACK-BOX · **About:** 3 days

Click any event in the event list to open a replay of the evidence: the 10 seconds before and after, as charts of the measurements and probabilities **from the database** (no video), with the thresholds drawn as lines, and the reason codes and `trigger_json` written in words ([ICD §6](../04-design/22-interface-control-document.md#6-reason-codes-eventsreason_codes)).

✅ **Done when** a test opens the view for a stored event from the smoke-test database, and screenshots are in the pull request.

- [ ] Step 8 merged

### Phase 4 · Step 9 — The "no hard-coded numbers" check

**Branch:** `task/app-no-numbers-check` · **Builds:** STAT-MODELS · **About:** 1 day

> 💡 **New idea: an automatic rule check.** A small script that reads our Python files and fails if it finds a number that looks like a threshold (for example `0.21` in a comparison) outside the params loader. Then nobody has to remember the boundary rule: the check reminds them on every pull request.

**What you will build:** `tools/check_no_numbers.py`, using Python's built-in `ast` module (which reads Python code as a tree), that flags numeric constants used in comparisons or arithmetic inside `python_app/engine/`, `python_app/vision/` and `python_app/study/`, except 0, 1, -1, array indices and an explicit allow-list with a reason for each entry. Add it to `make check` and to CI.

✅ **Done when** the check passes on the code, fails on a test file containing `if ear < 0.2:`, and runs in CI.

- [ ] Step 9 merged — **Phase 4 complete: live probability bars, no hand-picked numbers left in Python**

---

## Phase 5 — Freeze for the study

### Phase 5 · Step 1 — Freeze the app and the params

Before the first Group E session:
1. The Statistics lead releases the final `params_v1.json`; you confirm the app loads it and shows "calibrated".
2. Tag the code: `git tag v0.9-study && git push origin v0.9-study`. The study runs on exactly this version.
3. From now on, only bug fixes the team agrees, each with a new tag and a note in the study log.

> 💡 **New idea: a tag.** A permanent name for one commit, like a bookmark. "The study ran on `v0.9-study`" lets anyone rebuild exactly that version later.

- [ ] App and params frozen; tag pushed

---

## Phase 6 — Main study

### Phase 6 · Step 1 — Support the sessions

Be on call for the Group E sessions. If something breaks: write down the session code and time, follow "no fix before a failing reproduction", and get team agreement before changing anything during the study.

- [ ] Sessions supported

---

## Phase 8 — Challenge Mode and demo

### Phase 8 · Step 1 — Challenge Mode

**Branch:** `task/app-challenge-mode` · **Builds:** CHALLENGE · **About:** 2 days

The professor acts out any behaviour; Blink guesses; the operator enters what the professor really did ([Project Plan §8](../PROJECT_PLAN.md#8-professor-challenge-mode-the-demo-highlight)). Your part: a Challenge tab that records each try (instructed, predicted, time) in the database. The **statistics** (exact confidence interval, Bayesian accuracy curve) are computed in R and shown in the Shiny Challenge tab (Statistics and Research leads), because Python does not compute statistics.

✅ **Done when** tries are saved and the Shiny Challenge tab updates within a second after each try.

- [ ] Step 1 merged

### Phase 8 · Step 2 — The fallback replay mode

**Branch:** `task/app-replay-mode` · **Builds:** CHALLENGE, BLACK-BOX · **About:** 2 days

If the camera fails during the demo, the show must go on. Add a mode that replays a **recorded session's measurements** from the database through the live window, as if live. Use a demo session recorded by a team member who agreed to it (numbers only, no video).

✅ **Done when** the full demo can run with the camera unplugged.

- [ ] Step 2 merged

Sources: [Python sqlite3](https://docs.python.org/3.11/library/sqlite3.html), [SQLite WAL mode](https://www.sqlite.org/wal.html), [jsonschema for Python](https://python-jsonschema.readthedocs.io/), [Qt for Python (PySide6)](https://doc.qt.io/qtforpython-6/), [QSoundEffect](https://doc.qt.io/qtforpython-6/PySide6/QtMultimedia/QSoundEffect.html), [Python subprocess](https://docs.python.org/3.11/library/subprocess.html), [Python ast](https://docs.python.org/3.11/library/ast.html), [Rabiner 1989, a tutorial on hidden Markov models](https://doi.org/10.1109/5.18626), [Basner, Mollicone & Dinges 2011, PVT-B](https://doi.org/10.1016/j.actaastro.2011.07.015), [Åkerstedt & Gillberg 1990, KSS](https://doi.org/10.3109/00207459008994241).
