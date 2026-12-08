# Spec 013: The one-click session report (Quarto)

**Branch:** `task/analysis-report` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Analysis lead

## What it does

Adds `r/quarto/session_report.qmd`, exactly the template in [analysis-lead.md Phase 6 Step 4](../../docs/guide/analysis-lead.md#phase-6--step-4--the-session-report-one-click): one PDF per session with the number of events and minutes, the state over time, the table of events (behaviour, start, length, peak probability, alert), and the Black Box chart of every event (`black_box_plot()`, spec 007). The session and the database are parameters:

```bash
quarto render r/quarto/session_report.qmd -P session_id:S20270301101500 -P db:../../data/blink.sqlite
```

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| BLACK-BOX | docs/requirements.md | TEST-BLACK-BOX-2: the report renders for a simulated session (not yet run, see Gaps) |

**Decisions relied on:** D-009 (Quarto), D-014, D-018.

**Plan phase:** Phase 6 (analysis-lead.md Phase 6 Step 4): "report renders for any session".

## Rules of RULES.md §3 touched

- **Reproducible:** every number and chart is drawn from the database when it renders.
- **No video, no names:** the report shows session codes only.

## How it is tested

Rendered with Quarto 1.11.9 for a simulated session (`data/sim.sqlite` from the Model lead's `write_sim_db()`, 4 people, 5 minutes each): `quarto render r/quarto/session_report.qmd` made a 4-page PDF for `SIM01-S01` (6 events in 5 minutes, the state over time, the events table and a Black Box chart per event). TEST-BLACK-BOX-2 now exists.

## Gaps found

- On simulated data the `peak_prob` values are stand-ins written by `write_sim_db()` and there are no probabilities around the events, so the Black Box charts show measurements only.
- **Merge order:** built on the Analysis tab branch (spec 007, `black_box_plot()`), so it goes after PR #20.
