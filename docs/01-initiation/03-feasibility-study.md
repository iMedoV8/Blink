# Feasibility Study

| | |
|---|---|
| Document ID | BLK-DOC-03 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Vision lead |
| Reviewers | Statistics lead, App lead |
| Related | [Project Charter](01-project-charter.md), [Risk Management Plan](../02-planning/08-risk-management-plan.md), [Literature Review](05-literature-review.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft; spikes not yet run |

---

## 1. Purpose

To decide, before any code, whether Blink can be built and evaluated as planned, and which assumptions must be checked first by short experiments ("spikes"). Nothing here has been measured on our hardware yet; every number marked *to verify* comes from published documentation and must be confirmed by a spike.

## 2. Summary verdict

| Dimension | Verdict | Main condition |
|---|---|---|
| Technical | **Feasible** | Python 3.11 environment; frame rate confirmed on the laptop (Spike S1) |
| Statistical | **Feasible with care** | N from the power analysis; analysis at participant level |
| Operational | **Feasible** | Volunteers available; sessions of about 45 minutes |
| Schedule | **Feasible** | No fixed deadline; batches ordered by dependency |
| Economic | **Feasible** | All tools free; zero cost |
| Legal / ethical | **Conditional** | University ethics route confirmed before recruiting (OQ-09) |

## 3. Technical feasibility

### 3.1 Components

| Need | Candidate | Evidence | Risk | Spike |
|---|---|---|---|---|
| Camera capture | OpenCV `VideoCapture` | Standard, cross-platform | Low | S1 |
| Face landmarks, eyes, iris | MediaPipe Face Landmarker: 478 landmarks including iris, built for real-time on-device use (Kartynnik et al. 2019) | Google documentation | Medium: needs Python 3.11/3.12 (not 3.14 on this Mac) | S1 |
| Hands | MediaPipe Hand Landmarker: 21 landmarks per hand (Zhang et al. 2020) | Google documentation | Medium: adds CPU load | S2 |
| Objects (phone, cup, bottle, food) | Ultralytics YOLO11n on COCO classes; the documentation lists about 56 ms per 640-px image on CPU with ONNX (*to verify*) | Ultralytics documentation | Medium: CPU load; COCO food classes are limited | S2 |
| Head pose | OpenCV `solvePnP` with a generic 3D face model | Standard technique | Low | S1 |
| Storage | SQLite in WAL mode (R reads while Python writes) | Standard | Low | S3 |
| Statistics | R packages on CRAN: mclust, qcc, nnet, ranger, depmixS4, yardstick, pROC, lme4, ordinal, mgcv, survival, rmcorr, irr | All mature | Low | — |
| Live dashboard | Shiny `reactivePoll` on SQLite, 1 s | Standard | Low | S3 |
| Reports | Quarto | Standard | Low | — |

### 3.2 Compute budget (to verify by Spike S1/S2)

The live loop must reach ≥ 15 FPS (SPEED-FPS). Proposed budget per frame at 15 FPS (≈ 66 ms):

| Step | Rate | Proposed budget |
|---|---|---|
| Capture + resize | every frame | ≤ 5 ms |
| Face landmarks | every frame | ≤ 25 ms |
| Hand landmarks | every frame or every 2nd | ≤ 15 ms |
| YOLO11n | 5 Hz (every 3rd frame), ideally on a worker thread | ≈ 56 ms per call, off the main loop |
| Features + engine + HMM filter | every frame | ≤ 3 ms |
| Database write | 10 Hz, batched | ≤ 2 ms |
| UI update | every frame | ≤ 10 ms |

**Fallbacks** if S1/S2 miss the target: lower the capture resolution, run hands at 7.5 Hz, run YOLO at 2–3 Hz, or use a smaller input size for YOLO.

### 3.3 Spikes to run first (before the related code tasks)

| ID | Question | Pass condition | Feeds |
|---|---|---|---|
| S1 | Does face landmarks + EAR + head pose reach ≥ 15 FPS on the study laptop? | Median FPS ≥ 15 over 2 minutes | SPEED-FPS, OQ-12 |
| S2 | Can YOLO11n and hand landmarks run alongside without dropping below 15 FPS? | Median FPS ≥ 15 with YOLO at 5 Hz on a worker thread | SPEED-FPS |
| S3 | Can R read the SQLite database while Python writes at 10 Hz without locks or errors? | 10 minutes, no lock errors, Shiny refresh ≤ 1 s | SPEED-DASHBOARD |
| S4 | Does MediaPipe EAR separate open from closed eyes clearly enough for a 2-component GMM? | Visible bimodality on 3 team members' calibration data | CALIBRATION, OQ-02 |
| S5 | Does COCO's food and drink coverage suffice, or do we need fine-tuning? | Cup/bottle/phone detected in ≥ 80% of staged frames by the team | PHONE, EATING, DRINKING |

Spikes are throwaway code. Their results are recorded in this document and in `decisions.md`.

## 4. Statistical feasibility

| Question | Assessment |
|---|---|
| Is the unit of analysis right? | Yes: trials, events and participants, never frames (RULES §3). Uncertainty by participant-clustered bootstrap and mixed models. |
| Is the sample big enough? | Unknown until the simulation-based power analysis (SIMULATOR). With about 10–12 Group E participants × 6 behaviours × 3 repetitions × 2 conditions, there are about 360–430 trials, but only 10–12 independent clusters. Participant-level conclusions will have wide intervals; the paper must say so. |
| Can mixed models be fitted with ~10 clusters? | Random intercepts are feasible; random slopes may not converge. The SAP pre-specifies a simpler fallback model. |
| Is real fatigue inducible in 25 minutes? | Partly. Monotonous tasks raise sleepiness ratings in some people, especially after lunch or in the evening; effects vary. H2/H3 are tested within participants, which helps. Scheduling sessions after lunch is advised. |
| Is ground truth reliable? | Prompted trial windows plus annotators; Cohen's κ is reported (EXPERIMENT). |
| Is calibration measurable? | Reliability diagrams need enough predictions per bin; with ~400 trials, 5 bins are realistic, not 10. |

## 5. Operational feasibility

- **Session length:** about 45 minutes per Group E participant (consent, PVT, calibration, staged block, 25-minute fatigue block, PVT, debrief).
- **Staff per session:** one operator and one live observer (annotator A).
- **Place:** a quiet room with controllable lighting (bright and dim conditions).
- **Equipment:** the laptop, a phone, a cup, a water bottle, a snack (prop list in the study protocol).

## 6. Schedule feasibility

No fixed deadline (D-004). The critical path is: documentation → sensing MVP → Group T data → model training → pre-registration → Group E study → analysis. Ethics approval can block the study, so it is requested in parallel with the sensing MVP. Proposed durations are in the [SPMP](../02-planning/06-project-management-plan.md).

## 7. Economic feasibility

| Item | Cost |
|---|---|
| Software (Python, R, packages, Quarto, GitHub private repo) | Free |
| Hardware | Existing laptop and webcam |
| Props (snack, drinks) | Negligible, `[TEAM TO FILL]` |
| Participant compensation | None planned, `[TEAM TO FILL]` if the university requires it |

## 8. Legal and ethical feasibility

- Webcam images of faces are biometric, special-category personal data in most data-protection laws, so a Data Protection Impact Assessment is drafted ([Ethics Pack](../05-research/30-ethics-pack.md)).
- Mitigations: consent, pseudonymous codes, no raw video by default, local storage only, deletion at project end.
- **Condition:** the university's ethics route for student studies is confirmed before any recruitment (OQ-09).
- Licences: MediaPipe (Apache 2.0) and OpenCV (Apache 2.0) are permissive. Ultralytics YOLO is AGPL-3.0, which is fine for a private educational project but must be noted if the code is ever published or distributed (record in an ADR).

## 9. Recommendation

Proceed. Run spikes S1–S5 at the start of the sensing MVP, before the tasks that depend on them, and ask about the ethics route now.
