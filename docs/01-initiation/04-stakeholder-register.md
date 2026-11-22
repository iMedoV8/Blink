# Stakeholder Register & RACI

| | |
|---|---|
| Document ID | BLK-DOC-04 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [Project Charter](01-project-charter.md), [Communication Plan](../02-planning/09-communication-plan.md), [StRS](../03-requirements/12-stakeholder-requirements.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; names to fill (OQ-10) |

---

## 1. Stakeholder register

| ID | Stakeholder | Role in the project | Interests and expectations | Influence | Interest | Strategy |
|---|---|---|---|---|---|---|
| SH-01 | Course instructor | Evaluator; sets the brief | Every brief requirement met; R used for statistics; sound methods; honest limits; a working demo | High | High | **Manage closely**: share milestones; invite to the Challenge Mode demo |
| SH-02 | Vision lead `[TEAM TO FILL]` | Builds face, hand and object sensing | Reliable features; achievable FPS | High | High | Manage closely |
| SH-03 | App lead `[TEAM TO FILL]` | Builds the desktop app, engine, alerts, database, study tools | Clear interfaces; stable params format | High | High | Manage closely |
| SH-04 | Statistics lead `[TEAM TO FILL]` | Builds `blinkstats`, trains models, runs the analysis | Clean data; enough participants; fixed analysis plan | High | High | Manage closely |
| SH-05 | Research & reporting lead `[TEAM TO FILL]` | Protocol, ethics, recruitment, annotation, dashboard, paper, demo | Ethics approval; well-run sessions; reproducible outputs | High | High | Manage closely |
| SH-06 | Group T participants | Provide training data | Short, comfortable sessions; privacy; can withdraw | Low | Medium | **Keep informed**: information sheet, consent, debrief |
| SH-07 | Group E participants | Provide evaluation data | Same as SH-06; the fatigue block may be boring | Low | Medium | Keep informed |
| SH-08 | Annotators (team members) | Label trials | Clear guidelines; manageable workload | Medium | Medium | **Keep satisfied**: annotation guidelines, training |
| SH-09 | University ethics / data-protection office | Approves human-participant work | Consent, data minimisation, DPIA | High | Low | **Keep satisfied**: ask early (OQ-09) |
| SH-10 | Drivers (hypothetical end users) | The people a real product would serve | Fewer false alarms; no missed sleepiness; privacy | Low | Low | Monitor: represented through requirements |
| SH-11 | Other students and future readers | May read the paper or reuse the method | Clear, reproducible documentation | Low | Low | Monitor |

## 2. Power–interest grid

```mermaid
quadrantChart
    title Stakeholder power and interest
    x-axis Low interest --> High interest
    y-axis Low influence --> High influence
    quadrant-1 Manage closely
    quadrant-2 Keep satisfied
    quadrant-3 Monitor
    quadrant-4 Keep informed
    Instructor: [0.9, 0.9]
    Team leads: [0.95, 0.8]
    Ethics office: [0.3, 0.85]
    Annotators: [0.55, 0.55]
    Participants: [0.6, 0.2]
    End drivers: [0.2, 0.15]
    Future readers: [0.25, 0.3]
```

## 3. RACI matrix

R = Responsible (does the work), A = Accountable (one owner, signs off), C = Consulted, I = Informed.

| Deliverable | Vision lead | App lead | Statistics lead | Research & reporting lead | Instructor |
|---|---|---|---|---|---|
| Documentation suite | C | C | C | **A/R** | I |
| Face, hand, object features | **A/R** | C | C | I | — |
| Desktop app, engine, alerts | C | **A/R** | C | I | — |
| Database schema and ICD | C | **A/R** | R | I | — |
| `params_vX.json` format (contract) | C | R (import) | **A/R** (export) | I | — |
| `blinkstats` package, models | I | C | **A/R** | C | — |
| Simulator and power analysis | — | — | **A/R** | C | — |
| Study protocol, ethics pack | I | I | C | **A/R** | C (route) |
| Recruitment and sessions | R | R | R | **A/R** | — |
| Annotation | R | R | C | **A/R** | — |
| Pre-registration (SAP) | I | I | **A/R** | R | I |
| Statistical analysis | — | — | **A/R** | C | — |
| Shiny dashboard | — | C | R | **A/R** | — |
| Quarto paper and reports | C | C | R | **A/R** | I |
| Calibration wizard, PVT, KSS, Challenge Mode UI | C | **A/R** | C | C | — |
| Demo and presentation | R | R | R | **A/R** | I |
| Local gate and CI | C | **A/R** | R | I | — |

## 4. Team contact list

`[TEAM TO FILL]`: names, preferred contact channel and availability. Kept out of the repository if it contains personal phone numbers or emails; store it in the team's private channel instead.
