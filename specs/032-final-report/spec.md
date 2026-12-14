# Final report (PDF)

**Branch** `task/lead-final-report` · **Created** 2026-12-13 · **Status** Draft · Decisions [D-002, D-018, D-020, D-028, D-031](../../docs/decisions.md)

One graded report of 20 to 25 A4 pages for the professor, grown out of `r/quarto/paper.qmd`, readable without the team in the room.

## The team lead's decisions, 2026-12-13

1. One report; `paper.qmd` is extended in place, so it still rebuilds from the real study later.
2. It describes the real-clip detection work ([spec 031](../031-real-clip-detection/spec.md)).
3. The simulated study leads the results. The real video clips and the real demo sessions follow.
4. "Simulated" is stated in the summary and at the opening of the results; captions stay clean.
5. Software-project chapters; plain academic look with Blink's navy and logo (this replaces the report stills of [DESIGN.md](../../DESIGN.md) for this document).
6. Full names, student IDs and roles on the cover (changed from first names the same day); one short paragraph on the use of AI assistants.

## User scenarios and testing

- The professor reads the summary alone and knows what Blink is, the main numbers, and that the volunteer study has not run.
- `make report` rebuilds the PDF from the databases and result files. A missing input stops the render with an error.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| ANALYSIS | [Requirements](../../docs/requirements.md) | Every analysis the brief expects has a table, figure or sentence in chapter 7 |
| ACCURACY | [Requirements](../../docs/requirements.md) | `test-clips.R` (clip table, false-event rate), `test-paper.R` (status note, no percentage typed by hand) |
| CONFIDENCE | [Requirements](../../docs/requirements.md) | Reliability chart and Brier score, computed at render time |
| SAFETY | [Requirements](../../docs/requirements.md) | The disclaimer on the cover and in the discussion |

## Rules of RULES.md §3 touched

Every statistic is computed in R; results carry their denominator, interval and number of people; failures are reported; no faces, names of participants or participant rows enter the repository (`data/` stays git-ignored).

## Success criteria

`make report` and `make check` pass; every page has been looked at; 20 to 25 pages.
