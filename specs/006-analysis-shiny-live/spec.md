# Spec 006: Blink Lab and its Live tab

**Branch:** `task/analysis-shiny-live` · **Status:** Draft · **Created:** 2026-12-02 · **Role:** Analysis lead

## What it does

Builds `r/shiny/app.R`, the Blink Lab dashboard, as in [analysis-lead.md Phase 2 Step 3](../../docs/guide/analysis-lead.md#phase-2--step-3--the-app-and-the-live-tab), drawn to the agreed look in [DESIGN.md](../../DESIGN.md) (layout 2) and the still `design/stills/lab-01-live.png`:

- **Same data logic as the guide:** `query()` opens the database read-only, asks, and closes; `reactivePoll()` checks the newest `observation_id` every second and only then reads the newest rows; outputs `state` and `alert` keep the guide's names; the guide's test is used unchanged.
- **The look (DESIGN.md):** a dark navigation column (Live, Analysis, Results); a context bar (page title; session, participant, personal set-up, params; one action on the right: "Change session"); a 48 px warning line (quiet, INFO, WARNING, CRITICAL); the state block (icon + state name, probability, how long so far, lowest EAR, calibration badge); all six probabilities as bars, only the leading one in its behaviour colour; the open events and warnings table; the last 65 seconds as a recording strip (hypnogram, EAR, yaw, pitch, gaps where the face was lost). Square corners, no cards, no shadows. Analysis and Results are placeholders until Step 4 and Phase 6.
- **Charts are `blinkstats` functions** (so the Black Box and the paper draw the same picture): `r/blinkstats/R/lab_plots.R` holds `BEHAVIOUR_COLOURS`, `theme_blink()` and `plot_recording_strip()`.
- `r/shiny/dev/feed_sim.R` from the guide, to watch the tab move without the Python app.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| DASHBOARD | docs/requirements.md | TEST-DASHBOARD-1 (`r/shiny/tests/testthat/test-live.R`, the guide's `testServer` test); the recording strip test in `r/blinkstats/tests/testthat/test-lab-plots.R`; screenshots in the pull request |

**Decisions relied on:** D-002 (no statistic computed in the app: it only reads and shows saved rows), D-005 (SQLite read-only), D-009, D-014, D-018. The look: DESIGN.md (agreed from the stills, RULES.md §8).

**Plan phase:** Phase 2 (analysis-lead.md Phase 2 Step 3): "the test passes and the Live tab updates within about a second of a new row; screenshots in the pull request".

## Rules of RULES.md §3 touched

- **Missing is NULL and `Unknown`, never 0 and never `Normal`:** a missing probability or EAR shows `—`; `Unknown` is grey with its own icon; in the recording strip a lost face is a gap, never a Normal line (tested).
- **Fail closed:** the params field shows `UNCALIBRATED` unless the session's set-up was accepted and its params version is a real model (not missing, `simulated` or `v0`).
- **Event counts come from the `events` table:** the events table on the page is read from `events`, one row per event.
- **No video, no names:** the page shows participant codes only.

**Speed:** the dashboard runs in its own R process and only reads the database, so it does not touch `SPEED-FPS` or `SPEED-ALERT`. It polls once a second with one cheap query (`MAX(observation_id)`).

## How it is tested

1. The guide's `setup.R` and `test-live.R` (TEST-DASHBOARD-1) and a recording strip test; they fail before the code exists.
2. `Rscript -e 'testthat::test_dir("r/shiny/tests/testthat")'` and `Rscript r/blinkstats/tests/run_tests.R`.
3. Run the dashboard on a simulated database with `feed_sim.R`, check it updates within about a second, and take screenshots at 1920×1080 and 1280×800.

## Gaps found

- **Needs the Model lead's pieces first:** `BLINK_STATES` (model-lead.md Phase 1 Step 1) and `write_sim_db()` (Phase 2 Step 1) are not on `main`. The tests and the app use them, so this branch is merged after those land.
- **Fonts:** DESIGN.md asks for Inter, Atkinson Hyperlegible and Roboto Mono saved with the project. They are not in the repository yet; the CSS asks for them first and falls back to system fonts until the `.ttf` files are added to `r/shiny/www/fonts/`.
- The guide's `root <- Sys.getenv("BLINK_ROOT", ".")` breaks when the app is started with `shiny::runApp("r/shiny")`, because Shiny runs the app from its own folder; the default is the project folder two levels up.
- The guide's `feed_sim.R` stops with "database is locked" after a second or two, because the simulated database is not in WAL mode (`create_blink_db()` skips the `PRAGMA` lines of `schema.sql`). One line turns WAL on, as `schema.sql` asks; with it the Live tab followed new rows second by second.
- The session picker of `lab-02-live-session-picker.png` (search, type filters) is a simple list of sessions here, newest first, with "Follow live" on top.
