# Spec 004: Brief CSV export update (D-022)

**Branch:** `task/app-brief-export` · **Status:** Draft · **Created:** 2026-12-01

## What it does

Updates the `brief_export` SQLite view in `python_app/storage/schema.sql` to match [D-022](../../docs/decisions.md) and [docs/design.md §10](../../docs/design.md#10-the-briefs-csv-export):

- Keeps the seven brief columns (`Session_ID`, `Timestamp`, `Behavior`, `EAR`, `Head_Pose`, `Confidence`, `Alert`) and adds `Timestamp_UTC` as the eighth column (the database itself stays in UTC).
- Formats `Timestamp` as local `HH:MM:SS` (`strftime('%H:%M:%S', utc, 'localtime')`) while preserving the full ISO-8601 UTC timestamp in `Timestamp_UTC`.
- Adds one `Normal` row (`Alert = 'OFF'`) for each gap (`e1.end_t_ms < e2.start_t_ms`) between consecutive risky events in the same session, ordered by `Session_ID` and time (`start_t_ms` / gap `end_t_ms`).
- Summarises `EAR` and `Confidence` (`p_normal`) from `observations` within the gap if any exist, keeping missing values `NULL` (empty CSV cell, never `0`).

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| EVENT-LOG | docs/requirements.md §1 | `python_app/tests/test_schema.py` (`TEST-EVENT-LOG-1`..`4`, `TEST-EVENT-LOG-6`), `python_app/tests/test_storage.py` (`TEST-EVENT-LOG-5`) |

**Decisions relied on:** D-005 (SQLite + `brief_export` view), D-006 (tests first, local gate, CI), D-014 (one-page spec), D-018 (optional review, CI gate), D-022 (Normal gap rows, local `HH:MM:SS` `Timestamp`, `Timestamp_UTC`).

## Rules of RULES.md §3 touched

- **Missing is NULL:** missing `EAR`, `Head_Pose`, and `Confidence` stay `NULL` (empty CSV cell, never `0`).
- **Event counts come from the `events` table:** risky event rows still come one-per-row from `events`; `Normal` rows represent intervals between closed risky events without inventing synthetic risky events.
- **No real participant data:** tests use temporary SQLite databases and hand-made event/observation rows only.

No speed impact (`SPEED-FPS`, `SPEED-ALERT` untouched): view-only SQL change used on CSV export.

## How it is tested

1. **Tests first:** update `python_app/tests/test_schema.py` (`TEST-EVENT-LOG-6`) and `python_app/tests/test_storage.py` to expect the 8 columns, local `HH:MM:SS` `Timestamp`, `Timestamp_UTC`, and `Normal` (`Alert = 'OFF'`) gap rows; run `pytest` and observe failure.
2. **Implementation:** update `brief_export` in `python_app/storage/schema.sql`.
3. **Verification:** run `ruff check .`, `ruff format --check .`, `pytest`, and `tools/docs_check.py`.
