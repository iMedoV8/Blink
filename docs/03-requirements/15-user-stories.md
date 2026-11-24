# User Stories & Acceptance Criteria

| | |
|---|---|
| Document ID | BLK-DOC-15 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Whole team |
| Related | [SRS](13-software-requirements-specification.md), [Use cases](14-use-case-model.md), [WBS](../02-planning/07-work-breakdown-structure.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |

---

## 1. How stories are used

Each story is a candidate spec-kit feature, or part of one. Priority uses MoSCoW: **M**ust, **S**hould, **C**ould, **W**on't (this time). Size is a relative estimate in points (1, 2, 3, 5, 8). Acceptance criteria are in Gherkin (Given / When / Then) and become test cases.

## 2. Backlog by epic

### Epic E1 — Live monitoring (WBS 1.2, 1.3)

| ID | Story | Pri | Size | Requirements | UC |
|---|---|---|---|---|---|
| US-01 | As an operator, I want to start and stop a session for a participant code, so that every recording is identified and timed. | M | 2 | MONITORING-2 | UC-01 |
| US-02 | As an operator, I want a clear message and a retry when the camera fails, so that a session is not lost. | M | 2 | MONITORING-4 | UC-01 |
| US-03 | As an operator, I want to see the live video with optional overlays, so that I can check tracking quality. | S | 2 | MONITORING-6 | UC-01 |
| US-04 | As a participant, I want my eye closure tracked, so that drowsiness is detected. | M | 5 | DROWSINESS-1 to DROWSINESS-5 | UC-01 |
| US-05 | As a participant, I want my head and gaze tracked, so that looking away is detected. | M | 5 | DISTRACTION-1 to DISTRACTION-5 | UC-01 |
| US-06 | As an operator, I want phone use detected only when the phone is used, so that a phone on the table does not raise alarms. | M | 5 | PHONE-1 to PHONE-3 | UC-01 |
| US-07 | As an operator, I want eating and drinking attempted where visible, so that the brief's categories are covered. | M | 8 | EATING, DRINKING | UC-01 |
| US-08 | As an operator, I want the state shown as Unknown when the face is hidden, so that missing data is never called Normal. | M | 1 | CLASSIFY-2 | UC-01 |
| US-09 | As an operator, I want one event per episode with start and end, so that counts and durations are right. | M | 3 | CLASSIFY-4, CLASSIFY-5 | UC-01 |

### Epic E2 — Warnings (WBS 1.3.4)

| ID | Story | Pri | Size | Requirements | UC |
|---|---|---|---|---|---|
| US-10 | As a participant, I want a clear on-screen warning within half a second, so that I notice risky behaviour. | M | 3 | SCREEN-WARNING-1, SCREEN-WARNING-2 | UC-01 |
| US-11 | As a participant, I want a warning that escalates once instead of beeping repeatedly, so that I am not annoyed or startled. | S | 3 | SCREEN-WARNING-3, SAFETY-3 | UC-01 |
| US-12 | As an operator, I want to mute sound and acknowledge warnings, so that I control the session. | C | 1 | SCREEN-WARNING-4, SOUND-ALERT | UC-01 |

### Epic E3 — Data and export (WBS 1.3.1)

| ID | Story | Pri | Size | Requirements | UC |
|---|---|---|---|---|---|
| US-13 | As the professor, I want the event data in the brief's 7-column format, including Normal intervals, so that I can check it against the brief. | M | 2 | EVENT-LOG-3, EVENT-LOG-4 | UC-12 |
| US-14 | As a statistician, I want every session and event to carry its params version, so that results are reproducible. | M | 1 | EVENT-LOG-5 | UC-01 |
| US-15 | As an operator, I want logging that never freezes the live window, so that detection stays real-time. | M | 2 | EVENT-LOG-6 | UC-01 |

### Epic E4 — Statistical engine (WBS 1.3.2, 1.3.3, 1.4.3, 1.4.4)

| ID | Story | Pri | Size | Requirements | UC |
|---|---|---|---|---|---|
| US-16 | As a statistician, I want to export all detection parameters from R as one validated JSON file, so that the app has no hand-tuned numbers. | M | 3 | STAT-MODELS-1, STAT-MODELS-2 | UC-07 |
| US-17 | As an operator, I want the app to say UNCALIBRATED when params are missing, so that nobody mistakes guesses for calibrated output. | M | 1 | STAT-MODELS-3 | UC-01 |
| US-18 | As a participant, I want a 30-second calibration, so that the thresholds fit my face. | M | 5 | CALIBRATION | UC-02 |
| US-19 | As the professor, I want the confidence to be a calibrated probability, so that 0.8 means right about 80% of the time. | M | 5 | CONFIDENCE | UC-07, UC-13 |
| US-20 | As a statistician, I want the HMM filter in Python to match the R reference exactly, so that the deployed model is the trained model. | M | 2 | CLASSIFY-1 | UC-07 |

### Epic E5 — Study (WBS 1.3.6, 1.5)

| ID | Story | Pri | Size | Requirements | UC |
|---|---|---|---|---|---|
| US-21 | As an operator, I want the app to prompt behaviours in each participant's Latin-square order and log trial times, so that trials are balanced and labelled. | M | 5 | EXPERIMENT-1 | UC-03 |
| US-22 | As an operator, I want a fatigue block with the drive video and KSS prompts every 5 minutes, so that real fatigue is measured. | M | 3 | FATIGUE-STUDY-1, FATIGUE-STUDY-2 | UC-04 |
| US-23 | As a participant, I want a short reaction-time test before and after, so that my fatigue is measured objectively. | M | 3 | FATIGUE-STUDY-3 | UC-05 |
| US-24 | As an annotator, I want a form that shows each trial and records my label blind to others, so that ground truth is independent. | M | 3 | EXPERIMENT-2 | UC-06 |

### Epic E6 — Statistics in R (WBS 1.4)

| ID | Story | Pri | Size | Requirements | UC |
|---|---|---|---|---|---|
| US-25 | As the professor, I want every analysis the brief lists, with intervals, so that the statistics are complete. | M | 8 | ANALYSIS | UC-13 |
| US-26 | As the professor, I want accuracy, precision, recall, F1 and a confusion matrix with participant-level intervals, so that I can judge reliability. | M | 5 | ACCURACY | UC-13 |
| US-27 | As a statistician, I want a simulator with known truth, so that I can test every analysis before real data exists. | M | 5 | SIMULATOR-1, SIMULATOR-2 | UC-13 |
| US-28 | As a statistician, I want a simulation-based power analysis, so that we recruit enough participants. | S | 5 | SIMULATOR-3 | UC-13 |

### Epic E7 — Explainability and showcase (WBS 1.6, 1.7.2)

| ID | Story | Pri | Size | Requirements | UC |
|---|---|---|---|---|---|
| US-29 | As the professor, I want to click an alert and see why it fired, so that I trust or question it. | S | 5 | BLACK-BOX-1, BLACK-BOX-2 | UC-09 |
| US-30 | As a statistician, I want a one-command trip report per session, so that each session is summarised reproducibly. | S | 3 | BLACK-BOX-3 | UC-11 |
| US-31 | As the professor, I want to test the system myself and see it scored live, so that the claims are checkable. | S | 5 | CHALLENGE | UC-10 |
| US-32 | As the professor, I want a live dashboard, so that I see the state and history while the session runs. | C | 3 | DASHBOARD | UC-08 |
| US-33 | Predict a drowsy event 15 s ahead (Predictive Risk Radar). | W | 8 | — (stretch) | — |

## 3. Acceptance criteria (Gherkin)

```gherkin
Feature: Drowsiness detection (US-04)

  Scenario: An ordinary blink is not a drowsy event            # DROWSINESS-5, TEST-DROWSINESS-5
    Given a calibrated participant
    When the participant blinks once normally
    Then a blink is recorded with its duration
    And no Drowsy event is opened

  Scenario: Prolonged eye closure opens one Drowsy event        # DROWSINESS-4, TEST-DROWSINESS-4
    Given a calibrated participant
    When the participant closes their eyes longer than the R-estimated closure duration
    Then exactly one Drowsy event is opened
    And a warning is shown within the SPEED-ALERT latency
    And when the eyes open the event is closed with its duration
```

```gherkin
Feature: Phone use (US-06)

  Scenario: Phone on the table is not phone use                 # PHONE-3, TEST-PHONE-1
    Given a phone lies visible on the desk
    And the participant does not touch it for 30 seconds
    Then no Using Phone event is recorded

  Scenario: Phone held to the ear is phone use                  # PHONE-3, TEST-PHONE-2
    Given the participant holds the phone to their ear
    When the interaction lasts longer than the R-estimated duration
    Then one Using Phone event is recorded
```

```gherkin
Feature: Missing face (US-08)

  Scenario: Face hidden                                          # CLASSIFY-2, TEST-CLASSIFY-2
    Given a session is running
    When the participant covers their face with both hands
    Then the state is Unknown
    And EAR, yaw and pitch are stored as NULL
    And the time is not counted as valid time
```

```gherkin
Feature: Params file (US-16, US-17)

  Scenario: Valid params                                        # STAT-MODELS-2, TEST-STAT-MODELS-1
    Given models/params_v1.json is valid against the schema
    When the app starts
    Then the params version is shown and recorded on the session

  Scenario: Missing or invalid params                           # STAT-MODELS-3, TEST-STAT-MODELS-2
    Given no valid params file
    When the app starts
    Then an UNCALIBRATED banner is shown
    And the session records params_version as "UNCALIBRATED"
```

```gherkin
Feature: Brief export (US-13)

  Scenario: Export matches the brief's columns                   # EVENT-LOG-3, TEST-EVENT-LOG-1
    Given a session with a Drowsy event with an alert and a Normal interval
    When I export the brief CSV
    Then the columns are Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert, Timestamp_UTC
    And the Drowsy row has Alert "ON"
    And the Normal row has Alert "OFF"
```

```gherkin
Feature: Challenge Mode (US-31)

  Scenario: Truth is entered after the prediction                # CHALLENGE-1, TEST-CHALLENGE-3
    Given Challenge Mode is open
    When the professor performs a behaviour
    Then the system locks its prediction before the truth field is enabled
    And after the truth is entered the accuracy posterior is updated
```

```gherkin
Feature: Calibration (US-18)

  Scenario: Calibration accepted                                 # CALIBRATION-2, TEST-CALIBRATION-1
    Given a participant completes all calibration steps with a visible face
    When R fits the calibration
    Then a calibrations row is stored with quality "accepted"
    And the personal threshold is used for the rest of the session

  Scenario: Calibration insufficient                             # CALIBRATION-3, TEST-CALIBRATION-2
    Given the eyes-closed step had too few valid samples
    When R fits the calibration
    Then quality is "insufficient"
    And the population threshold is used and recorded
```
