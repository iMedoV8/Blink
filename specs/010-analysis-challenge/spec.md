# Spec 010: The Professor Challenge score

**Branch:** `task/analysis-challenge` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Analysis lead

## What it does

Adds `challenge_score(correct)` in `r/blinkstats/R/challenge.R` and its test, exactly as written in [analysis-lead.md Phase 7 Step 1](../../docs/guide/analysis-lead.md#phase-7--step-1--challenge_score). From the list of right and wrong Challenge tries it returns the accuracy, the exact Clopper–Pearson interval, and the Beta posterior from the flat Beta(1, 1) prior with its 95% credible interval ([statistics.md §10](../../docs/statistics.md#10-challenge-mode-challenge)). The Results tab (Phase 6 Step 2) uses it.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| CHALLENGE | docs/requirements.md | `r/blinkstats/tests/testthat/test-challenge.R`: TEST-CHALLENGE-1 (8 right of 10 gives the exact interval and Beta(9, 3)) |

**Decisions relied on:** D-020 (flat Beta(1, 1) prior), D-014, D-018.

**Plan phase:** Phase 7 (analysis-lead.md Phase 7 Step 1), built early because the Results tab needs it.

## Rules of RULES.md §3 touched

- **Report honestly:** the accuracy always comes with its exact interval and the number of tries.
- **No real participant data:** hand-made right/wrong values only.

No speed impact.

## How it is tested

The guide's test fails before `challenge.R` exists; then `Rscript r/blinkstats/tests/run_tests.R`.

## Gaps found

None.
