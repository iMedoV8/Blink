# Decision record

Each decision gets the next free number. A decision is changed only by a new decision that names
the one it replaces. Specs link to these numbers; they never restate them.

| ID | Date | Decision | Why |
|---|---|---|---|
| D-001 | 2026-11-23 | Python does the real-time capture, detection and alerts. R does the statistical analysis. | The team chose "R for analysis only"; real-time video needs Python's computer-vision libraries. |
| D-002 | 2026-11-23 | Boundary rule: **Python measures, R decides how to decide.** Every data-driven number Python uses (thresholds, coefficients, matrices, calibration maps) is estimated in R and loaded from `models/params_vX.json`. | The course requires R for every statistical and mathematical operation (D-001 keeps Python real-time). |
| D-003 | 2026-11-23 | The study has two parts: staged behaviour trials and a real-fatigue block (KSS + PVT + monotonous drive). | The team chose the more ambitious study (`PROJECT_PLAN.md` §6). |
| D-004 | 2026-11-23 | Team of 3–4 people; no fixed deadline; work is ordered by dependency (`PROJECT_PLAN.md` §11). | Team answer. |
| D-005 | 2026-11-23 | Storage is a local SQLite database (`python_app/storage/schema.sql`); the brief's 7-column table is the `brief_export` view. | One file both languages read; meets EVENT-LOG exactly. |
| D-006 | 2026-11-23 | The workflow is copied from the Slash projects: spec-kit, tests first, a local gate (`make check`, `make security`), and CI `checks.yml` on every pull request. | Team request. |
| D-007 | 2026-11-23 | The project is named **Blink** (it was "SENTINEL AI"). The R package is `blinkstats`, the live app is Blink Live, the dashboard is Blink Lab, and the database is `data/blink.sqlite`. | Team choice: a short, simple name about the eyes, which is what the system measures. |
| D-008 | 2026-11-23 | Documentation work packages (the `docs/` suite) are exempt from spec-kit: they produce the requirements, design and plans that spec-kit features rely on. They still go through pull requests and review. | Approved with the documentation-suite plan; spec-kit needs these documents as inputs. |
