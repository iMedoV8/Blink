# Glossary & Acronyms

| | |
|---|---|
| Document ID | BLK-DOC-39 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Statistics lead, Vision lead |
| Related | [requirements.md](requirements.md), [05-literature-review](01-initiation/05-literature-review.md) |
| Last updated | 2026-11-23 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |

---

Use these words exactly, in documents, code and the interface. Behaviour labels are written exactly as the brief writes them.

## Behaviour labels

| Term | Meaning |
|---|---|
| **Normal** | The driver's face is visible and no risky behaviour is detected. |
| **Drowsy** | Visual signs of sleepiness: prolonged eye closure, frequent or long blinks, yawning, head nodding. |
| **Distracted** | Head or gaze turned away from the road-facing position for longer than the allowed time. |
| **Using Phone** | A phone is held and used near the face or hands (not merely visible in the frame). |
| **Eating** | Food moved to the mouth, with chewing, where visible. |
| **Drinking** | A cup or bottle raised to the mouth, where visible. |
| **Unknown** | The face or eyes are not visible enough to judge. Never recorded as Normal. |

## Study and data terms

| Term | Meaning |
|---|---|
| **Session** | One continuous monitoring run for one participant (`sessions` table). Types: calibration, training, staged, fatigue, challenge, demo, synthetic. |
| **Observation** | One sampled row of measurements, about 10 per second (`observations` table). |
| **Event** (episode) | One continuous stretch of a risky behaviour, with a start and an end. Counted once, however many frames it covers (`events` table). |
| **Trial** | One prompted behaviour in the staged block, with a human ground-truth label (`trials` table). The unit of accuracy evaluation. |
| **Valid time** | Time during which the face was visible. Rates are per valid hour. |
| **Group T** | Training participants: their data fit the models. |
| **Group E** | Evaluation participants: held out completely; their data only test the models. |
| **Ground truth** | The human label of what really happened in a trial. Kept separate from predictions. |
| **Params file** | `models/params_vX.json`: every number Python uses, estimated in R (D-002). |
| **Calibration** | (1) The 30-second personal set-up that estimates a driver's own baseline. (2) Probability calibration: adjusting scores so that a confidence of 0.8 is right about 80% of the time. The context says which. |
| **UNCALIBRATED** | The state of the app when no valid params file is loaded; it shows this instead of pretending its labels are calibrated. |
| **Pre-registration** | The analysis plan written and frozen before the main study ([SAP](05-research/28-statistical-analysis-plan.md)). |

## Measures

| Term | Meaning |
|---|---|
| **EAR** | Eye Aspect Ratio: eye height divided by eye width from six landmarks; falls towards 0 when the eye closes (Soukupová & Čech 2016). |
| **MAR** | Mouth Aspect Ratio: the same idea for the mouth; rises during yawning and chewing. |
| **PERCLOS** | Percentage of eyelid closure: share of valid time in a window (here 60 s) with the eyes mostly closed. |
| **Blink** | A short close-then-open eye cycle (roughly 100–400 ms). |
| **Gaze ratio** | Iris position within the eye opening, horizontally and vertically, from MediaPipe's iris landmarks. |
| **Yaw / pitch / roll** | Head rotation left–right, up–down, and tilt, in degrees. |
| **KSS** | Karolinska Sleepiness Scale: a 1–9 self-rating of sleepiness (Åkerstedt & Gillberg 1990). |
| **PVT** | Psychomotor Vigilance Task: press a key as soon as a stimulus appears; slower reactions and lapses indicate fatigue (Dinges & Powell 1985). PVT-B is the 3-minute version. |
| **Lapse** | A PVT reaction slower than a threshold (see OQ-01). |
| **Detection latency** | Time from the true start of a behaviour to the system's alert. |

## Statistical methods

| Term | Meaning |
|---|---|
| **GMM** | Gaussian Mixture Model: here two normal distributions (eyes open, eyes closed) fitted to a driver's EAR values. |
| **Mahalanobis distance** | Distance from a point to the centre of a distribution, scaled by its covariance; its square follows a χ² distribution under normality. |
| **CUSUM** | Cumulative sum control chart: detects a sustained shift from a baseline (Page 1954). |
| **EWMA** | Exponentially weighted moving average chart: another shift detector. |
| **ARL** | Average Run Length: expected samples until a control chart signals; ARL₀ (no shift) sets the false-alarm rate. |
| **HMM** | Hidden Markov Model: hidden states (behaviours) that switch with fixed probabilities and produce observed features. |
| **Forward filter** | The HMM algorithm that gives the probability of each state now, given everything observed so far. |
| **Posterior** | Probability of a state after seeing the evidence. |
| **Platt scaling / isotonic regression** | Methods that turn raw scores into calibrated probabilities. |
| **Brier score** | Mean squared difference between predicted probabilities and outcomes (0 is perfect). |
| **Reliability diagram** | Plot of predicted probability against observed frequency; a calibrated model lies on the diagonal. |
| **Confusion matrix** | Table of true versus predicted labels. |
| **Precision / recall / F1** | Share of alerts that were right / share of true events caught / their harmonic mean. |
| **ROC / AUC** | Receiver operating characteristic curve and the area under it. |
| **DeLong test** | Test comparing two correlated AUCs (DeLong et al. 1988). |
| **McNemar test** | Test for paired binary outcomes, such as two detectors judged on the same trials. |
| **Cohen's κ** | Agreement between two annotators beyond chance. |
| **Cluster bootstrap** | Resampling whole participants (not frames) to estimate uncertainty. |
| **Mixed-effects model** | A regression with random effects, here one per participant, to account for repeated measures. |
| **GAM** | Generalized Additive Model: regression with smooth curves (`mgcv`). |
| **LOPO-CV** | Leave-one-participant-out cross-validation. |
| **Clopper–Pearson interval** | Exact confidence interval for a proportion. |
| **Beta-binomial posterior** | Bayesian update of an accuracy estimate: Beta prior + binomial trials → Beta posterior. |
| **Power analysis** | Working out how many participants a test needs to detect an effect of a given size. |
| **Holm correction** | Adjustment of p-values for multiple tests. |

## Acronyms

| Acronym | Expansion |
|---|---|
| ADR | Architecture Decision Record |
| C4 | Context, Containers, Components, Code (architecture diagrams) |
| DFD | Data Flow Diagram |
| DMP | Data Management Plan |
| DPIA | Data Protection Impact Assessment |
| ERD | Entity–Relationship Diagram |
| ICD | Interface Control Document |
| MoSCoW | Must, Should, Could, Won't (prioritisation) |
| NFR | Non-Functional Requirement |
| RACI | Responsible, Accountable, Consulted, Informed |
| RTM | Requirements Traceability Matrix |
| SAP | Statistical Analysis Plan |
| SDD | Software Design Description |
| SPMP | Software Project Management Plan |
| SRS | Software Requirements Specification |
| StRS | Stakeholder Requirements Specification |
| WAL | Write-Ahead Logging (SQLite mode) |
| WBS | Work Breakdown Structure |
