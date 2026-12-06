# Spec 023: The final-model and results scripts, run end to end on a simulated study

**Branch:** `task/stats-run-scripts` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Model lead

## What it does

The two run scripts of [model-lead.md Phase 6](../../docs/guide/model-lead.md#phase-6--the-final-model-and-fair-results), which waited for the outside data (now on `main`, specs 016 and 022), made testable **before** the study, as Phase 3 Step 4's "Done when" asks ("the Phase 6 scripts run on simulated data with a small fake outside set").

| Piece | Does |
|---|---|
| `inst/scripts/make_params_v1.R` | The guide's script (refit LOPO for both H1 versions, nested choice of the event settings, the deployed model on everyone plus the outside training rows, `params_v1.json` with `"calibrated": true`). Paths come from `--db`, `--outside`, `--outside-source` (DMD, or UTA for the fallback split: only the people `models/outside_split.csv` marks `train`), `--out-dir` (the `lopo_*.rds` files) and `--params-out`, with the guide's paths as defaults |
| `inst/scripts/make_results.R` | The guide's script (trial accuracy with its person-resampled interval, reliability table, Brier score and no-skill reference, `n_unknown`) **plus** H1 (Phase 6 Step 3's snippet) **plus** the §11 outside test: UTA-RLDD rows (`--uta`; only the `test` people if the fallback split exists) → `outside_windows()` with the params' population values → probabilities with the **exported** numbers (`softmax_probs()`, exactly what the app computes) → `outside_test()` with the params' event settings. If the UTA file does not exist, the outside result is `NULL` with the reason "not measured yet" (never invented). Saves everything to `<out-dir>/results.rds`. Ends with a marked spot where the Analysis lead appends H2 and the conditions analysis |
| `script_args(defaults)` (`R/scripts.R`) | Reads `--key=value` arguments over the defaults; unknown keys stop with an error |
| `simulate_session(..., states = NULL)` | When `states` is given, the simulator uses that timeline instead of drawing its own |
| `write_sim_study_db(path, n_people, seed)` | A simulated **study** database: per person a `study` session with the set-up rows (`setup_step` forward / blink / closed, lengths from `settings.yml`), a calibration from `fit_setup()`, then the trials of `make_order()` (each lighting block's Normal block, acted trials, rests) with matching observations, written to the real schema |

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| STAT-MODELS | docs/requirements.md | `test-scripts.R` (slow): both scripts run on a simulated study of 6 people plus a fake DMD set and a fake UTA set in a temporary folder; `params_v1.json` has `calibrated: true`, 6 states, a 6 × 10 weight matrix and the chosen event settings; the outside people never appear in a test fold (the `lopo_refit` guard) |
| CONFIDENCE, CALIBRATION, ACCURACY | docs/requirements.md | `results.rds` has the accuracy table and interval, the reliability table, the Brier and no-skill scores, H1 (`p_exact`, `n_zero`) and the outside test with its AUC, numbers of videos and people |
| SIMULATOR | docs/requirements.md | `test-simulate.R`: a given state timeline is followed; `write_sim_study_db()` writes study sessions, set-up rows, calibrations and trials whose instructed behaviours match the order file |

**Decisions relied on:** D-019, D-020 (fair testing, nested choice, H1 per person), D-011, D-002, D-014.

## Rules of RULES.md §3 touched

- **Fair testing:** everything learned from people is refit in each fold; outside people only train.
- **Report honestly:** the outside test reports "not measured yet" when its data are missing; numbers of trials, unknowns and people are saved.
- **No real participant data in the repository:** simulated databases and fake outside rows live in temporary folders; `data/` is git-ignored.
- **Reproducible:** paths are arguments; the same scripts run on the real database after the study.

No speed impact on the live app (offline R).

## How it is tested

1. `test-simulate.R` additions and `test-scripts.R` (slow: `BLINK_SLOW_TESTS=1`).
2. Local gate: `make check PY=.venv/bin/python`, `make security`, `BLINK_SLOW_TESTS=1 make check-r`.
3. The simulated `params_v1.json` is loaded by the Python loader (`python_app.detector.load_params`) in the PR's evidence.
