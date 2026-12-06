# Spec 024: The study screens — personal set-up, acted trials, sleepiness ratings

**Branch:** `task/vision-study-screens` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Vision lead

## What it does

[vision-lead.md Phase 3 Steps 4, 5 and 6](../../docs/guide/vision-lead.md#phase-3--step-4--the-personal-set-up-screen), plugged into the App lead's worker and window (spec 020), drawn as the approved stills `design/stills/live-10` … `live-16` and [DESIGN.md](../../DESIGN.md) (prompt band, KSS scale). One pull request: the three steps share `study.py`, the worker hooks and the prompt band.

| Piece | Does |
|---|---|
| `python_app/study.py` | The guide's `setup_step_at`, `run_calibration` (calibrate.R exit codes 0 / 2 / 1 and the 30 s safety timeout), `load_personal`, `read_order`, `TrialRunner` (prompt with countdown, rest, row saved when the rest ends so **X** still counts), `kss_row` (whole numbers 1–9 only) |
| `Prompt` (in `StepResult`) | What the prompt band shows: context line, instruction, timer text, progress 0–1 |
| `Worker` (`main.py`) | Key presses arrive through a thread-safe queue that the worker drains each frame (the window never touches the trial runner or the pipeline's state). **C**: set-up steps from `timing.setup_ms` tag the saved rows with `setup_step`; at the end the rows are flushed, `calibrate.R` runs on the worker thread, the pipeline switches to the personal values if accepted, and `setup_done` tells the window. **T**: this participant's `data/orders/Pxx.csv` (from `make_orders.R`); finished trials go to the pipeline's rows. **X**: flags the current trial |
| `BlinkWindow` (`window.py`) | The prompt band (DESIGN.md `prompt-band`: inverted, instruction 45 px bold, mono timer with a thin progress line, under the warning band); the set-up outcome (accepted / not accepted, stills 12–13); **K** opens the KSS panel (nine square boxes, ends labelled "1 extremely alert" and "9 fighting sleep"; a click or a digit 1–9 picks), the rating is queued with `pipeline.queue("kss", ...)`; a reminder every `timing.kss_every_ms` shows "How sleepy do you feel, from 1 to 9?" in the prompt band until a rating is given |

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| CALIBRATION | docs/requirements.md | `test_study.py`: TEST-CALIBRATION-3, Python side (set-up steps follow the params durations; exit codes 0, 2, 1 and the timeout with a fake subprocess; personal values read back); the worker runs calibration only after the set-up rows are in the database and switches to the personal values |
| EXPERIMENT, CONDITIONS | docs/requirements.md | The order file is read with numbers; trials run in order with countdown and rest; **X** flags the current trial, also during its rest; Normal blocks keep their note; rows reach the `trials` table |
| FATIGUE-STUDY | docs/requirements.md | TEST-FATIGUE-STUDY-1 (ratings outside 1–9 refused; a rating is saved at its minute) |

**Decisions relied on:** D-011 (personal set-up), D-015 (study screens), D-021 (Normal blocks, trial orders), D-002 (every duration from the params file), D-014. **Design:** DESIGN.md and the stills live-10 … live-16 (RULES.md §8: designed and shown before building).

## Rules of RULES.md §3 touched

- **Python measures, R decides:** set-up durations, the KSS interval and the trial durations come from the params file and R's order files; the personal values come from `calibrate.R`.
- **Fail closed:** R missing, slow or failing → population values, and the window says so.
- **No video, no names:** the participant is a code (`P07`); nothing visual is saved.
- **Report honestly:** flagged trials are saved with `excluded = 1`, never deleted.

Speed: R runs on the worker thread, never the window's (RULES.md §4); during the ~2 s R call the worker pauses frames (stated in the guide).

## How it is tested

1. `test_study.py` (fails before `study.py` exists) and worker tests with fakes (no camera, no models, no R).
2. Local gate: `QT_QPA_PLATFORM=offscreen make check PY=.venv/bin/python`, `make security`.
3. Screenshots of the built prompt band and KSS panel (offscreen renders) in the pull request, next to the stills.
