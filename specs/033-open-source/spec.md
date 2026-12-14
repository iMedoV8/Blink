# Spec 033: Prepare the repository for open source

**Branch:** `task/lead-open-source` · **Status:** Draft · **Created:** 2026-12-14 · **Role:** Team lead

## What it does

| File | Change |
|---|---|
| `LICENSE`, `r/blinkstats/LICENSE`, `DESCRIPTION`, `pyproject.toml` | The MIT licence, declared in each place a tool looks for it |
| `THIRD_PARTY_NOTICES.md`, `LICENSES/` | The licences of bundled fonts, icons and skills, and the AGPL-3.0 note about Ultralytics |
| `README.md`, `docs/assets/` | A front page for strangers: what Blink is, how it works, what is and is not known, how to run it |
| `CONTRIBUTING.md` | How an outsider sends a change |
| `r/quarto/paper.qmd`, `typst-show.typ`, `Makefile` | Student IDs leave the source. The graded cover reads them from `data/report/team.yml`, which Git ignores |
| `docs/reference/` | The university brief and the first plan are no longer tracked: we may not redistribute the brief |

Not part of this task: making the repository public. That waits for OQ-31 in [the open questions](../../docs/00-open-questions.md).

## Before it goes public

Deleting a file does not delete it from the history. The history and the old pull requests still hold four student IDs, three private e-mail addresses and the university brief. So:

1. Every teammate agrees to MIT and to their name being public.
2. Publish a **fresh repository with one first commit**, and keep this one private.
3. Decide whether `design/blink.pen` goes along: it holds a pen.dev `fileToken` that was reviewed only for a private repository.

## Requirements covered

None changed. SAFETY: the README opens with the warning that Blink is not a safety device.

## Rules of RULES.md §3 touched

- **Report honestly:** the README gives each result with its count or interval, says the study has not run, and labels simulated results.
- **Privacy:** no student ID is left in the tracked files.

No speed impact: no code the app runs has changed.

## How it is tested

- `test-paper.R`: the report source holds no student ID.
- `make report` gives the same text as the graded PDF with `team.yml`, and a cover without IDs when that file is absent.
- `make docs-check` covers the links; `make check` and `make security` pass.
- Every command in the README is run from a fresh clone.
