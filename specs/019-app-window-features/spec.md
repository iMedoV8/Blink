# Spec 019: The ten window features in Python, checked against R on one shared fixture

**Branch:** `task/app-window-features` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** App lead (built by the Model lead, with the team's agreement)

## What it does

[app-lead.md Phase 1 Step 3](../../docs/guide/app-lead.md#phase-1--step-3--the-ten-features-per-second), as written there, following [design.md §5](../../docs/design.md#5-detection-step-by-step). It was deferred in [spec 003](../003-app-phase1/spec.md) until `FrameFeatures` existed (now on `main`).

| Piece (`python_app/detector.py`) | Does |
|---|---|
| `mean_or_none`, `closed_frac`, `mean_abs_z` | Small helpers that skip missing values |
| `WindowFeatures(params, personal=None)` | Keeps the last `timing.window_ms` of `FrameFeatures`; `compute()` gives the ten features with the person's set-up values (else the population values), the fill values when no hand is seen, 0 when no object of a group is seen, and `None` (Unknown) when the visible share is below `timing.visibility_floor` |

`python_app/tests/fixtures/window_case.json` is the hand-computed case **both** languages test: the R test in `test-model.R` that has been skipping ("the App lead adds it in their Step 3") now runs, so R and Python are shown to give the same ten features (RULES.md §2).

`docs/testing.md` is corrected: the rows for this step point at `test_window_features.py`; four rows whose tests already exist under other names (TEST-CLASSIFY-1 in `test_probabilities.py`, TEST-CLASSIFY-3 and TEST-DROWSINESS-2 in `test_events.py`, TEST-STAT-MODELS-2 in `test_params.py`) now name those files and say "exists".

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| DISTRACTION | docs/requirements.md | `test_window_features.py`: TEST-DISTRACTION-2 (`mean_abs_z`; `yaw_z`, `pitch_z` in the fixture) |
| PHONE, EATING, DRINKING | docs/requirements.md | TEST-PHONE-2, TEST-EATING-1, TEST-DRINKING-1 (scores by group, 0 if none; hand distance or fill value) |
| CLASSIFY | docs/requirements.md | TEST-CLASSIFY-2 (a mostly hidden face gives no features: Unknown, never Normal) |
| STAT-MODELS | docs/requirements.md | TEST-STAT-MODELS-3 (Python and R equal the fixture's hand-computed features) |
| DROWSINESS | docs/requirements.md | `closed_frac` counts only valid frames |

**Decisions relied on:** D-002 (every number from the params file), D-011 (personal set-up), D-014.

## Rules of RULES.md §3 touched

- **Python measures, R decides:** cut-off, means, spreads and fill values come from the params file; no number is chosen here.
- **Missing is NULL and `Unknown`:** too few visible frames → `None`; a missing value is skipped, never treated as 0.
- **Where Python and R compute the same thing, a test checks they agree:** the shared fixture.

Speed: one pass over ~10–30 frames per second; no measurable effect expected (`SPEED-FPS` is measured by the benchmark task).

## How it is tested

1. `test_window_features.py` (fails before `WindowFeatures` exists); the R fixture test stops skipping.
2. Local gate: `make check PY=.venv/bin/python`, `make security`.
