# Release & Deployment Plan

| | |
|---|---|
| Document ID | BLK-DOC-37 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Research & reporting lead |
| Related | [CM Plan](../02-planning/10-configuration-management-plan.md), [Architecture §7](../04-design/18-software-architecture-document.md#7-deployment-view), [Demo Plan](38-demo-plan.md), [DMP](../05-research/29-data-management-plan.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First draft |

---

## 1. What is deployed, and where

Everything runs on **one laptop**, the study and demo laptop (OQ-12). There is no server, store or cloud. A "deployment" means putting a tagged version of the repository, its pinned environments and a released params file on that laptop, and checking it works.

## 2. Releases

| Release | Milestone | Contents | Tag |
|---|---|---|---|
| 0.1 | M1 | Sensing MVP, logging, brief CSV | `v0.1.0` |
| 0.2 | M2 | R foundation and Shiny v1 | `v0.2.0` |
| 0.3 | M3 | `params_v1` and training report | `v0.3.0` |
| 0.4 | M4 | Statistical engine, study tools | `v0.4.0` (the study build) |
| Pre-registration freeze | M5 | SAP v1.0 + frozen params | `prereg-v1.0` |
| 1.0 | M8 | Final app, Shiny lab, paper, demo | `v1.0.0` |

**Release checklist:**
- [ ] `main` green in CI; local gate passes on the study laptop
- [ ] Version bumped (`pyproject.toml`, `DESCRIPTION`); change summary in the release notes
- [ ] `params_vN.json` validated and recorded in `decisions.md`
- [ ] Schema migrations applied and `schema_version` matches
- [ ] System tests for the milestone pass on the study laptop ([Master Test Plan §7](../06-verification/33-master-test-plan.md#7-schedule))
- [ ] Tag created on `main`; GitHub release notes written (no personal data)

## 3. Setting up the study laptop

1. **Disk encryption on** (FileVault or BitLocker) and an account password (Threat Model T-02).
2. Clone the repository; check out the release tag.
3. Python 3.11 venv; `pip install -r python_app/requirements.txt`.
4. R; `renv::restore()` in `r/`; Quarto installed.
5. Download the model weights once (MediaPipe task files, YOLO11n) with the setup script; verify the checksums; disable library telemetry or sync settings (T-04).
6. `python python_app/storage/db.py` to create the database; apply migrations.
7. Copy the released `models/params_vN.json` (in the repository) and confirm Blink Live shows its version.
8. Run the camera test (spike S1 script) and record FPS (TEST-SPEED-1).
9. Turn off notifications, automatic updates and sleep during sessions.
10. Put the drive video in place (OQ-08); confirm it plays offline.

## 4. The study build freeze

From the first Group E session until the last, the laptop runs **one** tagged build (`v0.4.x`) with the frozen `params_v1` (SAP §3). Bug fixes during the study:
- **S1 (blocks sessions or corrupts data):** fix, test, tag `v0.4.(x+1)`, record the change in the deviation log with the sessions affected.
- **Anything else:** wait until the study is over.

## 5. Demo-day deployment

See the [Demo Plan](38-demo-plan.md) §4: the checklist the morning of the demo, plus the fallback replay data prepared in advance.

## 6. Rollback

Each release is a tag. To roll back: check out the previous tag, `pip install -r` and `renv::restore()` for that tag, and use the params version that matches it. The database schema is only migrated forward; migrations are tested on a copy before being applied to the study database.

## 7. Decommissioning

At project end (SPMP §8): tag `v1.0.0`; delete the database, backups, clips and key list per the [DMP](../05-research/29-data-management-plan.md); log the deletion; keep the repository and the anonymised export.
