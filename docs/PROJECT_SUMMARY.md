# Blink — Project Summary

| | |
|---|---|
| Document ID | BLK-DOC-00a |
| Version | 0.2 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | Every document; the full map is [docs/README.md](README.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | One-page summary of the whole plan for the team |
| 0.2 | 2026-11-24 | Drafted with Claude Code | Descriptive requirement names; plainer wording |

---

> **Read this first.** It summarises the whole project on a few pages. Every section links to the full document if you need the details. Any word you don't know is explained in the [Glossary](glossary.md).

## 1. What we are building

**Blink** is a driver-monitoring prototype for our Advanced Statistics course. A laptop webcam watches a seated person and detects six states: **Normal, Drowsy, Distracted, Using Phone, Eating, Drinking**. It shows a warning (and optionally plays a sound), logs every event, and analyses the logs statistically in R.

**Our big idea:** *every alert is a statistical decision.* Most teams will build "webcam + one fixed threshold + a few charts". In Blink:
- every rule the detector uses is a statistical model estimated in **R**
- every confidence score is a **calibrated probability**
- the system is tested in a **pre-registered study** that includes **real fatigue**, not just acting

It is an educational prototype, not a safety device. Nobody drives; all testing is seated.

Full story: [Vision & Scope](01-initiation/02-vision-and-scope.md) · [Project Charter](01-initiation/01-project-charter.md) · [Original plan](PROJECT_PLAN.md) · [University brief (PDF)](reference/university-brief.pdf)

## 2. What the university requires (the brief)

| Name | What it means |
|---|---|
| MONITORING | Live monitoring from a laptop webcam |
| DROWSINESS | Drowsiness: eye closure, blinking (EAR) |
| DISTRACTION | Distraction: head turned, looking away |
| PHONE | Phone use |
| EATING, DRINKING | Eating, drinking (where visible) |
| CLASSIFY | Classify into the six states |
| SCREEN-WARNING, SOUND-ALERT | On-screen warning; optional sound |
| EVENT-LOG | Log events in the brief's 7-column table |
| ANALYSIS | Statistical analysis: frequencies, durations, time patterns, confidence, session comparison |
| ACCURACY | Accuracy, precision, recall, confusion matrix on labelled data |
| DASHBOARD | Optional live dashboard |
| CONDITIONS, SAFETY | Test under different lighting and camera angles; software only, not a safety device |

Each requirement has a short capital-letter name; we use the same names in every document and test. Full list: [requirements.md](requirements.md) · The 99 detailed "must" statements: [SRS](03-requirements/13-software-requirements-specification.md)

## 3. The features that make us stand out

| Name | Feature | In one line |
|---|---|---|
| STAT-MODELS | **Statistical detectors** | Every cut-off and rule comes from a statistical model fitted in R, never typed by hand |
| CONFIDENCE | **Trustworthy confidence** | When it says 80% sure, it is right about 80% of the time, and we prove it |
| FATIGUE-STUDY | **Real-fatigue study** | 25-minute boring drive video + sleepiness ratings (KSS) + reaction-time test (PVT) before and after |
| EXPERIMENT | **Fair experiment** | The analysis is written down before testing (pre-registration); training and test people are different; results come with honest uncertainty ranges |
| SIMULATOR | **Fake-driver simulator** | R makes up realistic sessions with known answers, to test every analysis and work out how many volunteers we need |
| CALIBRATION | **Personal calibration** | 30-second set-up so the thresholds fit each person's eyes |
| BLACK-BOX | **Black Box replay** | Click any alert to see the 20 seconds of evidence behind it; one-click trip report |
| CHALLENGE | **Professor Challenge Mode** | The professor acts out behaviours and sees the system scored live, with a Bayesian accuracy curve |

More: [Vision & Scope §2](01-initiation/02-vision-and-scope.md) · How each method works mathematically: [Statistical Methods Spec](04-design/23-statistical-methods-specification.md)

## 4. How it works

**The one rule that matters most (D-002): Python measures, R decides how to decide.**
- **Python** reads the camera, measures the eyes, head, hands and objects, applies the parameters, warns and logs.
- **R** estimates every parameter and does every statistic.
- They share **one database file** (SQLite) and **one parameters file** (`params_vN.json`, written by R).

```mermaid
flowchart LR
  CAM[Webcam] --> LIVE["Blink Live<br/>(Python app)"]
  LIVE -- "warnings" --> USER[Driver]
  LIVE -- "logs everything" --> DB[("Database<br/>SQLite")]
  DB --> R["blinkstats<br/>(R package)"]
  R -- "params_vN.json<br/>every threshold and model" --> LIVE
  R --> LAB["Blink Lab<br/>(Shiny dashboard)"]
  R --> PAPER["Paper and trip reports<br/>(Quarto)"]
```

Inside the detector, each 100 ms goes through five steps:
1. personalised evidence (eyes, head, hands, objects)
2. a 6-state probability model
3. HMM smoothing
4. probability calibration
5. events and escalating alerts

Details: [Architecture (arc42 + C4)](04-design/18-software-architecture-document.md) · [Design description](04-design/19-software-design-description.md) · [Python–R contract](04-design/22-interface-control-document.md) · [Data flows](04-design/21-data-flow-diagrams.md)

## 5. Tech we use

| Part | Technology |
|---|---|
| Live app | Python 3.11, OpenCV, MediaPipe (face and hand landmarks), Ultralytics YOLO11n (phone, cup, bottle, food), PySide6 (window) |
| Statistics | R 4.4+: mclust, qcc, nnet, ranger, depmixS4, glmmTMB, lme4, ordinal, mgcv, survival, pROC, yardstick, rmcorr, irr, boot |
| Storage | SQLite (one file), with the brief's table as a view; [ERD and data dictionary](04-design/20-database-design.md) |
| Dashboard | R Shiny (Blink Lab) |
| Reports | Quarto (paper, per-session trip report, website) |
| Quality | ruff + pytest (Python), testthat (R), gitleaks (secrets), GitHub Actions CI |
| Workflow | GitHub (private repo `iMedoV8/Blink`), spec-kit, one task = one pull request |

Why each choice: [Decision records (ADRs)](adr/README.md) · [Decisions log](decisions.md) · [Feasibility study](01-initiation/03-feasibility-study.md)

## 6. The study

| | Group T (training) | Group E (evaluation) |
|---|---|---|
| People | ~6 (team members allowed) | ~10–12, decided by the power analysis; **never** team members |
| What they do | Calibration + 24 staged trials (6 behaviours × 4 light/camera conditions) + extras | Same staged trials + 25-min fatigue drive with KSS + PVT before/after |
| Time | ~40 min | ~55 min |
| Used for | Fitting every model | Testing, held out completely |

**Hypotheses:**
- **H1:** personal thresholds cut false drowsiness alerts without missing real ones
- **H2:** camera-measured eye closure (PERCLOS) rises with how sleepy people say they are
- **H3:** more detected drowsiness goes with slower reaction times
- **H4:** accuracy drops in dim light, at side angles and with glasses (exploratory)

Details: [Study Protocol](05-research/27-study-protocol.md) · [Analysis plan / pre-registration](05-research/28-statistical-analysis-plan.md) · [Annotation guidelines](05-research/31-annotation-guidelines.md) · [Ethics pack (consent, DPIA)](05-research/30-ethics-pack.md) · [Data management](05-research/29-data-management-plan.md)

## 7. The plan, step by step

| Phase | What | Done when |
|---|---|---|
| 0 | Documents and setup | Team reviewed the docs; open questions answered |
| 1 | Sensing MVP (all six states, logging, CSV) | All six attempted live; brief CSV exported |
| 2 | R foundation (every brief analysis, simulator, dashboard v1) | Analyses render on simulated and real data |
| 3 | Group T sessions and model training | `params_v1.json` released |
| 4 | Statistical engine in the app (calibration wizard, alerts, Black Box, study tools) | No hand-typed numbers left in Python |
| 5 | Power analysis and pre-registration | Analysis plan frozen and tagged |
| 6 | Group E study | Data collected and double-labelled |
| 7 | Analysis, dashboard, paper | Paper rebuilt by one command |
| 8 | Challenge Mode and demo | Two full rehearsals done |

Phases 1 and 2 run **in parallel**: Python people build sensing while R people build analyses on simulated data.

**How to build it, step by step:** the [Implementation Guide](08-implementation/40-implementation-guide.md) takes each of us from a fresh laptop to the finished project, with one guide per role, split into these phases.

Details: [Project management plan + schedule](02-planning/06-project-management-plan.md) · [Work breakdown (who, what, effort)](02-planning/07-work-breakdown-structure.md) · [Risks](02-planning/08-risk-management-plan.md)

## 8. Team roles

Four roles; with four of us, one each. Who does what for every deliverable: [RACI table](01-initiation/04-stakeholder-register.md#3-raci-matrix).

| Role | Owns | Phases where busiest |
|---|---|---|
| **Vision lead** | Camera, face and hand landmarks, object detection, frame rate | 1, 4 |
| **App lead** | Desktop app, detection engine, alerts, database, study tools (calibration, PVT, KSS, Challenge Mode) | 1, 4, 8 |
| **Statistics lead** | The R package: simulator, model training, params file, every analysis, power analysis | 2, 3, 5, 7 |
| **Research & reporting lead** | Ethics, recruitment, running sessions, annotation, dashboard, paper, demo | 0, 3, 6, 7, 8 |

Names: `[TEAM TO FILL]`.

## 9. How we work (the short version)

1. **No code without a spec:** each task goes through spec-kit (specify → clarify → plan → tasks → analyze → implement).
2. **Tests first,** named after the requirement they check.
3. **Before every push:** `make check` and `make security`.
4. **One task = one branch = one pull request,** reviewed by someone else, merged only when CI is green.
5. **Never:**
   - put participant data in Git
   - type a threshold into Python
   - count frames as if they were people
   - test on the training group

Full rules: [AGENTS.md](../AGENTS.md) · [RULES.md](../RULES.md) · [Coding standards](07-delivery/36-coding-standards.md) · [Setup instructions](../README.md)

## 10. What we must decide first

18 open questions, each with a recommended answer: [Open Questions](00-open-questions.md). The ones that block work:

| # | Question |
|---|---|
| OQ-09 | Which ethics process does the university require? **Nobody is recruited until we know.** |
| OQ-10 | Who takes which role? |
| OQ-12 | Which laptop do we use for the study and the demo? |
| OQ-17 | Approve the database fixes (schema v2) before recording real sessions |
| OQ-18 | 24 trials per person (~55-min sessions) instead of 18? |

## 11. All documents

| Area | Documents |
|---|---|
| Start here | [Documentation map](README.md) · [Glossary](glossary.md) · [Open questions](00-open-questions.md) |
| Initiation | [Charter](01-initiation/01-project-charter.md) · [Vision & scope](01-initiation/02-vision-and-scope.md) · [Feasibility](01-initiation/03-feasibility-study.md) · [Stakeholders & RACI](01-initiation/04-stakeholder-register.md) · [Literature review](01-initiation/05-literature-review.md) |
| Planning | [Project plan](02-planning/06-project-management-plan.md) · [WBS](02-planning/07-work-breakdown-structure.md) · [Risks](02-planning/08-risk-management-plan.md) · [Communication](02-planning/09-communication-plan.md) · [Configuration mgmt](02-planning/10-configuration-management-plan.md) · [Quality assurance](02-planning/11-quality-assurance-plan.md) |
| Requirements | [Stakeholder reqs](03-requirements/12-stakeholder-requirements.md) · [SRS](03-requirements/13-software-requirements-specification.md) · [Use cases](03-requirements/14-use-case-model.md) · [User stories](03-requirements/15-user-stories.md) · [Quality scenarios](03-requirements/16-non-functional-requirements.md) · [Traceability matrix](03-requirements/17-traceability-matrix.md) |
| Design | [Architecture](04-design/18-software-architecture-document.md) · [Design description](04-design/19-software-design-description.md) · [ERD & data dictionary](04-design/20-database-design.md) · [Data flows](04-design/21-data-flow-diagrams.md) · [Python–R contract](04-design/22-interface-control-document.md) · [Statistical methods](04-design/23-statistical-methods-specification.md) · [UI/UX](04-design/24-ui-ux-design-specification.md) · [ADRs](adr/README.md) · [Threat model](04-design/26-threat-model.md) |
| Research | [Study protocol](05-research/27-study-protocol.md) · [Analysis plan](05-research/28-statistical-analysis-plan.md) · [Data management](05-research/29-data-management-plan.md) · [Ethics pack](05-research/30-ethics-pack.md) · [Annotation](05-research/31-annotation-guidelines.md) · [Model card](05-research/32-model-card-and-datasheet.md) |
| Testing | [Test plan](06-verification/33-master-test-plan.md) · [Test cases](06-verification/34-test-case-specification.md) · [Acceptance plan](06-verification/35-acceptance-test-plan.md) |
| Delivery | [Coding standards](07-delivery/36-coding-standards.md) · [Release plan](07-delivery/37-release-and-deployment-plan.md) · [Demo plan](07-delivery/38-demo-plan.md) |

Want it all in one file? Run `make docs` to build the Word pack.
