# Spec 015: Vision set-up — the face-point table, the fake-face helper and the hand-off record

**Branch:** `task/vision-setup` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Vision lead

## What it does

Adds the first Vision files, as written in [vision-lead.md Phase 1 Step 1](../../docs/guide/vision-lead.md#phase-1--step-1--folders-the-fake-face-helper-and-the-hand-off-record):

| File | Contents |
|---|---|
| `python_app/landmarks.py` | The MediaPipe face-mesh point numbers Blink uses (eyes, mouth, face edges near the ears, outer eye corners) and `blank_face()`, 478 points at (0, 0) for hand-made test faces |
| `python_app/vision.py` | `OBJECT_GROUPS` (YOLO class name → phone, cup or food) and the frozen `FrameFeatures` dataclass, the one record per frame handed to the App lead |
| `.gitignore` | `python_app/models/` (downloaded model files, never committed) and `scratch/` (throw-away experiments) |

`python_app/__init__.py`, `python_app/storage/__init__.py` and `pythonpath = ["."]` in `pyproject.toml` already exist on `main`, so this step does not touch them.

The `FrameFeatures` field names are the `observations` columns of `python_app/storage/schema.sql` (except `face_visible`, which only the App lead's code reads), so the App lead can save a record without mapping.

Not in this step: the trackers (camera, face, hands, YOLO), which arrive in Phase 1 Steps 2–9.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| MONITORING | docs/requirements.md | `test_landmarks.py`: the fake face has one row per point; `test_vision.py`: every `FrameFeatures` field but `face_visible` is an `observations` column |
| CLASSIFY | docs/requirements.md | `OBJECT_GROUPS` maps every YOLO class Blink uses to one group (used later for `phone_score`, `cup_score`, `food_score`) |

The TEST-MONITORING-1 and -2 rows are built in later steps (camera, smoke test).

**Decisions relied on:** D-002 (Python measures: no cut-off here), D-005 (the `observations` table), D-014 (one-page spec).

## Rules of RULES.md §3 touched

- **Missing is NULL and `Unknown`:** every measurement field is `float | None`; a frame with no face carries `None`, never 0.
- **No video, no names:** nothing here stores images; model files are git-ignored.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): constants and a dataclass only.

## How it is tested

1. `test_landmarks.py` and `test_vision.py`; they fail before the modules exist.
2. Local gate: `make check PY=.venv/bin/python`, `make security`.
