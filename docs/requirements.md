# Requirements

Every spec links to the IDs below, and every test names the ID it checks (`test_f10_...` in Python,
`test_that("F10: ...")` in R). A spec never rewords a requirement. If a task needs a requirement
that is missing or unclear, the task stops and the team decides (record the decision in `decisions.md`).

**Sources.** `F` and `Q` IDs come from the university brief (`reference/university-brief.pdf`). The
numbering follows the traceability table in `reference/sentinel-blueprint-v1.docx` §3. `X` IDs are our
own additions from `PROJECT_PLAN.md` §1. `NFR-PERF` targets are proposed and not yet measured.

**Status.** Drafted 2026-11-23; the team has not confirmed it yet.

## Required by the brief

| ID | Requirement | Source |
|---|---|---|
| F01 | Real-time monitoring from a webcam connected directly to the laptop or desktop; start and stop a session | Brief p.1, objective 1 |
| F02 | Detect drowsiness from prolonged eye closure and repeated blinking (EAR where appropriate) | Brief p.1, objective 2 |
| F03 | Detect distraction from head orientation and looking away from the road | Brief p.1, objective 3 |
| F04 | Detect mobile-phone use: a phone and/or phone-use behaviour near the face or hands | Brief p.1, objective 4 |
| F05 | Recognise eating where visually observable | Brief p.1, objective 5 |
| F06 | Recognise drinking where visually observable | Brief p.1, objective 5 |
| F07 | Classify the driver's state as Normal, Drowsy, Distracted, Using Phone, Eating or Drinking | Brief p.2, objective 6 |
| F08 | Show a clear on-screen warning when a risky behaviour is detected | Brief p.2, objective 7 |
| F09 | Optional audible alert through the computer's audio output | Brief p.1–2 |
| F10 | Record each detection event with timestamp, behaviour, confidence and session ID (the brief's 7-column structure: Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert) | Brief p.2, objective 8 and table |
| F11 | Statistical analysis: behaviour frequency and percentage; number and duration of drowsy and distraction events per session; phone, eating and drinking frequency; time-based patterns; confidence distribution per behaviour; session comparison | Brief p.2, "Expected Analysis" |
| F12 | Accuracy, precision, recall and confusion matrix on labelled test data | Brief p.3 |
| F13 | Optional real-time dashboard: current state, detected behaviour, event history, warning status | Brief p.3 |
| Q01 | Test under different lighting, camera positions and driver movements; document the limits of eating and drinking detection | Brief p.3, implementation notes |
| Q02 | Software only, on the main computer; an educational prototype that must not distract a driver or replace safe driving | Brief p.1 and p.3 |

## Our additions (the "stand out" features)

| ID | Requirement | Plan section |
|---|---|---|
| X01 | Statistically trained detectors: every data-driven threshold, coefficient and matrix is estimated in R and loaded by Python from `models/params_vX.json` | §1 P1, §3 |
| X02 | Calibrated confidence: the logged confidence is a calibrated probability, shown with a reliability diagram and Brier score | §1 P2, §3 |
| X03 | Real-fatigue validation study: KSS ratings, a pre/post PVT and a monotonous-drive block | §1 P3, §6 |
| X04 | Pre-registered staged accuracy experiment with participant-held-out evaluation | §1 P4, §5B, §6 |
| X05 | Monte-Carlo driver simulator and simulation-based power analysis | §1 P5, §5C |
| X06 | Personal calibration wizard with a mixture-model threshold | §1 P6, §3 |
| X07 | Explainable Black Box incident replay and a per-trip Quarto report | §1 P7, §7 |
| X08 | Professor Challenge Mode with an exact interval and a live Beta-binomial posterior | §1 P8, §8 |

## Performance targets (proposed, none measured)

| ID | Measure | Proposed target |
|---|---|---|
| NFR-PERF-01 | Processing rate of the live app on the demo laptop | 15 frames per second or more |
| NFR-PERF-02 | Time from the evidence crossing a threshold to the on-screen warning | Under 500 ms at p95 |
| NFR-PERF-03 | Refresh of the live Shiny dashboard | Within 1 second of the database write |
| NFR-PERF-04 | Full rebuild of the paper and reports (`quarto render`) | Under 5 minutes |
