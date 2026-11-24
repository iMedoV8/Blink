# Software Architecture Document (arc42 + C4)

| | |
|---|---|
| Document ID | BLK-DOC-18 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Whole team |
| Related | [SRS](../03-requirements/13-software-requirements-specification.md), [SDD](19-software-design-description.md), [ICD](22-interface-control-document.md), [Database Design](20-database-design.md), [ADRs](../adr/README.md), [NFR](../03-requirements/16-non-functional-requirements.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; the 12 arc42 sections with C4 diagrams in Mermaid |

---

## 1. Introduction and goals

### 1.1 Requirements overview

Blink monitors a seated person through a laptop webcam and classifies their state as Normal, Drowsy, Distracted, Using Phone, Eating or Drinking. It warns, logs events, and analyses the logs statistically in R. Full requirements: [SRS](../03-requirements/13-software-requirements-specification.md) (99 sub-requirements under the IDs in `requirements.md`).

### 1.2 Quality goals

| Priority | Quality goal | Scenario |
|---|---|---|
| 1 | **Statistical correctness:** every decision comes from a model estimated in R; results at the right unit, with uncertainty | QS-30–QS-33 |
| 2 | **Privacy:** no faces or identities leave the laptop or enter Git | QS-20–QS-24 |
| 3 | **Responsiveness:** ≥ 15 FPS; warning within 500 ms | QS-01, QS-02 |
| 4 | **Reliability:** sessions survive camera loss, crashes and R being absent | QS-10–QS-14 |
| 5 | **Reproducibility:** every result rebuilt by code from versioned data and params | QS-04, CM Plan |

### 1.3 Stakeholders

See the [Stakeholder Register](../01-initiation/04-stakeholder-register.md). For the architecture specifically:
- the **instructor** expects R to do the statistics and wants to trace every alert
- the **vision and app leads** need a stable contract with R
- the **statistics lead** needs clean, unit-correct data

## 2. Architecture constraints

| Constraint | Background |
|---|---|
| Python for real time, R for every statistic (D-001, D-002) | Course rule plus computer-vision libraries |
| One laptop, offline, webcam only (brief, SAFETY) | Software-only prototype |
| SQLite storage (D-005) | One file both languages read |
| Python 3.11/3.12 | MediaPipe support |
| No raw video by default (RULES §3) | Participant privacy |
| Free, open-source tools; zero budget | Charter |

## 3. Context and scope

### 3.1 Business context (C4 level 1: System Context)

```mermaid
flowchart TB
  P["Participant / driver<br/>[Person]<br/>Sits in front of the laptop"]
  O["Operator<br/>[Person]<br/>Runs sessions and trials"]
  A["Annotator<br/>[Person]<br/>Labels trials"]
  S["Statistician<br/>[Person]<br/>Trains models, analyses data"]
  PR["Professor<br/>[Person]<br/>Evaluates, uses Challenge Mode"]
  B[["Blink<br/>[Software System]<br/>Monitors driver state, warns, logs,<br/>and analyses the logs statistically"]]
  CAM["Webcam<br/>[Device]"]
  SPK["Speakers / display<br/>[Device]"]

  P -- "is watched by" --> B
  CAM -- "frames" --> B
  B -- "warnings" --> SPK
  O -- "starts sessions, prompts trials, records KSS" --> B
  A -- "enters ground-truth labels" --> B
  S -- "runs training and analysis" --> B
  PR -- "views dashboard, challenges the system" --> B
  B -- "paper, trip reports, brief CSV" --> PR
```

### 3.2 Technical context

| Partner | Channel | Data |
|---|---|---|
| Webcam | OpenCV `VideoCapture` (USB/built-in) | Frames, typically 640×480 to 1280×720 at 30 FPS |
| Display, speakers | PySide6 window, system audio | Warnings |
| Keyboard | PySide6 key events | PVT responses (ms timing) |
| File system | Local files | `data/blink.sqlite`, `models/params_vN.json`, exports, reports |

There are no network partners (QS-22).

## 4. Solution strategy

| Goal | Approach |
|---|---|
| R decides, Python measures | Every number Python uses arrives in one validated JSON params file written by R (IF-1). Python applies parameters; it never estimates. |
| Real time | A threaded Python pipeline: capture and landmarks on a worker thread, YOLO on its own thread at 5 Hz, batched database writes on a writer thread, UI on the main thread. |
| Robust classification | A layered model (ADR-011): personalised evidence features → multinomial logistic emission → HMM forward filter → probability calibration → hysteresis events. |
| Loose coupling between languages | No per-frame Python–R calls. The database and params file are the interfaces; one short `Rscript` call for calibration. |
| Live statistics | The Shiny dashboard reads SQLite (WAL) every second. |
| Honest evaluation | An offline replay in R reproduces the live pipeline exactly, to compare personal against fixed thresholds on the same trials. |
| Reproducibility | Versioned params, schema and exports; Quarto renders everything from the database. |

## 5. Building block view

### 5.1 Level 2: Containers (C4)

```mermaid
flowchart LR
  subgraph Laptop["Study / demo laptop"]
    LIVE["Blink Live<br/>[Container: Python 3.11, PySide6]<br/>Capture, features, inference,<br/>events, alerts, study tools"]
    DB[("Database<br/>[Container: SQLite, WAL]<br/>data/blink.sqlite")]
    PJ[["Params file<br/>[Container: JSON]<br/>models/params_vN.json"]]
    RPKG["blinkstats<br/>[Container: R package]<br/>Calibration, training, export,<br/>analysis, simulator"]
    LAB["Blink Lab<br/>[Container: R Shiny]<br/>Live and analytical dashboard"]
    QTO["Reports<br/>[Container: Quarto]<br/>Paper, trip reports, website"]
  end
  CAM[Webcam] --> LIVE
  LIVE -- "writes sessions, observations,<br/>events, trials, KSS, PVT" --> DB
  LIVE -- "reads and validates" --> PJ
  LIVE -- "Rscript calibrate.R" --> RPKG
  RPKG -- "reads (read-only),<br/>writes calibrations, predictions" --> DB
  RPKG -- "export_params()" --> PJ
  LAB -- "reads every 1 s" --> DB
  LAB -- "uses" --> RPKG
  QTO -- "uses" --> RPKG
```

| Container | Responsibility | Technology | Main requirements |
|---|---|---|---|
| Blink Live | All real-time work and study tools | Python 3.11, OpenCV, MediaPipe, Ultralytics, PySide6 | MONITORING, DROWSINESS, DISTRACTION, PHONE, EATING, DRINKING, CLASSIFY, SCREEN-WARNING, SOUND-ALERT, EVENT-LOG, DASHBOARD-3, STAT-MODELS, FATIGUE-STUDY, EXPERIMENT, CALIBRATION, BLACK-BOX, CHALLENGE |
| Database | System of record for all logged data | SQLite 3, WAL | EVENT-LOG |
| Params file | The R → Python contract | JSON + JSON Schema | STAT-MODELS, CONFIDENCE |
| blinkstats | Every estimate and every statistic | R 4.4+ | ANALYSIS, ACCURACY, STAT-MODELS, CONFIDENCE, FATIGUE-STUDY, EXPERIMENT, SIMULATOR, CALIBRATION, CHALLENGE |
| Blink Lab | Dashboard | Shiny, bslib, plotly | DASHBOARD, BLACK-BOX |
| Reports | Paper and per-session reports | Quarto | ANALYSIS-7, BLACK-BOX-3 |

### 5.2 Level 3: Components of Blink Live

```mermaid
flowchart TB
  subgraph LIVE["Blink Live"]
    CAP["capture<br/>camera, timestamps, FPS"]
    FACE["vision.face<br/>MediaPipe face landmarks"]
    HAND["vision.hands<br/>MediaPipe hands"]
    OBJ["vision.objects<br/>YOLO11n worker"]
    FEAT["vision.features<br/>Level 0–1: measurements,<br/>evidence windows"]
    PAR["engine.params<br/>load, validate, merge personal"]
    DET["engine.detectors<br/>Level 2 emission + Level 4 calibration"]
    HMM["engine.hmm_filter<br/>Level 3 forward filter"]
    EVT["engine.events<br/>Level 5 segmentation"]
    ALR["engine.alerts<br/>escalation, cooldown, sound"]
    STO["storage<br/>db writer thread, export"]
    UI["ui<br/>live window, Black Box"]
    STU["study<br/>calibration, runner, fatigue,<br/>PVT, annotation, challenge"]
  end
  CAP --> FACE --> FEAT
  CAP --> HAND --> FEAT
  CAP --> OBJ --> FEAT
  PAR --> FEAT
  PAR --> DET
  PAR --> HMM
  PAR --> EVT
  PAR --> ALR
  FEAT --> DET --> HMM --> EVT --> ALR --> UI
  HMM --> UI
  FEAT --> STO
  HMM --> STO
  EVT --> STO
  ALR --> STO
  STU --> STO
  STU --> UI
  STU -- "Rscript" --> RCAL[(blinkstats calibrate)]
```

### 5.3 Level 3: Components of blinkstats

| Component (R files) | Responsibility | Requirements |
|---|---|---|
| `ingest.R` | Read the database (read-only), the brief export | EVENT-LOG, ANALYSIS |
| `simulate.R` | Monte-Carlo sessions and studies | SIMULATOR |
| `calibrate.R` | Personal GMM, forward pose, quality | CALIBRATION |
| `train.R` | Population params, emission model, HMM, event and calibration maps; LOPO-CV | STAT-MODELS, CONFIDENCE |
| `export_params.R` | Write and validate `params_vN.json` | STAT-MODELS |
| `replay.R` | Offline Levels 1–5 for fixed/personal predictions | H1, ACCURACY |
| `analytics.R` | Every brief analysis | ANALYSIS |
| `evaluate.R` | Metrics, cluster bootstrap, McNemar, DeLong, κ | ACCURACY, EXPERIMENT |
| `fatigue.R` | KSS, PVT, PERCLOS analyses | FATIGUE-STUDY |
| `power.R` | Simulation-based power analysis | SIMULATOR |
| `challenge.R` | Clopper–Pearson, Beta posterior | CHALLENGE |

## 6. Runtime view

### 6.1 Frame to warning (main loop)

```mermaid
sequenceDiagram
    autonumber
    participant CAM as Webcam
    participant CAP as capture (worker)
    participant VIS as vision.* (worker)
    participant OBJ as objects (YOLO thread)
    participant FEAT as features
    participant ENG as detectors + HMM + events
    participant ALR as alerts
    participant UI as UI (main thread)
    participant W as db writer thread
    CAM->>CAP: frame
    CAP->>VIS: frame + t_ms
    CAP-->>OBJ: every 3rd frame (5 Hz)
    VIS->>FEAT: face obs, hand obs
    OBJ-->>FEAT: latest object boxes
    FEAT->>ENG: window features (every 100 ms)
    ENG->>ENG: emission → forward step → calibration
    ENG->>ALR: open/close event edges
    ALR->>UI: alert state (signal)
    ENG->>UI: posterior, primary state (signal)
    FEAT-)W: observation record (10 Hz, batched)
    ENG-)W: event edges
    ALR-)W: alert records
```

### 6.2 Personal calibration

```mermaid
sequenceDiagram
    autonumber
    actor P as Participant
    participant UI as Calibration wizard
    participant W as db writer
    participant R as Rscript calibrate.R
    participant DB as SQLite
    participant PRM as engine.params
    UI->>P: step prompts with countdown
    P->>UI: looks forward, blinks, closes eyes, looks left/right/down
    UI->>W: observations tagged by step
    W->>DB: commit
    UI->>R: Rscript calibrate.R --session S0007 (timeout 30 s)
    R->>DB: read observations (read-only)
    R->>R: GMM, MCD forward pose, quality
    R->>DB: insert calibrations row
    R-->>UI: {"calibration_id": 12, "quality": "accepted"} exit 0
    UI->>PRM: merge personal params
    UI->>P: "Calibration accepted"
```

### 6.3 Training and releasing params

```mermaid
sequenceDiagram
    autonumber
    actor S as Statistician
    participant R as blinkstats::train_models
    participant DB as SQLite (read-only)
    participant X as export_params
    participant G as Git / PR
    S->>R: train_models(group = "T")
    R->>DB: load Group T only, assert no Group E codes
    R->>R: Level 1 params, emission model (LOPO-CV), HMM, events, calibration map
    R->>X: models
    X->>X: validate against params.schema.json
    X-->>S: models/params_vN.json + training report
    S->>G: pull request (params + report), D-number
```

### 6.4 Live dashboard refresh

Every 1 s, Blink Lab's `reactivePoll` runs a cheap check: the maximum `observation_id` for the running session. If it has changed, Blink Lab reads the new rows and re-renders the Live tab. If the database is locked or missing, the tab shows "No data" (DASHBOARD-3).

### 6.5 Challenge Mode trial

1. The UI starts a trial timer.
2. The engine runs as normal, and the predicted state is locked at trial end.
3. The UI enables the "true behaviour" input.
4. The operator enters the truth.
5. The UI writes `trials` and `predictions(live)` rows.
6. Blink Lab's Challenge tab calls `challenge_update()` and redraws the Beta posterior.

## 7. Deployment view

```mermaid
flowchart TB
  subgraph Laptop["Study / demo laptop  [TEAM TO FILL: model, OS]"]
    subgraph Py["Python 3.11 venv"]
      LIVE[Blink Live process]
    end
    subgraph Rrt["R 4.4+ with renv library"]
      LAB[Blink Lab: shiny::runApp on 127.0.0.1]
      RS[Rscript calibrate.R, on demand]
      QR[quarto render, on demand]
    end
    FS[("Local disk<br/>data/blink.sqlite<br/>models/params_vN.json<br/>data/export/")]
    CAM[Webcam]
  end
  CAM --> LIVE
  LIVE --> FS
  LAB --> FS
  RS --> FS
  QR --> FS
```

- One machine; Shiny binds to `127.0.0.1` only.
- Development machines run the same environment (`requirements.txt`, `renv.lock`) with synthetic data.
- No server, no cloud, no network.

## 8. Crosscutting concepts

| Concept | Rule |
|---|---|
| **Parameters** | All numbers from `params_vN.json` (IF-1); fail closed to UNCALIBRATED; `params_version` on every session and event |
| **Time** | Monotonic `t_ms` for durations; UTC for wall clock; local time only in exports |
| **Missing data** | NULL and `Unknown`; invalid windows predict-only in the HMM; valid time is the exposure for rates |
| **Units and conventions** | ICD §5 |
| **Threading** | UI on the main thread; capture/vision worker; YOLO worker; single db writer; Qt signals between them; no blocking calls on the UI thread |
| **Error handling** | Camera loss → warning + retry; params invalid → UNCALIBRATED; R missing → population params; crash → recovery closes the session on restart |
| **Logging** | Application log to a local file without personal data (no frames, no names) |
| **Privacy** | No frames to disk unless `video_consent`; pseudonyms; database git-ignored; gitleaks |
| **Testing** | Tests named after requirement IDs; known-truth statistical tests; Python–R agreement tests ([Master Test Plan](../06-verification/33-master-test-plan.md)) |
| **Configuration** | Camera index, resolution, paths in a local config file (not committed if it holds personal paths); algorithm numbers only in params |
| **Internationalisation** | UI text in one strings file so participant-facing prompts can be translated (OQ-11) |

## 9. Architecture decisions

See the [ADR index](../adr/README.md): ADR-001 to ADR-008 mirror D-001 to D-008. ADR-009 to ADR-015 are proposed design decisions made in this document set.

## 10. Quality requirements

### 10.1 Quality tree

```mermaid
flowchart LR
  Q[Quality] --> C[Correctness]
  Q --> PRV[Privacy & security]
  Q --> PERF[Performance]
  Q --> REL[Reliability]
  Q --> MNT[Maintainability]
  Q --> USE[Interaction capability]
  Q --> SAF[Safety]
  C --> QS30[QS-30 Python = R]
  C --> QS31[QS-31 recovery]
  C --> QS32[QS-32 coverage]
  PRV --> QS20[QS-20 no data in Git]
  PRV --> QS21[QS-21 no frames on disk]
  PRV --> QS22[QS-22 offline]
  PERF --> QS01[QS-01 ≥15 FPS]
  PERF --> QS02[QS-02 <500 ms]
  REL --> QS10[QS-10 camera loss]
  REL --> QS12[QS-12 R absent]
  MNT --> QS40[QS-40 one-PR param change]
  USE --> QS51[QS-51 readable warning]
  SAF --> QS60[QS-60 disclaimer]
```

### 10.2 Scenarios

All scenarios are in [NFR](../03-requirements/16-non-functional-requirements.md).

## 11. Risks and technical debt

| Item | Type | Mitigation |
|---|---|---|
| CPU budget for face + hands + YOLO | Risk (R-03) | Spikes S1/S2; YOLO cadence and resolution fallbacks |
| Duplicate implementation of Levels 1–5 in Python and R | Debt (deliberate) | Agreement tests within 1e-6 (TEST-PYTHON-R-MATCH-1); R is the reference |
| SQLite concurrency under load | Risk | WAL; single writer; spike S3 |
| Random forest not exportable | Risk (OQ-16) | Deploy multinomial logistic |
| Ultralytics AGPL licence | Risk (R-18) | Private use; ADR-013 |
| Schema v1 gaps | Debt (OQ-17) | Schema v2 before first real session |

## 12. Glossary

See [glossary.md](../glossary.md).
