# ADR-014: Live dashboard by Shiny reactivePoll on SQLite

- **Status:** Proposed (2026-11-23), to confirm by spike S3
- **Deciders:** Research & reporting lead

## Decision
Blink Lab's Live tab uses `shiny::reactivePoll`, once per second. A cheap check (the maximum `observation_id`) decides whether to re-read new rows through a read-only connection.

## Alternatives considered
Pushing from Python to Shiny by WebSocket or HTTP adds a Python–R runtime coupling that D-001 avoids.

## Consequences
Refresh latency up to about 1 s (SPEED-DASHBOARD). The live app does not depend on Shiny (DASHBOARD-3).
