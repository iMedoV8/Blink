# Work Breakdown Structure & WBS Dictionary

| | |
|---|---|
| Document ID | BLK-DOC-07 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [SPMP](06-project-management-plan.md), [PROJECT_PLAN.md §11](../PROJECT_PLAN.md), [RTM](../03-requirements/17-traceability-matrix.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |

---

## 1. WBS tree

```mermaid
flowchart TD
  B[1 Blink] --> W1[1.1 Project management & docs]
  B --> W2[1.2 Sensing - Python]
  B --> W3[1.3 Engine & app - Python]
  B --> W4[1.4 Statistics - R]
  B --> W5[1.5 Study]
  B --> W6[1.6 Outputs]
  B --> W7[1.7 Quality & delivery]
  W1 --> W11[1.1.1 Documentation suite]
  W1 --> W12[1.1.2 Planning & control]
  W2 --> W21[1.2.1 Spikes S1–S5]
  W2 --> W22[1.2.2 Capture]
  W2 --> W23[1.2.3 Face features]
  W2 --> W24[1.2.4 Hand & object features]
  W3 --> W31[1.3.1 Storage & export]
  W3 --> W32[1.3.2 Params loader]
  W3 --> W33[1.3.3 Detectors & HMM filter]
  W3 --> W34[1.3.4 Events & alerts]
  W3 --> W35[1.3.5 Desktop UI]
  W3 --> W36[1.3.6 Study tools]
  W4 --> W41[1.4.1 Ingest & analytics]
  W4 --> W42[1.4.2 Simulator & power]
  W4 --> W43[1.4.3 Calibration & training]
  W4 --> W44[1.4.4 Params export]
  W4 --> W45[1.4.5 Evaluation & study analysis]
  W5 --> W51[1.5.1 Ethics & materials]
  W5 --> W52[1.5.2 Group T sessions]
  W5 --> W53[1.5.3 Pre-registration]
  W5 --> W54[1.5.4 Group E sessions]
  W5 --> W55[1.5.5 Annotation]
  W6 --> W61[1.6.1 Shiny lab]
  W6 --> W62[1.6.2 Quarto paper & reports]
  W6 --> W63[1.6.3 Model card & datasheet]
  W7 --> W71[1.7.1 Test suites & benchmarks]
  W7 --> W72[1.7.2 Demo & Challenge Mode]
  W7 --> W73[1.7.3 Release & closeout]
```

## 2. WBS dictionary

Effort is in ideal person-days and is a **proposal** (SPMP §4.1), before the 30% contingency. "Phase" refers to `PROJECT_PLAN.md` §11.

| WBS | Work package | Deliverable / exit evidence | Owner role | Depends on | Requirements | Phase | Effort |
|---|---|---|---|---|---|---|---|
| 1.1.1 | Documentation suite | All BLK-DOC documents *Reviewed*; open questions answered | Research & reporting | — | all | 0 | 8 |
| 1.1.2 | Planning & control | Weekly status; milestone reports | Research & reporting | 1.1.1 | — | all | 0.5/week |
| 1.2.1 | Spikes S1–S5 | Spike results recorded in the Feasibility Study | Vision | 1.1.1 | NFR-PERF-01, 03 | 1 | 3 |
| 1.2.2 | Capture | Camera open/close, timestamps, camera-loss handling, FPS logging | Vision | 1.2.1 | F01 | 1 | 2 |
| 1.2.3 | Face features | EAR, MAR, PERCLOS window, blinks, head pose, gaze ratio, visibility | Vision | 1.2.2 | F02, F03 | 1 | 5 |
| 1.2.4 | Hand & object features | Hand landmarks, YOLO on worker thread, hand–mouth/ear and object–mouth distances | Vision | 1.2.2 | F04–F06 | 1 | 5 |
| 1.3.1 | Storage & export | Session/observation/event writers; `brief_export` incl. OQ-03/04 fixes; CSV export | App | 1.1.1 | F10 | 1 | 3 |
| 1.3.2 | Params loader | JSON Schema validation; version check; UNCALIBRATED fallback | App | 1.4.4 (format) | X01 | 4 | 2 |
| 1.3.3 | Detectors & HMM filter | Placeholder rules (phase 1), then R-parameterised detectors and the forward filter (phase 4); Python–R agreement test | App | 1.3.2, 1.2.3, 1.2.4 | F02–F07, X01, X02 | 1, 4 | 7 |
| 1.3.4 | Events & alerts | Event segmentation; alert policy (INFO/WARNING/CRITICAL, cooldown); sound | App | 1.3.3 | F07–F09 | 1, 4 | 4 |
| 1.3.5 | Desktop UI | Live window: video, state card, posterior bars, sparklines, event list, Black Box view | App | 1.3.4 | F08, F13, X07 | 1, 4 | 6 |
| 1.3.6 | Study tools | Calibration wizard; PVT-B; KSS prompt; Study Runner (Latin square, trial logging); Challenge Mode | App | 1.3.5 | X03, X06, X08 | 4, 8 | 7 |
| 1.4.1 | Ingest & analytics | `load_blink`, every brief analysis (F11) with intervals; tests on simulator | Statistics | 1.3.1 (schema) | F11 | 2 | 6 |
| 1.4.2 | Simulator & power | Extended simulator; parameter-recovery tests; simulation-based power analysis | Statistics | — | X05 | 2, 5 | 5 |
| 1.4.3 | Calibration & training | GMM calibration; Mahalanobis; CUSUM/ARL; classifier (LOPO-CV); HMM matrix; probability calibration | Statistics | 1.5.2 | X01, X02, X06 | 3 | 8 |
| 1.4.4 | Params export | `export_params()` writing `params_vX.json` per the ICD | Statistics | 1.4.3 | X01 | 3 | 2 |
| 1.4.5 | Evaluation & study analysis | F12 metrics; H1–H4 analyses per SAP; sensitivity analyses | Statistics | 1.5.4, 1.5.5 | F12, X03, X04 | 7 | 8 |
| 1.5.1 | Ethics & materials | Ethics route confirmed; information sheet, consent, DPIA, props, scripts | Research & reporting | 1.1.1 | Q02 | 0–1 | 3 |
| 1.5.2 | Group T sessions | ~6 participants' labelled training sessions | Research & reporting | 1.5.1, 1.2.x, 1.3.6 (basic) | X01 | 3 | 4 |
| 1.5.3 | Pre-registration | SAP v1.0 frozen with N from 1.4.2 | Statistics | 1.4.2, 1.4.3 | X04 | 5 | 2 |
| 1.5.4 | Group E sessions | Staged + fatigue sessions for N participants | Research & reporting | 1.5.3, 1.3.6 | X03, X04, Q01 | 6 | 6 |
| 1.5.5 | Annotation | Two-annotator labels; adjudication; κ | Research & reporting | 1.5.4 | X04 | 6 | 4 |
| 1.6.1 | Shiny lab | Seven tabs (`PROJECT_PLAN.md` §7) | Research & reporting | 1.4.1, 1.4.5 | F13, X07 | 2, 7 | 7 |
| 1.6.2 | Quarto paper & reports | Paper, parameterised trip report, website; one-command rebuild | Research & reporting | 1.4.5 | F11, X07 | 7 | 7 |
| 1.6.3 | Model card & datasheet | Results sections completed | Statistics | 1.4.5 | X02, X04 | 7 | 1 |
| 1.7.1 | Test suites & benchmarks | Unit, integration, statistical validation tests; `make perf` | App + Statistics | ongoing | NFR-PERF | all | 5 |
| 1.7.2 | Demo & Challenge Mode | Demo script; two rehearsals; fallback replay | Research & reporting | 1.3.6, 1.6.x | X08 | 8 | 4 |
| 1.7.3 | Release & closeout | `v1.0` tag; Word pack; data deletion; lessons learned | Research & reporting | all | — | 8 | 2 |

**Total proposed effort:** about 135 person-days before contingency, about 175 with 30% contingency, or roughly 11 weeks for 4 people at half-time. This is a planning estimate, not a measurement.
