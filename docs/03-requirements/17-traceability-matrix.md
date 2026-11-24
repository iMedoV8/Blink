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
| MONITORING | p.1 objective 1 | MONITORING-1 to MONITORING-6 | SN-01 | UC-01 | `capture`, `storage.db`, `ui.live_window` | TEST-MONITORING-1 to TEST-MONITORING-4, TEST-SAFETY-1, TEST-SAFETY-3 | — | Specified |
| DROWSINESS | p.1 objective 2 | DROWSINESS-1 to DROWSINESS-7 | SN-01, SN-61 | UC-01, UC-02 | `vision.face`, `vision.features`, `engine.detectors`; R `calibrate`, `train` | TEST-DROWSINESS-1 to TEST-DROWSINESS-7 | H1 | Specified |
| DISTRACTION | p.1 objective 3 | DISTRACTION-1 to DISTRACTION-5 | SN-01 | UC-01, UC-02 | `vision.face`, `vision.features`, `engine.detectors`; R `calibrate` | TEST-DISTRACTION-1 to TEST-DISTRACTION-5 | — | Specified |
| PHONE | p.1 objective 4 | PHONE-1 to PHONE-3 | SN-01 | UC-01 | `vision.objects`, `vision.hands`, `vision.features`, `engine.detectors`; R `train` | TEST-PHONE-1, TEST-PHONE-2 | H4 | Specified |
| EATING | p.1 objective 5 | EATING-1 to EATING-3 | SN-01 | UC-01 | `vision.objects`, `vision.hands`, `vision.features`, `engine.detectors`; R `train` | TEST-EATING-1, TEST-EATING-2 | H4 | Specified |
| DRINKING | p.1 objective 5 | DRINKING-1 to DRINKING-3 | SN-01 | UC-01 | `vision.objects`, `vision.hands`, `vision.features`, `engine.detectors`; R `train` | TEST-DRINKING-1 | H4 | Specified |
| CLASSIFY | p.2 objective 6 | CLASSIFY-1 to CLASSIFY-5 | SN-01 | UC-01 | `engine.hmm_filter`, `engine.events`; R `train` | TEST-CLASSIFY-1 to TEST-CLASSIFY-5, TEST-PYTHON-R-MATCH-1 | — | Specified |
| SCREEN-WARNING | p.2 objective 7 | SCREEN-WARNING-1 to SCREEN-WARNING-4 | SN-02, SN-35 | UC-01 | `engine.alerts`, `ui.live_window` | TEST-SCREEN-WARNING-1, TEST-SCREEN-WARNING-2 | — | Specified |
| SOUND-ALERT | p.1–2 | SOUND-ALERT-1 to SOUND-ALERT-2 | SN-02 | UC-01 | `engine.alerts` | TEST-SOUND-ALERT-1 | — | Specified |
| EVENT-LOG | p.2 objective 8 + table | EVENT-LOG-1 to EVENT-LOG-7 | SN-03 | UC-01, UC-12 | `storage.db`, `storage.export`, `schema.sql` | TEST-EVENT-LOG-1 to TEST-EVENT-LOG-6 | — | Specified |
| ANALYSIS | p.2 Expected Analysis | ANALYSIS-1 to ANALYSIS-7 | SN-04, SN-22 | UC-13 | R `ingest`, `analytics`; Quarto `paper` | TEST-ANALYSIS-1 to TEST-ANALYSIS-6, TEST-BLACK-BOX-2 | — | Specified |
| ACCURACY | p.3 | ACCURACY-1 to ACCURACY-3 | SN-05, SN-06 | UC-13 | R `evaluate` | TEST-ACCURACY-1 to TEST-ACCURACY-3 | H1, H4 | Specified |
| DASHBOARD | p.3 (optional) | DASHBOARD-1 to DASHBOARD-3 | SN-12 | UC-08 | Shiny `live`; `storage.db` | TEST-DASHBOARD-1, TEST-DASHBOARD-2 | — | Specified |
| CONDITIONS | p.3 notes | CONDITIONS-1 to CONDITIONS-2 | SN-10 | UC-03 | `study.runner`; R `evaluate` | TEST-CONDITIONS-1, TEST-CONDITIONS-2 | H4 | Specified |
| SAFETY | p.1, p.3 | SAFETY-1 to SAFETY-3 | SN-11, SN-31, SN-34 | UC-01 | `ui.live_window`, `capture` | TEST-SAFETY-1 to TEST-SAFETY-3 | — | Specified |
| STAT-MODELS | Plan §1 P1 | STAT-MODELS-1 to STAT-MODELS-5 | SN-07, SN-20, SN-23 | UC-01, UC-07 | `engine.params`; R `train`, `export_params` | TEST-STAT-MODELS-1 to TEST-STAT-MODELS-3, TEST-EXPERIMENT-4 | H1 | Specified |
| CONFIDENCE | Plan §1 P2 | CONFIDENCE-1 to CONFIDENCE-3 | SN-06, SN-60 | UC-07, UC-13 | `engine.detectors`; R `train`, `evaluate` | TEST-CONFIDENCE-1, TEST-CONFIDENCE-2 | — | Specified |
| FATIGUE-STUDY | Plan §1 P3 | FATIGUE-STUDY-1 to FATIGUE-STUDY-4 | SN-07 | UC-04, UC-05 | `study.fatigue`, `study.pvt`; R `fatigue` | TEST-FATIGUE-STUDY-1 to TEST-FATIGUE-STUDY-3 | H2, H3 | Specified |
| EXPERIMENT | Plan §1 P4 | EXPERIMENT-1 to EXPERIMENT-4 | SN-06, SN-40, SN-41 | UC-03, UC-06 | `study.runner`, `study.annotation`; R `evaluate` | TEST-EXPERIMENT-1 to TEST-EXPERIMENT-4 | H1–H4 | Specified |
| SIMULATOR | Plan §1 P5 | SIMULATOR-1 to SIMULATOR-3 | SN-21, SN-25 | UC-13 | R `simulate`, `power` | TEST-SIMULATOR-1 to TEST-SIMULATOR-4 | H1 (power) | Specified |
| CALIBRATION | Plan §1 P6 | CALIBRATION-1 to CALIBRATION-3 | SN-23, SN-60 | UC-02 | `study.calibration`; R `calibrate` | TEST-CALIBRATION-1, TEST-CALIBRATION-2 | H1 | Specified |
| BLACK-BOX | Plan §1 P7 | BLACK-BOX-1 to BLACK-BOX-3 | SN-09 | UC-09, UC-11 | `ui.blackbox`; Shiny `blackbox`; Quarto `trip_report` | TEST-BLACK-BOX-1, TEST-BLACK-BOX-2 | — | Specified |
| CHALLENGE | Plan §1 P8 | CHALLENGE-1 to CHALLENGE-3 | SN-08 | UC-10 | `study.challenge`; R `challenge` | TEST-CHALLENGE-1 to TEST-CHALLENGE-3 | — | Specified |
| SPEED-FPS | Plan §14 | QS-01, QS-14 | SN-24 | UC-01 | whole live pipeline | TEST-SPEED-1 | — | Specified |
| SPEED-ALERT | Plan §14 | QS-02 | SN-24 | UC-01 | `engine.alerts`, `ui.live_window` | TEST-SPEED-2 | — | Specified |
| SPEED-DASHBOARD | Plan §7 | QS-03 | SN-12 | UC-08 | Shiny `live` | TEST-SPEED-3 | — | Specified |
| SPEED-REPORT | Plan §14 | QS-04 | SN-22 | UC-13 | Quarto `paper` | TEST-SPEED-4 | — | Specified |

## 3. Hypotheses → requirements (backward)

| Hypothesis | Requirements it depends on |
|---|---|
| H1 Personal thresholds reduce false drowsiness alerts without significant loss of recall | DROWSINESS, ACCURACY, STAT-MODELS, EXPERIMENT, SIMULATOR, CALIBRATION |
| H2 PERCLOS correlates with KSS within participants | DROWSINESS, FATIGUE-STUDY |
| H3 More detected drowsy time goes with larger PVT slowdown | DROWSINESS, CLASSIFY, FATIGUE-STUDY |
| H4 (exploratory) Accuracy drops in dim light and with glasses | PHONE, EATING, DRINKING, ACCURACY, CONDITIONS, EXPERIMENT |

## 4. Coverage summary

| Group | IDs | With a use case | With a design element | With test cases |
|---|---|---|---|---|
| From the brief | 15 | 15 | 15 | 15 |
| Our extra features | 8 | 8 | 8 | 8 |
| Speed targets (SPEED-…) | 4 | 4 | 4 | 4 |
| **Total** | **27** | **27** | **27** | **27** |
