# Master Test Plan

| | |
|---|---|
| Document ID | BLK-DOC-33 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead (Python) and Statistics lead (R) |
| Reviewers | Whole team |
| Related | [Test Case Specification](34-test-case-specification.md), [Acceptance Test Plan](35-acceptance-test-plan.md), [RULES.md](../../RULES.md) §2, §5, [QA Plan](../02-planning/11-quality-assurance-plan.md), [RTM](../03-requirements/17-traceability-matrix.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First draft; structure after ISO/IEC/IEEE 29119-3 (test plan) |

---

## 1. Context of testing

### 1.1 Test items

| Item | Version basis |
|---|---|
| Blink Live (`python_app/`) | Git commit under test |
| `blinkstats` (`r/blinkstats/`) | Package version + commit |
| Blink Lab (`r/shiny/`) | Commit |
| Quarto outputs (`r/quarto/`) | Commit |
| Database schema | `schema_version` |
| Params file | `params_version` |

### 1.2 Scope

**In scope:** every requirement in the [SRS](../03-requirements/13-software-requirements-specification.md) (99 sub-requirements), the quality scenarios in [NFR](../03-requirements/16-non-functional-requirements.md), the statistical correctness of every estimator and interval, and the study tools.

**Out of scope:** the accuracy of MediaPipe or YOLO themselves (third-party), real-road behaviour, and other operating systems than the study laptop (best effort).

### 1.3 Test basis

SRS, NFR, ICD, Methods Spec, Database Design, Use cases, User stories (Gherkin), SAP.

## 2. Test strategy

### 2.1 Test levels

| Level | What | Tools | Who | When |
|---|---|---|---|---|
| **Unit (Python)** | Measurement functions (EAR, MAR, pose, gaze, distances), HMM step, event segmenter, alert policy, params loader, schema | pytest, fixtures | App, Vision | Every change (local gate + CI) |
| **Unit (R)** | Every exported function; known-truth checks | testthat | Statistics | Every change |
| **Statistical validation (R)** | Parameter recovery, interval coverage, ARL calibration, power-analysis reproducibility | testthat with simulations (seeded; long ones tagged `slow`) | Statistics | Every change (fast set); before each params release (slow set) |
| **Cross-language agreement** | Python against R on the same inputs: emission model, HMM filter, calibration map, full replay | pytest calling stored R reference outputs | App + Statistics | Every change touching engine or `replay.R` |
| **Integration** | Pipeline with a recorded feature stream (no camera): features → events → database; params round trip R → JSON → Python; Rscript calibration | pytest | App | Every change touching those parts |
| **System** | The full app with a camera, run by a person, against scripted behaviours | Manual, checklists | Team | At milestones M1, M4, M8 |
| **Performance** | FPS, alert latency, dashboard refresh, render time | `make perf` scripts (to build) | App | Before M4, M8; when a target is touched |
| **Usability** | Operator pilot of S-01 to S-07 | Manual (QS-50) | Research & reporting | Before Group T |
| **Acceptance** | The professor's view of each brief requirement | [Acceptance Test Plan](35-acceptance-test-plan.md) | Team + instructor | M8 |
| **Study validation** | The study itself is the large-scale test of accuracy (SAP) | R analysis | Statistics | Phase 7 |

### 2.2 Techniques

- **Tests first** (RULES §1): each test is written and seen to fail before the code.
- **Known truth** for statistics: simulated data with known parameters, or hand-made rows with known answers.
- **Equivalence classes and boundaries:** e.g. EAR exactly at the threshold, an event exactly `min_event_ms` long, PERCLOS window with exactly 50% valid time.
- **Fixtures, never real data:** hand-placed landmarks, synthetic boxes, simulator streams (RULES §2).
- **Negative tests:** malformed params, missing face, camera loss, R absent, hostile session IDs.
- **Recorded streams:** the integration tests replay a synthetic feature stream through the pipeline at faster than real time; no camera.

### 2.3 Naming and traceability

Every automated test names its requirement (`test_event_log_…`, `test_that("ANALYSIS: …")`) and its test case ID in the docstring or description (`TEST-EVENT-LOG-1`). The [RTM](../03-requirements/17-traceability-matrix.md) maps both ways.

## 3. Test environment

| Environment | Used for | Set-up |
|---|---|---|
| Developer machines | Unit, statistical, agreement, integration | `pip install -r python_app/requirements-dev.txt` (+ `requirements.txt` for vision tests), `renv::restore()` |
| CI (GitHub Actions, Ubuntu) | The required checks: secret scan, Python lint/format/tests, R tests | `.github/workflows/checks.yml` |
| Study laptop | System, performance, usability, acceptance | The pinned environments; the camera; the params file |

Tests that need MediaPipe or a camera are marked (`@pytest.mark.vision`, `@pytest.mark.camera`) and skipped in CI **with a visible reason**. They are not silently passed; they run on the study laptop before milestones. This marking is a recorded decision, not a weakening (RULES §2), and is listed as such in the QA records.

## 4. Entry and exit criteria

| Level | Entry | Exit |
|---|---|---|
| Unit / statistical / agreement | The code's spec and tasks exist; tests written first | All pass; no skipped test without a recorded reason |
| Integration | Units pass | All pass |
| System (milestone) | Integration passes on the study laptop; params version recorded | All system test cases for the milestone pass, or failures are recorded as issues with severity |
| Performance | System tests pass | Speed targets (SPEED-…) met, or a recorded decision accepts the miss |
| Acceptance | All of the above for M8 | Every acceptance check passes, or the gap is documented honestly |

**Suspension:** testing a level stops if a blocking defect makes further results meaningless (e.g. params loader broken). It resumes after the fix plus its regression test.

## 5. Defect management

- Report: a GitHub issue with the bug template (no personal data).
- Severity: **S1** blocks a study session or corrupts data; **S2** wrong result or requirement failure; **S3** degraded but workable; **S4** cosmetic.
- S1 and S2 are fixed before the next milestone. A fix starts with a failing reproduction and a regression test (AGENTS.md).

## 6. Roles

| Role | Testing responsibility |
|---|---|
| App lead | Python unit and integration tests; agreement tests (Python side); performance scripts |
| Vision lead | Vision fixtures; spike measurements; system tests of sensing |
| Statistics lead | R unit and statistical validation tests; R reference outputs for agreement tests |
| Research & reporting lead | Usability pilot; system-test checklists; acceptance plan; e2e for Shiny when set up (RULES §7) |

## 7. Schedule

Tests are written with each work package (WBS), before its code. Milestone test runs: M1 (sensing system tests), M2 (R analytics on simulated and real logs), M3 (params release: slow statistical set), M4 (full system + performance), M7 (reproducibility: `quarto render` from a clean clone), M8 (acceptance).

## 8. Risks to testing

| Risk | Mitigation |
|---|---|
| Vision tests cannot run in CI | Marked and run on the study laptop at milestones (§3) |
| Slow simulation tests lengthen CI | Fast set in CI; slow set before params releases |
| Non-determinism (threads, timing) | Engine tested on recorded streams with explicit timestamps; seeds everywhere |
| Python and R drift apart | Agreement tests on every engine or replay change |

## 9. Test deliverables

Test code; the [Test Case Specification](34-test-case-specification.md); CI logs; milestone system-test checklists; performance results; the acceptance report.
