# Spec 022: Measuring outside videos with the same Python code (`outside_measure.py`)

**Branch:** `task/model-outside-measure` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Model lead

## What it does

The Python half of [model-lead.md Phase 3 Step 4](../../docs/guide/model-lead.md#phase-3--step-4--outside-data-dmd-for-training-uta-rldd-as-the-outside-test) (item 3). The R half (`read_outside()`, spec 016) is on `main`.

`python -m python_app.outside_measure --video PATH --participant DMD-01 --label safe_drive --out ~/blink-outside/dmd_rows.csv`

| Piece (`python_app/outside_measure.py`) | Does |
|---|---|
| `measure_video(path, participant, label, vision, observation_hz)` | Reads a video with OpenCV; `t_ms` = frame index × 1000 / the file's frame rate (video time); **every** frame goes through `vision.process()` exactly as in the live app (YOLO on every `timing.yolo_every_n_frames`-th frame inside `Vision`); a row is kept when at least `1000 / observation_hz` ms have passed since the last kept row, as the live pipeline saves rows; each row = the `FrameFeatures` fields + `participant_code`, `video_id` (the file name without extension), `label` (the source's own class name, mapped later in R) |
| `main()` | Loads the params file the app uses (timing), builds a **new `Vision` per video** (MediaPipe's VIDEO mode needs timestamps that only increase; every file starts at 0), appends rows to `--out` (header written once), prints the number of rows |

The rows and videos stay outside the repository (`~/blink-outside/`, D-019); a code like `DMD-01` is the only identifier.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| STAT-MODELS | docs/requirements.md | `test_outside_measure.py`: on a short video **generated in the test** (`cv2.VideoWriter`, temporary folder) and a fake `Vision`, every frame is processed, rows are kept at `observation_hz` with the right `t_ms`, the columns are the `FrameFeatures` fields plus `participant_code`, `video_id`, `label`, and two videos appended to one file give one header; a missing video file stops with a clear error |
| ACCURACY | docs/requirements.md | The written CSV loads with R's `read_outside()` (checked by hand in the PR on the test's output; no R call from pytest) |

**Decisions relied on:** D-019 (outside data, kept outside the repository), D-002 (Python measures; the label map is R's), D-014.

## Rules of RULES.md §3 touched

- **Python measures, R decides:** the script only measures; `label` is the source's raw class name.
- **No real participant data in the repository:** tests use a generated video of coloured frames; the real videos and rows stay in `~/blink-outside/`.
- **No video stored by Blink:** the script reads files someone else published; it saves only numbers.

No speed impact on the live app (offline script).

## How it is tested

1. `test_outside_measure.py` (fails before the module exists).
2. Local gate: `make check PY=.venv/bin/python`, `make security`.
