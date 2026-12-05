# Spec 017: The camera and the face measurements (EAR, MAR, head angles)

**Branch:** `task/vision-camera-measures` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Vision lead

## What it does

Phase 1 Steps 2, 4, 5 and 6 of [vision-lead.md](../../docs/guide/vision-lead.md#phase-1--step-2--the-camera), as written there. One pull request because the four steps are small, pure and independent of the trackers (Step 3, the face tracker, comes with the hands in the next task).

| File | Contents |
|---|---|
| `python_app/camera.py` | `Frame` (image + monotonic `t_ms`), `Camera` taking an injected source (`read()`, `release()`), a `lost` flag and `None` for a missing picture (never a black frame), `FpsCounter` over the last second |
| `python_app/measures.py` | `dist`, `ear` (Soukupová & Čech 2016), `ear_avg`, `mar`, `head_angles` from MediaPipe's 4×4 facial transformation matrix. Pure maths, no cut-offs |

Head-angle signs follow [design.md §9](../../docs/design.md#9-units-and-conventions) (yaw positive when the driver turns to their left, pitch positive looking up); the sign is checked live by the Vision lead with `scratch/try_angles.py` after the face tracker exists, and a test locks it in then.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| MONITORING | docs/requirements.md | `test_camera.py`: TEST-MONITORING-1 (a lost camera gives `None` and sets `lost`); the FPS counter counts the last second |
| DROWSINESS | docs/requirements.md | `test_measures.py`: TEST-DROWSINESS-1 (EAR 0.3 open, 0 closed, `None` broken; `ear_avg` with two, one, no eyes); MAR |
| EATING | docs/requirements.md | `test_measures.py`: MAR 0.5 on a hand-made mouth; `None` without a mouth |
| DISTRACTION | docs/requirements.md | `test_measures.py`: TEST-DISTRACTION-1 (known yaw, pitch, roll recovered within 1e-6 degrees) |

**Decisions relied on:** D-002 (no cut-offs in Python), D-014.

## Rules of RULES.md §3 touched

- **Missing is NULL:** no picture → `None`; a zero-width eye or mouth → `None`, never 0.
- **No video:** frames live in memory only; tests never open the camera.

Speed: these functions run every frame but are a few arithmetic operations; `SPEED-FPS` is measured by the benchmark task.

## How it is tested

1. `test_camera.py`, `test_measures.py`; they fail before the modules exist.
2. Local gate: `make check PY=.venv/bin/python`, `make security`.
