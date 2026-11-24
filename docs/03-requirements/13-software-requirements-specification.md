# Software Requirements Specification (SRS)

| | |
|---|---|
| Document ID | BLK-DOC-13 |
| Version | 0.2 |
| Status | Draft — awaiting team review |
| Owner | App lead (Python) and Statistics lead (R) |
| Reviewers | Whole team |
| Related | [requirements.md](../requirements.md), [StRS](12-stakeholder-requirements.md), [Use cases](14-use-case-model.md), [NFR](16-non-functional-requirements.md), [RTM](17-traceability-matrix.md), [ICD](../04-design/22-interface-control-document.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; structure after ISO/IEC/IEEE 29148 (SRS) |
| 0.2 | 2026-11-24 | Drafted with Claude Code | Descriptive requirement names; plain-language explanations for every requirement group |

---

## 1. Introduction

### 1.1 Purpose

The SRS (Software Requirements Specification) lists **exactly what the Blink software must do**, one small checkable statement at a time. Designers build from it, testers test against it, and the professor's acceptance checks refer to it.

Each statement belongs to one of the requirements in [requirements.md](../requirements.md), which stays the source of truth. This document only breaks them into details; it never adds new requirements.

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

Each row in the tables below has:

| Column | Meaning |
|---|---|
| **ID** | The requirement name plus a number: `DROWSINESS-3` is detail 3 of `DROWSINESS` |
| **Requirement** | What the system must do. "Shall" is the standard word for "must" |
| **Pri** (priority) | **M** = Must have; **S** = Should have (important, but the project survives without it); **C** = Could have (nice extra) |
| **Ver** (how we check it) | **T** = an automated or scripted test; **D** = shown in a live demonstration; **I** = checked by reading the code or documents; **A** = shown by analysing the study data |
| **Tests** | The test cases that check it ([Test Cases](../06-verification/34-test-case-specification.md)) |

Each group starts with a short **In plain words** explanation.

**About numbers.** You won't find thresholds or durations ("2 seconds", "EAR 0.2") here. They are **calculated by R from data** and loaded from the params file (decision D-002). The requirement states the rule; R supplies the number.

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
| EI-07 | CSV export | The app and R shall export the brief's table as CSV with the columns in EVENT-LOG-3. |
| EI-08 | Rscript | The app shall call the R calibration entry point by `Rscript` with a session ID and receive a calibration ID or an error. |

### 3.2 Functional requirements

#### MONITORING — Real-time monitoring and sessions

> **In plain words:** the app opens the webcam, records a session from Start to Stop, and keeps running even if the camera fails. Nothing leaves the laptop.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| MONITORING-1 | The system shall capture frames from a webcam connected to the computer, selectable by camera index. | M | T | TEST-MONITORING-1 |
| MONITORING-2 | The operator shall be able to start and stop a session. Each session shall get a unique `session_id` and record its type, participant code, conditions, start and end time (UTC), and `params_version`. | M | T | TEST-MONITORING-1 |
| MONITORING-3 | Every processed frame shall carry a monotonic timestamp. All durations shall be computed from monotonic time, not wall-clock time. | M | T | TEST-MONITORING-3 |
| MONITORING-4 | If the camera is unavailable or stops, the system shall show a clear message, keep running, offer a retry, and record the gap as not-valid time. | M | T | TEST-MONITORING-2 |
| MONITORING-5 | Frames shall be processed in memory on the computer; no frame shall be sent over a network or written to disk unless video capture is enabled with consent (C-05). | M | I | TEST-SAFETY-1, TEST-SAFETY-3 |
| MONITORING-6 | The live window shall show the video with optional landmark and box overlays that the operator can toggle. | S | D | TEST-MONITORING-4 |

#### DROWSINESS — Drowsiness

> **In plain words:** the app measures how open each eye is (EAR, eye height ÷ width), counts blinks, works out PERCLOS (the share of the last minute with the eyes mostly closed) and spots yawns. A long eye closure counts as drowsy; a normal quick blink does not. All these clues are combined by a model fitted in R into one probability of Drowsy.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| DROWSINESS-1 | The system shall compute the EAR of each eye on every frame with a visible face, and the average of both. When an eye is not visible, its EAR shall be NULL. | M | T | TEST-DROWSINESS-1 |
| DROWSINESS-2 | The system shall detect blinks (close-then-open cycles) and record each blink's duration. R shall compute blink rate per minute of valid time. | M | T | TEST-DROWSINESS-2 |
| DROWSINESS-3 | The system shall compute PERCLOS over a sliding window (60 s, a declared parameter), using only valid time in the denominator. | M | T | TEST-DROWSINESS-3 |
| DROWSINESS-4 | The system shall flag prolonged eye closure when closure persists beyond the R-estimated duration, using the personal closed-eye threshold (CALIBRATION) or the population threshold if uncalibrated. | M | T | TEST-DROWSINESS-4 |
| DROWSINESS-5 | An ordinary short blink shall not by itself start a Drowsy event. | M | T | TEST-DROWSINESS-5 |
| DROWSINESS-6 | The system shall compute the MAR on every frame and detect yawns using R-estimated parameters. | S | T | TEST-DROWSINESS-6 |
| DROWSINESS-7 | The system shall combine eye-closure, PERCLOS, blink-duration, yawn and head-pitch evidence into a probability of Drowsy using the R-estimated model (STAT-MODELS). | M | T | TEST-DROWSINESS-7 |

#### DISTRACTION — Distraction

> **In plain words:** the app measures which way the head is turned and where the eyes look. It compares that with this person's normal forward position, using a "how unusual is this?" score (the Mahalanobis distance, explained in the [Glossary](../glossary.md)). If the head stays unusually far from normal for long enough, that's Distracted. Both limits come from R.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| DISTRACTION-1 | The system shall estimate head yaw, pitch and roll in degrees on every frame with a visible face. | M | T | TEST-DISTRACTION-1 |
| DISTRACTION-2 | The system shall compute a horizontal and vertical gaze ratio from the iris landmarks. | S | T | TEST-DISTRACTION-2 |
| DISTRACTION-3 | The system shall treat the driver as looking away when the squared Mahalanobis distance of (yaw, pitch, gaze) from the personal forward distribution exceeds the R-supplied χ² threshold, and as Distracted when this lasts longer than the R-supplied minimum duration. | M | T | TEST-DISTRACTION-3 |
| DISTRACTION-4 | Looking away and then back shall produce exactly one Distracted event with start and end times matching the look-away. | M | T | TEST-DISTRACTION-4 |
| DISTRACTION-5 | The system shall assign each event a head-pose category (`Forward`, `Down`, `Side`, `Down/Side`) using category boundaries exported by R (OQ-05). | M | T | TEST-DISTRACTION-5 |

#### PHONE — Phone use

> **In plain words:** seeing a phone is not enough. The phone must be in a hand and near the ear or face for long enough. A phone lying on the desk must never trigger Using Phone.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| PHONE-1 | The system shall detect phones (COCO class *cell phone*) with a detection score, at least 5 times per second (proposed rate). | M | T | TEST-PHONE-1 |
| PHONE-2 | The system shall compute hand–phone overlap and hand–ear and hand–face distances, normalised by face size. | M | T | TEST-PHONE-1 |
| PHONE-3 | The system shall classify Using Phone only when phone–hand and phone–face/ear interaction evidence persists for the R-estimated duration. A phone visible but not handled shall not produce Using Phone. | M | T | TEST-PHONE-1, TEST-PHONE-2 |

#### EATING — Eating

> **In plain words:** food seen near a hand, the hand going to the mouth, and a chewing rhythm together mean Eating. If the hands or mouth are hidden, the app does not guess.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| EATING-1 | The system shall detect food objects (COCO food classes) and compute hand–mouth and object–mouth distances over time, plus chewing periodicity from the MAR. | M | T | TEST-EATING-1 |
| EATING-2 | The system shall classify Eating from these features using the R-trained classifier. | M | T | TEST-EATING-1 |
| EATING-3 | When hands or mouth are occluded, the system shall not force an Eating label; evidence shall be recorded as insufficient. | M | T | TEST-EATING-2 |

#### DRINKING — Drinking

> **In plain words:** a cup or bottle raised to the mouth, usually with the head tilting back, means Drinking. A cup just sitting in view does not.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| DRINKING-1 | The system shall detect cups, bottles and glasses (COCO *cup*, *bottle*, *wine glass*) and compute object–mouth distance and head-pitch change. | M | T | TEST-DRINKING-1 |
| DRINKING-2 | The system shall classify Drinking from these features using the R-trained classifier. | M | T | TEST-DRINKING-1 |
| DRINKING-3 | A cup or bottle in view but not raised to the mouth shall not produce Drinking. | M | T | TEST-DRINKING-1 |

#### CLASSIFY — State classification and events

> **In plain words:** every moment, the app gives a probability for each of the six states (they add up to 100%). It smooths them over time with an HMM (a model that knows behaviours last a while), so the label doesn't flicker. When the face is hidden the state is Unknown, never Normal. Continuous stretches of a risky state become **events** (one event per episode, with a start and an end). "Hysteresis" means it takes a higher probability to start an event than to keep it going, which stops events switching on and off rapidly.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| CLASSIFY-1 | On every frame with a visible face, the system shall compute a probability for each of the six states that sums to 1, smoothed by the HMM forward filter with the R-estimated transition matrix. | M | T | TEST-CLASSIFY-1, TEST-PYTHON-R-MATCH-1 |
| CLASSIFY-2 | The system shall set the state to `Unknown` and record NULL measurements when the face is not visible. It shall never record `Normal` for a frame without a visible face. | M | T | TEST-CLASSIFY-2 |
| CLASSIFY-3 | The displayed primary state shall follow the documented priority Drowsy > Using Phone > Distracted > Drinking > Eating > Normal; all active state flags shall be stored. | M | T | TEST-CLASSIFY-3 |
| CLASSIFY-4 | The system shall segment the state sequence into events, each counted once, with start, end and duration, using R-estimated entry and exit rules (hysteresis). | M | T | TEST-CLASSIFY-4 |
| CLASSIFY-5 | When a session stops during an event, the event shall be closed and flagged `incomplete`. | M | T | TEST-CLASSIFY-5 |

#### SCREEN-WARNING — On-screen warnings

> **In plain words:** when a risky event starts, a clear warning appears quickly. It shows what was detected and why, gets more serious if the behaviour continues (INFO → WARNING → CRITICAL), and does not keep re-alarming for the same event.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| SCREEN-WARNING-1 | When a risky event starts, the system shall show a warning within the latency of SPEED-ALERT. | M | T | TEST-SCREEN-WARNING-1 |
| SCREEN-WARNING-2 | The warning shall show the behaviour, severity and a one-line evidence summary (for example "eyes closed 2.4 s"). | M | D | TEST-SCREEN-WARNING-1 |
| SCREEN-WARNING-3 | Warnings shall escalate INFO → WARNING → CRITICAL by duration and probability, use hysteresis, and observe a cooldown, so one event produces one escalating warning, not repeated alarms. | S | T | TEST-SCREEN-WARNING-2 |
| SCREEN-WARNING-4 | The operator shall be able to acknowledge a warning; acknowledgements shall be logged. | S | T | TEST-SCREEN-WARNING-2 |

#### SOUND-ALERT — Sound

> **In plain words:** an optional chime for the more serious warnings, with a mute button.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| SOUND-ALERT-1 | The system shall play an alert sound for WARNING and CRITICAL when sound is enabled, and shall provide a mute control. | C | T | TEST-SOUND-ALERT-1 |
| SOUND-ALERT-2 | Each alert shall record whether sound was played. | C | T | TEST-SOUND-ALERT-1 |

#### EVENT-LOG — Event logging and export

> **In plain words:** everything is saved in the database: events, about 10 measurement rows per second, and which version of R's rules was used. The brief's 7-column table can be exported as a CSV file. Saving never slows down the live window.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| EVENT-LOG-1 | The system shall record each event with session ID, behaviour, start and end, duration, peak probability, EAR minimum, maximum yaw, head-pose category, reason codes, trigger values and params version (schema `events`). | M | T | TEST-EVENT-LOG-1 |
| EVENT-LOG-2 | The system shall record observations at about 10 Hz (schema `observations`), with NULL for unavailable measures. | M | T | TEST-EVENT-LOG-6 |
| EVENT-LOG-3 | The system shall provide the brief's table with columns `Session_ID`, `Timestamp`, `Behavior`, `EAR`, `Head_Pose`, `Confidence`, `Alert`, including Normal intervals (OQ-03) and a local `HH:MM:SS` timestamp plus `Timestamp_UTC` (OQ-04). | M | T | TEST-EVENT-LOG-1, TEST-EVENT-LOG-2, TEST-EVENT-LOG-4 |
| EVENT-LOG-4 | The system shall export that table as CSV. | M | T | TEST-EVENT-LOG-4 |
| EVENT-LOG-5 | Every session and event shall record the `params_version` in use. | M | T | TEST-EVENT-LOG-5 |
| EVENT-LOG-6 | Database writes shall not block the live window; observations may be written in batches. | M | T | TEST-EVENT-LOG-6 |
| EVENT-LOG-7 | Event labels outside the brief's categories shall be rejected by the database. | M | T | TEST-EVENT-LOG-3 |

#### ANALYSIS — Statistical analysis (R)

> **In plain words:** every analysis the brief lists, done in R from the database, with uncertainty ranges. A *Wilson interval* is a standard confidence interval for a percentage; a *bootstrap interval* estimates uncertainty by re-sampling; a *negative-binomial model* compares counts between sessions of different lengths fairly. All are in the [Glossary](../glossary.md).

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| ANALYSIS-1 | R shall compute the frequency and percentage of each behaviour, both as event counts and as share of valid time, with Wilson intervals. | M | T | TEST-ANALYSIS-1 |
| ANALYSIS-2 | R shall compute the number and duration of Drowsy and Distracted events per session, with median and bootstrap interval, and fit candidate duration distributions. | M | T | TEST-ANALYSIS-2 |
| ANALYSIS-3 | R shall compute the frequency of Using Phone, Eating and Drinking events per valid hour, with Poisson intervals. | M | T | TEST-ANALYSIS-3 |
| ANALYSIS-4 | R shall show time-based patterns: events by minute of session, and a smooth risk curve over elapsed time. | M | T | TEST-ANALYSIS-4 |
| ANALYSIS-5 | R shall show the distribution of confidence for each behaviour. | M | T | TEST-ANALYSIS-5 |
| ANALYSIS-6 | R shall compare sessions by exposure-adjusted event rates (negative-binomial model with offset log(valid hours)). | M | T | TEST-ANALYSIS-6 |
| ANALYSIS-7 | Every analysis shall read the database and be rebuilt by code, with no hand-entered values. | M | I | TEST-BLACK-BOX-2 |

#### ACCURACY — Detection performance (R)

> **In plain words:** how often the system is right, measured per trial against the true labels: accuracy, precision (how many alerts were right), recall (how many real cases were caught), F1, and the confusion matrix (what gets mixed up with what). Uncertainty is computed by re-sampling whole people, because trials from the same person are similar.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| ACCURACY-1 | R shall compute the confusion matrix, accuracy, per-class precision, recall and F1, and macro averages, at trial level. | M | T | TEST-ACCURACY-1, TEST-ACCURACY-2 |
| ACCURACY-2 | R shall give 95% intervals for these metrics by participant-clustered bootstrap. | M | T | TEST-ACCURACY-3 |
| ACCURACY-3 | Trials predicted `Unknown` shall be reported separately, never dropped silently. | M | T | TEST-ACCURACY-1 |

#### DASHBOARD — Live dashboard

> **In plain words:** the optional Shiny dashboard shows the running session live. The camera app must keep working even if R or the dashboard is closed.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| DASHBOARD-1 | Blink Lab shall show the current state, the behaviour detected, the event history and the warning status of the running session. | C | D | TEST-DASHBOARD-1 |
| DASHBOARD-2 | It shall refresh within the time of SPEED-DASHBOARD. | C | T | TEST-DASHBOARD-1 |
| DASHBOARD-3 | The live app shall keep working when R or Blink Lab is not running. | M | T | TEST-DASHBOARD-2 |

#### CONDITIONS — Testing under conditions

> **In plain words:** we test in bright and dim light and from the centre and the side, and report honestly where eating and drinking detection fails.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| CONDITIONS-1 | The evaluation shall cover two lighting levels (bright, dim) and two camera angles (centre, side), with driver movement, balanced across participants. | M | A | TEST-CONDITIONS-1 |
| CONDITIONS-2 | The report shall document where eating and drinking detection fails, with examples and rates. | M | I | TEST-CONDITIONS-2 |

#### SAFETY — Scope and safety

> **In plain words:** everything runs on the laptop, the app says clearly it is not a safety device, and warnings never flash in a harmful way.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| SAFETY-1 | All processing, alerts and storage shall run on the main computer; no external hardware or network service shall be required. | M | I | TEST-SAFETY-1 |
| SAFETY-2 | The app shall state at start-up and in the documents that it is an educational prototype, not a safety device, and must not be used while driving. | M | I | TEST-SAFETY-2 |
| SAFETY-3 | Alerts shall be designed not to startle (no flashing faster than 3 times per second; moderate sound level). | S | I | TEST-SAFETY-2 |

#### STAT-MODELS — Statistically trained detectors

> **In plain words:** the app gets every rule from one params file written by R, checks that the file is valid, and says UNCALIBRATED if it isn't. The Python code must not contain any hand-picked thresholds. R fits the rules on training volunteers (Group T) only.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| STAT-MODELS-1 | The app shall load every threshold, duration, coefficient, transition matrix and calibration map from `params_vX.json`. | M | T | TEST-STAT-MODELS-1 |
| STAT-MODELS-2 | The app shall validate the params file against the JSON Schema and version in the ICD before use. | M | T | TEST-STAT-MODELS-1 |
| STAT-MODELS-3 | If no valid params file is loaded, the app shall run in `UNCALIBRATED` mode, show this clearly, and log it on the session. | M | T | TEST-STAT-MODELS-2 |
| STAT-MODELS-4 | The Python source shall contain no hard-coded detection thresholds or coefficients outside the params loader. | M | I | TEST-STAT-MODELS-3 |
| STAT-MODELS-5 | R shall estimate the parameters from Group T data only, and record the data and code version used. | M | I | TEST-EXPERIMENT-4 |

#### CONFIDENCE — Calibrated confidence

> **In plain words:** the confidence number is adjusted so it can be trusted: of all the times it says 80%, it should be right about 80% of the time. R tries two standard adjustment methods (Platt scaling and isotonic regression) and keeps the better one. We prove it on the test volunteers with a reliability chart and a Brier score.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| CONFIDENCE-1 | R shall fit a probability calibration map (Platt or isotonic, chosen by cross-validated Brier score) on Group T cross-validated predictions, and export it. | M | T | TEST-CONFIDENCE-1 |
| CONFIDENCE-2 | The logged confidence shall be the calibrated probability. | M | T | TEST-CONFIDENCE-1 |
| CONFIDENCE-3 | R shall report a reliability diagram and the Brier score on Group E. | M | T | TEST-CONFIDENCE-2 |

#### FATIGUE-STUDY — Real-fatigue study

> **In plain words:** the app plays a boring 25-minute drive video while monitoring, lets the operator type in a sleepiness rating (KSS, 1–9) every 5 minutes, and runs a 3-minute reaction test (PVT) before and after. R summarises the reaction times.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| FATIGUE-STUDY-1 | The app shall run a fatigue block that plays a monotonous drive video for a configured duration (25 min proposed) while monitoring continues. | M | D | TEST-FATIGUE-STUDY-1 |
| FATIGUE-STUDY-2 | The app shall let the operator record a KSS score (1–9) every 5 minutes, with its time. | M | T | TEST-FATIGUE-STUDY-1 |
| FATIGUE-STUDY-3 | The app shall run a 3-minute PVT-B before and after the fatigue block and record every reaction time and false start. | M | T | TEST-FATIGUE-STUDY-2 |
| FATIGUE-STUDY-4 | R shall compute PVT summaries (median RT, lapses with the threshold as a parameter, OQ-01). | M | T | TEST-FATIGUE-STUDY-3 |

#### EXPERIMENT — Pre-registered staged experiment

> **In plain words:** the app prompts each behaviour in a fairly shuffled order (Latin square) and records when each trial starts and ends. Two annotators label what really happened without seeing the system's guesses. R measures how well they agree (Cohen's kappa). Testing uses only the evaluation volunteers (Group E), with the rules frozen beforehand.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| EXPERIMENT-1 | The Study Runner shall present behaviour prompts in a Latin-square order assigned per participant and record each trial's start and end. | M | T | TEST-EXPERIMENT-1, TEST-EXPERIMENT-2 |
| EXPERIMENT-2 | Annotators shall record labels per trial (annotator A, B, adjudicated), stored separately from predictions. | M | T | TEST-EXPERIMENT-2 |
| EXPERIMENT-3 | R shall compute Cohen's κ between annotators. | M | T | TEST-EXPERIMENT-3 |
| EXPERIMENT-4 | Evaluation shall use only Group E participants, with params frozen before Group E. | M | I | TEST-EXPERIMENT-4 |

