# Quality Assurance Plan

| | |
|---|---|
| Document ID | BLK-DOC-11 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Statistics lead |
| Reviewers | Whole team |
| Related | [RULES.md](../../RULES.md), [constitution](../../.specify/memory/constitution.md), [Master Test Plan](../06-verification/33-master-test-plan.md), [CM Plan](10-configuration-management-plan.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; structure after IEEE 730 |

---

## 1. Purpose and quality goals

Quality for Blink has four parts, in this order:

1. **Statistical integrity:** results are honest, reproducible and computed at the right unit, with uncertainty (RULES §3).
2. **Participant protection:** consent, privacy, safety (RULES §3).
3. **Correctness:** the software does what the requirements say, proven by tests (RULES §2).
4. **Performance and usability:** the live app is fast and clear enough to be useful (RULES §4).

## 2. Quality gates

```mermaid
flowchart LR
  A[Idea / task] --> R{Definition<br/>of Ready}
  R -->|yes| S[spec-kit:<br/>spec → clarify → plan → tasks]
  S --> AN{/speckit-analyze<br/>no open findings}
  AN -->|yes| T[Tests written,<br/>seen failing]
  T --> C[Code]
  C --> L{Local gate<br/>make check + security}
  L -->|green| PR[Pull request]
  PR --> CI{CI checks}
  CI -->|green| RV{Review on<br/>two axes}
  RV -->|approved| M[Squash merge]
  M --> D{Definition<br/>of Done}
```

### 2.1 Definition of Ready (a task may start)

- [ ] The requirement IDs it covers exist in `requirements.md`.
- [ ] Its dependencies are done (WBS).
- [ ] Open questions that affect it are answered.
- [ ] The team gave the go-ahead.

### 2.2 Definition of Done (a task is finished)

- [ ] Spec, plan and tasks exist and were reviewed.
- [ ] Tests named after the requirement IDs exist, were seen failing, now pass.
- [ ] `make check` and `make security` pass; CI is green.
- [ ] Review done on both axes (standards, spec), by a team member other than the author.
- [ ] Statistical-integrity and privacy rules touched are named in the PR with their tests.
- [ ] Performance targets touched are measured before and after.
- [ ] Documents affected (SRS, ICD, data dictionary, RTM) are updated in the same PR.
- [ ] No hard-coded threshold, coefficient or statistic in Python (D-002).

## 3. Reviews

| Review | What | Who | When |
|---|---|---|---|
| Document review | Each BLK-DOC document | A team member other than the owner | Before status *Reviewed* |
| Spec review | spec.md, plan.md, tasks.md | The team | Before implementation |
| Code review: standards axis | Rules in AGENTS.md and RULES.md | Reviewer | Every PR |
| Code review: spec axis | Does it do what the requirement says, nothing missing, nothing extra? | Reviewer | Every PR |
| Second review | Train/eval split, pre-registration, evaluation metrics, personal data stored | A second team member | Before merge (RULES §3) |
| Statistical review | Unit of analysis, intervals, model assumptions, leakage | Statistics lead | Every analysis PR |
| Pre-registration review | SAP | Whole team | Before freeze |
| Milestone audit | Exit evidence vs claims (CM Plan §8) | Research & reporting lead | Each milestone |

### Review checklist (paste into PR reviews)

- [ ] Tests first and named after requirement IDs
- [ ] No frame-level statistics; unit stated; uncertainty by participant
- [ ] No Group E data in training or tuning
- [ ] No new number estimated in Python
- [ ] Missing values are NULL/Unknown, not 0/Normal
- [ ] Events counted from `events`, rates per valid hour
- [ ] No personal data, faces or database files in the diff
- [ ] Docs updated (SRS/ICD/data dictionary/RTM)
- [ ] Performance numbers given if a target is touched

## 4. Standards and conventions

- Workflow and rules: AGENTS.md, RULES.md, the spec-kit constitution.
- Coding: [Coding Standards](../07-delivery/36-coding-standards.md).
- Documents: [docs/README.md](../README.md) document control.
- Tests: [Master Test Plan](../06-verification/33-master-test-plan.md).

## 5. Tools

| Purpose | Tool |
|---|---|
| Python lint and format | ruff |
| Python tests | pytest |
| R tests | testthat |
| Secret scanning | gitleaks |
| CI | GitHub Actions `checks.yml` |
| Documentation consistency | `make docs-check` (links, IDs, headers) |
| Not yet wired in | `pip-audit`, `lintr`, benchmarks (`make perf`) |

## 6. Quality metrics

| Metric | Target | Source |
|---|---|---|
| CI pass rate on `main` | 100% (never merge red) | GitHub Actions |
| Requirements with at least one passing test | 100% of brief requirements and extra features at M7 | RTM |
| Statistical functions with known-truth tests | 100% | testthat |
| Python–R agreement tests | All pass within 1e-6 | pytest/testthat |
| Annotation agreement (Cohen's κ) | ≥ 0.6 (proposed) | Annotation |
| Open questions older than 2 weeks | 0 | Open questions doc |
| Pull requests merged without review | 0 | GitHub |

## 7. Problem reporting and corrective action

1. A defect is reported as a GitHub issue (bug template: no personal data).
2. Fix starts with a failing reproduction (AGENTS.md, "No fix before a failing reproduction").
3. A regression test is added before the fix.
4. If the defect affected results already reported, the affected analysis is re-run and the change is noted in the paper.

## 8. Records

Kept in the repository: PR reviews, CI logs (on GitHub), decisions, meeting notes, milestone reports, the frozen pre-registration and the export manifests.
