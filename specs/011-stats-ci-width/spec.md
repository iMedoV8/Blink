# Spec 011: How precise will we be? Interval width by study size

**Branch:** `task/stats-ci-width` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds `ci_width_by_n()` and its test, as written in [model-lead.md Phase 3 Step 3](../../docs/guide/model-lead.md#phase-3--step-3--how-precise-will-we-be-sample-size), and fills the `[TO FILL …]` in [statistics.md §9](../../docs/statistics.md#9-simulator-and-sample-size-simulator) with its table: the average width of the 95% cluster-bootstrap interval of accuracy for 8, 10, 12 and 14 people.

| Function | Returns |
|---|---|
| `ci_width_by_n(n_grid, reps, trials, mean_acc, acc_sd, B, seed)` | One row per study size: the mean width of the 95% interval over `reps` simulated studies. Each person's accuracy is drawn from a Beta distribution with mean `mean_acc` and SD `acc_sd`; each has `trials` trials; the interval resamples people |

The table states its assumptions next to it: a mean accuracy of 0.80 and a between-person SD of 0.08 are **guesses**, to be replaced after the pilot (and said so), and the interval is the quick people-resampling interval, not the full leave-one-person-out pipeline.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| SIMULATOR | docs/requirements.md | `test-precision.R`: more people give a narrower interval; the table is in statistics.md §9 |

**Decisions relied on:** D-009 (simplest honest form: precision by simulation, no formal power analysis), D-014 (one-page spec).

**Plan phase:** Phase 3 (model-lead.md Phase 3 Step 3): "table in statistics.md".

## Rules of RULES.md §3 touched

- **The analysis plan is fixed before the study:** this fills one of the open parts of statistics.md before `prereg-v1.0`.
- **Report honestly:** the inputs are labelled guesses; the widths are expected widths under those guesses, not results.
- **The unit is the person:** the simulated interval resamples people.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only.

## How it is tested

1. `r/blinkstats/tests/testthat/test-precision.R`; it fails before the function exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. `ci_width_by_n()` with its defaults (seed 1) produces the table written into statistics.md §9; re-running gives the same numbers.
4. Local gate: `make check`, `make security`.
