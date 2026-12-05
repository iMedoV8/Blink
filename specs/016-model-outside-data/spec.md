# Spec 016: Outside data — label map, outside windows, the outside test (R part)

**Branch:** `task/model-outside-data` · **Status:** Draft · **Created:** 2026-12-05 · **Role:** Model lead

## What it does

The R half of [model-lead.md Phase 3 Step 4](../../docs/guide/model-lead.md#phase-3--step-4--outside-data-dmd-for-training-uta-rldd-as-the-outside-test), following [statistics.md §4 and §11](../../docs/statistics.md#11-the-outside-test-uta-rldd) and D-019. The Python half (`python_app/outside_measure.py`, which needs the Vision lead's `Vision`) is a later task.

| Function / file | Does |
|---|---|
| `read_outside(path, source)` (`R/outside.R`) | Reads the measured outside rows (the `FrameFeatures` columns plus `participant_code`, `video_id` and `label`, the source's own class name), maps `label` to our states with a fixed table per source (DMD, UTA), drops unmapped classes and reports how many rows each label had |
| `outside_windows(rows, pop, fill, timing)` | Window features per video with the **population** values (outside people have no set-up); every window gets its video's state; `session_id` = `video_id` |
| `is_outside(code)` | TRUE for `DMD-…` and `UTA-…` codes |
| `outside_test(window_probs, events)` | statistics.md §11: one share of Drowsy windows per video; the AUC of that share for drowsy versus alert videos (Mann–Whitney form, ties count one half) with an interval that resamples **people**; the Drowsy recall (drowsy videos with at least one Drowsy event under the deployed event settings) and, for honesty, the same share on alert videos; numbers of videos and people |
| `lopo_refit()` (`R/folds.R`) | One guard added: it stops if a test fold contains an outside person |
| `inst/scripts/split_outside.R` | The fallback only if DMD is refused: UTA-RLDD people split 40 train / 20 test with a fixed seed, written to `models/outside_split.csv` (codes only). Not run in this task |

**Label map** (from the datasets' published class lists; to be checked against the real lists after download, as the guide says):
- DMD: `safe_drive` → Normal; `texting_right`, `texting_left`, `phonecall_right`, `phonecall_left` → Using Phone; `drinking` → Drinking; `eyes_closed`, `yawning_with_hand`, `yawning_without_hand` → Drowsy.
- UTA-RLDD: `0` / `alert` → Normal; `10` / `drowsy` → Drowsy. `5` (low vigilance) is dropped.

**One sentence added to statistics.md §11**: §11 said "the Drowsy recall at the share our own study's cut-offs give", which can be read two ways. It now reads: the Drowsy recall is the share of drowsy videos in which the deployed event rule (the enter, exit and minimum-duration settings in `params_v1.json`) opens at least one Drowsy event; the same share on alert videos is reported next to it. Flagged for the team before `prereg-v1.0`.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| ACCURACY | docs/requirements.md | `test-outside.R`: TEST-ACCURACY-5 (outside rows are mapped to our labels, unmapped classes dropped; an outside person in a test fold stops `lopo_refit`) |
| STAT-MODELS | docs/requirements.md | `outside_windows()` uses population values; `outside_test()` AUC and recall equal hand-computed values; the interval's coverage is measured (slow test) |

**Decisions relied on:** D-019 (DMD trains, UTA-RLDD is the outside test, fallback split), D-002, D-020 (fair testing), D-014.

## Rules of RULES.md §3 touched

- **Fair testing:** outside people are only ever training data; the guard makes a leak a hard error.
- **The unit is the person:** the outside test predicts one number per video and resamples people.
- **No real participant data in the repository:** outside rows stay in `~/blink-outside/`; tests use hand-made rows.
- **The analysis plan is fixed before the study:** one clarifying sentence in §11, before the tag.
- **Report honestly:** dropped labels are counted; the alert-video share is reported next to the recall.

No speed impact: offline R only.

## How it is tested

1. `test-outside.R` (fails before `outside.R` exists); the coverage check runs with `BLINK_SLOW_TESTS=1`.
2. Local gate: `make check PY=.venv/bin/python`, `make security`, `BLINK_SLOW_TESTS=1 make check-r`.
