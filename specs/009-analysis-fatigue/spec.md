# Spec 009: H2, eye closure before each sleepiness rating

**Branch:** `task/analysis-fatigue` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Analysis lead

## What it does

Adds `eye_closure_before()` in `r/blinkstats/R/fatigue.R` and its tests, exactly as written in [analysis-lead.md Phase 6 Step 1](../../docs/guide/analysis-lead.md#phase-6--step-1--h2-fatigue-and-conditions). For each sleepiness rating it takes the share of frames with the eyes below that person's cut-off in the 5 minutes before it, counting only the drive (never the acted trials before it). The rating at the start of the drive has no drive frames and gives `NA`.

These numbers feed H2 ([statistics.md §7](../../docs/statistics.md#7-hypotheses)): the repeated-measures correlation (`rmcorr`) between eye closure and sleepiness within each person. A test checks that `rmcorr` finds a within-person rise that differences between people would hide.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| FATIGUE-STUDY | docs/requirements.md | `r/blinkstats/tests/testthat/test-fatigue.R`: TEST-FATIGUE-STUDY-2 (eye closure in the 5 minutes before each rating; only the drive counts; rmcorr finds the within-person rise) |

**Decisions relied on:** D-002, D-020 (H2 stays `rmcorr`; time is stated as a limit, one exploratory mixed model), D-014, D-018.

**Plan phase:** Phase 6 (analysis-lead.md Phase 6 Step 1).

## Rules of RULES.md §3 touched

- **The unit is the person and the rating, never the frame:** frames only build one eye-closure number per rating; the test is within person.
- **Missing is NULL:** a rating with no drive frames gives `NA` and is dropped and counted, never 0.
- **No real participant data:** hand-made rows and simulated numbers only.

No speed impact: offline R analysis.

## How it is tested

The guide's three tests; the two that call `eye_closure_before()` fail before `fatigue.R` exists. Then `Rscript r/blinkstats/tests/run_tests.R`.

## Gaps found

- **Not done here:** running H2 and accuracy by lighting (CONDITIONS) on the study data. The guide adds those lines at the end of the Model lead's `make_results.R`, which is not on `main` yet. TEST-CONDITIONS-1 is in the Model lead's `test-accuracy.R`.
- `docs/testing.md` names the function `h2_fatigue()`; the guide's code calls it `eye_closure_before()` plus `rmcorr::rmcorr()`. The test list now points to this test file.
