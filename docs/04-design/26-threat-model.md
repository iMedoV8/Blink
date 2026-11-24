# Threat Model & Privacy by Design

| | |
|---|---|
| Document ID | BLK-DOC-26 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Research & reporting lead, Statistics lead |
| Related | [DFDs](21-data-flow-diagrams.md), [Ethics Pack](../05-research/30-ethics-pack.md) (DPIA), [DMP](../05-research/29-data-management-plan.md), [RULES.md](../../RULES.md) §3, [Risk Register](../02-planning/08-risk-management-plan.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | STRIDE per DFD element; privacy threats; statistical-integrity threats |

---

## 1. Scope and method

**System:** Blink on one offline laptop ([DFD Level 1](21-data-flow-diagrams.md#level-1--main-processes)).

**Assets, most valuable first:**
1. Participants' faces and identities.
2. Biometric-derived measurements linked to a participant code.
3. The integrity of the study results.
4. The params file (it controls every decision).
5. Availability during sessions and the demo.

**Method:** STRIDE applied to each DFD element, plus privacy threats (identifiability, linkability, disclosure) and **statistical-integrity threats**, which matter here as much as security does.

**Attackers considered:** not organised attackers. The realistic adversaries are accidental disclosure by the team (wrong file committed, laptop shared or lost), a curious third party with access to the laptop, malformed input files, and the team's own bias (tuning on test data).

## 2. Trust boundaries

```mermaid
flowchart LR
  subgraph TB1["Boundary A — Laptop (trusted, team-controlled)"]
    LIVE[Blink Live] --> DB[(Database)]
    R[blinkstats] --> PJ[(Params)]
    PJ --> LIVE
    DB --> R
  end
  subgraph TB2["Boundary B — Git / GitHub (private, but shared and durable)"]
    REPO[(Repository)]
  end
  subgraph TB3["Boundary C — Outside world"]
    PROF[Professor / readers]
  end
  CAM[Webcam: untrusted content] --> LIVE
  TB1 -- "code, params, docs only" --> REPO
  TB1 -- "reviewed anonymised exports, paper" --> PROF
```

Crossing B or C is where disclosure happens. Nothing personal may cross either boundary without review.

## 3. STRIDE analysis

| ID | Element | STRIDE | Threat | Likelihood | Impact | Mitigation | Verified by |
|---|---|---|---|---|---|---|---|
| T-01 | D1 Database | Information disclosure | The database file is committed to Git or shared | Medium | High | `.gitignore` (`data/*.sqlite*`); gitleaks in gate and CI; review checklist | TEST-SAFETY-3, QS-20 |
| T-02 | Laptop | Information disclosure | The laptop is lost or used by others; the database is readable | Low | High | Full-disk encryption on the study laptop `[TEAM TO FILL: confirm]`; OS account with password; delete data per DMP | DMP check |
| T-03 | P1 Sense | Information disclosure | Frames written to disk (debug dumps, screenshots) | Medium | High | No frame writing unless `video_consent`; filesystem check test; no debug image dumps in committed code | TEST-SAFETY-3, QS-21 |
| T-04 | P1–P6 | Information disclosure | Network transmission (telemetry in a library, model download at runtime) | Low | High | Models downloaded once at setup with checksum; runtime runs offline; Ultralytics settings: disable telemetry/sync `[to verify in setup]` | TEST-SAFETY-1, QS-22 |
| T-05 | D2 Params | Tampering | A malformed or hand-edited params file changes every decision | Low | High | JSON Schema validation; size limit; immutable released files; version logged; review | TEST-STAT-MODELS-1, QS-24 |
| T-06 | D2 Params | Denial of service | A huge or deeply nested params file crashes or stalls the app | Low | Medium | 1 MB size limit before parsing; schema bounds on array sizes | TEST-STAT-MODELS-1 |
| T-07 | D1 Database | Tampering | Labels or predictions edited by hand after the fact | Low | High | One writer per table (ICD §3); annotations blind; frozen export with SHA-256 manifest before analysis | CM Plan audit |
| T-08 | P4 Annotation | Tampering / repudiation | Annotator sees predictions and is biased | Medium | Medium | Blind form; adjudication logged | TEST-EXPERIMENT-2, QS-23 |
| T-09 | Rscript call | Tampering / elevation | Session ID string injected into the command line | Low | Medium | Arguments passed as a list (no shell); session ID validated against `^S[0-9]{4}$` | TEST-CALIBRATION-1 |
| T-10 | Exports (D3) | Information disclosure | Export contains free-text notes with names | Medium | Medium | Anonymised export drops free-text columns; manual review before sharing | DMP |
| T-11 | Webcam frames | Spoofing | A photo or video in front of the camera | Low | Low | Out of scope (no authentication); noted as a limitation | — |
| T-12 | P1 Sense | Denial of service | CPU overload drops frames and delays alerts | Medium | Medium | Thread design; YOLO cadence fallback; FPS logged | TEST-SPEED-1 |
| T-13 | Logs | Information disclosure | Application log contains personal data | Low | Medium | Log only codes, IDs and technical messages | Review |
| T-14 | Repository | Information disclosure | Secrets in the repository (future API keys) | Low | Medium | None needed at runtime; gitleaks | CI |

## 4. Privacy threats (identifiability and linkability)

| ID | Threat | Mitigation |
|---|---|---|
| PR-01 | The participant code is linked back to a name | The key list (code ↔ name) is kept on paper or in an encrypted file outside the repository, accessible only to the research & reporting lead; destroyed at project end |
| PR-02 | Measurements re-identify a person (face geometry) | Store derived measures only (EAR, angles, distances), not raw landmark meshes or frames; landmark arrays are not persisted |
| PR-03 | Small groups make people identifiable in results ("the only participant with glasses") | Report demographics in bands; suppress cells with n < 3 in published tables |
| PR-04 | Consented clips are kept too long | Clips stored offline, outside the repository; deletion date in the DMP; deletion logged |
| PR-05 | Data collected beyond the purpose | Data minimisation: only fields in the data dictionary; no age, gender or contact details in the database |

## 5. Statistical-integrity threats

| ID | Threat | Mitigation | Verified by |
|---|---|---|---|
| SI-01 | Training data leaks into evaluation | Group split by participant; `train_models()` asserts no Group E codes; second review | TEST-EXPERIMENT-4 |
| SI-02 | Tuning on Group E after seeing results | `params_v1` and SAP frozen and tagged before Group E | CM Plan; SAP |
| SI-03 | Frame-level pseudo-replication | Trial/participant unit; cluster bootstrap; mixed models | QA checklist |
| SI-04 | Selective reporting | Pre-registration; deviations listed; failures reported | SAP |
| SI-05 | Live and offline pipelines differ, so the comparison is invalid | Agreement test within 1e-6 | TEST-PYTHON-R-MATCH-1 |
| SI-06 | Raw score presented as probability | Calibration map; reliability diagram | TEST-CONFIDENCE-2 |

## 6. Privacy-by-design principles applied

| Principle | How Blink applies it |
|---|---|
| Proactive, not reactive | DPIA and this model written before any data collection |
| Privacy as the default | Video capture off by default; offline; codes not names |
| Privacy embedded into design | No frames or meshes persisted; one-writer contract; schema without contact fields |
| Full functionality | Detection and analysis work entirely on derived measures |
| End-to-end security | Disk encryption, account password, deletion schedule |
| Visibility and transparency | Information sheet explains exactly what is stored; this document is part of the pack |
| Respect for the user | Withdrawal at any time; data deleted on request until analysis freeze |

## 7. Residual risks

- A determined person with the unlocked laptop can read pseudonymised measurements (mitigated by encryption and deletion, not eliminated).
- Re-identification from published aggregate results is unlikely but possible in tiny samples (mitigated by suppression rules).
- These are accepted for a small, consented, educational study, subject to the university's ethics route (OQ-09).
