# Data Flow Diagrams

| | |
|---|---|
| Document ID | BLK-DOC-21 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Statistics lead |
| Related | [Architecture](18-software-architecture-document.md), [Database Design](20-database-design.md), [Threat Model](26-threat-model.md), [DMP](../05-research/29-data-management-plan.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | Levels 0, 1 and 2 (Yourdon/DeMarco notation in Mermaid) |

---

**Notation:**
- rectangles = external entities
- rounded boxes = processes, numbered
- cylinders = data stores (D1…)
- arrows = data flows, labelled with the data

The threat model uses these diagrams as its trust map.

## Level 0 — Context diagram

```mermaid
flowchart LR
  PART[Participant]
  OPR[Operator]
  ANN[Annotator]
  STAT[Statistician]
  PROF[Professor]
  B((0<br/>Blink))
  PART -- "face, hands, objects (video frames)" --> B
  PART -- "PVT key presses, KSS answers" --> B
  B -- "warnings, prompts" --> PART
  OPR -- "participant code, conditions, commands, KSS entries" --> B
  ANN -- "trial labels" --> B
  STAT -- "training and analysis commands" --> B
  B -- "brief CSV, trip reports, paper, dashboard" --> PROF
  PROF -- "Challenge Mode truth" --> B
```

## Level 1 — Main processes

```mermaid
flowchart LR
  PART[Participant]
  OPR[Operator]
  ANN[Annotator]
  STAT[Statistician]
  PROF[Professor]

  P1(["1.0 Sense<br/>(capture, landmarks, objects)"])
  P2(["2.0 Infer state<br/>(features, emission, HMM,<br/>calibration, events)"])
  P3(["3.0 Alert"])
  P4(["4.0 Run study tasks<br/>(calibration, trials, fatigue,<br/>PVT, annotation, challenge)"])
  P5(["5.0 Estimate parameters<br/>(R: calibrate, train, export)"])
  P6(["6.0 Analyse & report<br/>(R: analytics, evaluation,<br/>Shiny, Quarto)"])

  D1[(D1 Database<br/>blink.sqlite)]
  D2[(D2 Params file<br/>params_vN.json)]
  D3[(D3 Exports<br/>CSV, anonymised export)]

  PART -- frames --> P1
  P1 -- "measurements (per frame)" --> P2
  D2 -- "population + model params" --> P2
  P2 -- "posterior, events" --> P3
  P3 -- warnings --> PART
  P2 -- "observations, events" --> D1
  P3 -- alerts --> D1
  OPR -- "codes, conditions, commands" --> P4
  PART -- "PVT presses, KSS" --> P4
  ANN -- labels --> P4
  P4 -- "sessions, trials, KSS, PVT, labels" --> D1
  P4 -- "calibration request" --> P5
  D1 -- "Group T data; calibration samples" --> P5
  P5 -- "calibrations, predictions" --> D1
  P5 -- params --> D2
  STAT -- commands --> P5
  STAT -- commands --> P6
  D1 -- "all tables (read-only)" --> P6
  P6 -- "brief CSV, anonymised export" --> D3
  P6 -- "dashboard, reports, paper" --> PROF
  PROF -- "challenge truth" --> P4
```

## Level 2 — Process 2.0 Infer state

```mermaid
flowchart LR
  IN1["from 1.0:<br/>face obs, hand obs, object boxes"]
  P21(["2.1 Compute Level 0–1 evidence<br/>EAR, PERCLOS, blinks, yawns,<br/>CUSUM, D², interaction features"])
  P22(["2.2 Emission model<br/>6-class probabilities"])
  P23(["2.3 HMM forward step"])
  P24(["2.4 Calibrate probabilities"])
  P25(["2.5 Segment events<br/>(hysteresis, min durations)"])
  D2[(D2 Params)]
  D4[(D4 Rolling buffers<br/>last 60 s, memory only)]
  D1[(D1 Database)]
  OUT["to 3.0: open/close edges,<br/>posterior, primary state"]

  IN1 --> P21
  D4 <--> P21
  D2 -- "Level 1 params (+ personal)" --> P21
  P21 -- "feature vector or None" --> P22
  D2 -- "emission model" --> P22
  P22 -- "6 probabilities" --> P23
  D2 -- "A, π, class priors" --> P23
  P23 -- "filtered posterior" --> P24
  D2 -- "calibration map" --> P24
  P24 -- "calibrated posterior" --> P25
  D2 -- "event params" --> P25
  P25 --> OUT
  P21 -- "measurements (10 Hz), micro-events" --> D1
  P24 -- "p_* (10 Hz)" --> D1
  P25 -- events --> D1
```

## Level 2 — Process 5.0 Estimate parameters

```mermaid
flowchart LR
  D1[(D1 Database)]
  P51(["5.1 Select Group T data<br/>assert no Group E"])
  P52(["5.2 Fit personal calibration<br/>(on request)"])
  P53(["5.3 Fit population Level 1"])
  P54(["5.4 Fit emission model<br/>LOPO-CV"])
  P55(["5.5 Estimate HMM, events,<br/>calibration map"])
  P56(["5.6 Export + validate params"])
  D2[(D2 Params file)]
  D5[(D5 Training reports)]
  D1 --> P51
  D1 -- "calibration session samples" --> P52
  P52 -- "calibrations row" --> D1
  P51 --> P53 --> P54 --> P55 --> P56
  P56 --> D2
  P54 -- "CV metrics" --> D5
  P55 -- "diagnostics" --> D5
```

## Data stores

| ID | Store | Contents | Personal data? | Location | Retention |
|---|---|---|---|---|---|
| D1 | Database | All logged data (pseudonymised) | Yes: biometric-derived measurements linked to a code | `data/blink.sqlite`, local only | DMP |
| D2 | Params file | Model parameters | No (aggregate) | `models/`, in Git | Permanent |
| D3 | Exports | Brief CSV; anonymised analysis export | Pseudonymised; no free text | `data/export/`, local; shared only after review | DMP |
| D4 | Rolling buffers | Last 60 s of frame-level measurements | Yes, transient | RAM only | Seconds |
| D5 | Training reports | CV metrics, diagnostics | No (aggregate) | `r/reports/`, in Git | Permanent |

**Video frames never enter a data store** unless `video_consent = 1` for that session. In that case consented clips go to an offline folder outside the repository, covered by the DMP.
