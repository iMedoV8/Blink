# Spec 008: Fair accuracy — leave-one-person-out and the cluster bootstrap

**Branch:** `task/stats-accuracy` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds `r/blinkstats/R/accuracy.R` and its tests, as written in [model-lead.md Phase 2 Step 2](../../docs/guide/model-lead.md#phase-2--step-2--accuracy-leave-one-person-out-and-the-cluster-bootstrap), implementing [statistics.md §5](../../docs/statistics.md#5-fair-accuracy-leave-one-person-out-accuracy-experiment).

| Function | Returns |
|---|---|
| `lopo_predict(windows, states, feature_names, trainer)` | Window probabilities, each from a model trained without that person |
| `trial_predictions(window_probs, trials, states, step_ms, skip_ms)` | One answer per trial: highest mean probability, first 0.5 s ignored; `Unknown` (NA probabilities) under half the expected windows |
| `accuracy_table(pred, states)` | Confusion matrix, accuracy (Unknown counts as wrong), **accuracy without Unknown trials and their count**, precision / recall / F1 per state |
| `cluster_boot_ci(trials, metric, B, seed)` | 95% percentile interval resampling **people** with all their trials |

One addition to the guide's code, also written into the guide: statistics.md §5 promises accuracy "also reported without Unknown", which the guide's `accuracy_table()` did not compute. It now also returns `accuracy_known` (correct ÷ trials that are not Unknown) and `n_unknown`.

The measured coverage of the cluster bootstrap with 10 people is written into statistics.md §12 (replacing the guide-time figure), as the guide asks.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| ACCURACY | docs/requirements.md | `test-accuracy.R`: TEST-ACCURACY-1 (metrics on a hand-made confusion matrix, with and without Unknown), TEST-ACCURACY-2 (leave-one-person-out never trains on the tested person, checked with a spy trainer), TEST-ACCURACY-3 (cluster bootstrap coverage in simulation; slow, `BLINK_SLOW_TESTS=1`) |
| EXPERIMENT | docs/requirements.md | `test-accuracy.R`: one prediction per trial from the mean probability, `Unknown` when too few windows |

**Decisions relied on:** D-002 (statistics in R), D-020 (fair testing on people never seen), D-009 (simplest honest form), D-014 (one-page spec).

**Plan phase:** Phase 2 (model-lead.md Phase 2 Step 2).

## Rules of RULES.md §3 touched

- **Fair testing:** every prediction comes from a model that never saw that person; a spy trainer proves it.
- **The unit is the trial or person, never the frame:** one prediction per trial; intervals resample people.
- **Report honestly:** the measured bootstrap coverage (below 95% with 10 people) goes into statistics.md §12; the slow test is never tuned to pass. Unknown trials count as wrong, and the share without them is reported next to it, with the number of Unknown trials.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only.

## How it is tested

1. The tests in `r/blinkstats/tests/testthat/test-accuracy.R`; they fail before `accuracy.R` exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green; once with `BLINK_SLOW_TESTS=1` for the coverage check.
3. Local gate: `make check`, `make security`.

## Not covered

Refitting the population and fill values inside each fold, and nested choice of event settings: Phase 6 (`lopo_refit`, `nested_events`, TEST-ACCURACY-4).
