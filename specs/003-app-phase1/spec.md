# Spec 003: Blink Live — App Lead Phase 1 (independent core modules)

**Branch:** `task/app-phase1` · **Status:** Draft · **Created:** 2026-12-01

## What it does

Builds the independent parts of **Blink Live** from Phase 1 of [docs/guide/app-lead.md](../../docs/guide/app-lead.md) (Steps 1, 2, 4, 5, 6, and 7):

- **Storage (`python_app/storage/db.py`):** `utc_now()`, `add_participant()`, `start_session()`, `end_session()`, batched `write_rows()`, `update_event()`, and `export_brief_csv()` against the existing `brief_export` view.
- **Detector core (`python_app/detector.py`):**
  - `load_params()` (fail-closed loader for `models/params_vN.json`, returning `UNCALIBRATED` when missing, oversized, invalid JSON, missing keys, or mismatched model shapes).
  - `probabilities()` and `primary_state()` (softmax over R's fitted center/scale/intercept/coefficients, `Unknown` when features are absent, fixed priority tie-breaker).
  - `EventTracker` (hysteresis event tracking per risky state using `enter_prob`, `exit_prob`, `min_event_ms`, and `stop()`).
  - `AlertPolicy` (calm escalation `OFF` → `INFO` → `WARNING` → `CRITICAL`, cooldown, and acknowledgement).
- **Sound asset (`python_app/sounds/alert.wav`):** short local alert tone for `QSoundEffect`.
- **Window (`python_app/window.py`):** PySide6 `BlinkWindow` following `DESIGN.md` (dark mode, square corners, behaviour/severity tokens) and `docs/design.md` §7 (video area, state card, `UNCALIBRATED` badge, probability bars, warning banner with `Acknowledge`, event list, status bar with FPS, keyboard shortcuts emitted via `action` signal, and `DISCLAIMER` constant).

**Deferred within Phase 1 (waiting on Vision lead's `python_app/vision.py` and `python_app/camera.py`):**
- Step 3 (`WindowFeatures`) and Step 8 (`Pipeline`, `Worker`, `main.py`), which import `FrameFeatures`, `OBJECT_GROUPS`, `Camera`, `FpsCounter`, and `Vision` (per `AGENTS.md`: do not start a step whose dependencies are not done; do not duplicate `FrameFeatures`).
- The `brief_export` view update for D-022 (`TEST-EVENT-LOG-6`) remains its own follow-up task as noted in `specs/001-grill-decisions/spec.md` and `docs/guide/app-lead.md`.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| EVENT-LOG | docs/requirements.md §1 | `python_app/tests/test_storage.py` (`TEST-EVENT-LOG-5`), `test_events.py` |
| STAT-MODELS | docs/requirements.md §2 | `python_app/tests/test_params.py` (`TEST-STAT-MODELS-2`) |
| CLASSIFY | docs/requirements.md §1 | `python_app/tests/test_probabilities.py`, `test_events.py` (`TEST-CLASSIFY-1`, `TEST-CLASSIFY-3`) |
| DROWSINESS | docs/requirements.md §1 | `python_app/tests/test_events.py` (`TEST-DROWSINESS-2`) |
| SCREEN-WARNING | docs/requirements.md §1 | `python_app/tests/test_alerts.py`, `test_window.py` (`TEST-SCREEN-WARNING-1`) |
| SOUND-ALERT | docs/requirements.md §1 | `python_app/tests/test_alerts.py` (`TEST-SOUND-ALERT-1`) |
| DASHBOARD | docs/requirements.md §1 | `python_app/tests/test_window.py` (state card, bars, banner, event list, FPS status bar) |
| SAFETY | docs/requirements.md §1 | `python_app/tests/test_window.py` (`TEST-SAFETY-1`: `DISCLAIMER` wording) |

**Decisions relied on:** D-001 (Python 3.11+, SQLite, PySide6), D-002 (Python applies R's numbers; no hand-picked thresholds/weights), D-005 (`schema.sql`, WAL mode, `brief_export`), D-006 (tests first, local gate, CI), D-011 (one multinomial logistic model, two-cutoff hysteresis), D-012 (`PySide6` + `QSoundEffect`), D-014 (one-page spec), D-018 (optional review, CI gate), D-020 (one tracker per risky state).

## Rules of RULES.md §3 touched

- **Python measures, R decides how to decide (D-002):** `detector.py` and `window.py` contain zero hand-picked thresholds, weights, or durations; every decision parameter is passed in from `params`.
- **Fail closed:** `load_params()` rejects missing, oversized (> 1 MB), malformed, or mismatched params files with `(None, "UNCALIBRATED: ...")`.
- **Missing is NULL and `Unknown`:** `write_rows()` and `export_brief_csv()` preserve `None`/`NULL` (empty CSV cell, never 0); `primary_state(None, ...)` returns `"Unknown"`.
- **An event is counted once:** `EventTracker` opens/closes discrete episodes with backdated `open_since` and `stop()` incomplete handling.
- **Privacy & safety:** tests use temporary SQLite databases, hand-made sequences, and `QT_QPA_PLATFORM=offscreen` (no real participants, no video, no camera, no network). `DISCLAIMER` explicitly states it is a student prototype, not a safety device, and never used while driving.
- **Performance:** `BlinkWindow` performs no camera, YOLO, database, or R work on the UI thread.

## How it is tested

1. **Tests first:** write `test_storage.py`, `test_params.py`, `test_probabilities.py`, `test_events.py`, `test_alerts.py`, `conftest.py`, and `test_window.py` before implementation and verify they fail.
2. **Implementation:** build `db.py` extensions, `detector.py` (`load_params`, `probabilities`, `primary_state`, `EventTracker`, `AlertPolicy`), `sounds/alert.wav`, and `window.py` (`BlinkWindow`).
3. **Verification:** run `ruff check .`, `ruff format --check .`, `pytest`, `python tools/docs_check.py`, and offscreen screenshot capture of `BlinkWindow`.
