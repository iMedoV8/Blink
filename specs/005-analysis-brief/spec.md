# Spec 005: The brief's analyses and the Black Box window

**Branch:** `task/analysis-brief` · **Status:** Draft · **Created:** 2026-12-02 · **Role:** Analysis lead

## What it does

Adds `r/blinkstats/R/analysis.R` and its tests exactly as written in [analysis-lead.md Phase 2 Step 1](../../docs/guide/analysis-lead.md#phase-2--step-1--the-briefs-analyses):

| Function | Returns |
|---|---|
| `rate_per_hour(n_events, valid_hours)` | Events per valid hour with an exact Poisson 95% interval |
| `episode_summary(events)` | Count and median duration (Q1, Q3) per session and behaviour |
| `rates_by_behaviour(events, sessions)` | Episodes per valid hour for each behaviour, over all sessions |
| `compare_sessions(events, sessions, behavior)` | Poisson regression with `offset(log(valid hours))` by lighting; quasi-Poisson when dispersion > 1; rate ratios with intervals |
| `event_window(obs, event, seconds = 10)` | The Black Box: measurements from 10 s before an event to 10 s after it |

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| ANALYSIS | docs/requirements.md | `test-analysis.R`: TEST-ANALYSIS-2 (rate and exact interval on hand-made numbers); episode counts and median duration; rate ratio near 2 on simulated counts |
| BLACK-BOX | docs/requirements.md | `test-analysis.R`: TEST-BLACK-BOX-1 (the 20-second window) |

**Decisions relied on:** D-002 (every statistic in R), D-005 (SQLite `events` and `sessions` tables), D-009 (simplest honest form), D-014 (one-page spec), D-018 (optional review).

**Plan phase:** Phase 2 (analysis-lead.md Phase 2 Step 1): "every analysis returns the known counts, durations and rates".

## Rules of RULES.md §3 touched

- **Event counts come from the `events` table; rates are per valid hour:** every count is a row of `events`; exposure is `sessions.valid_seconds`.
- **The unit is the event or session, never the frame:** rate intervals are exact Poisson on counts.
- **No real participant data:** tests use hand-made rows and simulated counts only.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R analysis only.

## How it is tested

1. The guide's tests in `r/blinkstats/tests/testthat/test-analysis.R`; they fail before `analysis.R` exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. Local gate: `make check`, `make security` (anything that cannot run on this laptop is said so in the pull request).

## Gaps found (for the team, not changed here)

- statistics.md §8 also lists the share of valid time, the heat map of risky time per minute and the confidence box plots; the guide's code has no function for them, so **TEST-ANALYSIS-3 stays "to build"**.
- `event_window()` ends an open event (`end_t_ms` NULL) at the last row of **every** session's observations, not its own session's. It only matters when `obs` holds several sessions and the event is still open.
- `episode_summary()` gives `NA` durations for a group with an open event (`duration_ms` NULL); `rates_by_behaviour()` leaves out a behaviour with no episodes instead of reporting 0.
