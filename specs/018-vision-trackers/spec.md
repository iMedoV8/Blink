# Spec 018: The Vision class — face, hands, objects, and one FrameFeatures per frame

**Branch:** `task/vision-trackers` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Vision lead

## What it does

Phase 1 Steps 3, 7, 8 and 9 of [vision-lead.md](../../docs/guide/vision-lead.md#phase-1--step-3--find-the-face-points), as written there. One pull request because the four steps grow one class (`Vision` in `python_app/vision.py`) method by method.

| Piece | Does |
|---|---|
| `to_mp_image()` | BGR picture → RGB `mp.Image` |
| `Vision(face, hands, objects)` | Trackers are injected; tests pass fakes. `Vision.create(model_dir, yolo_every_n)` loads the real MediaPipe Face and Hand Landmarkers (VIDEO mode) and YOLO11n; never called in tests |
| `face_points()` | 478 points in pixels and the 4×4 head matrix, or `None` when no face |
| `hand_points()` | One 21 × 2 array per hand, an empty list when none |
| `hand_distances()` (`measures.py`) | Smallest hand-point-to-mouth-centre and hand-point-to-ear-side distance (all 21 points, as design.md §2 says; the guide used fingertips only for the mouth and is corrected), divided by the outer-eye-corner distance; `(None, None)` without a face or a hand |
| `ObjectDetector` | YOLO on every Nth frame (N = `timing.yolo_every_n_frames` from the params file, passed in by the caller), the last answer reused in between; our classes chosen **by name** from `OBJECT_GROUPS`; the best box's class name and raw score, or `None`; no score cut-off |
| `Vision.process(frame)` | Fills `FrameFeatures`. No face: `face_visible = False`, `visibility = 0`, every face field `None` (an object can still be seen) |

Checked before writing this spec: the guide's MediaPipe calls work unchanged with the installed MediaPipe 1.3 and Ultralytics 8.4 (both landmarkers and YOLO load from `python_app/models/`; a blank image gives empty results).

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| DROWSINESS, DISTRACTION | docs/requirements.md | `test_vision.py`: face points come back in pixels; no face gives `None` |
| PHONE, EATING, DRINKING | docs/requirements.md | `test_measures.py`: TEST-PHONE-1 (hand distances in eye-distances on hand-made points; `None` without face or hand); `test_vision.py`: the best object is chosen by name, people ignored, YOLO runs on every Nth frame and the answer is reused, nothing of ours gives `None` |
| MONITORING, CLASSIFY | docs/requirements.md | `test_vision.py`: no face gives `None` measurements, never zeros; a hand-made face gives its EAR |

**Decisions relied on:** D-002 (no cut-offs; YOLO's every-N from the params file), D-012 (OpenCV contrib, MediaPipe, YOLO11n), D-014.

## Rules of RULES.md §3 touched

- **Python measures, R decides (D-002):** no score threshold; `yolo_every_n` comes from the params file through the caller.
- **Missing is NULL and `Unknown`:** no face → `None` fields and visibility 0.
- **No video:** frames are processed in memory; tests never open the camera or load model files.

Speed: YOLO on every Nth frame only; `SPEED-FPS` is measured by the benchmark task.

## How it is tested

1. New tests in `test_vision.py` and `test_measures.py`; they fail before the code exists.
2. Local gate: `make check PY=.venv/bin/python`, `make security`.
3. Live (the Vision lead, own face only, nothing saved): `scratch/try_face.py`, `try_angles.py`, `try_features.py`.
