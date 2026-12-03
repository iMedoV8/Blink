# Spec 010: Trial order files

**Branch:** `task/stats-trial-orders` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Model lead

## What it does

Adds `make_order()` and the script that writes one order file per participant code, as written in [model-lead.md Phase 3 Step 2](../../docs/guide/model-lead.md#phase-3--step-2--trial-order-files), following [study.md](../../docs/study.md) and [D-021](../../docs/decisions.md).

| Piece | What it does |
|---|---|
| `make_order(participant_number, settings, seed)` | Two lighting blocks; each starts with a 2-minute Normal block (`note = "normal block"`), then each of the six behaviours `trials.reps` times in random order. Odd numbers start in bright light, even numbers in dim light |
| `inst/scripts/make_orders.R` | Writes `data/orders/P01.csv` … `P14.csv` (git-ignored) with seeds 1001…1014 |

Order file columns (the contract for the App lead's study screen): `order_index, instructed, lighting, duration_ms, rest_ms, note` (empty note for acted trials). The durations come from `settings.yml` (`trials`).

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| EXPERIMENT | docs/requirements.md | `test-orders.R`: TEST-EXPERIMENT-1 (balanced: each behaviour twice per lighting; a 2-minute Normal block opens each light; the first light alternates by participant number; reproducible from its seed) |

**Decisions relied on:** D-021 (Normal blocks and counterbalanced lighting), D-014 (one-page spec).

**Plan phase:** Phase 3 (model-lead.md Phase 3 Step 2).

## Rules of RULES.md §3 touched

- **The analysis plan is fixed before the study:** the orders are made once, from fixed seeds, before the first volunteer.
- **No names:** files are named by code (`P01` …) and hold no personal data; they live in git-ignored `data/`.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): offline R only.

## How it is tested

1. `r/blinkstats/tests/testthat/test-orders.R`; it fails before `make_order()` exists.
2. `Rscript r/blinkstats/tests/run_tests.R` until green; `Rscript r/blinkstats/inst/scripts/make_orders.R` writes the 14 files.
3. Local gate: `make check`, `make security`.
