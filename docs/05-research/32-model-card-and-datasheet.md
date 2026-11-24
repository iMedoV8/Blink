# Model Card & Datasheet (drafts)

| | |
|---|---|
| Document ID | BLK-DOC-32 |
| Version | 0.1 |
| Status | Draft — structure and intended use filled; results sections empty until the study is analysed |
| Owner | Statistics lead |
| Reviewers | Whole team |
| Related | [Methods Spec](../04-design/23-statistical-methods-specification.md), [SAP](28-statistical-analysis-plan.md), [DMP](29-data-management-plan.md), [Study Protocol](27-study-protocol.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | Model card after Mitchell et al. (2019); datasheet after Gebru et al. (2021) |

---

# Part 1 — Model Card: Blink driver-state model

## 1. Model details

| Item | Content |
|---|---|
| Name and version | Blink driver-state model, `params_v1` (to be released in phase 3) |
| Developers | The Blink team `[TEAM TO FILL]`, Advanced Statistics course |
| Date | `[TO FILL at release]` |
| Type | Layered pipeline ([ADR-011](../adr/ADR-011-layered-detection-pipeline.md)): personalised evidence features → 6-class multinomial logistic emission model → HMM forward filter → per-state probability calibration → hysteresis events |
| Inputs | MediaPipe face and hand landmarks and YOLO11n object detections from a laptop webcam, summarised as the features in Methods Spec §5.1 |
| Outputs | Calibrated probabilities for Normal, Drowsy, Distracted, Using Phone, Eating, Drinking every 100 ms; events with start, end and peak probability; `Unknown` when the face is not visible |
| Training | Estimated in R (`blinkstats::train_models`) on Group T data only; hyperparameters by leave-one-participant-out cross-validation |
| Licence | Educational use. Depends on MediaPipe (Apache 2.0) and Ultralytics YOLO (AGPL-3.0, ADR-013) |
| Contact | `[TEAM TO FILL]` |

## 2. Intended use

- **Primary use:** demonstrating and evaluating statistically principled driver-state monitoring in a university course, in seated, stationary, controlled conditions.
- **Primary users:** the team and the course instructor.

## 3. Out-of-scope uses

- **Any use while driving**, or as a safety device. The model is not certified and must not be relied on to prevent harm (brief, SAFETY).
- Medical diagnosis of sleepiness or sleep disorders.
- Judging, ranking or monitoring people in employment or education.
- Identifying people. The model does not recognise identities and must not be adapted to.
- Use on populations, cameras or lighting very different from the study without re-evaluation.

## 4. Factors

| Factor | Why it matters | Evaluated? |
|---|---|---|
| Lighting (bright, dim) | Landmark quality falls in dim light | Yes, H4 |
| Camera angle (centre, side) | Head pose and occlusion change | Yes, H4 |
| Glasses | Glare and frame occlusion affect eye landmarks | Yes, H4 (observational) |
| Personal calibration accepted or not | Personal versus population thresholds | Yes, H1 |
| Skin tone, age, eye shape | Landmark models may perform unevenly across groups | **No.** Not collected (data minimisation) and the sample is too small; stated as a limitation |
| Real versus acted behaviour | Acted drowsiness differs from real fatigue | Partly: fatigue block (H2, H3) |

## 5. Metrics

Defined in Methods Spec §11 and SAP §7–§8:
- trial-level confusion matrix, accuracy, per-class precision, recall and F1, and macro averages, with participant-clustered bootstrap intervals
- false Drowsy events per valid hour
- detection latency
- Unknown rate
- multiclass Brier score, reliability diagram and ECE
- association with KSS and PVT

## 6. Evaluation data

Group E participants: held out, never used in training (RULES §3). Staged block of 24 trials per participant under 4 conditions, plus a 25-minute fatigue block ([Study Protocol](27-study-protocol.md)).

## 7. Training data

Group T participants ([Datasheet](#part-2--datasheet-blink-study-dataset) below).

## 8. Quantitative analyses

`[TO BE FILLED after the study]`: results per metric overall and per factor (lighting, angle, glasses), with intervals and denominators; the random-forest benchmark comparison (ADR-015).

## 9. Ethical considerations

- Biometric-derived data of volunteers: consent, pseudonyms, no frames stored by default, deletion schedule ([Ethics Pack](30-ethics-pack.md), [DMP](29-data-management-plan.md)).
- A system that labels people "drowsy" or "distracted" could be misused for surveillance; that is why section 3 excludes such uses.
- False alarms erode trust and true misses give false reassurance; both rates are reported.

## 10. Caveats and recommendations

- A small sample (about 10–12 evaluation participants) gives wide intervals. The results describe these participants and conditions, not drivers in general.
- Acted behaviours are cleaner than real ones; staged accuracy likely overstates real-world accuracy.
- Eating and drinking are hard to separate when hands or objects are hidden (CONDITIONS).
- Re-evaluate before any use outside the study conditions.

---

# Part 2 — Datasheet: Blink study dataset

## 1. Motivation

| Question | Answer |
|---|---|
| Why was the dataset created? | To train and evaluate the Blink model, and to test the study hypotheses H1–H4 |
| Who created it? | The Blink team `[TEAM TO FILL]` |
| Funding | None |

## 2. Composition

| Question | Answer |
|---|---|
| What does an instance represent? | Several levels: a session; an observation (10 Hz measurement row); an event; a trial with its ground-truth label; a KSS rating; a PVT response ([data dictionary](../04-design/20-database-design.md#4-physical-design-data-dictionary)) |
| How many instances? | `[TO FILL]`: participants per group, sessions, trials, observations |
| Is it a sample? | A convenience sample of volunteers; not representative of all drivers |
| Labels | Trial labels from two annotators plus adjudication ([Annotation Guidelines](31-annotation-guidelines.md)); KSS self-ratings; PVT reaction times |
| Missing data | NULL where a measurement was not observable; `Unknown` states; reported per table |
| Confidential or sensitive data? | Biometric-derived measurements linked to pseudonyms. No names, demographics or images (unless consented clips, which are not part of the dataset) |
| Can individuals be identified? | Not from the dataset alone. The key list is kept separately and destroyed at grading |

## 3. Collection process

| Question | Answer |
|---|---|
| How was it collected? | Blink Live on one laptop, following the [Study Protocol](27-study-protocol.md) |
| Who collected it? | Team members as operators and annotators |
| Over what time frame? | `[TO FILL]` |
| Ethical review | `[TEAM TO FILL: university route and reference]` (OQ-09) |
| Consent | Written, with optional video consent ([Ethics Pack](30-ethics-pack.md)) |

## 4. Preprocessing and labelling

- Measurements computed in real time (Methods Spec §2–§4); raw frames discarded.
- The anonymised export drops free-text notes and uses relative times (DMP §5).
- Labels adjudicated and frozen before evaluation.

## 5. Uses

| Question | Answer |
|---|---|
| Used for | Training (Group T), evaluation (Group E), the course paper |
| Should not be used for | Identification, surveillance, any purpose outside the course without new consent |

## 6. Distribution

Not publicly distributed. The anonymised export may be shared with the instructor (DMP §8).

## 7. Maintenance

Maintained by the statistics lead until grading; the database is then deleted and only the anonymised export is kept with the repository.
