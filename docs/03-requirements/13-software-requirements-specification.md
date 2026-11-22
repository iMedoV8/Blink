# Software Requirements Specification (SRS)

| | |
|---|---|
| Document ID | BLK-DOC-13 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead (Python) and Statistics lead (R) |
| Reviewers | Whole team |
| Related | [requirements.md](../requirements.md), [StRS](12-stakeholder-requirements.md), [Use cases](14-use-case-model.md), [NFR](16-non-functional-requirements.md), [RTM](17-traceability-matrix.md), [ICD](../04-design/22-interface-control-document.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; structure after ISO/IEC/IEEE 29148 (SRS) |

---

## 1. Introduction

### 1.1 Purpose

This SRS states precisely what the Blink software shall do. It is the basis for design, tests and acceptance. Every requirement here is a sub-requirement of an ID in [requirements.md](../requirements.md), which stays the source of truth (constitution I). This SRS does not add new top-level IDs.

### 1.2 Scope

Blink consists of:
- **Blink Live**, a Python desktop app: capture, features, detection, alerts, logging, study tools.
- **blinkstats**, an R package: model estimation, parameter export, and every analysis.
- **Blink Lab**, an R Shiny dashboard.
- Quarto outputs: the paper and the trip reports.

What is excluded: [Vision & Scope](../01-initiation/02-vision-and-scope.md) §3.2.

### 1.3 Definitions

See the [Glossary](../glossary.md).

### 1.4 How to read a requirement

Each requirement has:
- an **ID**: the parent ID from `requirements.md` plus a number, e.g. `F02.3`
- a **"shall" statement**
- a **priority**: M = Must, S = Should, C = Could
- a **verification method**: T = test, D = demonstration, I = inspection, A = analysis
- the **test cases** that verify it, from the [Test Case Specification](../06-verification/34-test-case-specification.md)

Thresholds, durations and coefficients are never fixed in this document. They are **parameters estimated in R** and loaded from `params_vX.json` (D-002). The requirement states the rule; R supplies the number.

### 1.5 References

The university brief, `requirements.md`, `decisions.md`, `PROJECT_PLAN.md`, and the documents in the header.

## 2. Overall description

### 2.1 Product perspective

```mermaid
flowchart LR
  CAM[Webcam] --> LIVE
  SPK[Speakers] 
  subgraph Laptop
    LIVE[Blink Live<br/>Python 3.11] -->|write| DB[(SQLite<br/>data/blink.sqlite)]
    DB -->|read| R[blinkstats<br/>R 4.4+]
    R -->|write| PJ[models/params_vX.json]
    PJ -->|read| LIVE
    DB -->|read| LAB[Blink Lab<br/>Shiny]
    R --> Q[Quarto outputs]
    LIVE -->|Rscript call for calibration| R
  end
  LIVE --> SPK
```

Blink is self-contained and runs offline on one laptop. Python and R never call each other per frame; they exchange data through the database and the params file. The one exception is a short `Rscript` call to fit a personal calibration (UC-02).

### 2.2 Product functions (summary)

1. Monitor a seated person through the webcam and measure eyes, head, gaze, hands and objects.
2. Classify the state as Normal, Drowsy, Distracted, Using Phone, Eating, Drinking or Unknown, with a calibrated probability.
3. Warn on screen and optionally by sound, with escalation and cooldown.
4. Log observations, events, alerts, trials, KSS and PVT data.
5. Estimate every detection parameter in R, and export it to the app.
6. Analyse the logs in R: the brief's analyses, accuracy, and the study hypotheses.
7. Show results live (Shiny) and in reports (Quarto).
8. Support the study: calibration, staged trials, the fatigue block, PVT, annotation, Challenge Mode.

### 2.3 User classes

| Class | Description | Uses |
|---|---|---|
| Participant / driver | Sits in front of the camera; no training | Sees warnings; does calibration, PVT; gives KSS |
| Operator | Team member running a session; trained on the protocol | Blink Live: sessions, trials, KSS, acknowledgements |
| Annotator | Team member labelling trials | Annotation form |
| Statistician | Team member running R | `blinkstats`, Quarto |
| Professor / viewer | Evaluator | Blink Lab, Challenge Mode, paper |

### 2.4 Operating environment

- One laptop (macOS or Windows `[TEAM TO FILL]`, OQ-12) with a built-in or USB webcam and speakers.
- Python 3.11 or 3.12; R 4.4 or newer; Quarto.
- No network connection needed at runtime.

### 2.5 Design and implementation constraints

| ID | Constraint | Source |
|---|---|---|
| C-01 | Every data-driven number (threshold, coefficient, matrix, calibration map) is estimated in R and loaded from `params_vX.json` | D-002 |
| C-02 | Every statistic, test and model fit is computed in R | D-001, D-002 |
| C-03 | Storage is SQLite (`schema.sql`); the brief's table is the `brief_export` view | D-005 |
| C-04 | Python 3.11/3.12 for MediaPipe | Feasibility |
| C-05 | No raw video stored unless consented per session | RULES §3 |
| C-06 | Software only, one computer, no embedded hardware | Brief |

### 2.6 Assumptions and dependencies

- MediaPipe Face and Hand Landmarkers, Ultralytics YOLO11n and OpenCV run on the laptop at the needed rate (spikes S1–S2).
- The R packages named in `PROJECT_PLAN.md` §2 install from CRAN.
- Participants are seated, facing the camera, in a room whose lighting the team controls.

## 3. Specific requirements

### 3.1 External interface requirements

| ID | Interface | Requirement |
|---|---|---|
| EI-01 | Camera | The app shall read frames from a camera chosen by index, at the resolution set in configuration, through OpenCV. |
| EI-02 | Display | The app shall show a live window (UI spec, BLK-DOC-24) that stays responsive during processing. |
| EI-03 | Audio | The app shall play an alert sound through the system output when sound is enabled. |
| EI-04 | Keyboard | The PVT shall record key presses with millisecond timing. |
| EI-05 | Database | Python shall write and R shall read `data/blink.sqlite` per the ownership contract in the ICD. |
| EI-06 | Params file | R shall write and Python shall read `models/params_vX.json`, valid against the JSON Schema in the ICD. |
| EI-07 | CSV export | The app and R shall export the brief's table as CSV with the columns in F10.3. |
| EI-08 | Rscript | The app shall call the R calibration entry point by `Rscript` with a session ID and receive a calibration ID or an error. |

### 3.2 Functional requirements

#### F01 — Real-time monitoring and sessions

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F01.1 | The system shall capture frames from a webcam connected to the computer, selectable by camera index. | M | T | TC-001 |
| F01.2 | The operator shall be able to start and stop a session. Each session shall get a unique `session_id` and record its type, participant code, conditions, start and end time (UTC), and `params_version`. | M | T | TC-001 |
| F01.3 | Every processed frame shall carry a monotonic timestamp. All durations shall be computed from monotonic time, not wall-clock time. | M | T | TC-003 |
| F01.4 | If the camera is unavailable or stops, the system shall show a clear message, keep running, offer a retry, and record the gap as not-valid time. | M | T | TC-002 |
| F01.5 | Frames shall be processed in memory on the computer; no frame shall be sent over a network or written to disk unless video capture is enabled with consent (C-05). | M | I | TC-120, TC-122 |
| F01.6 | The live window shall show the video with optional landmark and box overlays that the operator can toggle. | S | D | TC-004 |

#### F02 — Drowsiness

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F02.1 | The system shall compute the EAR of each eye on every frame with a visible face, and the average of both. When an eye is not visible, its EAR shall be NULL. | M | T | TC-010 |
| F02.2 | The system shall detect blinks (close-then-open cycles) and record each blink's duration. R shall compute blink rate per minute of valid time. | M | T | TC-011 |
| F02.3 | The system shall compute PERCLOS over a sliding window (60 s, a declared parameter), using only valid time in the denominator. | M | T | TC-012 |
| F02.4 | The system shall flag prolonged eye closure when closure persists beyond the R-estimated duration, using the personal closed-eye threshold (X06) or the population threshold if uncalibrated. | M | T | TC-013 |
| F02.5 | An ordinary short blink shall not by itself start a Drowsy event. | M | T | TC-014 |
| F02.6 | The system shall compute the MAR on every frame and detect yawns using R-estimated parameters. | S | T | TC-015 |
| F02.7 | The system shall combine eye-closure, PERCLOS, blink-duration, yawn and head-pitch evidence into a probability of Drowsy using the R-estimated model (X01). | M | T | TC-016 |

#### F03 — Distraction

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F03.1 | The system shall estimate head yaw, pitch and roll in degrees on every frame with a visible face. | M | T | TC-020 |
| F03.2 | The system shall compute a horizontal and vertical gaze ratio from the iris landmarks. | S | T | TC-021 |
| F03.3 | The system shall treat the driver as looking away when the squared Mahalanobis distance of (yaw, pitch, gaze) from the personal forward distribution exceeds the R-supplied χ² threshold, and as Distracted when this lasts longer than the R-supplied minimum duration. | M | T | TC-022 |
| F03.4 | Looking away and then back shall produce exactly one Distracted event with start and end times matching the look-away. | M | T | TC-023 |
| F03.5 | The system shall assign each event a head-pose category (`Forward`, `Down`, `Side`, `Down/Side`) using category boundaries exported by R (OQ-05). | M | T | TC-024 |

#### F04 — Phone use

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F04.1 | The system shall detect phones (COCO class *cell phone*) with a detection score, at least 5 times per second (proposed rate). | M | T | TC-030 |
| F04.2 | The system shall compute hand–phone overlap and hand–ear and hand–face distances, normalised by face size. | M | T | TC-030 |
| F04.3 | The system shall classify Using Phone only when phone–hand and phone–face/ear interaction evidence persists for the R-estimated duration. A phone visible but not handled shall not produce Using Phone. | M | T | TC-030, TC-031 |

#### F05 — Eating

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F05.1 | The system shall detect food objects (COCO food classes) and compute hand–mouth and object–mouth distances over time, plus chewing periodicity from the MAR. | M | T | TC-040 |
| F05.2 | The system shall classify Eating from these features using the R-trained classifier. | M | T | TC-040 |
| F05.3 | When hands or mouth are occluded, the system shall not force an Eating label; evidence shall be recorded as insufficient. | M | T | TC-042 |

#### F06 — Drinking

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F06.1 | The system shall detect cups, bottles and glasses (COCO *cup*, *bottle*, *wine glass*) and compute object–mouth distance and head-pitch change. | M | T | TC-041 |
| F06.2 | The system shall classify Drinking from these features using the R-trained classifier. | M | T | TC-041 |
| F06.3 | A cup or bottle in view but not raised to the mouth shall not produce Drinking. | M | T | TC-041 |

#### F07 — State classification and events

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F07.1 | On every frame with a visible face, the system shall compute a probability for each of the six states that sums to 1, smoothed by the HMM forward filter with the R-estimated transition matrix. | M | T | TC-050, TC-210 |
| F07.2 | The system shall set the state to `Unknown` and record NULL measurements when the face is not visible. It shall never record `Normal` for a frame without a visible face. | M | T | TC-051 |
| F07.3 | The displayed primary state shall follow the documented priority Drowsy > Using Phone > Distracted > Drinking > Eating > Normal; all active state flags shall be stored. | M | T | TC-052 |
| F07.4 | The system shall segment the state sequence into events, each counted once, with start, end and duration, using R-estimated entry and exit rules (hysteresis). | M | T | TC-053 |
| F07.5 | When a session stops during an event, the event shall be closed and flagged `incomplete`. | M | T | TC-054 |

#### F08 — On-screen warnings

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F08.1 | When a risky event starts, the system shall show a warning within the latency of NFR-PERF-02. | M | T | TC-060 |
| F08.2 | The warning shall show the behaviour, severity and a one-line evidence summary (for example "eyes closed 2.4 s"). | M | D | TC-060 |
| F08.3 | Warnings shall escalate INFO → WARNING → CRITICAL by duration and probability, use hysteresis, and observe a cooldown, so one event produces one escalating warning, not repeated alarms. | S | T | TC-061 |
| F08.4 | The operator shall be able to acknowledge a warning; acknowledgements shall be logged. | S | T | TC-061 |

#### F09 — Sound

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F09.1 | The system shall play an alert sound for WARNING and CRITICAL when sound is enabled, and shall provide a mute control. | C | T | TC-062 |
| F09.2 | Each alert shall record whether sound was played. | C | T | TC-062 |

#### F10 — Event logging and export

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F10.1 | The system shall record each event with session ID, behaviour, start and end, duration, peak probability, EAR minimum, maximum yaw, head-pose category, reason codes, trigger values and params version (schema `events`). | M | T | TC-070 |
| F10.2 | The system shall record observations at about 10 Hz (schema `observations`), with NULL for unavailable measures. | M | T | TC-075 |
| F10.3 | The system shall provide the brief's table with columns `Session_ID`, `Timestamp`, `Behavior`, `EAR`, `Head_Pose`, `Confidence`, `Alert`, including Normal intervals (OQ-03) and a local `HH:MM:SS` timestamp plus `Timestamp_UTC` (OQ-04). | M | T | TC-070, TC-071, TC-073 |
| F10.4 | The system shall export that table as CSV. | M | T | TC-073 |
| F10.5 | Every session and event shall record the `params_version` in use. | M | T | TC-074 |
| F10.6 | Database writes shall not block the live window; observations may be written in batches. | M | T | TC-075 |
| F10.7 | Event labels outside the brief's categories shall be rejected by the database. | M | T | TC-072 |

#### F11 — Statistical analysis (R)

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F11.1 | R shall compute the frequency and percentage of each behaviour, both as event counts and as share of valid time, with Wilson intervals. | M | T | TC-080 |
| F11.2 | R shall compute the number and duration of Drowsy and Distracted events per session, with median and bootstrap interval, and fit candidate duration distributions. | M | T | TC-081 |
| F11.3 | R shall compute the frequency of Using Phone, Eating and Drinking events per valid hour, with Poisson intervals. | M | T | TC-082 |
| F11.4 | R shall show time-based patterns: events by minute of session, and a smooth risk curve over elapsed time. | M | T | TC-083 |
| F11.5 | R shall show the distribution of confidence for each behaviour. | M | T | TC-084 |
| F11.6 | R shall compare sessions by exposure-adjusted event rates (negative-binomial model with offset log(valid hours)). | M | T | TC-085 |
| F11.7 | Every analysis shall read the database and be rebuilt by code, with no hand-entered values. | M | I | TC-191 |

#### F12 — Detection performance (R)

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F12.1 | R shall compute the confusion matrix, accuracy, per-class precision, recall and F1, and macro averages, at trial level. | M | T | TC-090, TC-091 |
| F12.2 | R shall give 95% intervals for these metrics by participant-clustered bootstrap. | M | T | TC-092 |
| F12.3 | Trials predicted `Unknown` shall be reported separately, never dropped silently. | M | T | TC-090 |

#### F13 — Live dashboard

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| F13.1 | Blink Lab shall show the current state, the behaviour detected, the event history and the warning status of the running session. | C | D | TC-100 |
| F13.2 | It shall refresh within the time of NFR-PERF-03. | C | T | TC-100 |
| F13.3 | The live app shall keep working when R or Blink Lab is not running. | M | T | TC-102 |

#### Q01 — Testing under conditions

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| Q01.1 | The evaluation shall cover two lighting levels (bright, dim) and two camera angles (centre, side), with driver movement, balanced across participants. | M | A | TC-110 |
| Q01.2 | The report shall document where eating and drinking detection fails, with examples and rates. | M | I | TC-111 |

#### Q02 — Scope and safety

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| Q02.1 | All processing, alerts and storage shall run on the main computer; no external hardware or network service shall be required. | M | I | TC-120 |
| Q02.2 | The app shall state at start-up and in the documents that it is an educational prototype, not a safety device, and must not be used while driving. | M | I | TC-121 |
| Q02.3 | Alerts shall be designed not to startle (no flashing faster than 3 times per second; moderate sound level). | S | I | TC-121 |

#### X01 — Statistically trained detectors

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X01.1 | The app shall load every threshold, duration, coefficient, transition matrix and calibration map from `params_vX.json`. | M | T | TC-130 |
| X01.2 | The app shall validate the params file against the JSON Schema and version in the ICD before use. | M | T | TC-130 |
| X01.3 | If no valid params file is loaded, the app shall run in `UNCALIBRATED` mode, show this clearly, and log it on the session. | M | T | TC-131 |
| X01.4 | The Python source shall contain no hard-coded detection thresholds or coefficients outside the params loader. | M | I | TC-132 |
| X01.5 | R shall estimate the parameters from Group T data only, and record the data and code version used. | M | I | TC-163 |

#### X02 — Calibrated confidence

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X02.1 | R shall fit a probability calibration map (Platt or isotonic, chosen by cross-validated Brier score) on Group T cross-validated predictions, and export it. | M | T | TC-140 |
| X02.2 | The logged confidence shall be the calibrated probability. | M | T | TC-140 |
| X02.3 | R shall report a reliability diagram and the Brier score on Group E. | M | T | TC-141 |

#### X03 — Real-fatigue study

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X03.1 | The app shall run a fatigue block that plays a monotonous drive video for a configured duration (25 min proposed) while monitoring continues. | M | D | TC-150 |
| X03.2 | The app shall let the operator record a KSS score (1–9) every 5 minutes, with its time. | M | T | TC-150 |
| X03.3 | The app shall run a 3-minute PVT-B before and after the fatigue block and record every reaction time and false start. | M | T | TC-151 |
| X03.4 | R shall compute PVT summaries (median RT, lapses with the threshold as a parameter, OQ-01). | M | T | TC-152 |

#### X04 — Pre-registered staged experiment

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X04.1 | The Study Runner shall present behaviour prompts in a Latin-square order assigned per participant and record each trial's start and end. | M | T | TC-160, TC-161 |
| X04.2 | Annotators shall record labels per trial (annotator A, B, adjudicated), stored separately from predictions. | M | T | TC-161 |
| X04.3 | R shall compute Cohen's κ between annotators. | M | T | TC-162 |
| X04.4 | Evaluation shall use only Group E participants, with params frozen before Group E. | M | I | TC-163 |

#### X05 — Simulator and power analysis

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X05.1 | R shall simulate sessions with known true states, matching the `observations` schema, reproducibly from a seed. | M | T | TC-170, TC-171 |
| X05.2 | Estimation code shall recover simulated parameters within stated tolerances. | M | T | TC-172, TC-180 |
| X05.3 | R shall perform a simulation-based power analysis for H1 and report the required N. | M | T | TC-173 |

#### X06 — Personal calibration

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X06.1 | The app shall run a guided 30-second calibration: look forward, blink normally, close eyes 3 s, look left, right and down. | M | D | TC-180 |
| X06.2 | R shall fit a 2-component Gaussian mixture to the calibration EAR and the forward-pose mean and covariance, and store them in `calibrations`. | M | T | TC-180 |
| X06.3 | R shall rate calibration quality (accepted / insufficient) from valid sample count and mixture separation; insufficient calibration falls back to the population threshold and is logged. | M | T | TC-181 |

#### X07 — Black Box and trip report

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X07.1 | For any event, the app and Blink Lab shall replay the telemetry from 10 s before to 10 s after it, with the thresholds that applied. | S | T | TC-190 |
| X07.2 | The replay shall show the reason codes and trigger values recorded with the event. | S | T | TC-190 |
| X07.3 | R shall render a per-session trip report (Quarto, parameterised by session ID). | S | T | TC-191 |

#### X08 — Challenge Mode

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| X08.1 | Challenge Mode shall time a trial, record the system's prediction, then ask the operator for the true behaviour. The truth shall be entered after the prediction is locked. | S | T | TC-202 |
| X08.2 | R shall update the confusion matrix and an exact Clopper–Pearson interval after each trial. | S | T | TC-200 |
| X08.3 | R shall update and display a Beta-binomial posterior for accuracy after each trial. | S | T | TC-201 |

### 3.3 Performance requirements

See NFR-PERF-01 to 04 in `requirements.md` and the quality scenarios in [NFR](16-non-functional-requirements.md). Tests TC-220 to TC-223.

### 3.4 Logical database requirements

See the [Database Design](../04-design/20-database-design.md): entities, keys, NULL meanings, retention.

### 3.5 Software system attributes

Reliability, privacy, maintainability, portability and usability are specified as quality scenarios in [NFR](16-non-functional-requirements.md).

## 4. Verification

Every requirement above names its test cases; the [RTM](17-traceability-matrix.md) shows coverage, and the [Master Test Plan](../06-verification/33-master-test-plan.md) says how and when they run.

## 5. Appendix: requirement count

| Group | Sub-requirements |
|---|---|
| F01–F13 | 58 |
| Q01–Q02 | 5 |
| X01–X08 | 28 |
| External interfaces | 8 |
| **Total** | **99** |
