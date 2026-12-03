# Spec 008: Check a session is complete (pilot and study days)

**Branch:** `task/analysis-pilot-checks` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Analysis lead

## What it does

Adds `check_session(db, session_id)` in `r/blinkstats/R/checks.R` and its test, exactly as written in [analysis-lead.md Phase 3 Step 1](../../docs/guide/analysis-lead.md#phase-3--step-1--check-the-pilot-sessions). It counts how many rows one session saved in each table (observations, set-up rows, events, trials, excluded trials, sleepiness ratings), so after each pilot or study session we can see nothing is missing.

For a 39-minute session we expect about 23,000 observations, 26 trials rows and 4 ratings (the guide's numbers).

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| EXPERIMENT | docs/requirements.md | `r/blinkstats/tests/testthat/test-checks.R` (a simulated 30 s session has 300 observations and 0 trials) |

**Decisions relied on:** D-005 (SQLite, read-only), D-014, D-018.

**Plan phase:** Phase 3 (analysis-lead.md Phase 3 Step 1). The pilot itself (2 sessions in week 6) and running the check on them are still to do.

## Rules of RULES.md §3 touched

- **No real participant data:** the test uses a simulated database only. The function opens the database read-only.

No speed impact: run by hand after a session.

## How it is tested

The guide's test, which fails before `checks.R` exists; then `Rscript r/blinkstats/tests/run_tests.R`.

## Gaps found

- **Needs the Model lead's `write_sim_db()`** (model-lead.md Phase 2 Step 1) on `main`: the test builds its simulated database with it, so it fails until then.
