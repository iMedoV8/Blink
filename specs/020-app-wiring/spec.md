# Spec 020: The pipeline, the worker thread and `main.py` (Blink Live wired end to end)

**Branch:** `task/app-wiring` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** App lead (built by the Model lead, with the team's agreement)

## What it does

[app-lead.md Phase 1 Step 8](../../docs/guide/app-lead.md#phase-1--step-8--the-pipeline-the-worker-thread-and-wiring), as written there, deferred in [spec 003](../003-app-phase1/spec.md) until the Vision lead's `FrameFeatures`, `Camera` and `Vision` existed (now on `main`).

| Piece | Does |
|---|---|
| `StepResult`, `Pipeline` (`python_app/detector.py`) | One `FrameFeatures` in → `WindowFeatures` (fed only the frames saved at `timing.observation_hz`, exactly what R trains on) → `probabilities()` → one `EventTracker` per risky state → `AlertPolicy` → rows queued for `observations`, `events` (with `params_version`), and closed-event updates; `flush(conn)` writes them once a second; `queue()` takes rows from the window's thread under a lock; `stop()` closes open events with `incomplete = 1`; valid time = time with a visible face |
| `python_app/main.py` | `Worker` (`QThread`: camera → `Vision.process` → `Pipeline.step` → signal to the window; its own SQLite connection; saves the last rows and the valid seconds on quit), `on_action` (acknowledge, mute), `main()` with `--session-type`, `--participant`, `--lighting`, `--camera`; loads the params file (fail closed: `UNCALIBRATED`, nothing detected), shows the disclaimer, starts the session row |

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| MONITORING | docs/requirements.md | `test_pipeline.py`: TEST-MONITORING-2 (smoke test: scripted measurements, eyes closed 3 s then no face, through the whole live chain into a temporary database) |
| CLASSIFY | docs/requirements.md | The smoke test: no face gives `Unknown` rows with NULL measurements, never `Normal` |
| EVENT-LOG | docs/requirements.md | The smoke test: exactly one Drowsy event row with `params_version`; the brief CSV export has its row |

**Decisions relied on:** D-002, D-005 (SQLite, batch writes), D-012 (one window, one worker thread), D-020 (one event per episode), D-014.

## Rules of RULES.md §3 touched

- **Python measures, R decides:** every cut-off, duration and rate comes from the params file; `params_version` is saved on the session and every event.
- **An event is counted once, from the `events` table;** rates use valid time (face visible).
- **Missing is NULL and `Unknown`.**
- **Fail closed:** no valid params file → `UNCALIBRATED`, nothing detected.
- **No video, no names:** frames are never saved; `--participant` takes a code.

Speed (`SPEED-FPS`, `SPEED-ALERT`): camera, vision and database work run on the worker thread, never the window's (RULES.md §4); rows are written once a second in a batch. Measured by the benchmark task.

## How it is tested

1. `test_pipeline.py` (fails before `Pipeline` exists).
2. Local gate: `make check PY=.venv/bin/python`, `make security`.
3. Live (a team member, own face only): `python -m python_app.main --session-type demo`, act out each behaviour, quit, export the CSV.
