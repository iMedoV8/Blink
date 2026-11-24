# Data Management Plan (DMP)

| | |
|---|---|
| Document ID | BLK-DOC-29 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Statistics lead, App lead |
| Related | [Ethics Pack](30-ethics-pack.md), [Threat Model](../04-design/26-threat-model.md), [Database Design](../04-design/20-database-design.md), [CM Plan](../02-planning/10-configuration-management-plan.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First draft |

---

## 1. Data summary

| Data | Description | Format | Personal? | Approx. volume |
|---|---|---|---|---|
| Measurements | EAR, MAR, head angles, gaze, hand and object distances, probabilities (10 Hz) | SQLite | Yes: biometric-derived, pseudonymised | ~7 MB per hour |
| Events, alerts, trials, KSS, PVT | Study records | SQLite | Pseudonymised | < 1 MB per session |
| Calibrations | Personal model parameters | SQLite (JSON column) | Pseudonymised | Negligible |
| Consent forms | Signed forms | Paper or encrypted PDF | Yes: names, signatures | One page per person |
| Key list | Participant code ↔ name | Paper or encrypted file | Yes | One page |
| Consented clips (optional) | Short trial videos, only with video consent | MP4 | Yes: faces | ~5 MB per trial |
| Params, training reports | Aggregate model parameters and metrics | JSON, HTML | No | Small |
| Anonymised export | Analysis tables without free text | CSV + manifest | Pseudonymised | < 50 MB |

**Not collected:** names in the database, age, gender, contact details, raw video by default, raw landmark meshes.

## 2. Collection and documentation

- Collected only through Blink Live, following the [Study Protocol](27-study-protocol.md).
- Every column is documented in the [data dictionary](../04-design/20-database-design.md#4-physical-design-data-dictionary).
- Each session records `params_version` and `app_version`; each export carries a SHA-256 manifest (CM Plan §4).
- The [Datasheet](32-model-card-and-datasheet.md) describes the dataset as a whole.

## 3. Storage and backup

| Data | Where | Backup |
|---|---|---|
| Database | Study laptop, `data/blink.sqlite`, encrypted disk `[TEAM TO FILL: confirm FileVault or BitLocker]` | After each study day, an encrypted copy on one team-controlled encrypted USB drive kept by the research & reporting lead |
| Consent forms, key list | Locked drawer or encrypted folder, outside the repository | None (originals only) |
| Consented clips | Encrypted folder outside the repository, on the study laptop | None |
| Code, documents, params, reports | Git, GitHub private repository | GitHub |

**Never in Git:** the database, exports containing personal data, clips, consent forms, the key list. `.gitignore` and gitleaks enforce this (Threat Model T-01).

## 4. Access

| Data | Who can access it |
|---|---|
| Key list, consent forms | Research & reporting lead only (and the university, if its rules require) |
| Database, clips | The team, on the study laptop |
| Anonymised export | The team; the instructor on request |
| Published results | Aggregates only; cells with n < 3 suppressed (Threat Model PR-03) |

## 5. Pseudonymisation and anonymisation

- Participants are `P01`, `P02`, …; the key list is the only link to names.
- The **anonymised export**:
  - drops free-text columns (`notes`, `operator_note`)
  - replaces session start dates with relative times, keeping only the hour of day for the fatigue analysis
  - keeps participant codes, which mean nothing without the key list
- Once the key list is destroyed (§7), the export is effectively anonymous.

## 6. Ethics and legal compliance

- Processing is based on consent ([Ethics Pack](30-ethics-pack.md)). Face-derived measurements are treated as special-category biometric data; the DPIA is in the Ethics Pack.
- The university's ethics and data-protection route is followed (OQ-09) `[TEAM TO FILL: approval reference]`.

## 7. Retention and deletion

| Item | Kept until | How it is deleted |
|---|---|---|
| Consented clips | Annotation is complete | Securely deleted; deletion logged |
| Database and its backups | The course is graded `[TEAM TO FILL: date]` | Deleted; logged |
| Key list | The course is graded | Shredded or securely deleted; logged |
| Consent forms | As long as the university requires (OQ-15) `[TEAM TO FILL]` | Per university rules |
| Anonymised export | Kept with the repository for reproducibility | — |

**Withdrawal:** if a participant withdraws before the analysis freeze, all their rows are deleted with one script (`delete_participant(code)`), and the deletion is logged without their name. After the freeze, results already aggregated cannot be changed; the information sheet says so.

## 8. Sharing and reuse

The anonymised export, model card, datasheet and code may be shared with the instructor. No public release of participant data is planned; a public release would need new consent.

## 9. Responsibilities

| Role | Responsibility |
|---|---|
| Research & reporting lead | Owns this plan, the key list, consent forms, backups and the deletion log |
| Statistics lead | Builds and checks the anonymised export and its manifest |
| App lead | Ensures the software writes no frames to disk and no personal data to logs |
| Whole team | Never copies data off the study laptop except the documented backup |

## 10. Costs

None, apart from an encrypted USB drive if the team does not have one `[TEAM TO FILL]`.
