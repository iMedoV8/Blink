# Spec 021: The speed benchmark (`make perf`)

**Branch:** `task/vision-benchmark` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Vision lead

## What it does

[vision-lead.md Phase 3 Step 1](../../docs/guide/vision-lead.md#phase-3--step-1--the-speed-benchmark-make-perf), with two additions written into the guide:

| Piece (`python_app/bench.py`) | Does |
|---|---|
| `summarise(frame_ms, seconds)` | Frames per second and the 50th / 95th percentile time per frame (the guide's) |
| `run(camera, step, seconds, clock)` | The measuring loop, with the camera, the per-frame work and the clock **injected**, so a test drives it with a fake camera and a fake clock whose delays are known |
| `alert_bound_ms(timing, p95_ms, refresh_ms)` | The SPEED-ALERT bound (see below) |
| `main()` | Real camera; per frame times **the whole live chain** — `Vision.process()` then `Pipeline.step()` (the guide timed only `process()` because the pipeline did not exist yet); prints FPS, p50, p95 and the alert bound; raw times to `data/bench.csv` (git-ignored) |
| `Makefile` `perf` | `$(PY) -m python_app.bench --seconds 30` |

**SPEED-ALERT, how it is measured.** requirements.md: "time from the moment the evidence crosses the cut-off to the warning on screen". The evidence crosses the cut-off when the event rule is met (probability ≥ `enter_prob` for `min_event_ms`; that duration is R's decision rule, not delay). The warning on screen is the first banner, at **INFO** (requirements.md SCREEN-WARNING: "the banner appears and escalates calmly (INFO → WARNING → CRITICAL)"; still `design/stills/live-02-info.png`); the later escalation after `warning_after_ms` is the calm-escalation rule, not delay. The window showed the banner only from WARNING on; this task makes it show the quiet INFO banner as the still does. After that moment the app can be late by at most: the wait for the next model step (`timing.step_ms`), the wait for the next saved frame (`1000 / timing.observation_hz`), the processing of that frame (the measured p95), and one screen refresh (1000 / 60 ms). `alert_bound_ms` adds these; with `params_v0` and a 30 ms p95 it is about 647 ms. This reading is written into testing.md §4 for the team to confirm.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| SPEED-FPS | docs/requirements.md | `test_bench.py`: TEST-SPEED-1 (summary of known frame times; the loop on a fake camera and a fake clock with known delays gives the known FPS and percentiles) |
| SPEED-ALERT | docs/requirements.md | `test_bench.py`: TEST-SPEED-2 (the bound is step + frame gap + p95 + refresh for given timing) |

The real numbers come from `make perf` on the demo laptop (a person at the camera) and go into testing.md §4.

**Decisions relied on:** D-012, D-014. RULES.md §4: measure before optimising.

## Rules of RULES.md §3 touched

- **No video:** frames are processed and dropped; only per-frame times are saved.
- **Python measures:** the timing numbers come from the params file.

Speed: this is the speed measurement itself.

## How it is tested

1. `test_bench.py` (fails before `bench.py` exists).
2. Local gate: `make check PY=.venv/bin/python`, `make security`.
3. `make perf PY=.venv/bin/python` on the demo laptop (the Vision lead).
