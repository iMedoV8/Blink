# Real-clip detection

**Feature branch** `task/model-real-clip-detection` · **Feature folder** `specs/031-real-clip-detection`
**Created** 2026-12-13 · **Status** Development
**Input** The simulator taught Blink to miss clear sips and texting.

## User scenarios & testing

### Recognise an action (P1)

A seated user takes a sip or texts with the phone held low. Replay hand-made measurements in
`test_clip_model.py`. The matching event should open. A bottle or phone on the desk should open none.

### Explain a Drowsy warning (P1)

When Drowsy leads, continuous eye closure for 3 s should show Sleeping and trigger CRITICAL
even during cooldown. A yawn should show Yawning and reach at most WARNING.
Check both reasons in the Drowsy log and try the cooldown case manually.

### Edge cases

A missing face gives Unknown. A missing hand gives zero nearness. Reject a bad class map.

## Requirements

| Requirement | Defined in | Check |
|---|---|---|
| CLASSIFY | [Requirements](../../docs/requirements.md) | Clear actions and look-alikes in `test_clip_model.py` |
| PHONE | [Requirements](../../docs/requirements.md) | Low phone and desk phone |
| DRINKING | [Requirements](../../docs/requirements.md) | Cup and bottle in `test_window_features.py` |
| EATING | [Requirements](../../docs/requirements.md) | Mouth motion and food in the same test file |
| DISTRACTION | [Requirements](../../docs/requirements.md) | Head angles in the same test file |
| DROWSINESS | [Requirements](../../docs/requirements.md) | Sleeping, Yawning and a normal blink |
| SCREEN-WARNING | [Requirements](../../docs/requirements.md) | Alert levels and manual screen check |
| EVENT-LOG | [Requirements](../../docs/requirements.md) | Drowsy reasons in `test_clip_model.py` |
| STAT-MODELS | [Requirements](../../docs/requirements.md) | Shared window and class map in `test-model.R` and Python |
| SIMULATOR | [Requirements](../../docs/requirements.md) | Seeded cues, best object and missing values in `test-simulate.R` |
| CALIBRATION | [Requirements](../../docs/requirements.md) | Minimum spreads in `test-setup.R` |
| EXPERIMENT | [Requirements](../../docs/requirements.md) | Source grouping in `test-clips.R` |
| ACCURACY | [Requirements](../../docs/requirements.md) | Event counts in `test-clips.R` |

**Decisions** [D-002, D-011, D-019, D-029 and D-031](../../docs/decisions.md) cover the R export, model, data and blink timing.
**Plan phase** [Live app v1](../../docs/PROJECT_PLAN.md) — “All six behaviours tried live; CSV exported”.

## Success criteria

R and Python agree on all 13 features, including evidence before the short window.
The simulated model still detects closed eyes with personal and population values.
The clip model keeps six states and shows UNCALIBRATED.

## Assumptions

Keep public clips and rows outside the repository. Use synthetic test inputs.
Check that source videos stay together in development folds. Reserve study accuracy for held-out people.
