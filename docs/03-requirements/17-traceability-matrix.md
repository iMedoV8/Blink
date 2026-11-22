# Requirements Traceability Matrix (RTM)

| | |
|---|---|
| Document ID | BLK-DOC-17 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [requirements.md](../requirements.md), [SRS](13-software-requirements-specification.md), [Use cases](14-use-case-model.md), [SDD](../04-design/19-software-design-description.md), [Test Cases](../06-verification/34-test-case-specification.md), [SAP](../05-research/28-statistical-analysis-plan.md), [rtm.csv](rtm.csv) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First version, forward and backward traceability for every requirement ID |

---

## 1. Purpose

The RTM shows, for every requirement, where it comes from (backward) and what designs, tests and hypotheses depend on it (forward). Machine-readable copy: [rtm.csv](rtm.csv). `make docs-check` fails if a requirement ID in `requirements.md` is missing here or has no test case.

**Status column** (updated as work proceeds): `Specified` → `Designed` → `Implemented` → `Verified` (all its test cases pass).

## 2. Matrix

| Req | Source (brief) | SRS sub-requirements | Stakeholder needs | Use cases | Design elements (SDD modules) | Test cases | Hypothesis | Status |
|---|---|---|---|---|---|---|---|---|
| F01 | p.1 objective 1 | F01.1–F01.6 | SN-01 | UC-01 | `capture`, `storage.db`, `ui.live_window` | TC-001–TC-004, TC-120, TC-122 | — | Specified |
| F02 | p.1 objective 2 | F02.1–F02.7 | SN-01, SN-61 | UC-01, UC-02 | `vision.face`, `vision.features`, `engine.detectors`; R `calibrate`, `train` | TC-010–TC-016 | H1 | Specified |
| F03 | p.1 objective 3 | F03.1–F03.5 | SN-01 | UC-01, UC-02 | `vision.face`, `vision.features`, `engine.detectors`; R `calibrate` | TC-020–TC-024 | — | Specified |
| F04 | p.1 objective 4 | F04.1–F04.3 | SN-01 | UC-01 | `vision.objects`, `vision.hands`, `vision.features`, `engine.detectors`; R `train` | TC-030, TC-031 | H4 | Specified |
| F05 | p.1 objective 5 | F05.1–F05.3 | SN-01 | UC-01 | `vision.objects`, `vision.hands`, `vision.features`, `engine.detectors`; R `train` | TC-040, TC-042 | H4 | Specified |
| F06 | p.1 objective 5 | F06.1–F06.3 | SN-01 | UC-01 | `vision.objects`, `vision.hands`, `vision.features`, `engine.detectors`; R `train` | TC-041 | H4 | Specified |
| F07 | p.2 objective 6 | F07.1–F07.5 | SN-01 | UC-01 | `engine.hmm_filter`, `engine.events`; R `train` | TC-050–TC-054, TC-210 | — | Specified |
| F08 | p.2 objective 7 | F08.1–F08.4 | SN-02, SN-35 | UC-01 | `engine.alerts`, `ui.live_window` | TC-060, TC-061 | — | Specified |
| F09 | p.1–2 | F09.1–F09.2 | SN-02 | UC-01 | `engine.alerts` | TC-062 | — | Specified |
| F10 | p.2 objective 8 + table | F10.1–F10.7 | SN-03 | UC-01, UC-12 | `storage.db`, `storage.export`, `schema.sql` | TC-070–TC-075 | — | Specified |
| F11 | p.2 Expected Analysis | F11.1–F11.7 | SN-04, SN-22 | UC-13 | R `ingest`, `analytics`; Quarto `paper` | TC-080–TC-085, TC-191 | — | Specified |
| F12 | p.3 | F12.1–F12.3 | SN-05, SN-06 | UC-13 | R `evaluate` | TC-090–TC-092 | H1, H4 | Specified |
| F13 | p.3 (optional) | F13.1–F13.3 | SN-12 | UC-08 | Shiny `live`; `storage.db` | TC-100, TC-102 | — | Specified |
| Q01 | p.3 notes | Q01.1–Q01.2 | SN-10 | UC-03 | `study.runner`; R `evaluate` | TC-110, TC-111 | H4 | Specified |
| Q02 | p.1, p.3 | Q02.1–Q02.3 | SN-11, SN-31, SN-34 | UC-01 | `ui.live_window`, `capture` | TC-120–TC-122 | — | Specified |
| X01 | Plan §1 P1 | X01.1–X01.5 | SN-07, SN-20, SN-23 | UC-01, UC-07 | `engine.params`; R `train`, `export_params` | TC-130–TC-132, TC-163 | H1 | Specified |
| X02 | Plan §1 P2 | X02.1–X02.3 | SN-06, SN-60 | UC-07, UC-13 | `engine.detectors`; R `train`, `evaluate` | TC-140, TC-141 | — | Specified |
| X03 | Plan §1 P3 | X03.1–X03.4 | SN-07 | UC-04, UC-05 | `study.fatigue`, `study.pvt`; R `fatigue` | TC-150–TC-152 | H2, H3 | Specified |
| X04 | Plan §1 P4 | X04.1–X04.4 | SN-06, SN-40, SN-41 | UC-03, UC-06 | `study.runner`, `study.annotation`; R `evaluate` | TC-160–TC-163 | H1–H4 | Specified |
| X05 | Plan §1 P5 | X05.1–X05.3 | SN-21, SN-25 | UC-13 | R `simulate`, `power` | TC-170–TC-173 | H1 (power) | Specified |
| X06 | Plan §1 P6 | X06.1–X06.3 | SN-23, SN-60 | UC-02 | `study.calibration`; R `calibrate` | TC-180, TC-181 | H1 | Specified |
| X07 | Plan §1 P7 | X07.1–X07.3 | SN-09 | UC-09, UC-11 | `ui.blackbox`; Shiny `blackbox`; Quarto `trip_report` | TC-190, TC-191 | — | Specified |
| X08 | Plan §1 P8 | X08.1–X08.3 | SN-08 | UC-10 | `study.challenge`; R `challenge` | TC-200–TC-202 | — | Specified |
| NFR-PERF-01 | Plan §14 | QS-01, QS-14 | SN-24 | UC-01 | whole live pipeline | TC-220 | — | Specified |
| NFR-PERF-02 | Plan §14 | QS-02 | SN-24 | UC-01 | `engine.alerts`, `ui.live_window` | TC-221 | — | Specified |
| NFR-PERF-03 | Plan §7 | QS-03 | SN-12 | UC-08 | Shiny `live` | TC-222 | — | Specified |
| NFR-PERF-04 | Plan §14 | QS-04 | SN-22 | UC-13 | Quarto `paper` | TC-223 | — | Specified |

## 3. Hypotheses → requirements (backward)

| Hypothesis | Requirements it depends on |
|---|---|
| H1 Personal thresholds reduce false drowsiness alerts without significant loss of recall | F02, F12, X01, X04, X05, X06 |
| H2 PERCLOS correlates with KSS within participants | F02, X03 |
| H3 More detected drowsy time goes with larger PVT slowdown | F02, F07, X03 |
| H4 (exploratory) Accuracy drops in dim light and with glasses | F04–F06, F12, Q01, X04 |

## 4. Coverage summary

| Group | IDs | With a use case | With a design element | With test cases |
|---|---|---|---|---|
| Brief (F, Q) | 15 | 15 | 15 | 15 |
| Additions (X) | 8 | 8 | 8 | 8 |
| Performance (NFR-PERF) | 4 | 4 | 4 | 4 |
| **Total** | **27** | **27** | **27** | **27** |
