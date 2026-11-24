# Non-Functional Requirements & Quality Scenarios

| | |
|---|---|
| Document ID | BLK-DOC-16 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Statistics lead, Vision lead |
| Related | [requirements.md](../requirements.md) (speed targets), [SRS](13-software-requirements-specification.md), [Architecture](../04-design/18-software-architecture-document.md) §10, [Threat Model](../04-design/26-threat-model.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft, organised by ISO/IEC 25010 quality characteristics |

---

## 1. Approach

Non-functional requirements are organised by the ISO/IEC 25010 product quality model. The 2023 edition renames some characteristics (usability becomes "interaction capability", portability becomes "flexibility") and adds "safety". Each requirement is written as a **quality attribute scenario**: source, stimulus, environment, artefact, response, and a **response measure**. Every number is *proposed* until measured (RULES §4).

## 2. Quality attribute priorities

| Rank | Characteristic | Why |
|---|---|---|
| 1 | Functional correctness (incl. statistical correctness) | The project is judged on valid results |
| 2 | Security & privacy | Biometric data of participants |
| 3 | Performance efficiency | A late warning is useless |
| 4 | Reliability | Sessions with participants cannot be repeated cheaply |
| 5 | Maintainability | Four people, two languages, one contract |
| 6 | Interaction capability (usability) | Operators and participants must not be confused or startled |
| 7 | Safety | Prototype must never be used on the road |
| 8 | Flexibility (portability) | One laptop, but reproducible elsewhere |

## 3. Quality scenarios

### 3.1 Performance efficiency

| ID | Source → stimulus | Environment | Response | Measure | Requirement | Test |
|---|---|---|---|---|---|---|
| QS-01 | Webcam → frames at 30 FPS | Study laptop, normal load, all detectors on | Process frames and update the state | Median processing rate ≥ 15 FPS over a 10-minute session | SPEED-FPS | TEST-SPEED-1 |
| QS-02 | Participant → eyes close past the closure duration | Live session | Show the warning | p95 latency from threshold crossing to warning on screen < 500 ms | SPEED-ALERT | TEST-SPEED-2 |
| QS-03 | Python → writes observations at 10 Hz | Blink Lab open | Dashboard shows the new state | Within 1 s of the database write, p95 | SPEED-DASHBOARD | TEST-SPEED-3 |
| QS-04 | Statistician → runs `quarto render` | Full study data | Paper and reports rebuilt | < 5 minutes on the study laptop | SPEED-REPORT | TEST-SPEED-4 |
| QS-05 | Operator → runs calibration | Live session | Personal params active | < 10 s from last step to "accepted" (proposed) | CALIBRATION | TEST-CALIBRATION-1 |

### 3.2 Reliability

| ID | Source → stimulus | Environment | Response | Measure | Test |
|---|---|---|---|---|---|
| QS-10 | Camera → disconnected mid-session | Live session | Warn, keep running, mark gap invalid, allow reconnect | No crash; gap recorded; 0 frames counted as valid during the gap | TEST-MONITORING-2 |
| QS-11 | App → crashes or is force-quit | Session running | On restart, close the session, flag open events incomplete | 100% of open events flagged; no corrupted database (WAL) | TEST-CLASSIFY-5 |
| QS-12 | R / Blink Lab → not running | Live session | Live app keeps detecting and alerting | No change in FPS or alerts | TEST-DASHBOARD-2 |
| QS-13 | Params file → malformed | App start | Refuse it, fall back to UNCALIBRATED | 100% of invalid files rejected by schema test suite | TEST-STAT-MODELS-1, TEST-STAT-MODELS-2 |
| QS-14 | Study session → 45 minutes | Study laptop | Run without memory growth | Memory growth < 10% from minute 5 to minute 45 (proposed) | TEST-SPEED-1 |

### 3.3 Security and privacy

| ID | Source → stimulus | Environment | Response | Measure | Test |
|---|---|---|---|---|---|
| QS-20 | Developer → commits files | Any time | Personal data never reaches Git | gitleaks clean; `data/*.sqlite`, video and exports ignored; 0 participant files in history | TEST-SAFETY-3 |
| QS-21 | Session → running with video capture off (default) | Any session | No frames written to disk | 0 image/video files created (filesystem check after session) | TEST-SAFETY-3 |
| QS-22 | App → any runtime | Offline laptop | No network traffic | 0 outbound connections during a session (network monitor) | TEST-SAFETY-1 |
| QS-23 | Annotator → labels trials | Annotation | Blind to predictions and to the other annotator | Form shows neither | TEST-EXPERIMENT-2 |
| QS-24 | Hostile params file (wrong types, huge arrays) | App start | Reject without crash | Schema validation + size limit; fail closed | TEST-STAT-MODELS-1 |

### 3.4 Functional and statistical correctness

| ID | Stimulus | Response | Measure | Test |
|---|---|---|---|---|
| QS-30 | Same input to Python and R HMM forward filters | Same output | Max absolute difference < 1e-6 | TEST-PYTHON-R-MATCH-1 |
| QS-31 | Simulated data with known parameters | R estimators recover them | Within stated tolerance (Methods Spec) | TEST-SIMULATOR-3, TEST-CALIBRATION-1 |
| QS-32 | Repeated simulation of interval methods | Nominal coverage | 95% intervals cover the truth in 93–97% of 1000 simulations | TEST-ACCURACY-3 |
| QS-33 | Any analysis | Unit of analysis is trial/event/participant | Inspection of every analysis PR (QA checklist) | TEST-EXPERIMENT-4 |

### 3.5 Maintainability

| ID | Stimulus | Response | Measure | Test |
|---|---|---|---|---|
| QS-40 | A new detector parameter is needed | Change R export, ICD and Python loader | One pull request; agreement test updated; no other module touched | Review |
| QS-41 | New team member | Sets up and runs the gate | From clone to green `make check` in < 1 hour using the README | Manual |
| QS-42 | Any code change | Lint and tests | `make check` green; ruff clean | CI |

### 3.6 Interaction capability (usability)

| ID | Stimulus | Response | Measure | Test |
|---|---|---|---|---|
| QS-50 | A trained operator runs a full session | Completes it without help | 0 protocol errors in a pilot session; checklist complete | Pilot |
| QS-51 | A warning appears | Participant understands it | Behaviour name readable at 1 m; colour + text (not colour alone) | TEST-SCREEN-WARNING-1 |
| QS-52 | Alerts in a 25-minute fatigue block | Do not wake the participant artificially | Fatigue-block alerts shown as a small indicator only (protocol) | Protocol review |

### 3.7 Safety

| ID | Stimulus | Response | Measure | Test |
|---|---|---|---|---|
| QS-60 | Any user starts the app | Sees that it is a prototype, not for driving | Disclaimer at start-up and in the README | TEST-SAFETY-2 |
| QS-61 | Alert presentation | No flashing faster than 3 Hz; moderate volume | Inspection | TEST-SAFETY-2 |

### 3.8 Flexibility (portability)

| ID | Stimulus | Response | Measure | Test |
|---|---|---|---|---|
| QS-70 | Fresh machine (macOS or Windows) | Environment restored | `pip install -r` + `renv::restore()` succeed; tests pass | CI + manual |
| QS-71 | Different webcam | Works after camera index change | No code change needed | Manual |
