# Spec: Record the team's answers to the open questions and the analysis-plan fixes

**Branch**: `task/model-grill-decisions` · **Folder**: `specs/001-grill-decisions` · **Created**: 2026-11-26 · **Status**: Draft

## What it does

A documents-only task. A question session with the team lead closed the open questions in
`docs/00-open-questions.md` and fixed places where the analysis plan broke the rules in
`RULES.md` §3. This task records the answers as decisions D-019 to D-022 and updates the
documents that depend on them, so `docs/statistics.md` can be frozen as `prereg-v1.0`.
No code changes; the code they imply is listed under "Follow-up tasks".

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| EXPERIMENT | docs/requirements.md §2 | statistics.md states every test, the tuning and the outside data before the tag |
| ACCURACY | docs/requirements.md §1 | statistics.md §5: per-fold refit, nested tuning, outside rows only ever in training |
| CALIBRATION | docs/requirements.md §2 | statistics.md §7: H1 tested per person |
| FATIGUE-STUDY | docs/requirements.md §2 | statistics.md §7: H2 and its exploratory time model |
| CHALLENGE | docs/requirements.md §2 | statistics.md §10: flat prior |
| EVENT-LOG | docs/requirements.md §1 | design.md §10: Normal rows and timestamp format decided (code is a follow-up) |
| CONDITIONS | docs/requirements.md §1 | study.md §2: camera-angle and movement set by team members |

**Decisions relied on**: D-002 (Python measures, R decides: the outside videos are measured by
the same Python code and mapped in R), D-009 (simplest honest form), D-010 (the session this
changes), D-011 (the one softmax model), D-016/D-018 (how an accepted risk is recorded).

**Plan phase**: 4. Analysis plan — exit evidence: "Tag pushed before the first volunteer".

## Rules of RULES.md §3 touched

- **The unit is the trial, event or person, never the frame:** H1 moves from McNemar on pooled trials to one number per person.
- **Fair testing:** population values, the model and the event settings are refit or chosen inside each fold; outside data are never in a test fold of our volunteers.
- **The analysis plan is fixed before the study:** every change lands before `prereg-v1.0`.
- **No real participant data in the repository:** outside videos and the rows measured from them stay outside the repository.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): no code changes.

## How it is tested

- `make docs-check` passes (links, every requirement has a test in `testing.md`, the document map).
- `make check` and `make security` pass.
- `grep -rn "McNemar\|Overlapping events are allowed\|35 minutes" docs/` finds nothing stale.
- `testing.md` lists the tests the follow-up code tasks must write first.

## Gaps found

- Not verified yet: DMD's real label list, download size and form; UTA-RLDD's licence and
  number of people; the licence of the chosen drive video. Each is checked before use.
- OQ-12 (study laptop) stays open.

## Follow-up tasks (code; each gets its own spec, tests first)

- `brief_export`: Normal rows; local `Timestamp` plus `Timestamp_UTC` (App lead).
- `make_orders.R`: Normal blocks and counterbalanced lighting order (Model lead).
- `h1_personal_vs_population()`, nested tuning in `lopo_predict()`, per-fold population refit (Model lead).
- Outside data: request form, Python batch measurement script, R label mapping (Ahmed).
