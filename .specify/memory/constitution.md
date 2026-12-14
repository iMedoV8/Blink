# Blink Constitution

These principles bind every spec, plan and task list in this repository, whether written by hand or with spec-kit. The fuller rules are in `AGENTS.md` and `RULES.md`.

## Core Principles

### I. The brief and the requirements are the source of truth

The university brief (`docs/reference/university-brief.pdf`, a local copy that is not in the repository) says what is required; `docs/requirements.md` names each requirement; `docs/decisions.md` records what the team decided; `docs/PROJECT_PLAN.md`, `docs/design.md` and `docs/statistics.md` hold the design. A spec links to requirement names and decisions; it never rewords or contradicts them. When two documents disagree, work stops and the team decides.

### II. Keep it simple

Every feature is built in its simplest honest form ([D-009](../../docs/decisions.md)). Build only what the task covers; add no abstraction until two real uses exist; add no dependency without a reason.

### III. Tests first (NON-NEGOTIABLE)

Tests are written before the code and seen to fail, and each names the requirement it checks. No test is deleted, weakened or skipped to make a task pass. Statistical code is tested on simulated data or hand-made rows with a known answer. Tests never hold real participant data, never open the camera and never use the network.

### IV. Python measures, R decides how to decide (NON-NEGOTIABLE)

Every estimate is made in R: the personal set-up values, the model's weights, the event cut-offs, every analysis, test and interval. Python measures, applies the numbers in `models/params_vN.json`, warns and logs. A missing or broken params file means `UNCALIBRATED`, never guessed numbers.

### V. Statistical integrity (NON-NEGOTIABLE)

The unit of analysis is the trial, event or person, never the frame; intervals resample people. Accuracy comes from leave-one-person-out. The analysis plan (`docs/statistics.md`) is tagged `prereg-v1.0` before the first volunteer; later analyses are labelled exploratory. Results are reported with denominator, interval and number of people, failures included. Missing is NULL and `Unknown`, never 0 and never `Normal`.

### VI. Participants are protected (NON-NEGOTIABLE)

A spoken yes to the agreement before any session; codes, never names; no video; the database is never committed; all sessions seated and stationary; nothing claims Blink is a safety device.

### VII. Speed and reproducibility

`SPEED-FPS` and `SPEED-ALERT` are requirements; a change that can affect them reports numbers before and after, and nothing blocks the live window. Every number in the paper is rebuilt from the database by `quarto render`; the params version is saved on every session and event.

## Quality gates

1. **Before a screen is built:** still images approved by the team.
2. **Before code:** a one-page spec exists.
3. **Before the study:** `docs/statistics.md` is complete and tagged `prereg-v1.0`.
4. **Before a push:** `make check` and `make security` pass.
5. **On every pull request:** CI passes. A teammate's review is optional (D-018).

## Governance

Where this file and the brief differ, the brief wins and this file is corrected. Amended only with the team's agreement, recorded in `docs/decisions.md`.

**Version**: 0.2.0 | **Drafted**: 2026-11-23 | **Simplified**: 2026-11-25 | **Ratified**: not yet
