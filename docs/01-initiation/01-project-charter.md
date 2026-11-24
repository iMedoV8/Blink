# Project Charter

| | |
|---|---|
| Document ID | BLK-DOC-01 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team; course instructor (informed) |
| Related | [Vision & Scope](02-vision-and-scope.md), [requirements.md](../requirements.md), [PROJECT_PLAN.md](../PROJECT_PLAN.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |

---

## 1. Project identification

| Item | Value |
|---|---|
| Project name | **Blink** (decision D-007; formerly "SENTINEL AI") |
| Course | Advanced Statistics `[TEAM TO FILL: course code and term]` |
| Institution | `[TEAM TO FILL]` |
| Sponsor / evaluator | Course instructor `[TEAM TO FILL: name]` |
| Team | 3–4 students (D-004), roles in [Stakeholder Register](04-stakeholder-register.md) |
| Repository | GitHub `iMedoV8/Blink` (private) |
| Charter date | 2026-11-23 |

## 2. Purpose and justification

The university brief asks every student team to build a webcam-based driver-monitoring prototype that detects drowsiness, distraction, phone use, eating and drinking, warns the driver, logs events, and analyses the logs statistically (brief p.1–3).

Blink meets every part of the brief. It also makes the project a genuine **Advanced Statistics** project: every detection rule is a statistical model estimated in R (D-002), every confidence score is a calibrated probability, and the system is tested in a pre-registered study that includes real fatigue (D-003). The aim is a project that a statistics examiner can challenge and that answers with evidence.

## 3. Objectives

Each objective is specific and measurable, and names the requirements it serves (IDs in [requirements.md](../requirements.md)).

| # | Objective | Measure of success | Requirements |
|---|---|---|---|
| O1 | Deliver a live monitor that classifies all six required states from a laptop webcam and warns on screen and by sound | All six states demonstrated live in controlled conditions; warnings shown; sound optional | MONITORING, DROWSINESS, DISTRACTION, PHONE, EATING, DRINKING, CLASSIFY, SCREEN-WARNING, SOUND-ALERT, SAFETY |
| O2 | Log every detection in a structured database and export the brief's 7-column table | `brief_export` reproduces the brief's table format from real sessions | EVENT-LOG |
| O3 | Produce every statistical analysis the brief lists, computed in R | Each analysis in brief p.2 rendered from real logs with denominators and intervals | ANALYSIS, ACCURACY |
| O4 | Replace hand-picked thresholds with statistical models estimated in R | No hard-coded threshold in Python; all parameters loaded from `params_vX.json` | STAT-MODELS, CALIBRATION |
| O5 | Make the confidence score a calibrated probability | Reliability diagram and Brier score reported on held-out participants | CONFIDENCE |
| O6 | Evaluate the system in a pre-registered study with held-out participants, including a real-fatigue block | Pre-registration frozen before Group E; results reported with participant-clustered intervals | FATIGUE-STUDY, EXPERIMENT, CONDITIONS |
| O7 | Justify the sample size by simulation | Simulation-based power analysis in the SAP | SIMULATOR |
| O8 | Explain every alert and make the demo interactive | Black Box replay of any event; Challenge Mode with a live posterior | BLACK-BOX, CHALLENGE, DASHBOARD |
| O9 | Keep the live app fast enough to be useful | ≥ 15 FPS and alert latency < 500 ms p95 on the demo laptop (proposed) | SPEED-FPS, SPEED-ALERT |

## 4. Scope

**In scope.** The desktop app, the R statistics package, the Shiny dashboard, the Quarto report and paper, the two-part study (staged + fatigue) with consenting volunteers, and all the documents in this folder. Details: [Vision & Scope](02-vision-and-scope.md) §4.

**Out of scope.** Real driving or road trials; certified safety claims; crash prediction; medical diagnosis; embedded hardware; collecting identifiable video beyond what consent allows; any cloud service.

## 5. Deliverables

1. Blink Live, the Python desktop app (detection, alerts, logging, calibration, PVT, KSS, Challenge Mode).
2. `blinkstats`, the R package (simulator, calibration, model training, parameter export, every analysis).
3. Blink Lab, the R Shiny dashboard.
4. The Quarto research paper, per-trip reports and project website.
5. The anonymised study dataset export and its datasheet.
6. This documentation suite, including the pre-registration.
7. The final demo and presentation.

## 6. Milestones

The project has no fixed deadline (D-004); milestones are ordered by dependency. Proposed durations are in the [SPMP](../02-planning/06-project-management-plan.md).

| # | Milestone | Exit evidence |
|---|---|---|
| M0 | Documentation suite approved | All documents *Reviewed*; open questions OQ-01–OQ-15 answered |
| M1 | Sensing MVP | All six states attempted live; brief CSV exported |
| M2 | R foundation | Every brief analysis renders on simulated and real logs |
| M3 | Models trained on Group T | `params_v1.json` exported; LOPO-CV report |
| M4 | Statistical engine in the app | No hard-coded thresholds; posterior bars live |
| M5 | Pre-registration frozen | SAP signed off with simulation-based N |
| M6 | Main study complete | Group E data collected; κ computed |
| M7 | Analysis and outputs | Paper, Shiny lab and reports rebuilt by one command |
| M8 | Demo ready | Two full dry runs; fallback tested |

## 7. Success criteria

The project succeeds when:
1. Every requirement every brief requirement and CONDITIONS, SAFETY is demonstrated and traced to a passing test ([RTM](../03-requirements/17-traceability-matrix.md)).
2. The study runs as pre-registered, and its results (including failures) are reported with intervals and participant counts.
3. Every number in the paper is rebuilt from the database by code.
4. The demo runs live, and a fallback exists if the camera fails.

## 8. Constraints

- **Language rule:** R performs every statistical and mathematical estimate; Python does real-time sensing (D-001, D-002).
- **Hardware:** one laptop with a webcam; no embedded device (brief p.1).
- **People:** 3–4 students, part-time.
- **Ethics:** human participants require consent and the university's ethics route (OQ-09).
- **Cost:** zero budget; free and open-source tools only.
- **Python 3.11 or 3.12** (MediaPipe does not support 3.14).

## 9. Assumptions

- The university allows a small study with student volunteers once its ethics route is followed.
- A consumer laptop can run face landmarks at ≥ 15 FPS and object detection at about 5 Hz on CPU (to verify: [Feasibility Study](03-feasibility-study.md)).
- Enough volunteers can be recruited for the power analysis's N (OQ-13).

## 10. High-level risks

Full register: [Risk Management Plan](../02-planning/08-risk-management-plan.md).

| Risk | Response |
|---|---|
| Eating and drinking are hard to detect reliably | Interaction features over time; honest reporting of limits (CONDITIONS) |
| Too few participants for the planned tests | Power analysis first; narrow the claims if needed |
| Ethics approval delays recruitment | Ask the instructor early (OQ-09); build and test on the simulator meanwhile |
| The laptop is too slow | Lower resolution and object-detection rate; measure in the first spike |
| A live demo fails | Recorded numeric replay as fallback |

## 11. Authority and approval

The team decides together; decisions are recorded in [decisions.md](../decisions.md). The course instructor evaluates the final work.

| Role | Name | Approval | Date |
|---|---|---|---|
| Vision lead | `[TEAM TO FILL]` | | |
| App lead | `[TEAM TO FILL]` | | |
| Statistics lead | `[TEAM TO FILL]` | | |
| Research & reporting lead | `[TEAM TO FILL]` | | |
