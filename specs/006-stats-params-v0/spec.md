# Spec 006: The first params file, `params_v0.json`, from simulated data

**Branch:** `task/stats-params-v0` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds the six-state model and the params file writer to `r/blinkstats`, as written in [model-lead.md Phase 1 Step 1](../../docs/guide/model-lead.md#phase-1--step-1--params_v0json-from-simulated-data), and writes `models/params_v0.json` from a simulated study so the App lead's detector has real-shaped numbers before real data exist.

| Piece | What it does |
|---|---|
| `features_of_window()`, `window_features()` | The ten features of [design.md §5](../../docs/design.md#5-detection-step-by-step) for every half-second window; no features (so `Unknown`) when under half the frames show a face |
| `fit_ear_mixture()`, `population_values()` | Two-curve Gaussian mixture on eye openness; the cut-off is where the weighted curves cross; the normal head position |
| `train_model()`, `model_numbers()`, `predict_probs()`, `softmax_probs()` | `nnet::multinom(state ~ ., decay = 0.01)` on standardised features (Normal = reference); its intercepts and weights for the file; probabilities from the exported numbers |
| `export_params()` | Refuses a list with a missing key; writes JSON with full precision and single numbers unboxed |
| `inst/config/settings.yml` | The team's design choices (alerts, timing, head-pose cut-off, trial layout) |
| `inst/scripts/make_params_v0.R` | Simulates 10 people, fits everything, writes `models/params_v0.json` with `"calibrated": false` |

One addition to the guide's code, also written into the guide: `train_model()` stops with a clear message when a state has no training windows, because `nnet` would otherwise fit fewer than six rows and the Python loader would reject the file.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| STAT-MODELS | docs/requirements.md | `test-model.R`: TEST-STAT-MODELS-1 (probabilities from the exported numbers equal `predict(type = "probs")` within 1e-9, through JSON); `export_params` refuses a missing key; single numbers are unboxed; the model has one row per state and one weight per feature; TEST-STAT-MODELS-3 (R half: features match the shared fixture, skipped until the App lead adds `window_case.json`) |
| SIMULATOR | docs/requirements.md | `make_params_v0.R` trains on `simulate_study()` only |
| CALIBRATION | docs/requirements.md | `test-model.R`: the mixture recovers known open and closed eye values within 10% with the cut-off between them (the same check TEST-CALIBRATION-1 makes for `fit_setup()` later) |

**Decisions relied on:** D-002 (Python measures, R decides: every number in the file comes from R), D-011 (personal set-up, one multinomial model, events with two cut-offs; v0 is marked uncalibrated), D-014 (one-page spec), D-018 (optional review).

**Plan phase:** Phase 1 (model-lead.md Phase 1 Step 1): "`make_params_v0.R` writes `models/params_v0.json` and the App lead's loader accepts it".

## Rules of RULES.md §3 touched

- **Python measures, R decides (D-002):** the cut-off, the head position, the fill values, the standardisation and the model weights are all fitted in R; the team's design choices come from `settings.yml`, copied in by R.
- **Report honestly:** the file says `"calibrated": false` and `"trained_on": "simulated study, 10 people"`. v0 uses the simulator's true Normal frames for the head position; that is only possible on simulated data and is said so in the script.
- **Fail closed:** `export_params()` refuses an incomplete list; the Python loader shows `UNCALIBRATED` for v0.
- **No real participant data:** tests and the script use the simulator and hand-made rows only; the committed JSON holds fitted numbers, no rows.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only. The live app reads the file once at start.

## How it is tested

1. The tests in `r/blinkstats/tests/testthat/test-model.R`; they fail before the code exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. `Rscript r/blinkstats/inst/scripts/make_params_v0.R` writes the file, and `python3 -c "from python_app.detector import load_params; print(load_params('models/params_v0.json'))"` prints `UNCALIBRATED: trained on simulated data (v0)`.
4. Local gate: `make check`, `make security` (anything that cannot run on this laptop is said so in the pull request).

## Not covered

- The real model (`params_v1.json`, Phase 6), the event cut-offs (v0 keeps the starting values 0.6 / 0.4 / 1000 ms), and calibration of the probabilities.
- TEST-STAT-MODELS-3 runs only once the App lead commits `python_app/tests/fixtures/window_case.json`.
