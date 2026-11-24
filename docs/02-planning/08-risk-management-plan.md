# Risk Management Plan & Risk Register

| | |
|---|---|
| Document ID | BLK-DOC-08 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [SPMP](06-project-management-plan.md), [Feasibility Study](../01-initiation/03-feasibility-study.md), [Threat Model](../04-design/26-threat-model.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft, extending blueprint §28 |

---

## 1. Process

1. **Identify:** anyone adds a risk at any time (pull request to this file).
2. **Analyse:** probability (1–5) × impact (1–5) = score.
3. **Plan a response:** avoid, reduce, transfer or accept, with an owner, a trigger and a contingency.
4. **Monitor:** reviewed at the weekly meeting; a triggered risk becomes an issue with an action.
5. **Close:** when it can no longer happen.

### Scales

| Score | Probability | Impact |
|---|---|---|
| 1 | Rare (< 10%) | Negligible: hours of rework |
| 2 | Unlikely (10–30%) | Minor: days of rework, no effect on results |
| 3 | Possible (30–50%) | Moderate: a feature or analysis weakened |
| 4 | Likely (50–80%) | Major: a requirement or hypothesis at risk |
| 5 | Almost certain (> 80%) | Severe: the study or demo fails |

**Rating:** 1–6 low, 8–12 medium, 15–25 high. High risks are discussed every week.

## 2. Risk register

| ID | Risk | Category | P | I | Score | Response (strategy: action) | Owner | Trigger | Contingency |
|---|---|---|---|---|---|---|---|---|---|
| R-01 | Eating and drinking are not visually separable often enough | Technical | 4 | 3 | 12 | Reduce: interaction features over time; S5 spike; controlled lighting and props | Vision | S5 shows < 80% object detection | Report class-level limits honestly (CONDITIONS); merge into "hand-to-mouth" for analysis only if the team agrees |
| R-02 | Phone visible but not used is flagged as phone use | Technical | 3 | 3 | 9 | Reduce: require hand–phone and phone–ear/face interaction over time (T06) | Vision | False phone alerts in staged "phone on table" trials | Raise the minimum interaction duration via the R-estimated rule |
| R-03 | Laptop too slow for face + hands + YOLO at ≥ 15 FPS | Technical | 3 | 4 | 12 | Reduce: S1/S2 spikes; YOLO on a worker thread at 5 Hz | Vision | S2 median FPS < 15 | Lower resolution, hands at 7.5 Hz, YOLO at 2–3 Hz |
| R-04 | MediaPipe does not support the installed Python | Technical | 5 | 2 | 10 | Avoid: Python 3.11 venv (README) | App | Install fails | Use 3.12 |
| R-05 | Too few participants for the planned tests | Statistical | 3 | 5 | 15 | Reduce: power analysis before Group E; recruit early | Statistics | Power analysis N > recruitable | Narrow the claims: H1 confirmatory, others exploratory; say so in the SAP |
| R-06 | Training data leaks into evaluation | Statistical | 2 | 5 | 10 | Avoid: Group T/E split by person; LOPO-CV; code review on the split (second review) | Statistics | Same participant code in both groups | Re-run evaluation without the leaked data; report |
| R-07 | Frame-level pseudo-replication inflates significance | Statistical | 3 | 4 | 12 | Avoid: trial/participant unit; cluster bootstrap; mixed models (RULES §3) | Statistics | Any interval computed over frames | Recompute at participant level |
| R-08 | The fatigue block does not induce measurable sleepiness | Research | 3 | 3 | 9 | Reduce: afternoon/evening sessions; monotonous video; warm, dim room | Research & reporting | KSS flat across the block for most participants | Report as a null/limited result; H2/H3 become exploratory |
| R-09 | Ethics approval delays or blocks the study | Ethics | 3 | 5 | 15 | Reduce: ask in week 1 (OQ-09); prepare a complete pack | Research & reporting | No answer after 3 weeks | Run Group T with team members only (if allowed) and keep building on the simulator; postpone Group E |
| R-10 | A participant's face or identity leaks (video, names in repo) | Privacy | 2 | 5 | 10 | Avoid: no raw video by default; pseudonyms; DB git-ignored; gitleaks; review | Research & reporting | Any identifiable file in a commit | Remove from history, report to the team and ethics office as required |
| R-11 | Annotator disagreement (low κ) | Research | 3 | 3 | 9 | Reduce: annotation guidelines; training round; adjudication | Research & reporting | κ < 0.6 on the pilot | Refine definitions; re-annotate pilot |
| R-12 | GMM calibration fails for some faces (no bimodality, glasses) | Technical/Stat | 3 | 3 | 9 | Reduce: S4 spike; calibration quality check; fallback to population threshold marked UNCALIBRATED-personal | Statistics | Calibration quality "insufficient" | Repeat calibration; use the population threshold and record it |
| R-13 | Live demo fails (camera, lighting, crash) | Delivery | 3 | 4 | 12 | Reduce: two rehearsals in the demo room; checklist | Research & reporting | Rehearsal failure | Recorded numeric replay mode (clearly labelled) |
| R-14 | Team member unavailable for weeks | People | 3 | 3 | 9 | Reduce: RACI with backups; documented interfaces | Research & reporting | Missed two weekly meetings | Reassign work packages; descope stretch features |
| R-15 | Scope creep from stretch features | Management | 3 | 3 | 9 | Avoid: stretch only after M4 (SPMP §5.2) | Research & reporting | Stretch work before M4 | Stop and return to the critical path |
| R-16 | Python and R implementations of the same calculation disagree | Technical | 2 | 4 | 8 | Reduce: agreement test within 1e-6 (RULES §2) | App + Statistics | Agreement test fails | Treat R as the reference; fix Python |
| R-17 | Params file malformed or wrong version at runtime | Technical | 2 | 3 | 6 | Reduce: JSON Schema validation; fail closed to UNCALIBRATED | App | Validation error | Load the last valid version; show UNCALIBRATED |
| R-18 | Ultralytics AGPL-3.0 licence conflicts with future publication | Legal | 2 | 2 | 4 | Accept for now: private educational use; record in an ADR | App | Decision to publish the code | Replace YOLO or comply with AGPL |
| R-19 | Pre-registered analysis turns out impossible (model will not converge) | Statistical | 3 | 3 | 9 | Reduce: SAP pre-specifies fallback models | Statistics | Convergence failure | Use the pre-specified fallback; report as such |
| R-20 | Results look worse than hoped, temptation to tune on test data | Integrity | 3 | 5 | 15 | Avoid: frozen SAP; frozen `params_v1`; second review of evaluation code | Statistics | Any change to params after Group E starts | Report the frozen results; label any later analysis exploratory |

## 3. Heat map (current scores)

| Impact → / Probability ↓ | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | | R-04 | | | |
| **4** | | | R-01 | | |
| **3** | | | R-02, R-08, R-11, R-12, R-14, R-15, R-19 | R-03, R-07, R-13 | R-05, R-09, R-20 |
| **2** | | R-18 | R-17 | R-16 | R-06, R-10 |
| **1** | | | | | |

High risks (score ≥ 15): R-05, R-09 and R-20 are discussed every week until their score falls.
