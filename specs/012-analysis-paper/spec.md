# Spec 012: The paper (Quarto)

**Branch:** `task/analysis-paper` · **Status:** Draft · **Created:** 2026-12-03 · **Role:** Analysis lead

## What it does

Adds `r/quarto/paper.qmd`, exactly the template in [analysis-lead.md Phase 6 Step 3](../../docs/guide/analysis-lead.md#phase-6--step-3--the-paper): the title, a setup chunk that loads `blinkstats`, the database and `data/results.rds`, the first results sentence with every number filled in by R (trials, people, accuracy and its interval), and the reliability figure. `quarto render r/quarto/paper.qmd` makes the PDF (`format: typst`, no LaTeX needed).

This is the start of the paper. The sections (introduction, methods from each teammate, one results section per analysis and hypothesis, limitations, conclusion) are written into this file as the study results arrive.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| ANALYSIS, ACCURACY | docs/requirements.md | `quarto render r/quarto/paper.qmd` rebuilds every number from the database (not yet run, see Gaps) |

**Decisions relied on:** D-009 (Quarto), D-014, D-018.

**Plan phase:** Phase 6 (analysis-lead.md Phase 6 Step 3): "the whole paper rebuilds from the database with one command".

## Rules of RULES.md §3 touched

- **Reproducible:** every number in the paper is computed when it renders; nothing is typed in by hand.
- **No real participant data in the repository:** the paper reads `data/` (git-ignored); only the template is committed.

## How it is tested

Render with `quarto render r/quarto/paper.qmd` once Quarto is installed and `data/blink.sqlite` and `data/results.rds` exist.

## Gaps found

- **Not rendered yet:** Quarto is not installed on this laptop, and the paper needs real study data plus `data/results.rds` from the Model lead's `make_results.R` (not on `main` yet). The guide itself notes its Quarto templates were not rendered when it was written.
