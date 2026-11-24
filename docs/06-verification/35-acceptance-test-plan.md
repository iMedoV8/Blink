# Acceptance Test Plan

| | |
|---|---|
| Document ID | BLK-DOC-35 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team; course instructor (informed) |
| Related | [StRS](../03-requirements/12-stakeholder-requirements.md), [RTM](../03-requirements/17-traceability-matrix.md), [Test Cases](34-test-case-specification.md), [Demo Plan](../07-delivery/38-demo-plan.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First draft |

---

## 1. Purpose

To state, in the instructor's terms, what "done" means for each requirement of the brief and each addition. The team runs this checklist before the final demo (milestone M8) and records the result. The instructor may run any check live.

## 2. Acceptance conditions

| ID | Check (what the instructor sees) | Needs | Pass condition | Evidence |
|---|---|---|---|---|
| AC-01 | A session starts from the laptop webcam and the live view shows the state | MONITORING, SN-01 | Live view within 10 s of "Start" | Live demo |
| AC-02 | Closing the eyes for a few seconds produces a Drowsy warning; a normal blink does not | DROWSINESS, SCREEN-WARNING | Warning appears; no warning for blinks | Live demo; TEST-DROWSINESS-4, TEST-DROWSINESS-5 |
| AC-03 | Looking at a side marker produces a Distracted warning, which clears after looking back | DISTRACTION, SCREEN-WARNING | One Distracted event with sensible duration | Live demo; TEST-DISTRACTION-4 |
| AC-04 | Holding the phone to the ear produces Using Phone; a phone lying on the desk does not | PHONE | Both behaviours as stated | Live demo; TEST-PHONE-1, TEST-PHONE-2 |
| AC-05 | Taking a sip from a bottle produces Drinking; a bite of a snack produces Eating, where visible | EATING, DRINKING | Detected in the demo, or the miss is explained with the measured rate from the study | Live demo; study results |
| AC-06 | Covering the face shows Unknown, not Normal | CLASSIFY | Unknown shown | Live demo; TEST-CLASSIFY-2 |
| AC-07 | An optional sound accompanies warnings and can be muted | SOUND-ALERT | Sound on and off | Live demo |
| AC-08 | The event log exports the brief's 7-column table | EVENT-LOG | CSV with the brief's columns, including Normal rows | CSV file; TEST-EVENT-LOG-1 to TEST-EVENT-LOG-4 |
| AC-09 | Every analysis listed in the brief is shown, computed in R, with intervals | ANALYSIS | All seven analysis types present in the paper and Blink Lab | Paper; Blink Lab Sessions tab |
| AC-10 | A confusion matrix, accuracy, precision and recall on labelled held-out data, with intervals | ACCURACY | Present, trial-level, participant-clustered intervals, Unknown column | Paper; Model Lab tab |
| AC-11 | A live dashboard shows the current state and history | DASHBOARD | Live tab updates within about 1 s | Blink Lab Live tab |
| AC-12 | Results under different lighting and camera positions, and the limits of eating/drinking | CONDITIONS | Condition analysis (H4) and a limitations section | Paper |
| AC-13 | The prototype runs entirely on the laptop and states that it is not a safety device | SAFETY | Disclaimer at start-up; no network use | Start-up screen; TEST-SAFETY-1 |
| AC-14 | No hand-tuned numbers in the app: the params file and its version are visible, produced by R | STAT-MODELS | Params version shown; R training report available | UI; `models/`; training report |
| AC-15 | The confidence score is calibrated | CONFIDENCE | Reliability diagram and Brier score on held-out data | Paper; Model Lab tab |
| AC-16 | Camera-measured drowsiness compared with sleepiness ratings and reaction times | FATIGUE-STUDY | H2 and H3 results reported, whatever their outcome | Paper; Fatigue Study tab |
| AC-17 | The study was pre-registered and evaluated on held-out participants | EXPERIMENT | SAP frozen with a tag dated before the first Group E session; deviations listed | Git tag `prereg-v1.0`; paper |
| AC-18 | The sample size was justified by simulation | SIMULATOR | Power table in the SAP | SAP §4.2 |
| AC-19 | A new person can calibrate in about 30 seconds and the threshold adapts | CALIBRATION | Calibration accepted; personal threshold shown | Live demo |
| AC-20 | Clicking any alert shows the evidence behind it | BLACK-BOX | Black Box replay with thresholds and reason codes | Live demo; Black Box tab |
| AC-21 | The instructor can challenge the system and see it scored with honest uncertainty | CHALLENGE | Challenge Mode updates the confusion matrix, the exact interval and the posterior | Live demo |
| AC-22 | The live app runs smoothly | SPEED-FPS, SPEED-ALERT | FPS ≥ 15 and latency p95 < 500 ms on the demo laptop (measured) | Performance results |
| AC-23 | Every number in the paper is rebuilt by code | ANALYSIS-7, QS-04 | `quarto render` from a clean clone reproduces the paper | Recorded run |

## 3. Procedure

1. **Dry run (team only), twice:** go through AC-01 to AC-23 on the demo laptop in the demo room; record pass/fail and notes.
2. **Fix or document:** each failure is fixed, or documented honestly in the paper's limitations, before the demo.
3. **Final demo:** follow the [Demo Plan](../07-delivery/38-demo-plan.md); the instructor may pick any check.
4. **Record:** `docs/07-delivery/acceptance-report.md` with the date, the build (commit, params version), each AC result, and evidence links.

## 4. Fallback

If the camera or lighting fails during the demo, AC-01 to AC-07 and AC-19 to AC-21 are shown with the recorded numeric replay mode, clearly labelled as a replay (risk R-13). All other checks do not depend on the live camera.
