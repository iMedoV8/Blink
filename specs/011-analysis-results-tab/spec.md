# Spec 011: The Results tab

**Branch:** `task/analysis-results` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Analysis lead

## What it does

Adds the Results tab to Blink Lab, as in [analysis-lead.md Phase 6 Step 2](../../docs/guide/analysis-lead.md#phase-6--step-2--the-results-tab). The server code and the test are the guide's, word for word; the page shows the guide's three parts in the DESIGN.md layout used by the other tabs (no cards):

- **Accuracy (leave-one-person-out):** trials, people, accuracy and its 95% interval, read from `data/results.rds` (made by the Model lead's `make_results.R`). Until that file exists the page says "No results yet: run make_results.R".
- **Is 80% really 80%?:** the reliability chart (`plot_reliability()`, Model lead).
- **Professor Challenge:** reads the `challenge` table every second; "x of n right" with the exact interval, and the Beta curve (`challenge_score()`, spec 010).

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| DASHBOARD, CHALLENGE, ACCURACY, CONFIDENCE | docs/requirements.md | The guide's `r/shiny/tests/testthat/test-results.R` (the Results tab counts the professor's tries live); screenshot in the pull request |

**Decisions relied on:** D-002 (the app computes nothing: every number comes from `results.rds` or `challenge_score()`), D-020, D-014, D-018.

**Plan phase:** Phase 6 (analysis-lead.md Phase 6 Step 2).

## Rules of RULES.md §3 touched

- **Report honestly:** accuracy with its interval and its numbers of trials and people; the Challenge score with its exact interval.
- **No real participant data:** the test adds four hand-made tries to a simulated database.

**Speed:** read-only, its own R process; one `COUNT(*)` on `challenge` per second.

## How it is tested

The guide's test fails before the code exists and passes after; the other dashboard tests still pass (Live, Analysis). Run on a simulated database with a few example tries.

## Gaps found

- **Merge order:** built on the Analysis tab branch (spec 007) with `main` and the Challenge score (spec 010) merged in, so it goes after PR #9, PR #20 and the Challenge pull request.
- **Not shown yet:** H1 and H2 on this tab ("Add the H1 and H2 results the same way once `make_results.R` saves them", the guide). `make_results.R` is not on `main` yet.
