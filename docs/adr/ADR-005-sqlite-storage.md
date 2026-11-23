# ADR-005: SQLite storage with the brief's table as a view

- **Status:** Accepted (D-005, 2026-11-23)
- **Deciders:** Team

## Context
Both Python and R must read the same data. The brief asks for a structured dataset (CSV or a local database).

## Decision
One SQLite file, `data/blink.sqlite`, with the schema in `python_app/storage/schema.sql`. The brief's 7-column table is the `brief_export` view.

## Consequences
- Rich relational data for R, while the brief's format stays one query away.
- Concurrency handled by ADR-009.
- Schema changes need migrations (CM Plan).
