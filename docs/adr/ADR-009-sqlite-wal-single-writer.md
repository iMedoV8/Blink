# ADR-009: SQLite in WAL mode with a single writer thread

- **Status:** Proposed (2026-11-23), to confirm by spike S3
- **Deciders:** App lead, Statistics lead

## Context
Python writes observations at 10 Hz while R and Shiny read the same file. SQLite allows one writer at a time; readers can block writers in rollback-journal mode.

## Decision
- Use `PRAGMA journal_mode = WAL`.
- Python owns one long-lived write connection on a dedicated writer thread, fed by a bounded queue and committing in batches every 0.5 s.
- R and Shiny open read-only connections.
- The R calibration entry point writes one row in a short transaction.

## Alternatives considered
- CSV files per session: simpler, but no relational integrity and awkward for live reads.
- A server database: unnecessary for one offline laptop.

## Consequences
- Database work never blocks the UI (EVENT-LOG-6).
- When the queue is full, observations may be dropped, and the drop is logged; events and alerts are never dropped.
