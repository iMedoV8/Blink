# Stakeholder Requirements Specification (StRS)

| | |
|---|---|
| Document ID | BLK-DOC-12 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [Stakeholder Register](../01-initiation/04-stakeholder-register.md), [SRS](13-software-requirements-specification.md), [RTM](17-traceability-matrix.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; structure after ISO/IEC/IEEE 29148 (StRS) |

---

## 1. Purpose

This document states **what each stakeholder needs** from Blink, in their own terms, before it is turned into software requirements. Each need (`SN-NN`) is traced to the requirement IDs in [requirements.md](../requirements.md) that satisfy it. The SRS then states those requirements precisely.

## 2. Business and mission context

Blink is a university Advanced Statistics project built on a common brief (see [Vision & Scope](../01-initiation/02-vision-and-scope.md)). The "business" goal is an outstanding, defensible project: every brief requirement met, statistics done in R at an advanced level, and honest evidence of how reliable the system is.

## 3. Operational concept

```mermaid
flowchart LR
  subgraph Session["A study session (seated, stationary)"]
    P[Participant<br/>in front of laptop] -->|face, hands, objects| CAM[Webcam]
    CAM --> LIVE[Blink Live<br/>Python app]
    OP[Operator] -->|starts session,<br/>prompts trials,<br/>records KSS| LIVE
    LIVE -->|warnings, sound| P
    LIVE -->|events, observations| DB[(SQLite)]
  end
  DB --> R[blinkstats<br/>R package]
  R -->|params_vX.json| LIVE
  R --> LAB[Blink Lab<br/>Shiny dashboard]
  R --> PAPER[Quarto paper<br/>& trip reports]
  ANN[Annotators] -->|ground-truth labels| DB
  PROF[Instructor] -->|Challenge Mode,<br/>reads results| LAB
```

**Typical day of use:**
1. The operator starts a session, and the participant runs the 30-second calibration.
2. The operator runs the staged block, prompting each behaviour.
3. The participant watches the drive video while the operator records KSS ratings; the PVT runs before and after.
4. Annotators label the trials.
5. The statistician trains or evaluates in R.
6. Everyone looks at the results in Blink Lab and the paper.

## 4. Stakeholder needs

### 4.1 Course instructor (SH-01)

| ID | Need | Priority | Satisfied by |
|---|---|---|---|
| SN-01 | See every behaviour in the brief detected live from a laptop webcam | Must | MONITORING, DROWSINESS, DISTRACTION, PHONE, EATING, DRINKING, CLASSIFY |
| SN-02 | See a clear warning when a risky behaviour is detected | Must | SCREEN-WARNING, SOUND-ALERT |
| SN-03 | Receive the event data in the structure the brief describes | Must | EVENT-LOG |
| SN-04 | See every analysis the brief lists, done in R | Must | ANALYSIS |
| SN-05 | See accuracy measured against labelled data | Must | ACCURACY |
| SN-06 | Know how reliable the results are, with uncertainty and failures shown | Must | ACCURACY, CONFIDENCE, EXPERIMENT |
| SN-07 | See advanced statistics used meaningfully, not decoratively | Must | STAT-MODELS, CONFIDENCE, FATIGUE-STUDY, EXPERIMENT, SIMULATOR, CALIBRATION |
| SN-08 | Be able to test the system personally during the demo | Should | CHALLENGE |
| SN-09 | See why a given alert happened | Should | BLACK-BOX |
| SN-10 | See testing under different conditions and honest limits | Must | CONDITIONS |
| SN-11 | Be assured the prototype makes no safety claims | Must | SAFETY |
| SN-12 | Optionally see a live dashboard | Could | DASHBOARD |

### 4.2 Team (SH-02 to SH-05)

| ID | Need | Priority | Satisfied by |
|---|---|---|---|
| SN-20 | Build Python and R parts in parallel, with a clear contract between them | Must | STAT-MODELS, ICD |
| SN-21 | Test statistical code against known truth before real data exists | Must | SIMULATOR |
| SN-22 | Rebuild every result with one command | Must | ANALYSIS, BLACK-BOX |
| SN-23 | Avoid hand-tuning thresholds that cannot be defended | Must | STAT-MODELS, CALIBRATION |
| SN-24 | A live app fast enough to react within a second | Must | SPEED-FPS, SPEED-ALERT |
| SN-25 | Know the sample size needed before recruiting | Should | SIMULATOR |

### 4.3 Participants (SH-06, SH-07)

| ID | Need | Priority | Satisfied by |
|---|---|---|---|
| SN-30 | Understand what the study involves before agreeing | Must | Ethics pack |
| SN-31 | Their face is not stored or shared without explicit consent | Must | SAFETY, RULES §3 |
| SN-32 | Be identified only by a code | Must | RULES §3 |
| SN-33 | Withdraw at any time without giving a reason | Must | Ethics pack |
| SN-34 | Sessions are safe (seated, no driving) and not too long | Must | SAFETY, protocol |
| SN-35 | Warnings are not startling or painfully loud | Should | SCREEN-WARNING, SOUND-ALERT |

### 4.4 Annotators (SH-08)

| ID | Need | Priority | Satisfied by |
|---|---|---|---|
| SN-40 | Clear definitions of each behaviour and of start/end | Must | Annotation guidelines |
| SN-41 | A simple way to record labels linked to each trial | Must | EXPERIMENT |

### 4.5 Ethics office (SH-09)

| ID | Need | Priority | Satisfied by |
|---|---|---|---|
| SN-50 | Consent, data minimisation and a DPIA for biometric data | Must | Ethics pack, DMP |
| SN-51 | Data stored securely and deleted on schedule | Must | DMP |

### 4.6 Drivers (SH-10, hypothetical)

| ID | Need | Priority | Satisfied by |
|---|---|---|---|
| SN-60 | Few false alarms, so the warnings are trusted | Should | CONFIDENCE, CALIBRATION, SCREEN-WARNING |
| SN-61 | Drowsiness caught early | Should | DROWSINESS, STAT-MODELS |

## 5. Constraints from stakeholders

- R for every statistical and mathematical estimate (course, D-002).
- Software only, on one laptop, no embedded hardware (brief).
- Zero budget; free tools only.
- The university's ethics route must be followed (OQ-09).

## 6. Stakeholder acceptance

The instructor's view of "done" is captured in the [Acceptance Test Plan](../06-verification/35-acceptance-test-plan.md); each SN above maps to acceptance checks there through the [RTM](17-traceability-matrix.md).
