# Vision & Scope

| | |
|---|---|
| Document ID | BLK-DOC-02 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [Project Charter](01-project-charter.md), [requirements.md](../requirements.md), [PROJECT_PLAN.md](../PROJECT_PLAN.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft, structure after Wiegers' vision-and-scope template |

---

## 1. Business requirements

### 1.1 Background

Drowsy and distracted driving are recognised causes of road crashes. The U.S. National Highway Traffic Safety Administration publishes annual estimates for both (see its pages on [drowsy driving](https://www.nhtsa.gov/risky-driving/drowsy-driving) and [distracted driving](https://www.nhtsa.gov/risky-driving/distracted-driving); insert the latest figures after checking them). Regulators now require driver-monitoring functions in new cars. The EU General Safety Regulation (EU) 2019/2144 includes driver drowsiness and attention warning and advanced driver distraction warning (verify the current application dates before quoting them).

The university brief turns this into a teaching project: a software-only driver monitor on a laptop, whose logs are then analysed statistically.

### 1.2 Problem statement

| | |
|---|---|
| **The problem of** | judging driver state from a webcam with fixed, hand-picked thresholds and unexplained "confidence" numbers |
| **affects** | the student team (whose results become arbitrary), the examiner (who cannot judge reliability), and, in a real product, drivers (false alarms or missed sleepiness) |
| **the impact of which is** | detectors that work for one face and fail for another, accuracy figures computed on correlated frames, and confidence values that mean nothing |
| **a successful solution would** | estimate every rule from data, personalise it to each driver, report calibrated probabilities, and prove reliability in a fair study with uncertainty |

### 1.3 Business objectives and success metrics

The objectives and their measures are in the [Project Charter](01-project-charter.md) §3 (O1–O9).

## 2. Vision of the solution

### 2.1 Vision statement

> **For** a statistics course examiner and the team presenting to them, **who** need a driver monitor whose decisions can be trusted and checked, **Blink** is a webcam driver-monitoring prototype **that** makes every alert a statistical decision: rules are estimated in R, personalised to each driver, reported as calibrated probabilities, and validated against real fatigue. **Unlike** the typical "webcam + fixed EAR threshold + a few charts" project, **Blink** shows the evidence behind every alert and the uncertainty behind every result.

### 2.2 Major features

Brief requirements (all mandatory):

| ID | Feature |
|---|---|
| MONITORING | Live monitoring from the laptop webcam |
| DROWSINESS | Drowsiness: eye closure, blinking (EAR) |
| DISTRACTION | Distraction: head orientation, looking away |
| PHONE | Phone use |
| EATING, DRINKING | Eating, drinking |
| CLASSIFY | Six-state classification |
| SCREEN-WARNING, SOUND-ALERT | On-screen warning; optional sound |
| EVENT-LOG | Structured event logging (brief's 7 columns) |
| ANALYSIS, ACCURACY | Statistical analysis; accuracy metrics |
| DASHBOARD | Live dashboard |

Our additions, the "stand out" features (the 8 pillars of `PROJECT_PLAN.md` §1):

| ID | Feature |
|---|---|
| STAT-MODELS | Statistically trained detectors (GMM, Mahalanobis, CUSUM, classifier, HMM) |
| CONFIDENCE | Calibrated confidence |
| FATIGUE-STUDY | Real-fatigue validation study (KSS, PVT, monotonous drive) |
| EXPERIMENT | Pre-registered staged experiment with held-out participants |
| SIMULATOR | Monte-Carlo simulator and power analysis |
| CALIBRATION | Personal calibration wizard |
| BLACK-BOX | Black Box incident replay and per-trip report |
| CHALLENGE | Professor Challenge Mode with a live Bayesian posterior |

### 2.3 Assumptions and dependencies

- MediaPipe, Ultralytics YOLO, OpenCV and the listed R packages remain freely available.
- Volunteers can be recruited once the ethics route is clear (OQ-09).
- One laptop is available for the study and demo (OQ-12).

## 3. Scope and limitations

### 3.1 Scope by release

| Release | Contents |
|---|---|
| **R0 Documents** | This suite, approved |
| **R1 MVP** | Live sensing of all six states with placeholder rules; logging; brief CSV; required R analyses on simulated and real data |
| **R2 Statistical engine** | R-trained parameters; calibration wizard; HMM smoothing; calibrated confidence; adaptive alerts; Black Box |
| **R3 Study** | Pre-registration, Group T training data, Group E study, analysis |
| **R4 Showcase** | Shiny lab complete, Quarto paper and trip reports, Challenge Mode, demo |
| **Stretch** | Predictive Risk Radar, Bayesian changepoint detection, behavioural fingerprint, public-dataset pre-training, head-nod spectral analysis (`PROJECT_PLAN.md` §9) |

### 3.2 Limitations and exclusions

- Not a safety device; never used while driving (brief, SAFETY).
- No real roads, no crash prediction, no medical diagnosis.
- Eating and drinking detection is attempted "where visually observable" (brief); failures are reported.
- Results from a small volunteer sample do not generalise to all drivers; the paper says so.
- No raw video is stored unless a participant consents in writing for that session.
- No cloud, accounts or networking; everything runs offline on one laptop.

## 4. Business context

### 4.1 Stakeholders

Full list: [Stakeholder Register](04-stakeholder-register.md). The main ones are the course instructor (evaluator), the team (builders and analysts), the study participants (data subjects), and annotators.

### 4.2 Project priorities

| Dimension | Driver (fixed) | Constraint (limited) | Degree of freedom |
|---|---|---|---|
| Statistical rigour | ✔ | | |
| Brief compliance (features) | ✔ | | |
| Participant privacy | | ✔ | |
| Schedule | | | ✔ (no fixed deadline, D-004) |
| Staff | | ✔ (3–4 people) | |
| Cost | | ✔ (zero) | |
| Stretch features | | | ✔ |

### 4.3 Operating environment

A single laptop (macOS or Windows `[TEAM TO FILL]`) with a built-in or USB webcam, in a quiet room, with the participant seated. Python 3.11 runs the live app; R 4.4+ runs the analysis and the Shiny dashboard on the same machine.
