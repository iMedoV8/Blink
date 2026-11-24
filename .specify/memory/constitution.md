# Blink Constitution

These principles bind every spec, plan and task list produced with spec-kit in this repository. The fuller rules are in `AGENTS.md` and `RULES.md`. They are adapted from the constitution of the Slash projects, with the parts about statistics and study participants added.

## Core Principles

### I. The brief and the requirements are the source of truth

The university brief (`docs/reference/university-brief.pdf`) says what is required. `docs/requirements.md` gives each requirement an ID, `docs/decisions.md` records what the team decided, and `docs/PROJECT_PLAN.md` holds the design. One task is one spec-kit feature. A spec links to requirement IDs and decisions; it never restates, replaces or contradicts them. When a spec needs a requirement or a decision changed, or two documents disagree, work stops and the team decides.

### II. Tests first (NON-NEGOTIABLE)

Tests are written before the code and seen to fail. Each test names the requirement it checks. No existing test is deleted, weakened or skipped to make a task pass. Statistical code is tested against known truth: simulator data or hand-made rows whose answer is known. Tests never hold real participant data, never open the camera and never call a paid or cloud model. Task lists put each test before the code it checks.

### III. Python measures, R decides how to decide (NON-NEGOTIABLE)

Every statistical and mathematical estimate is made in R: thresholds, mixture models, control-chart limits, classifier coefficients, transition matrices, confidence calibration, and every analysis, test and interval. Python measures (landmarks, EAR, angles, distances), applies the parameters R exported to `models/params_vX.json`, alerts and logs. A value used before R has produced one is marked `UNCALIBRATED`. When a params file is missing or invalid, the app fails closed: it says it is uncalibrated.

### IV. Statistical integrity (NON-NEGOTIABLE)

The unit of analysis is the trial, event or participant, never the frame, and uncertainty is resampled or modelled by participant. Training participants and evaluation participants are different people; nothing is tuned on evaluation data. The analysis plan is fixed in the statistical analysis plan (`docs/05-research/28-statistical-analysis-plan.md`, tagged `prereg-v1.0`) before the main study, and anything decided after seeing the data is labelled exploratory. Every result is reported with its denominator, its interval and its number of participants, failures included. A raw score is not called a probability until it is calibrated and checked. Missing data is NULL and `Unknown`, never 0 and never `Normal`. Every plan names the rules in `RULES.md` §3 it touches and the test that covers each.

### V. Participants are protected (NON-NEGOTIABLE)

Written consent comes before any session. Participants are coded, never named. No raw video is stored without written consent for that session, and none is ever committed. The database is never committed. All sessions are seated and stationary, and nothing claims the system is a safety device or predicts crashes.

### VI. Performance is a requirement

The speed targets (`SPEED-…`) in `docs/requirements.md` are requirements with numbers, proposed until measured. Every plan states which targets it can affect, or "none" with a reason. A task that touches a target reports the number before and after. A measured regression blocks the merge unless a recorded decision accepts it. Nothing blocks the live window.

### VII. Reproducible by construction

Every figure and number in the paper and reports is rebuilt from the database by code: one `quarto render`, no hand-pasted values. Parameter and model versions are recorded on every session and event. Package versions are pinned (`requirements.txt`, `renv.lock`).

### VIII. Small, deep, in scope

Build only what the task covers, inside the paths it names. Prefer a lot of behaviour behind a small interface; add no abstraction until two real uses exist. No dependency is added without checking its licence and its known vulnerabilities.

## Quality gates

1. **Before design is built:** new screens exist as stills and the team approved them.
2. **Before code:** spec, clarifications, plan and task list exist and `/speckit-analyze` reports no open finding.
3. **Before the main study:** the statistical analysis plan (`docs/05-research/28-statistical-analysis-plan.md`) is frozen and agreed, with the sample size justified by simulation.
4. **Before a push:** the local gate in `RULES.md` §5 passes.
5. **On every pull request:** the required checks in `RULES.md` §6 pass. A red or skipped check blocks the merge.

## Workflow

`/speckit-specify` → `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → `/speckit-implement`. Feature folders are named `specs/NNN-<name>`. Branches are `task/<task-id>-<short-name>`; one task, one pull request, squash merged; `main` always runs and always rebuilds the analysis. Every task needs the team's go-ahead, and no task starts before its dependencies are done.

## Governance

This constitution governs all spec-kit work in this repository. Where it and the university brief differ, the brief wins and this file is corrected. It is amended only with the team's agreement, recorded in `docs/decisions.md`; the version below is raised with each amendment. It was written on 2026-11-23 by adapting the Slash Voice constitution and has not yet been read by the team.

**Version**: 0.1.0 | **Drafted**: 2026-11-23 | **Ratified**: not yet
