# Spec 009: Each person's set-up, and the script the app runs

**Branch:** `task/stats-setup-fit` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds the personal set-up fit and the script the live app calls after the 30-second set-up, as written in [model-lead.md Phase 3 Step 1](../../docs/guide/model-lead.md#phase-3--step-1--each-persons-set-up-and-the-script-the-app-runs), following [statistics.md §3](../../docs/statistics.md#3-the-personal-set-up-calibration) and [design.md §6](../../docs/design.md#6-the-personal-set-up-call).

| Piece | What it does |
|---|---|
| `fit_setup(setup_obs)` | Eye-openness mixture (cut-off, open mean and SD), head position (yaw and pitch mean and SD from "look forward"), and the quality rule: *accepted* or *insufficient* |
| `setup_values(calibrations, session_id, pop)` | The session's latest accepted set-up, otherwise the population values |
| `inst/scripts/calibrate.R` | `--db … --session …`: fits, writes one `calibrations` row, prints one JSON line, exits 0 (accepted), 2 (insufficient) or 1 (error) |

One addition to the guide's code, also written into the guide and statistics.md §3: a set-up is *insufficient* when "look forward" gives no usable head position (yaw or pitch mean or SD missing, or an SD of 0). Without this, a set-up with good eye frames but no forward frames was *accepted* with a `NaN` head position, and every later window of that person became `Unknown` without any error.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| CALIBRATION | docs/requirements.md | `test-setup.R`: TEST-CALIBRATION-1 (recovers known open/closed values within 10%, cut-off between them), TEST-CALIBRATION-2 (too few closed frames gives insufficient; no usable forward frames gives insufficient), TEST-CALIBRATION-3 (the script exits 0, 2 and 1 as promised on a temporary database); a session uses its accepted set-up, otherwise the population values |

**Decisions relied on:** D-002 (R fits, Python applies), D-005 (the `calibrations` table), D-011 (the personal set-up), D-014 (one-page spec).

**Plan phase:** Phase 3 (model-lead.md Phase 3 Step 1).

## Rules of RULES.md §3 touched

- **Python measures, R decides:** the cut-off and head position are fitted in R and stored in `calibrations`; the app reads them.
- **Fail closed:** an insufficient set-up or an error means the population values, never guessed numbers; exit code 1 on any error.
- **The analysis plan is fixed before the study:** statistics.md §3 gains one clause (no usable head position is insufficient). The plan is not tagged yet; the pull request asks the Analysis lead to read it.
- **No real participant data:** tests use hand-made set-up rows and a temporary database.

**Speed:** `SPEED-FPS` and `SPEED-ALERT` untouched: the script runs once, after the set-up, on the app's worker thread (at most 30 s, design.md §6).

## How it is tested

1. The tests in `r/blinkstats/tests/testthat/test-setup.R`; they fail before the code exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. Local gate: `make check`, `make security`.