#### SIMULATOR — Simulator and power analysis

> **In plain words:** R can generate fake sessions where we know the truth, always the same for the same seed (a starting number for the random generator). Our fitting code must recover the known values, and R uses the simulator to work out how many volunteers we need (power analysis).

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| SIMULATOR-1 | R shall simulate sessions with known true states, matching the `observations` schema, reproducibly from a seed. | M | T | TEST-SIMULATOR-1, TEST-SIMULATOR-2 |
| SIMULATOR-2 | Estimation code shall recover simulated parameters within stated tolerances. | M | T | TEST-SIMULATOR-3, TEST-CALIBRATION-1 |
| SIMULATOR-3 | R shall perform a simulation-based power analysis for H1 and report the required N. | M | T | TEST-SIMULATOR-4 |

#### CALIBRATION — Personal calibration

> **In plain words:** a guided 30-second set-up (look forward, blink, close eyes, look left, right and down). R fits a two-curve model to this person's eye openness, one curve for "open" and one for "closed" (a Gaussian mixture). The personal cut-off is where the curves cross. R also learns their normal head position, and rates the set-up as good enough or not; if not, the app uses the general rules.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| CALIBRATION-1 | The app shall run a guided 30-second calibration: look forward, blink normally, close eyes 3 s, look left, right and down. | M | D | TEST-CALIBRATION-1 |
| CALIBRATION-2 | R shall fit a 2-component Gaussian mixture to the calibration EAR and the forward-pose mean and covariance, and store them in `calibrations`. | M | T | TEST-CALIBRATION-1 |
| CALIBRATION-3 | R shall rate calibration quality (accepted / insufficient) from valid sample count and mixture separation; insufficient calibration falls back to the population threshold and is logged. | M | T | TEST-CALIBRATION-2 |

