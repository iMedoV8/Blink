# Spec 025: Record what the Model and Vision leads finished, and the three open team questions

**Branch:** `task/docs-lead-status` · **Status:** Draft · **Created:** 2026-12-06 · **Role:** Model lead

## What it does

Documentation only, after pull requests #10–#31:

| File | Change |
|---|---|
| `docs/guide/model-lead.md`, `vision-lead.md`, `app-lead.md` | Tick the boxes of steps that are fully merged. A box whose line also names a person's action ("App lead informed", "numbers recorded", "DMD request sent on", "plan frozen", "sessions supported") stays open |
| `AGENTS.md` | "Commands": the live app and `make perf` now exist; only the dashboard and `quarto render` are not built yet |
| `docs/00-open-questions.md` | OQ-26 (set-up length: "30 seconds" in the documents, 23 s in `settings.yml`), OQ-27 (where SPEED-ALERT stops the clock), OQ-28 (the outside test's Drowsy recall wording), each with a recommended answer, to decide before `prereg-v1.0` |

## Requirements covered

None changed. CALIBRATION, SPEED-ALERT and the outside test (STAT-MODELS) are named in the questions.

**Decisions relied on:** the open-questions process in AGENTS.md; D-014.

## Rules of RULES.md §3 touched

- **The analysis plan is fixed before the study:** the three questions are raised before `prereg-v1.0`.

No speed impact.

## How it is tested

`make docs-check` (links, anchors, document map).
