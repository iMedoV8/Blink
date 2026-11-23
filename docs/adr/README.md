# Architecture Decision Records

| | |
|---|---|
| Document ID | BLK-DOC-25 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Whole team |
| Related | [decisions.md](../decisions.md), [Architecture §9](../04-design/18-software-architecture-document.md#9-architecture-decisions) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | ADR-001–008 mirror D-001–008; ADR-009–015 proposed |

---

Each ADR follows Michael Nygard's format: context, decision, consequences, plus the alternatives considered where relevant. `decisions.md` stays the index of what the team decided. An ADR marked **Proposed** becomes **Accepted** only when the team agrees and records a D-number. A changed decision gets a new ADR that supersedes the old one; old ADRs are never deleted.

| ADR | Title | Status | Decision |
|---|---|---|---|
| [ADR-001](ADR-001-python-realtime-r-analysis.md) | Python for real time, R for statistics | Accepted | D-001 |
| [ADR-002](ADR-002-boundary-rule.md) | Python measures, R decides how to decide | Accepted | D-002 |
| [ADR-003](ADR-003-two-part-study.md) | Two-part study (staged + real fatigue) | Accepted | D-003 |
| [ADR-004](ADR-004-team-and-schedule.md) | Team of 3–4, dependency-ordered phases | Accepted | D-004 |
| [ADR-005](ADR-005-sqlite-storage.md) | SQLite storage, brief table as a view | Accepted | D-005 |
| [ADR-006](ADR-006-slash-workflow.md) | Workflow copied from the Slash projects | Accepted | D-006 |
| [ADR-007](ADR-007-name-blink.md) | The project is named Blink | Accepted | D-007 |
| [ADR-008](ADR-008-docs-exempt-from-speckit.md) | Documentation exempt from spec-kit | Accepted | D-008 |
| [ADR-009](ADR-009-sqlite-wal-single-writer.md) | SQLite WAL with a single writer thread | Proposed | — |
| [ADR-010](ADR-010-pyside6-desktop-ui.md) | PySide6 for the desktop window | Proposed | — |
| [ADR-011](ADR-011-layered-detection-pipeline.md) | Layered detection pipeline | Proposed | — |
| [ADR-012](ADR-012-calibration-via-rscript.md) | Calibration via an Rscript subprocess | Proposed | — |
| [ADR-013](ADR-013-yolo-worker-thread.md) | YOLO11n on its own thread at 5 Hz | Proposed | — |
| [ADR-014](ADR-014-shiny-reactivepoll.md) | Live dashboard by Shiny reactivePoll | Proposed | — |
| [ADR-015](ADR-015-deploy-multinomial-logistic.md) | Deploy multinomial logistic; random forest as benchmark | Proposed | OQ-16 |