#### BLACK-BOX — Black Box and trip report

> **In plain words:** for any event, you can replay the 10 seconds before and after, with the thresholds that applied and the reason it fired. R can also produce a report for each session.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| BLACK-BOX-1 | For any event, the app and Blink Lab shall replay the telemetry from 10 s before to 10 s after it, with the thresholds that applied. | S | T | TEST-BLACK-BOX-1 |
| BLACK-BOX-2 | The replay shall show the reason codes and trigger values recorded with the event. | S | T | TEST-BLACK-BOX-1 |
| BLACK-BOX-3 | R shall render a per-session trip report (Quarto, parameterised by session ID). | S | T | TEST-BLACK-BOX-2 |

#### CHALLENGE — Challenge Mode

> **In plain words:** the professor acts out a behaviour, and the system locks its guess before the operator enters the truth, so it can't cheat. R then updates the score with an exact confidence interval (Clopper–Pearson, reliable even with few tries) and a Bayesian accuracy curve (Beta-binomial) that narrows with each try.

| ID | Requirement | Pri | Ver | Tests |
|---|---|---|---|---|
| CHALLENGE-1 | Challenge Mode shall time a trial, record the system's prediction, then ask the operator for the true behaviour. The truth shall be entered after the prediction is locked. | S | T | TEST-CHALLENGE-3 |
| CHALLENGE-2 | R shall update the confusion matrix and an exact Clopper–Pearson interval after each trial. | S | T | TEST-CHALLENGE-1 |
| CHALLENGE-3 | R shall update and display a Beta-binomial posterior for accuracy after each trial. | S | T | TEST-CHALLENGE-2 |

### 3.3 Performance requirements

See SPEED-FPS, SPEED-ALERT, SPEED-DASHBOARD and SPEED-REPORT in `requirements.md` and the quality scenarios in [NFR](16-non-functional-requirements.md). Tests TEST-SPEED-1 to TEST-SPEED-4.

### 3.4 Logical database requirements

See the [Database Design](../04-design/20-database-design.md): entities, keys, NULL meanings, retention.

### 3.5 Software system attributes

Reliability, privacy, maintainability, portability and usability are specified as quality scenarios in [NFR](16-non-functional-requirements.md).

## 4. Verification

Every requirement above names its test cases; the [RTM](17-traceability-matrix.md) shows coverage, and the [Master Test Plan](../06-verification/33-master-test-plan.md) says how and when they run.

## 5. Appendix: requirement count

| Group | Sub-requirements |
|---|---|
| every brief requirement | 58 |
| CONDITIONS, SAFETY | 5 |
| every extra feature | 28 |
| External interfaces | 8 |
| **Total** | **99** |
