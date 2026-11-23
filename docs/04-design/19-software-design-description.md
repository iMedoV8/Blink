# Software Design Description (SDD)

| | |
|---|---|
| Document ID | BLK-DOC-19 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Vision lead, Statistics lead |
| Related | [Architecture](18-software-architecture-document.md), [ICD](22-interface-control-document.md), [Methods Spec](23-statistical-methods-specification.md), [Database Design](20-database-design.md), [UI/UX Spec](24-ui-ux-design-specification.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft, organised by IEEE 1016-2009 design viewpoints |

---

## 1. Introduction

This SDD describes the internal design of Blink Live (Python) and `blinkstats` (R) at module and class level. It follows the design viewpoints of IEEE 1016-2009. Viewpoints covered fully elsewhere are linked rather than repeated.

| Viewpoint | Where |
|---|---|
| Context | [Architecture §3](18-software-architecture-document.md#3-context-and-scope) |
| Composition | §2 |
| Logical (classes) | §3 |
| Dependency | §4 |
| Information | [Database Design](20-database-design.md) |
| Interface | [ICD](22-interface-control-document.md) |
| Interaction | §5 and [Architecture §6](18-software-architecture-document.md#6-runtime-view) |
| State dynamics | §6 |
| Algorithm | [Methods Spec](23-statistical-methods-specification.md) |
| Resource | §7 |

Design principles (AGENTS.md):
- deep modules with small interfaces
- dependencies passed in, not created
- results returned rather than side effects
- no abstraction until two real uses exist

## 2. Composition viewpoint

### 2.1 Python package layout

```
python_app/
  main.py                 entry point: config, params, Qt application
  config.py               local settings (camera index, resolution, paths)
  capture.py              Camera: frames + monotonic t_ms, FPS, loss detection
  vision/
    face.py               FaceTracker → FaceObs (landmarks, EAR, MAR, pose, gaze)
    hands.py              HandTracker → HandObs
    objects.py            ObjectDetector (YOLO worker) → ObjObs
    features.py           FeatureWindow: Level 0–1 evidence; MicroEventDetector (blinks, yawns, nods)
  engine/
    params.py             load_params(), Params, Uncalibrated, JSON Schema validation
    detectors.py          emission_probs(), calibrate_probs()
    hmm_filter.py         HmmFilter
    events.py             EventSegmenter
    alerts.py             AlertPolicy, SoundPlayer
    pipeline.py           Pipeline: wires the above per step; the one place the order lives
  storage/
    schema.sql, migrations/
    db.py                 connect(), init_db(), Writer (thread, queue, batching)
    export.py             export_brief_csv()
    recovery.py           close_crashed_sessions()
  study/
    calibration.py        CalibrationWizard + run_r_calibration()
    runner.py             StudyRunner (Latin square, trials)
    fatigue.py            FatigueBlock (video, KSS prompts)
    pvt.py                PvtTask
    annotation.py         AnnotationForm
    challenge.py          ChallengeMode
  ui/
    live_window.py        MainWindow: video, state card, posterior bars, sparklines, events
    blackbox.py           BlackBoxView
    widgets.py            shared widgets
    strings.py            all user-facing text (OQ-11)
  tests/
```

### 2.2 R package layout

```
r/blinkstats/
  DESCRIPTION, NAMESPACE
  R/ ingest.R simulate.R calibrate.R train.R export_params.R replay.R
     analytics.R evaluate.R fatigue.R power.R challenge.R utils.R
  inst/scripts/calibrate.R      the IF-3 entry point
  inst/config/policy.yml        policy parameters (Methods Spec §9)
  inst/schema/params.schema.json  copy of docs/04-design/params.schema.json (checked identical in CI)
  tests/testthat/
r/shiny/app.R + modules/ (live, sessions, blackbox, models, fatigue, simulator, challenge)
r/quarto/ paper.qmd, trip_report.qmd, _quarto.yml
```

## 3. Logical viewpoint (key classes)

```mermaid
classDiagram
    class Camera {
      +open(index, width, height)
      +read() Frame
      +fps() float
      +close()
    }
    class Frame {
      +image: ndarray
      +t_ms: int
    }
    class FaceTracker {
      +process(frame) FaceObs | None
    }
    class FaceObs {
      +ear_l: float|None
      +ear_r: float|None
      +mar: float|None
      +yaw: float
      +pitch: float
      +roll: float
      +gaze_x: float|None
      +gaze_y: float|None
      +visibility: float
    }
    class HandTracker {
      +process(frame) HandObs | None
    }
    class ObjectDetector {
      +submit(frame)
      +latest() ObjObs | None
    }
    class FeatureWindow {
      +push(t_ms, face, hands, objs)
      +vector(params) ndarray | None
      +snapshot() dict
    }
    class MicroEventDetector {
      +update(t_ms, face) list~MicroEvent~
    }
    class Params {
      +version: str
      +population
      +emission_model
      +hmm
      +calibration_map
      +events
      +policy
      +with_personal(cal) Params
    }
    class Uncalibrated
    class HmmFilter {
      -alpha: ndarray
      +step(probs|None) ndarray
      +reset()
    }
    class EventSegmenter {
      +update(t_ms, posterior, valid) list~EventEdge~
      +close_all(t_ms) list~EventEdge~
    }
    class AlertPolicy {
      +update(t_ms, open_events) AlertState
      +acknowledge(t_ms)
    }
    class Pipeline {
      +on_frame(frame)
      +on_step(t_ms)
    }
    class Writer {
      +submit(record)
      +flush()
      +close()
    }
    Camera --> Frame
    FaceTracker --> FaceObs
    Pipeline --> FaceTracker
    Pipeline --> HandTracker
    Pipeline --> ObjectDetector
    Pipeline --> FeatureWindow
    Pipeline --> MicroEventDetector
    Pipeline --> HmmFilter
    Pipeline --> EventSegmenter
    Pipeline --> AlertPolicy
    Pipeline --> Writer
    Pipeline --> Params
    Params <|-- Uncalibrated
```

**Responsibilities and invariants:**

| Class | Responsibility | Invariants |
|---|---|---|
| `Camera` | Frames with monotonic timestamps; detects loss | `t_ms` strictly increasing within a session |
| `FaceTracker` | Landmarks → Level 0 face measurements | Returns `None` when no face; fields `None` below `visibility_floor` |
| `ObjectDetector` | YOLO on its own thread; keeps the latest result with its timestamp | Results older than 2 object periods are treated as absent |
| `FeatureWindow` | Rolling buffers; Level 1 features per Methods Spec §3–5 | Uses only valid frames; returns `None` when < 50% valid |
| `Params` | Immutable, validated parameters; personal merge | Built only by `load_params()`; never mutated |
| `HmmFilter` | Forward recursion (Methods §6) | `alpha` sums to 1; predict-only step on `None` |
| `EventSegmenter` | Hysteresis events per state (Methods §8) | One open event per state at most; `exit_prob < enter_prob` |
| `AlertPolicy` | Escalation and cooldown (Methods §9) | One alert per event; no alert during cooldown for that state |
| `Pipeline` | Orders the steps; owns no algorithm | Order: features → emission → filter → calibration → events → alerts → records |
| `Writer` | The only write connection; batching | All writes off the UI thread; flush on stop |

## 4. Dependency viewpoint

```mermaid
flowchart BT
  capture --> vision
  vision --> engine
  engine --> storage
  study --> engine
  study --> storage
  ui --> engine
  ui --> study
  ui --> storage
  engine -. params only .-> P[(params file)]
  study -. Rscript .-> R[(blinkstats)]
```

Rules:
- `engine` depends on nothing in `ui` or `study`, so it is testable without Qt.
- `vision` does not import `engine`.
- `storage` has no business logic.
- Only `study.calibration` runs an external process.

## 5. Interaction viewpoint

Main sequences are in [Architecture §6](18-software-architecture-document.md#6-runtime-view). Additional sequence: **session stop**.

```mermaid
sequenceDiagram
    participant O as Operator
    participant UI as MainWindow
    participant PL as Pipeline
    participant EV as EventSegmenter
    participant W as Writer
    O->>UI: Stop session
    UI->>PL: stop()
    PL->>EV: close_all(t_now)
    EV-->>PL: edges (incomplete = 1)
    PL->>W: event closes, final observation
    PL->>W: session end (ended_utc, valid_seconds)
    W->>W: flush, commit
    W-->>UI: done
    UI-->>O: "Session S0007 saved"
```

## 6. State dynamics viewpoint

### 6.1 Session lifecycle

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Starting: Start session
    Starting --> Running: camera open, params loaded
    Starting --> Running_Uncalibrated: params invalid
    Starting --> Idle: camera unavailable, retry declined
    Running --> CameraLost: no frames
    Running_Uncalibrated --> CameraLost: no frames
    CameraLost --> Running: frames resume
    CameraLost --> Stopping: operator stops
    Running --> Calibrating: Calibrate
    Calibrating --> Running: accepted or fallback
    Running --> Stopping: Stop
    Running_Uncalibrated --> Stopping: Stop
    Stopping --> Idle: flushed
```

### 6.2 Event for one state (hysteresis)

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Candidate: p ≥ enter_prob
    Candidate --> Closed: p < enter_prob before min_event_ms
    Candidate --> Open: p ≥ enter_prob for min_event_ms (start backdated)
    Open --> Closing: p < exit_prob
    Closing --> Open: p ≥ exit_prob
    Closing --> Closed: p < exit_prob for min_gap_ms (event closed)
    Open --> Closed: session stop (incomplete)
```

### 6.3 Alert escalation for one event

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Info: event opens and state not in cooldown
    Info --> Warning: event lasts warning_after_ms
    Warning --> Critical: state in critical_states and lasts critical_after_ms
    Info --> Off: event closes
    Warning --> Off: event closes
    Critical --> Off: event closes
    Off --> Cooldown: after clearing
    Cooldown --> Off: cooldown_ms elapsed
```

Acknowledgement silences sound but keeps the visual alert until the event closes.

### 6.4 Calibration wizard

```mermaid
stateDiagram-v2
    [*] --> Forward
    Forward --> Blink: 8 s valid
    Blink --> Closed: 8 s valid
    Closed --> Left: 3 s
    Left --> Right: 3 s
    Right --> Down: 3 s
    Down --> Fitting: done
    Forward --> Forward: face lost (repeat)
    Fitting --> Accepted: exit 0
    Fitting --> Insufficient: exit 2
    Fitting --> Failed: exit 1 or timeout
    Insufficient --> Forward: repeat
    Insufficient --> [*]: use population
    Failed --> [*]: use population
    Accepted --> [*]
```

## 7. Resource viewpoint

### 7.1 Threads

| Thread | Work | Communicates by |
|---|---|---|
| Main (Qt) | UI rendering, user input, PVT timing | Qt signals in; method calls out |
| Capture/vision worker | Camera read, face and hand landmarks, features, engine steps | Qt signals to main; queue to writer |
| YOLO worker | Object detection on every 3rd frame | Latest-value slot read by features |
| Writer | SQLite writes, batched every 0.5 s | Thread-safe queue |
| R subprocess | Calibration only | Process exit code + stdout |

The PVT runs on the main thread with a high-resolution timer and pauses non-essential rendering during the task, so key-press timing stays accurate. It is not run during monitoring-heavy blocks.

### 7.2 CPU and memory budget

Per-step budget: [Feasibility §3.2](../01-initiation/03-feasibility-study.md#32-compute-budget-to-verify-by-spike-s1s2).
- Rolling buffers keep at most 60 s of frame-level data (PERCLOS window).
- The writer queue is bounded (10,000 records). If it is full, observations are dropped and the drop is logged; events and alerts are never dropped.

### 7.3 Storage

About 7 MB per hour of observations ([Database Design §6](20-database-design.md#6-integrity-performance-and-retention)).

## 8. R design notes

- Functions are pure where possible: data frames in, data frames or lists out. Only `ingest.R`, `export_params.R` and `inst/scripts/calibrate.R` touch files.
- Every exported function validates its inputs (`stopifnot` / `rlang::abort`) and has roxygen docs.
- `replay.R` implements Levels 1–5 exactly as Python does. It is the reference implementation for the agreement tests.
- Randomness always takes a `seed` argument (simulation, bootstrap).
- The Shiny modules call package functions only; no statistics inside UI code.
