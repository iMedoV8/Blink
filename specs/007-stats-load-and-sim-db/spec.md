# Spec 007: Valid hours and a simulated Blink database

**Branch:** `task/stats-load-and-sim-db` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds three functions to `r/blinkstats/R/ingest.R`, as written in [model-lead.md Phase 2 Step 1](../../docs/guide/model-lead.md#phase-2--step-1--read-the-data-valid-time-a-fake-database), so every analysis and the dashboard can run end to end on a real SQLite file before any volunteer exists.

| Function | Returns |
|---|---|
| `valid_hours(sessions)` | Hours with a visible face per session, named by `session_id`: the exposure for every rate |
| `create_blink_db(path, schema)` | An empty database built from the same `python_app/storage/schema.sql` the Python app uses (a connection) |
| `write_sim_db(sim, path, schema)` | A `simulate_study()` result written into that database: participants, sessions (`session_type = "synthetic"`), observations, events |

Anyone can rebuild the shared file with `write_sim_db(simulate_study(10, seed = 1), "data/sim.sqlite")`; `data/` is git-ignored.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| SIMULATOR | docs/requirements.md | `test-ingest.R`: a simulated study goes into a real database and back with the same sessions and events, and a hidden face reads back as `NA`, never 0 |
| ANALYSIS | docs/requirements.md | `test-ingest.R`: valid hours come from `valid_seconds` (TEST-ANALYSIS exposure) |

**Decisions relied on:** D-002 (statistics in R), D-005 (SQLite, `schema.sql` is the one schema), D-009 (simplest honest form), D-014 (one-page spec).

**Plan phase:** Phase 2 (model-lead.md Phase 2 Step 1): "the tests pass and `load_blink("data/sim.sqlite")` reads the file, with `NA` (never 0) for missing values".

## Rules of RULES.md §3 touched

- **Rates are per valid hour:** `valid_hours()` turns `sessions.valid_seconds` into the exposure.
- **Missing is NULL, never 0:** the round-trip test checks hidden-face rows read back as `NA`.
- **No real participant data:** only simulated sessions; the file lives in git-ignored `data/`; participant codes are the simulator's `SIM01`…
- In the simulated file the simulator's truth stands in for the model's answer (`primary_state`) and `peak_prob` is a random stand-in: the file is for trying code, never for results.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only.

## How it is tested

1. The tests in `r/blinkstats/tests/testthat/test-ingest.R`; they fail before the functions exist.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. `write_sim_db(simulate_study(10, seed = 1), "data/sim.sqlite")` then `load_blink("data/sim.sqlite")` reads it.
4. Local gate: `make check`, `make security`.
