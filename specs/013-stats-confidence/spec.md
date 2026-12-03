# Spec 013: Checking the confidence — reliability chart and Brier score

**Branch:** `task/stats-confidence` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds `r/blinkstats/R/confidence.R` and its tests, as written in [model-lead.md Phase 6 Step 2](../../docs/guide/model-lead.md#phase-6--step-2--accuracy-and-the-confidence-check), following [statistics.md §6](../../docs/statistics.md#6-checking-the-confidence-confidence).

| Function | Returns |
|---|---|
| `reliability_table(prob, correct, person, bins, B)` | Trial predictions in 5 probability bins: mean probability, share right, a 95% interval that resamples **people**, number of trials and of people per bin |
| `brier_score(probs, truth, states)` | Squared gaps between the probabilities and the outcome (1 for the true state, 0 otherwise), **summed over the states** and averaged over predictions (Brier 1950; 0 is perfect, 2 is the worst) |
| `brier_no_skill(truth, states)` | The Brier score of a model that always predicts each state's overall share: the comparison statistics.md §6 promises |
| `plot_reliability(rel)` | The reliability chart (diagonal = "80% means 80%") |

Two changes against the guide and the plan, also written into them:
- statistics.md §6 said the Brier score is "the average … over the six states", while the guide's code and test sum over the states. The plan's wording now says summed over the states and averaged over trials, the original definition, so the number has one meaning.
- statistics.md §6 promises a comparison with a "no-skill" model, which the guide's code did not compute: `brier_no_skill()` is added, with a test.

Not in this step: `inst/scripts/make_results.R`. It reads the output of `make_params_v1.R` (`data/lopo_personal.rds`), which is added with Phase 3 Step 4; both scripts land together.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| CONFIDENCE | docs/requirements.md | `test-confidence.R`: TEST-CONFIDENCE-1 (honest simulated probabilities sit on the diagonal with every bin's interval covering its share; the Brier score of perfect and coin-flip predictions is 0 and 0.5); the no-skill Brier score on hand-made labels |

**Decisions relied on:** D-002 (statistics in R), D-020 (fair testing: the chart uses leave-one-person-out probabilities), D-014 (one-page spec).

**Plan phase:** Phase 6 Step 2, code and tests only (the real run waits for the study).

## Rules of RULES.md §3 touched

- **The unit is the trial and the person:** one prediction per trial; every bin's interval resamples people.
- **Report honestly:** a probability is called calibrated only after this check; the Brier score is reported next to the no-skill reference; each bin reports its trials and people.
- **The analysis plan is fixed before the study:** statistics.md §6 wording corrected before `prereg-v1.0`.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only.

## How it is tested

1. `test-confidence.R`; it fails before `confidence.R` exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. Local gate: `make check`, `make security`.
