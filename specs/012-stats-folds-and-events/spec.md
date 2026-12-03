# Spec 012: The event rule in R, refit leave-one-person-out, nested choice of event settings

**Branch:** `task/stats-params-v1` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds the functions Phase 6 needs to build `params_v1.json` fairly, as written in [model-lead.md Phase 6 Step 1](../../docs/guide/model-lead.md#phase-6--step-1--the-final-model-params_v1json), following [statistics.md §4–5](../../docs/statistics.md#5-fair-accuracy-leave-one-person-out-accuracy-experiment) and D-020. They are written and tested on hand-made and simulated data now, because Phase 4 freezes the analysis plan only after its code is tested.

| Function | What it does |
|---|---|
| `events_from_probs(t_ms, prob, enter, exit, min_ms)` | Events from one state's window probabilities: the same rule as Python's `EventTracker` (opens after `min_ms` at or above `enter`, backdated; closes below `exit`; a hidden face changes nothing; an event open at the end closes at the last time) |
| `label_windows(windows, trials, skip_ms)` | The instructed behaviour inside a trial (after `skip_ms`), Normal in the rest between two trials, otherwise dropped; excluded trials dropped |
| `event_scores(window_probs, trials, states, enter, exit, min_ms)` | Event F1, event recall, false events per Normal hour (Normal blocks and Normal trials; rests left out) |
| `lopo_refit(people, build, states, feature_names, trainer)` | Leave-one-person-out where `build(train, test)` refits everything learned from people on `train` only |
| `choose_events(window_probs, trials, states, grid, max_false)` | The grid setting with the best event F1 among those with at most `max_false` false events per Normal hour. If none meets the cap, use the setting with the fewest false events per Normal hour. |
| `nested_events(people, build, trials, states, feature_names, grid, trainer)` | For each person, settings chosen by an inner leave-one-person-out over the others only |

Two additions to the guide's code, also written into the guide:
- The R event test replays all four sequences of `python_app/tests/test_events.py` (not just one), so "the same rule as Python" is checked case by case.
- `event_scores()` gives F1 = 0 when no predicted event is correct (instead of `NaN` from 0 ÷ 0), so `choose_events()` never returns an empty choice when a setting predicts nothing.

Not in this step: `inst/scripts/make_params_v1.R`. It reads the outside training rows (`read_outside()`, Phase 3 Step 4), which do not exist yet; it is added with that step.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| ACCURACY | docs/requirements.md | `test-folds.R`: TEST-ACCURACY-4 (refit leave-one-person-out never lets the tested person into any fitted value; nested tuning never lets them help choose the event settings), checked with a spy `build` |
| STAT-MODELS | docs/requirements.md | `test-events.R`: R's event rule gives the same events as Python's `EventTracker` on the four sequences of the Python tests |
| EXPERIMENT | docs/requirements.md | `test-events.R`: windows labelled from trials and rests; excluded trials dropped; F1 is 0, not `NaN`, when nothing is found |

**Decisions relied on:** D-002 (R chooses the event settings; Python applies them), D-019 (outside rows train, never test), D-020 (refit in every fold; nested choice of event settings), D-014 (one-page spec).

**Plan phase:** Phase 6 Step 1, code and tests only (the real run waits for the study and the outside data).

## Rules of RULES.md §3 touched

- **Fair testing:** nothing learned from people (population values, fill values, model, event settings) is fitted with the tested person; spies prove it for both the outer and the nested loop.
- **Event counts come from events, never frames:** scores count events (overlap with trials), and false alarms are per Normal hour.
- **No real participant data:** hand-made rows and stubs only.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only.

## How it is tested

1. `test-events.R` and `test-folds.R`; they fail before the code exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. Local gate: `make check`, `make security`.
