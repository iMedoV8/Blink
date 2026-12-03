# Spec 014: H1 — personal versus population set-up, one number per person

**Branch:** `task/stats-h1` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds `r/blinkstats/R/hypotheses.R` and its tests, as written in [model-lead.md Phase 6 Step 3](../../docs/guide/model-lead.md#phase-6--step-3--h1-personal-versus-population-set-up), following H1 in [statistics.md §7](../../docs/statistics.md#7-hypotheses) and D-020.

| Function | Returns |
|---|---|
| `per_person_scores(window_probs, trials, fold_events, states)` | One row per person: false alarms per Normal hour and recall on risky trials, each with the event settings chosen without that person (nested leave-one-person-out) |
| `h1_per_person(personal, population)` | Per-person differences (personal minus population); the number of people and of 0 − 0 people; the one-sided Wilcoxon signed-rank test on the non-zero differences; the mean difference with a cluster-bootstrap interval; the recall difference with its interval; **whether the p-value is exact** |

One addition, also written into the guide and statistics.md §7: with small whole-number counts, ties between people are likely; R then cannot compute the exact Wilcoxon p-value and switches to the normal approximation with only a warning. statistics.md §7 now states which p-value is reported (exact without ties, otherwise R's normal approximation with continuity correction), and `h1_per_person()` returns `p_exact` (TRUE or FALSE) so the paper says which one it is.

Not in this step: running H1 on the study (`make_results.R`), which lands with `make_params_v1.R`.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| CALIBRATION | docs/requirements.md | `test-hypotheses.R`: TEST-CALIBRATION-4 (one difference per person, people with 0 − 0 dropped and counted, on hand-made numbers; the statistic, p-value, mean difference and recall interval are the hand-computed values; `p_exact` is FALSE with ties and TRUE without) |
| EXPERIMENT | docs/requirements.md | `per_person_scores()` scores each person with the settings chosen without them |

**Decisions relied on:** D-020 (H1 is per person; nested choice of event settings; 0 − 0 dropped and reported), D-011 (personal set-up), D-014 (one-page spec).

**Plan phase:** Phase 6 Step 3, code and tests only (the real run waits for the study).

## Rules of RULES.md §3 touched

- **The unit is the person:** one difference per volunteer; the test and both intervals are over people.
- **Fair testing:** each person's scores use event settings chosen without them.
- **Report honestly:** the number of 0 − 0 people, whether the p-value is exact, and the recall difference (so fewer false alarms cannot hide more misses) are all returned.
- **The analysis plan is fixed before the study:** statistics.md §7 gains one sentence on ties before `prereg-v1.0`.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only.

## How it is tested

1. `test-hypotheses.R`; it fails before `hypotheses.R` exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green.
3. Local gate: `make check`, `make security`.
