# Software Project Management Plan (SPMP)

| | |
|---|---|
| Document ID | BLK-DOC-06 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [Project Charter](../01-initiation/01-project-charter.md), [WBS](07-work-breakdown-structure.md), [Risk Plan](08-risk-management-plan.md), [CM Plan](10-configuration-management-plan.md), [QA Plan](11-quality-assurance-plan.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; section structure follows ISO/IEC/IEEE 16326 |

---

## 1. Overview

### 1.1 Purpose, scope and objectives

This plan says how the Blink project is organised, scheduled, controlled and closed. The product scope and objectives are in the [Project Charter](../01-initiation/01-project-charter.md) (objectives O1–O9) and the [Vision & Scope](../01-initiation/02-vision-and-scope.md).

### 1.2 Assumptions and constraints

See Charter §8–9. The constraints that most affect this plan:
- part-time team of 3–4
- no fixed deadline (D-004)
- human participants need the ethics route first (OQ-09)
- R for all statistics (D-002)

### 1.3 Deliverables

| Deliverable | Format | Milestone |
|---|---|---|
| Documentation suite (this folder) | Markdown + Word pack | M0 |
| Blink Live (Python app) | Source + run instructions | M1, M4 |
| `blinkstats` (R package) | Source + tests | M2, M3 |
| `params_v1.json` | JSON (versioned) | M3 |
| Pre-registration (SAP v1.0) | Markdown, frozen | M5 |
| Anonymised study dataset + datasheet | CSV/SQLite export + Markdown | M6 |
| Blink Lab (Shiny) | Source | M7 |
| Paper, trip reports, website | Quarto | M7 |
| Demo | Live + fallback replay | M8 |

### 1.4 Evolution of this plan

This plan is reviewed at each milestone. Changes go through a pull request, with a change-log line.

## 2. References

ISO/IEC/IEEE 16326:2019 (structure only), PMBOK concepts, and the project documents linked in the header.

## 3. Project organisation

### 3.1 Process model

**Phased, dependency-ordered delivery, with spec-kit per task.**
- The [WBS](07-work-breakdown-structure.md) breaks the phases of `PROJECT_PLAN.md` §11 into work packages.
- Each code work package becomes one spec-kit feature (specify → clarify → plan → tasks → analyze → implement) and one pull request (AGENTS.md).
- Documentation work packages are exempt from spec-kit, because they produce its inputs (D-008).

```mermaid
flowchart LR
  P0[Phase 0<br/>Docs & setup] --> P1[Phase 1<br/>Sensing MVP]
  P0 --> P2[Phase 2<br/>R foundation]
  P1 --> P3[Phase 3<br/>Group T data]
  P2 --> P3
  P3 --> P4[Phase 4<br/>Statistical engine]
  P3 --> P5[Phase 5<br/>Pre-registration<br/>+ power]
  P4 --> P6[Phase 6<br/>Main study]
  P5 --> P6
  P6 --> P7[Phase 7<br/>Analysis & outputs]
  P7 --> P8[Phase 8<br/>Challenge Mode<br/>& demo]
  E[Ethics route<br/>request] -.blocks.-> P3
```

### 3.2 Organisational structure

Four roles (`PROJECT_PLAN.md` §12; names in the [Stakeholder Register](../01-initiation/04-stakeholder-register.md), OQ-10):

| Role | Owns |
|---|---|
| Vision lead | Face, hand and object features; FPS |
| App lead | Desktop app, engine, HMM filter, alerts, SQLite, study tools |
| Statistics lead | `blinkstats`, models, calibration, analysis, simulator, power |
| Research & reporting lead | Protocol, ethics, recruitment, annotation, Shiny, Quarto, demo; this plan |

With three people, one person holds both the App and Vision roles. Accountability per deliverable: [RACI](../01-initiation/04-stakeholder-register.md#3-raci-matrix).

### 3.3 Coding programs

Claude Code orchestrates and plans; Codex may help through the `codex-delegate` skill. Neither commits without a team member reviewing the diff (AGENTS.md, "Orchestrator and helper").

## 4. Managerial process plans

### 4.1 Estimation

Estimates use relative sizing in **ideal person-days** per work package (WBS dictionary), with a 30% contingency because the team is part-time and new to some tools. Estimates are revisited at each milestone with the actual effort.

### 4.2 Schedule (proposed)

Start date and durations are proposals (D-004: no fixed deadline). Ethics is requested in week 1 and runs in parallel.

```mermaid
gantt
    title Blink proposed schedule (start date is a placeholder)
    dateFormat  YYYY-MM-DD
    axisFormat  %d %b
    section Phase 0
    Documentation review & approval      :p0, 2026-11-30, 7d
    Ethics route request                 :eth, 2026-11-30, 21d
    section Phase 1
    Spikes S1–S5                         :s1, after p0, 5d
    Sensing MVP (6 states, logging, CSV) :p1, after s1, 14d
    section Phase 2
    R foundation (analytics, simulator)  :p2, after p0, 21d
    Shiny v1 on synthetic data           :p2b, after p2, 7d
    section Phase 3
    Group T sessions                     :p3, after p1, 7d
    Model training & params_v1           :p3b, after p3, 10d
    section Phase 4
    Statistical engine in app            :p4, after p3b, 14d
    section Phase 5
    Power analysis & pre-registration    :p5, after p3b, 7d
    section Phase 6
    Group E study                        :p6, after p4, 14d
    Annotation & kappa                   :p6b, after p6, 5d
    section Phase 7
    Analysis                             :p7, after p6b, 10d
    Shiny lab, paper, reports            :p7b, after p7, 10d
    section Phase 8
    Challenge Mode & demo rehearsal      :p8, after p7b, 7d
```

### 4.3 Milestones

As in the Charter §6 (M0–M8). A milestone is reached only when its exit evidence exists in the repository.

### 4.4 Resource and staffing plan

| Phase | Vision | App | Statistics | Research & reporting |
|---|---|---|---|---|
| 0 Docs | Review | Review | Review | Lead |
| 1 Sensing MVP | Lead | Lead | Support | Ethics request |
| 2 R foundation | — | Support (DB) | Lead | Shiny v1 |
| 3 Group T | Sessions | Sessions | Training | Sessions lead |
| 4 Engine | Support | Lead | Support | Study tools UX |
| 5 Pre-registration | — | — | Lead | Co-author |
| 6 Study | Sessions | Sessions | Sessions | Lead, annotation |
| 7 Analysis | — | Support | Lead | Paper, Shiny |
| 8 Demo | All | All | All | Lead |

### 4.5 Budget

Zero monetary budget ([Feasibility](../01-initiation/03-feasibility-study.md) §7). The scarce resource is team time; it is tracked per work package.

## 5. Control plans

### 5.1 Requirements management

Requirement IDs live in [requirements.md](../requirements.md). A change is proposed in a pull request that edits `requirements.md` first, then the SRS and RTM. Changing a requirement after the pre-registration freeze changes no confirmatory analysis; it is recorded as a deviation.

### 5.2 Scope change control

1. Anyone may propose a change (issue or pull request).
2. The proposer states the requirement IDs affected, the effort, and the risk to the study.
3. The team decides; the decision is recorded with a D-number.
4. The WBS, SPMP and RTM are updated in the same pull request.

Stretch features (`PROJECT_PLAN.md` §9) enter scope only after M4, and only if the critical path is on schedule.

### 5.3 Schedule control

At the weekly meeting ([Communication Plan](09-communication-plan.md)), each work package owner reports done / in progress / blocked. A work package more than 30% over its estimate triggers a re-plan.

### 5.4 Quality control

See the [QA Plan](11-quality-assurance-plan.md): spec-kit gates, local gate, CI, reviews on two axes.

### 5.5 Reporting

| Report | Frequency | Audience | Content |
|---|---|---|---|
| Status update | Weekly | Team | Work packages, blockers, risks changed |
| Milestone report | At each milestone | Team, instructor (optional) | Exit evidence, deviations, next milestone |
| Final report | End | Instructor | The Quarto paper |

### 5.6 Metrics

| Metric | Source | Purpose |
|---|---|---|
| Work packages done vs planned | WBS status | Schedule control |
| Effort actual vs estimate | Weekly update | Estimation accuracy |
| Requirements traced to a passing test | RTM | Progress on O1–O9 |
| Open questions open | `00-open-questions.md` | Decision backlog |
| CI pass rate on `main` | GitHub Actions | Quality |
| FPS and latency on the demo laptop | Benchmarks | SPEED-FPS, SPEED-ALERT |

## 6. Risk management

See the [Risk Management Plan & Register](08-risk-management-plan.md). Risks are reviewed weekly.

## 7. Technical process plans

| Area | Plan |
|---|---|
| Lifecycle per task | spec-kit (AGENTS.md) |
| Methods | Tests first; deep modules; boundary rule D-002 |
| Tools | Python 3.11, R 4.4+, SQLite, Quarto, GitHub, GitHub Actions, ruff, pytest, testthat, gitleaks |
| Infrastructure | One study/demo laptop; each member's own machine for development |
| Configuration management | [CM Plan](10-configuration-management-plan.md) |
| Verification and validation | [Master Test Plan](../06-verification/33-master-test-plan.md) |
| Product acceptance | [Acceptance Test Plan](../06-verification/35-acceptance-test-plan.md) |

## 8. Closeout plan

1. Final pull requests merged; `main` tagged `v1.0`.
2. Paper and Word documentation pack submitted.
3. Identifiable data deleted per the [DMP](../05-research/29-data-management-plan.md); deletion recorded.
4. Lessons learned written in `docs/lessons-learned.md`.
5. Repository archived or kept private, as the team decides.
