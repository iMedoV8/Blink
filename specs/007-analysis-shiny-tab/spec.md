# Spec 007: The Analysis tab and the Black Box

**Branch:** `task/analysis-shiny-tab` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Analysis lead

## What it does

Adds the Analysis tab and the Black Box to Blink Lab, as in [analysis-lead.md Phase 2 Step 4](../../docs/guide/analysis-lead.md#phase-2--step-4--the-analysis-tab-and-the-black-box), drawn to [DESIGN.md](../../DESIGN.md) and the stills `lab-03-analysis.png` and `lab-04-black-box.png`:

- **Same logic as the guide:** `data <- eventReactive(input$reload, load_blink(db_path))`; a session filter (`input$session`); `output$episodes` from `episode_summary()`; `output$rates` from `rates_by_behaviour()`; `output$blackbox` draws `black_box_plot()` for the chosen event (`input$event`). The guide's test is used unchanged.
- **Analysis page:** how often each behaviour happens (episodes, per valid hour with the exact Poisson interval, as interval marks); the drowsy and distracted episodes of the chosen session; dim light against bright (rate ratios from `compare_sessions()`). Every chart has a line under it with the method and the number of sessions and people.
- **Black Box page** (under Analysis in the navigation): pick an event of the session (newest first); 10 seconds either side of it: the six probabilities, EAR, yaw and pitch, the event shaded; then why it fired (reason, peak probability, lowest EAR, head pose, length, sound).
- `r/blinkstats/R/black_box.R`: `black_box_plot()` from the guide, drawn in the Blink Lab look (`theme_blink()`, the behaviour and channel colours), so the session report (Phase 6) draws the same picture.
- The Live tab's session picker is renamed `live_session`, so `session` is the Analysis filter as in the guide.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| DASHBOARD, ANALYSIS, BLACK-BOX | docs/requirements.md | The guide's `r/shiny/tests/testthat/test-analysis.R` (the Analysis tab lists episodes and draws the Black Box); `r/blinkstats/tests/testthat/test-black-box.R`; screenshots in the pull request |

**Decisions relied on:** D-002 (the app computes no statistic: every number comes from a `blinkstats` function), D-005, D-009, D-014, D-018. The look: DESIGN.md.

**Plan phase:** Phase 2 (analysis-lead.md Phase 2 Step 4): "the tests pass and every brief analysis and the Black Box chart work on simulated data; screenshots in the pull request".

## Rules of RULES.md §3 touched

- **Event counts come from the `events` table; rates are per valid hour:** all counts from `episode_summary()` and `rates_by_behaviour()`.
- **Report honestly:** every rate with its interval, every chart with its method and its number of sessions and people; simulated data is labelled "Simulated data, not a result".
- **Missing is NULL:** a missing measurement is a gap in the Black Box, never 0.

**Speed:** read-only, in its own R process; `SPEED-FPS` and `SPEED-ALERT` not touched.

## How it is tested

1. The guide's Shiny test and a `black_box_plot()` test; they fail before the code exists.
2. `Rscript r/blinkstats/tests/run_tests.R` and the Shiny tests (with the Model lead's pieces, as for spec 006).
3. Run the dashboard on simulated data and take screenshots of both pages.

## Gaps found

- **Needs spec 006 (Live tab) merged first,** and so the Model lead's `BLINK_STATES` and `write_sim_db()`.
- **Not built yet:** the share of valid time, when risky behaviour happens (heat map) and confidence per behaviour in `lab-03-analysis.png` have no function in the guide (TEST-ANALYSIS-3 stays "to build"); the page says so.
- **The enter and exit cut-offs** drawn in `lab-04-black-box.png` come from the params file, which the dashboard does not read yet; they are left out rather than typed in by hand (D-002).
- The guide's `episode_summary()` stops with an error when a session has an open event (no `duration_ms` yet), which happens during every live session. The page leaves open events out of the episode lengths and says how many; `analysis.R` stays as the guide wrote it.
- The "Session report" button of the Black Box still belongs to Phase 6 Step 4.
