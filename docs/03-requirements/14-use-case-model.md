# Use-Case Model

| | |
|---|---|
| Document ID | BLK-DOC-14 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Whole team |
| Related | [SRS](13-software-requirements-specification.md), [User Stories](15-user-stories.md), [Study Protocol](../05-research/27-study-protocol.md), [RTM](17-traceability-matrix.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; fully dressed use cases (Cockburn style) |

---

## 1. Actors

| Actor | Type | Description |
|---|---|---|
| Participant | Primary, human | The person monitored (the "driver"). Seated, facing the camera. |
| Operator | Primary, human | Team member who runs Blink Live during a session. |
| Annotator | Primary, human | Team member who labels trials. |
| Statistician | Primary, human | Team member who runs `blinkstats`. |
| Professor | Primary, human | The evaluator; views results; takes part in Challenge Mode. |
| Webcam | Secondary, device | Supplies frames. |
| R runtime | Secondary, system | Runs `blinkstats` (calibration, training, analysis). |

## 2. Use-case diagram

```mermaid
flowchart LR
  P((Participant))
  O((Operator))
  A((Annotator))
  S((Statistician))
  PR((Professor))
  CAM[[Webcam]]
  RR[[R runtime]]

  subgraph Blink
    UC01([UC-01 Run a monitoring session])
    UC02([UC-02 Calibrate a driver])
    UC03([UC-03 Run the staged trial block])
    UC04([UC-04 Run the fatigue block])
    UC05([UC-05 Take the PVT-B])
    UC06([UC-06 Annotate trials])
    UC07([UC-07 Train models and export params])
    UC08([UC-08 Watch the live dashboard])
    UC09([UC-09 Investigate an incident])
    UC10([UC-10 Run Challenge Mode])
    UC11([UC-11 Generate a trip report])
    UC12([UC-12 Export the brief table])
    UC13([UC-13 Run the study analysis])
  end

  O --> UC01
  P --> UC01
  CAM --> UC01
  P --> UC02
  O --> UC02
  UC02 --> RR
  O --> UC03
  P --> UC03
  O --> UC04
  P --> UC04
  P --> UC05
  A --> UC06
  S --> UC07
  UC07 --> RR
  PR --> UC08
  O --> UC08
  O --> UC09
  PR --> UC09
  PR --> UC10
  O --> UC10
  S --> UC11
  O --> UC12
  S --> UC13
  UC13 --> RR

  UC03 -. includes .-> UC01
  UC04 -. includes .-> UC01
  UC10 -. includes .-> UC01
  UC01 -. extends with .-> UC02
```

## 3. Use-case summary

| ID | Name | Primary actor | Goal | Requirements |
|---|---|---|---|---|
| UC-01 | Run a monitoring session | Operator | Monitor a participant live and log everything | MONITORING, DROWSINESS, DISTRACTION, PHONE, EATING, DRINKING, CLASSIFY, SCREEN-WARNING, SOUND-ALERT, EVENT-LOG, DASHBOARD-3, STAT-MODELS |
| UC-02 | Calibrate a driver | Participant | Personal baseline for eyes and head | CALIBRATION, DROWSINESS-4, DISTRACTION-3 |
| UC-03 | Run the staged trial block | Operator | Labelled trials in Latin-square order | EXPERIMENT, CONDITIONS |
| UC-04 | Run the fatigue block | Operator | Monitor during a monotonous drive with KSS ratings | FATIGUE-STUDY |
| UC-05 | Take the PVT-B | Participant | Reaction-time measure of fatigue | FATIGUE-STUDY |
| UC-06 | Annotate trials | Annotator | Ground-truth labels | EXPERIMENT |
| UC-07 | Train models and export params | Statistician | `params_vN.json` from Group T | STAT-MODELS, CONFIDENCE, CALIBRATION |
| UC-08 | Watch the live dashboard | Professor | See state and history live | DASHBOARD |
| UC-09 | Investigate an incident | Operator | See why an alert fired | BLACK-BOX |
| UC-10 | Run Challenge Mode | Professor | Test the system and see it scored | CHALLENGE |
| UC-11 | Generate a trip report | Statistician | A report for one session | BLACK-BOX |
| UC-12 | Export the brief table | Operator | The brief's 7-column CSV | EVENT-LOG |
| UC-13 | Run the study analysis | Statistician | Results for ANALYSIS, ACCURACY, H1–H4 | ANALYSIS, ACCURACY, CONFIDENCE, FATIGUE-STUDY, EXPERIMENT, SIMULATOR |

## 4. Fully dressed use cases

### UC-01 Run a monitoring session

| Field | Content |
|---|---|
| Primary actor | Operator |
| Stakeholders | Participant (privacy, comfort); Professor (evidence) |
| Preconditions | App installed; camera connected; participant consented (for study sessions); params file present or UNCALIBRATED accepted |
| Trigger | Operator chooses "Start session" |
| Postconditions (success) | A `sessions` row with start/end, observations at ~10 Hz, events and alerts stored; no video stored unless consented |
| Postconditions (failure) | Session closed with an end time; open events flagged incomplete |

**Main success scenario:**
1. The operator enters the participant code, session type and conditions (lighting, camera angle).
2. The system loads and validates the params file and shows its version.
3. The system opens the camera and shows the live view with the state card.
4. For each frame, the system measures features, updates state probabilities, and shows the primary state.
5. When a risky event starts, the system opens an event and shows a warning (and plays a sound if enabled).
6. When the event ends, the system closes it and clears or downgrades the warning.
7. The operator chooses "Stop session"; the system closes open events, writes the end time and valid seconds.

**Extensions:**
- 2a. Params file missing or invalid: the system enters UNCALIBRATED mode, shows a banner, and records it on the session.
- 3a. Camera unavailable: the system shows "Camera not available", offers retry and camera selection; no crash (MONITORING-4).
- 4a. Face not visible: the state shows Unknown; measures are NULL; time is not valid (CLASSIFY-2).
- 4b. Frame rate drops below target: the system logs the FPS; YOLO cadence is reduced per configuration.
- 5a. The participant is not calibrated: the population threshold is used; the event records it.
- *a. The app crashes: on restart, the last session is closed with its last observation time and open events flagged incomplete.

**Special requirements:** SPEED-FPS, SPEED-ALERT; no network use.

### UC-02 Calibrate a driver

| Field | Content |
|---|---|
| Primary actor | Participant (guided by the operator) |
| Preconditions | A session of type `calibration` is open; face visible |
| Trigger | Operator chooses "Calibrate" |
| Postconditions | A `calibrations` row with GMM parameters, threshold, forward-pose mean and covariance, quality; personal params active |

**Main success scenario:**
1. The system shows the steps, each with a countdown: look at the road (8 s); blink normally (8 s); close your eyes (3 s); look at the left mirror, right mirror, down at a phone position (3 s each).
2. The system records observations for each step, tagged with the step name.
3. The system calls the R calibration entry point via `Rscript` with the session ID.
4. R fits the 2-component GMM on EAR and the forward-pose distribution, rates the quality, writes the `calibrations` row and a personal params section.
5. The system loads the personal parameters and shows "Calibration accepted" with the EAR plot.

**Extensions:**
- 2a. The face is lost for a step: the step repeats.
- 4a. Quality insufficient: the system shows "Calibration insufficient", offers to repeat; if declined, it uses the population threshold and records it (CALIBRATION-3).
- 4b. R fails or is not installed: the system shows the error, keeps the population threshold, and logs it.

### UC-03 Run the staged trial block

| Field | Content |
|---|---|
| Primary actor | Operator |
| Preconditions | Participant calibrated; Latin-square order assigned for the participant code; props ready |
| Trigger | Operator chooses "Start staged block" |
| Postconditions | One `trials` row per prompt with instructed behaviour, start, end and order index |

**Main success scenario:**
1. The system shows the next prompt from the participant's order (for example "Drink from the bottle").
2. The operator says "go"; the system records the trial start.
3. The participant performs the behaviour for the trial duration (protocol).
4. The system records the trial end and returns to Normal for a rest gap.
5. Steps 1–4 repeat for all 6 behaviours × 3 repetitions, under the assigned lighting and camera condition.
6. The system shows a summary of trials recorded.

**Extensions:**
- 3a. The participant did something else (for example, dropped the cup): the operator marks the trial "deviation" with a note; it stays in the data for annotation.
- *a. The participant asks to stop: the block ends; trials so far are kept (unless consent is withdrawn).

### UC-04 Run the fatigue block

| Field | Content |
|---|---|
| Primary actor | Operator |
| Preconditions | Staged block finished; PVT-B pre done; drive video available |
| Trigger | Operator chooses "Start fatigue block" |
| Postconditions | A `fatigue` session with observations and events; KSS rows every 5 minutes |

**Main success scenario:**
1. The system plays the drive video full screen with monitoring running and warnings shown only as a small indicator (protocol: alerts do not wake the participant during the block, OQ-07 note).
2. Every 5 minutes the system prompts the operator, who asks the participant for a KSS rating aloud and enters it.
3. After the configured duration, the video ends and the session closes.

**Extensions:**
- 2a. The operator misses a prompt: the system keeps the prompt visible; the late time is recorded.
- *a. The participant falls asleep deeply or feels unwell: the operator stops the block; the reason is noted.

### UC-05 Take the PVT-B

| Field | Content |
|---|---|
| Primary actor | Participant |
| Preconditions | Session open; phase (pre/post) selected |
| Trigger | Operator chooses "Start PVT" |
| Postconditions | One `pvt` row per stimulus with reaction time or false start |

**Main success scenario:**
1. The system shows instructions and a practice stimulus.
2. For 3 minutes, a stimulus appears after a random interval (protocol); the participant presses the key.
3. The system records each reaction time in milliseconds; presses before the stimulus are false starts.
4. The system shows "Done" (no score, to avoid influencing motivation).

### UC-06 Annotate trials

| Field | Content |
|---|---|
| Primary actor | Annotator |
| Preconditions | Trials recorded; annotation guidelines read |
| Trigger | Annotator opens the annotation form for a session |
| Postconditions | `label_a` or `label_b` set for each trial; disagreements adjudicated into `true_label` |

**Main success scenario:**
1. The form lists the session's trials with instructed behaviour, times, operator notes, and (if consented) a short clip.
2. The annotator selects the observed behaviour for each trial (one of the six, or Unknown).
3. The system saves the label under the annotator's slot (A or B), blind to the other annotator and to predictions.
4. When both labels exist, disagreements are listed for adjudication; the adjudicated label is stored as `true_label`.

### UC-07 Train models and export params

| Field | Content |
|---|---|
| Primary actor | Statistician |
| Preconditions | Group T sessions and labels in the database |
| Trigger | Statistician runs the training script |
| Postconditions | `models/params_vN.json` valid against the schema; training report with LOPO-CV results |

**Main success scenario:**
1. R loads Group T data only and checks that no Group E participant is included.
2. R fits the population EAR threshold, drowsiness model, distraction rule parameters, CUSUM limits, classifier, HMM transition matrix and probability calibration (Methods Spec).
3. R evaluates with leave-one-participant-out cross-validation and writes a training report.
4. R writes `params_vN.json` with the version, data hash and code commit, and validates it against the schema.
5. The statistician commits the params file through a pull request and records the version in `decisions.md`.

**Extensions:**
- 1a. A Group E code is found: training stops with an error.
- 2a. A model fails to converge: R uses the pre-specified fallback and records it.

### UC-08 Watch the live dashboard

1. The viewer opens Blink Lab (Live tab).
2. Blink Lab polls the database every second and shows the current state, probabilities, warning status and the event history of the running session.
3. If no session is running, it shows the last session's summary.

**Extension:** the database is locked or missing: Blink Lab shows "No data" without crashing; the live app is unaffected (DASHBOARD-3).

### UC-09 Investigate an incident

1. The operator or professor clicks an event in the event list (Blink Live) or the Black Box tab (Blink Lab).
2. The system shows the telemetry from 10 s before to 10 s after the event: EAR, PERCLOS, yaw, pitch, gaze, object scores, state probabilities, with the thresholds that applied.
3. The system shows the reason codes and the trigger values, for example "eyes closed 2.4 s; EAR 0.14 vs personal threshold 0.21".
4. The viewer can step through the replay with a cursor.

### UC-10 Run Challenge Mode

1. The operator opens Challenge Mode; the professor sits in front of the camera (quick calibration first).
2. The professor secretly chooses one of the six behaviours and performs it when the timer starts.
3. The system detects and locks its prediction and latency.
4. The operator enters the true behaviour (the professor tells them), only after the prediction is locked.
5. R updates the confusion matrix, the Clopper–Pearson interval and the Beta posterior; the screen shows the updated curve.
6. Steps 2–5 repeat as long as the professor wishes; results are labelled "demo score, not the study result".

### UC-11 Generate a trip report

1. The statistician runs the Quarto trip report with a session ID.
2. R reads the session and renders: summary, timeline with events, event table, per-behaviour counts and durations, PERCLOS curve, calibration used, params version.

### UC-12 Export the brief table

1. The operator chooses "Export brief CSV" for one or more sessions.
2. The system writes the CSV from `brief_export` with the brief's columns (EVENT-LOG-3).

### UC-13 Run the study analysis

1. The statistician runs the analysis pipeline after Group E annotation is complete.
2. R computes every analysis in the SAP in order, saving tables and figures.
3. The Quarto paper renders from those outputs.
4. Deviations from the SAP are listed automatically from a deviations log.
