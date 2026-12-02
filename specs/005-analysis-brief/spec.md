# Spec 005: The brief's analyses and the Black Box window

**Branch:** `task/analysis-brief` · **Status:** Draft · **Created:** 2026-12-02 · **Role:** Analysis lead

## What it does

Adds `r/blinkstats/R/analysis.R`, one function per row of [statistics.md §8](../../docs/statistics.md#8-what-the-brief-asks-for-analysis) plus the Black Box window, as in [analysis-lead.md Phase 2 Step 1](../../docs/guide/analysis-lead.md#phase-2--step-1--the-briefs-analyses):

| §8 row | Function | Returns |
|---|---|---|
| Frequency and share of each behaviour | `behaviour_share(events, sessions)` | Per session: episodes and share of valid time per behaviour; across sessions: mean share with a 95% bootstrap interval that resamples whole people (sessions when no `participant_code`) |
| Number and length of drowsy and distracted episodes | `episode_summary(events)` | Count and median duration (Q1, Q3) per session and behaviour |
| How often phone, eating, drinking happen | `rate_per_hour()`, `rates_by_behaviour(events, sessions)` | Episodes per valid hour with an exact Poisson interval; a behaviour with no episodes is reported as 0 with its interval, not dropped |
| When risky behaviour happens | `risky_time_by_minute(events)`, `plot_risky_heatmap()` | Seconds of each risky behaviour in each minute of each session, from event start and end times; a heat map |
| Confidence per behaviour | `confidence_summary(events)`, `plot_confidence()` | `peak_prob` per behaviour (n, median, quartiles, how many missing); a box plot |
| Comparing sessions | `compare_sessions(events, sessions, behavior)` | Poisson regression with `offset(log(valid hours))` by lighting; quasi-Poisson when dispersion > 1; rate ratios with intervals |
| (all of the above) | `brief_analyses(data)` | One list with every analysis, from the `load_blink()` list |
| Black Box | `event_window(obs, event, seconds = 10)` | That session's measurements from 10 s before the event to 10 s after it (to the session's last row while the event is open) |

The accuracy row of §8 belongs to the Model lead (`accuracy_table`, §5) and is not part of this task.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| ANALYSIS | docs/requirements.md | `test-analysis.R`: TEST-ANALYSIS-2 (rates and exact interval on hand-made numbers), TEST-ANALYSIS-3 (every analysis on a simulated study returns the true counts) |
| BLACK-BOX | docs/requirements.md | `test-analysis.R`: TEST-BLACK-BOX-1 (the 20-second window) |

**Decisions relied on:** D-002 (every statistic in R), D-005 (SQLite `events` and `sessions` tables), D-009 (simplest honest form), D-014 (one-page spec), D-018 (optional review).

**Plan phase:** Phase 2 (analysis-lead.md Phase 2 Step 1): "every analysis returns the known counts, durations and rates".

## Rules of RULES.md §3 touched

- **Event counts come from the `events` table; rates are per valid hour:** every count is a row of `events`; exposure is `sessions.valid_seconds`. No function counts observation rows.
- **The unit is the event, session or person, never the frame:** the share interval resamples people; rate intervals are exact Poisson on counts.
- **Report honestly:** every rate carries `n` and `hours`; zero-count behaviours are kept; missing `peak_prob` and open events (no duration) are counted and reported, not dropped silently.
- **Missing is NULL:** open events (`end_t_ms` NULL) are counted once; their duration is left out of duration summaries, and the number left out is reported.
- **No real participant data:** tests use hand-made rows and the simulator only.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R analysis only.

## How it is tested

1. **Tests first** in `r/blinkstats/tests/testthat/test-analysis.R`, named after the requirement; run them and see them fail.
2. Write `analysis.R`; run `Rscript r/blinkstats/tests/run_tests.R` until green.
3. Local gate: `make check`, `make security` (anything that cannot run on this laptop is said so in the pull request).

## Gaps found

- The guide's `event_window()` takes the end of an open event from `max(obs$t_ms)` over every session; this spec uses the event's own session. No requirement changes.
- `write_sim_db()` (the Model lead's Phase 2 Step 1) does not exist yet, so the tests use simulator data frames directly rather than a simulated database.
