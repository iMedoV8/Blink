# Blink — Full Project Plan (Advanced Statistics)
*"Every alert is a statistical decision."*

## Context
- **Brief (university PDF):** a webcam-on-laptop driver monitor that detects Normal / Drowsy / Distracted / Using Phone / Eating / Drinking, shows warnings and plays sounds, logs events (timestamp, label, EAR, head pose, confidence, alert), then analyses them statistically (frequencies, durations, time patterns, confidence distributions, session comparison, confusion matrix / precision / recall).
- **Course rule:** R must do the statistical and mathematical work.
- **Team decisions:** 3–4 people, no hard deadline, Python does real-time detection, R does analysis. The study covers both staged behaviors and real fatigue.
- **Existing work:** the ChatGPT blueprint (working title "SENTINEL AI", `docs/reference/sentinel-blueprint-v1.docx`) has good engineering and four strong ideas: calibration, Black Box, stress-test lab and Challenge Mode. Its weakness is that detection still runs on hand-picked "magic" thresholds, R only draws charts afterwards, and drowsiness is only ever *acted out*.
- **Upgrade thesis:** every other team will build "webcam + EAR threshold + ggplot". We build a system where **each decision comes from a statistical model estimated in R**, every confidence score is a *calibrated probability*, and the detector is **validated against real fatigue** in a pre-registered experiment. That is an Advanced Statistics project, not just a computer-vision demo.

### The boundary rule (how Python and R share the work)
> **Python measures, R decides how to decide.**
> Python extracts raw features (landmarks → EAR, MAR, head angles, hand/object distances) and applies parameters at runtime.
> **R estimates every data-driven number:** thresholds, mixture models, control-chart limits, classifier coefficients, HMM transition matrices and probability calibration. All of these are exported as `models/params_vX.json`. Python never "invents" a threshold.

This gives us real-time speed and full compliance with the R rule. It is also a strong viva answer: "Our Python app contains no hand-tuned constants. Everything came from R."

---

## 1. Concept: the 8 pillars

| # | Pillar | Origin | Why it wins |
|---|---|---|---|
| P1 | **Statistically-trained detectors** (GMM, Mahalanobis, CUSUM, multinomial/RF, HMM) | **New** | Replaces magic thresholds with models, which is the core of the course |
| P2 | **Calibrated confidence** (Platt/isotonic, reliability diagrams, Brier) | **New** | Makes the required "Confidence" column *mean* something |
| P3 | **Real-fatigue validation study** (KSS + PVT + monotonous drive) | **New** | Nobody else validates drowsiness against real sleepiness |
| P4 | **Pre-registered staged accuracy experiment** (Latin square, mixed models, kappa) | Upgraded (ChatGPT idea 4) | Rigorous evaluation with real uncertainty |
| P5 | **R Monte-Carlo driver simulator + power analysis** | **New** | Justifies sample size; tests the pipeline against known truth |
| P6 | **Personal calibration** via a 2-component Gaussian mixture | Upgraded (ChatGPT idea 1) | A principled personal threshold, not median×0.75 |
| P7 | **Explainable Black Box + per-trip Quarto report** | Upgraded (ChatGPT idea 2) | Every alert shows its evidence |
| P8 | **Professor Challenge Mode with a live Bayesian posterior** | Upgraded (ChatGPT idea 7) | Unforgettable demo moment |

All seven ChatGPT ideas still have a home. Adaptive alerts go into P1/P7, Markov transitions become the HMM in P1 (used for *inference*, not just description), and Predictive Risk Radar is in §9 stretch.

---

## 2. System architecture

```
 Webcam ──► PYTHON "Blink Live" (real-time, ~15–30 FPS)
            ├─ OpenCV capture + monotonic timestamps
            ├─ MediaPipe Face Landmarker (478 pts incl. iris) → EAR, MAR, iris-gaze ratio, head pose (solvePnP)
            ├─ MediaPipe Hand Landmarker → hand-to-mouth / hand-to-ear distances
            ├─ YOLO11n (COCO: cell phone, cup, bottle, wine glass, sandwich, banana, donut, pizza…) at ~5 Hz
            ├─ Runtime engine: applies R-exported params (GMM thresholds, CUSUM limits,
            │   classifier coefficients, HMM matrix, calibration map) → posterior per class
            ├─ Alert policy (INFO/WARNING/CRITICAL, hysteresis, cooldown) + sound
            ├─ Calibration wizard, PVT reaction-time test, KSS prompt, Challenge Mode UI
            └─ SQLite writer (observations @10 Hz, events, alerts, trials, KSS, PVT)
                         │                                 ▲
                         ▼                                 │ models/params_vX.json
            ┌──────────── R "Blink Lab" ────────────────┴──────────┐
            │ blinkstats (R package): ingest (DBI/RSQLite) → features│
            │ → model training → calibration → export params            │
            │ → required analytics → study analysis → simulator         │
            │ Shiny live dashboard (reactivePoll on SQLite, 1 s)       │
            │ Quarto: research paper, per-trip report, project website │
            └──────────────────────────────────────────────────────────┘
```

**Stack.** Python 3.11, opencv-python, mediapipe, ultralytics, numpy, PySide6 (desktop UI), sqlite3, simpleaudio. R 4.4+: tidyverse, DBI/RSQLite, mclust, qcc, nnet, ranger, depmixS4, yardstick, rsample, pROC, boot, lme4, ordinal, mgcv, survival, rmcorr, irr, fitdistrplus, DALEX, simr, shiny, bslib, plotly, quarto, renv, testthat.

**Why the live dashboard is Shiny:** the "real-time dashboard" in the brief is then *R*, polling SQLite every second. It shows R statistics updating live next to the Python video window.

---

## 3. Detection pipeline (Python features → R-estimated decision rules)

| Behavior | Python features (per frame) | R-estimated decision model |
|---|---|---|
| **Drowsy** | EAR (both eyes), blink events, blink duration, PERCLOS (60 s window), **MAR → yawns**, head-pitch "nodding" oscillation | (a) **Personal GMM**: `mclust` fits a 2-component mixture to calibration EAR (open vs closed). The threshold is where posterior(closed)=0.5. (b) **CUSUM/EWMA control chart** (`qcc`) on EAR deviation from the personal baseline, with limits chosen for a target **Average Run Length** (false-alarm rate controlled by design). (c) PERCLOS + yawn rate + blink duration → logistic model |
| **Distracted** | Head yaw/pitch/roll, **iris gaze ratio** (better than head pose alone) | **Mahalanobis distance** of (yaw, pitch, gaze) from the personal forward-looking distribution. Alert when D² > χ²₍₃₎ quantile for longer than a duration fitted by ROC |
| **Using Phone** | YOLO phone box + score, phone↔hand IoU, hand↔ear distance, hand↔face distance, head pitch down | Multinomial logistic regression (`nnet::multinom`) vs random forest (`ranger`), trained in R on our labeled clips and compared with grouped CV |
| **Eating** | Food-class boxes, hand↔mouth distance over time, MAR chewing periodicity (FFT power 1–2 Hz, computed in R for training) | Same classifier (shared multi-class model) |
| **Drinking** | Cup/bottle box, object↔mouth distance, head-pitch-up | Same classifier |
| **Normal** | Everything else, with valid visibility | Default state; never assigned when the face is missing (we log `Unknown`) |

**Temporal fusion: HMM forward filter.** R estimates a 6×6 behavior **transition matrix** from labeled sequences (`depmixS4`, or counts with Dirichlet smoothing). Python runs the forward algorithm on the per-frame class likelihoods. The result is a smoothed **posterior probability per state**, which becomes the logged Confidence. This stops one-frame flicker without ad-hoc debounce.

**Calibration of confidence.** R fits isotonic or Platt calibration on held-out data, so "Confidence 0.88" ≈ 88% observed correctness. We prove it with a reliability diagram and Brier score.

**Multi-label & quality.** All active flags are stored, and the displayed primary state follows a documented priority (Drowsy > Phone > Distracted > Drinking > Eating > Normal). `Unknown` is logged when the face or eyes aren't visible, never silently "Normal".

**Personal calibration wizard (30 s):** look forward → blink normally → close eyes 3 s → look at the left mirror, right mirror, and down at the "phone" position. R fits the GMM and forward-pose covariance, scores quality (enough valid samples, clear mixture separation), and writes the `calibration` row and params.

---

## 4. Data model (SQLite → R)

| Table | Key fields |
|---|---|
| `participants` | code (P01…), glasses, consent flag (no names) |
| `sessions` | session_id, participant, type (calibration / training / staged / fatigue / challenge), lighting, camera_angle, start/end UTC, params_version |
| `observations` (10 Hz) | session_id, t_ms, ear_l, ear_r, mar, yaw, pitch, roll, gaze_x, gaze_y, hand_mouth_d, hand_ear_d, obj_class, obj_score, posterior_* (6), primary_state, visibility, alert_level |
| `events` | event_id, session_id, behavior, start, end, duration_ms, peak_posterior, reason_codes, trigger_values_json, params_version |
| `alerts` | alert_id, event_id, severity, on, off, acknowledged, sound |
| `trials` | trial_id, session_id, instructed_behavior, true_label (annotator A/B), start, end, condition |
| `kss` | session_id, t_min, score 1–9 |
| `pvt` | session_id, phase (pre/post), trial, reaction_ms, lapse (>500 ms) |
| `calibrations` | participant, gmm_mu/sigma/pi, threshold, pose_mean, pose_cov, quality |

The university's 7-column CSV is produced as a **view/export** of `events`, so the required format is satisfied exactly. Missing values are NULL, never 0. Raw video is never stored by default.

---

## 5. R statistical program (the heart of the project)

### 5A. Required analyses from the brief, done properly
| Brief item | Our method |
|---|---|
| Frequency & % per behavior | Event counts **and** % of valid time; χ² goodness-of-fit vs uniform/expected; Wilson CIs for proportions |
| Number & duration of drowsy/distraction events per session | Event-level segmentation; duration distribution fitted with `fitdistrplus` (log-normal vs gamma vs Weibull, AIC); median + bootstrap CI |
| Phone / eating / drinking frequency | Counts per valid hour with Poisson CIs |
| Time-based patterns | Heatmap of minute-in-session × behavior; **GAM** (`mgcv`) of risky-event probability over elapsed time |
| Confidence distribution per behavior | Ridgeline/violin; Kruskal–Wallis + Dunn post-hoc; **reliability diagram + Brier** |
| Session comparison | **Negative-binomial GLM**: events ~ session_type + condition + offset(log(valid_hours)); rate ratios with CIs |
| Accuracy / precision / recall / confusion matrix | `yardstick` per class + macro; **participant-clustered bootstrap CIs**; trial-level, not frame-level |

### 5B. Advanced analyses (the upgrade)
1. **Fixed vs personalized threshold:** McNemar test on paired trial correctness; ROC/AUC per method with a **DeLong test** (`pROC`); difference in false alerts/hour with a cluster bootstrap CI.
2. **Condition effects:** mixed-effects logistic regression `glmer(correct ~ lighting + angle + glasses + behavior + (1|participant))`, with Holm correction for multiple comparisons.
3. **Model comparison for phone/eat/drink:** multinomial logit vs random forest vs LDA, using **leave-one-participant-out CV**; DALEX variable importance and partial dependence.
4. **Inter-rater reliability:** Cohen's κ between two annotators (`irr`) to show the ground truth is trustworthy.
5. **Fatigue validation (P3):**
   - Repeated-measures correlation PERCLOS ↔ KSS (`rmcorr`)
   - Cumulative-link mixed model `clmm(KSS ~ PERCLOS + blink_dur + yawn_rate + (1|participant))`
   - Linear mixed model `PERCLOS ~ minute + (minute|participant)`: does fatigue rise over the drive?
   - Paired pre/post PVT: median RT and lapses (Wilcoxon signed-rank; effect size r). Does camera-detected drowsiness predict the RT slowdown?
   - **Survival analysis:** time to first drowsy event (Kaplan–Meier; Cox model with glasses/lighting)
6. **Blink statistics:** blink inter-arrival times. Test a Poisson process (exponential fit, dispersion test). Blink rate vs KSS.
7. **Sequential-detection theory:** CUSUM ARL calibrated by simulation, and detection delay vs false-alarm trade-off curve.

### 5C. Monte-Carlo driver simulator (P5)
`simulate_session()` in R is an HMM generative model that produces realistic 10 Hz feature streams (EAR, yaw, etc.) with *known* true states. Uses:
- **Pipeline testing:** every analytics function is tested on data with known answers (testthat).
- **Power analysis:** simulate the planned study (via `simr` or a custom loop) to choose the number of participants needed to detect, say, a 30% reduction in false alerts with 80% power. This goes into the pre-registration.
- **Parameter recovery:** fitting the HMM to simulated data should recover the true matrix, which validates the estimation code.
- Demo data for the Shiny app before real data exists.

---

## 6. Study design (pre-registered)

**Write a pre-registration document *before* the main study** (hypotheses, metrics, analysis plan, sample-size justification from the simulator). Professors love this.

**Hypotheses**
- H1: Personalized GMM thresholds reduce false drowsiness alerts per hour vs a fixed EAR=0.21, with no significant loss of recall.
- H2: Detected PERCLOS correlates positively with self-rated sleepiness (KSS) within participants.
- H3: Participants with more detected drowsy time show larger PVT slowdowns (pre→post).
- H4 (exploratory): Detection accuracy drops in low light and with glasses.

**Participants:** Group T (training, ~6 people) is used only to fit models. Group E (evaluation, ~10–12 people, N set by power analysis) is held out entirely, so there is no leakage.

**Protocol per Group E participant (~45 min, seated, stationary):**
1. Consent → code assigned → PVT pre (3 min, built into the app)
2. Calibration wizard (30 s)
3. **Staged block:** 6 behaviors × 3 reps, **Latin-square order**, under 2 lighting conditions (bright / dim) × camera angle (center / side), split counterbalanced across participants. App prompts "Now: drink from the bottle" and logs trial start/end.
4. **Fatigue block:** 25 min of a monotonous highway dashcam video (low-stimulation "drive"), ideally scheduled after lunch or in the evening. KSS prompt every 5 min (on-screen 1–9 tap).
5. PVT post (3 min).

**Ground truth:** trial boundaries come from the app prompts. Two annotators review a numeric replay (or a consented clip) and label each trial. Cohen's κ is reported.

**Ethics:** information sheet + consent form, pseudonyms, no raw video by default, right to withdraw, stationary only. Disclaimer: educational prototype, not a safety device.

---

## 7. Interfaces

**Blink Live (Python, PySide6):** video with landmark/box overlay; big state card (green/amber/red) with posterior bars for all 6 classes; live EAR/gaze sparklines; alert banner with escalation + sound + acknowledge; tabs for Calibration, PVT, Study Runner (prompts trials, KSS), Challenge Mode; event list → click → Black Box.

**Blink Lab (R Shiny, bslib dark theme):**
1. *Live*: current state, rolling posteriors, event feed, alerts (reactivePoll)
2. *Sessions*: every required brief analysis with filters
3. *Incident Black Box*: pick an event to see the ±10 s telemetry replay (plotly with a moving cursor), trigger values vs personal thresholds, reason text
4. *Model Lab*: ROC curves, confusion matrices with CIs, reliability diagram, fixed vs personal comparison, DALEX importance
5. *Fatigue Study*: PERCLOS vs KSS, PVT pre/post, KM curves, GAM curve
6. *Simulator*: sliders for HMM parameters → simulate → see the power curve
7. *Challenge*: live scoreboard + Bayesian posterior

**Quarto outputs:** (a) research paper (IMRaD, figures, methods, limitations); (b) **parameterized per-trip report**, "Driver Trip Report" PDF per session; (c) project website bundling everything.

---

## 8. Professor Challenge Mode (demo centerpiece)
The professor picks any behavior and performs it. The system predicts it, then the operator enters the true label. R updates:
- the confusion matrix and exact **Clopper–Pearson CI** (honest with tiny n)
- a live **Beta-binomial posterior** for accuracy: a Beta(1,1) prior, with the curve sharpening on screen after each trial. Its prior can come from the main study, which shows "our study predicted X, your challenges agree or disagree."

## 9. Stretch ideas (parking lot, ranked)
1. **Predictive Risk Radar:** penalized logistic (`glmnet`) predicting a drowsy event in the next 15 s from preceding windows, with blocked/grouped CV and comparison to a no-skill baseline.
2. **Bayesian online changepoint detection** as an alternative to CUSUM, with a head-to-head comparison.
3. Behavioral fingerprint: per-session state-mix profiles + transition heatmaps, clustering only if n supports it.
4. Driving-game or simulator task instead of video (original simple game) for higher engagement.
5. Public-dataset pretraining (State Farm, RLDD) for the classifier, with a domain-shift analysis vs our webcam.
6. Microsleep detection from head-nod frequency (spectral analysis of pitch).

---

## 10. Repository structure
```
AdvStatisticsProject/
  README.md                    setup, run, demo, disclaimer
  docs/                        prereg.md, protocol.md, consent.md, data_dictionary.md, decisions.md
  python_app/
    main.py
    capture.py
    vision/face.py  hands.py  objects.py  features.py   (EAR, MAR, gaze, pose, distances)
    engine/params.py  hmm_filter.py  detectors.py  alerts.py  state.py
    study/calibration.py  pvt.py  kss.py  runner.py  challenge.py
    storage/db.py  schema.sql  export_csv.py
    ui/                        PySide6 windows
    tests/                     pytest (EAR on fixture landmarks, HMM filter, event segmentation)
  r/
    blinkstats/             R package: R/ingest.R features.R calibrate.R train.R
                               export_params.R analytics.R evaluate.R fatigue.R simulate.R
                               tests/testthat/
    shiny/app.R + modules/
    quarto/paper.qmd  trip_report.qmd  _quarto.yml (website)
    renv.lock
  models/params_vX.json        R → Python handoff (versioned)
  data/                        blink.sqlite (gitignored), synthetic/, fixtures/
```

---

## 11. Phased roadmap (no deadline, so ordered by dependency)

| Phase | Goal | Exit evidence |
|---|---|---|
| **0. Setup** | Repo, Python venv + renv, schema, roles, consent docs drafted | Camera opens, empty DB created, R reads it |
| **1. Sensing MVP** | Face/hand/YOLO features, heuristic placeholders for all 6 classes, events, simple alert, SQLite logging, CSV export in brief format | All 6 behaviors attempted live; brief CSV produced |
| **2. R foundation** | `blinkstats` ingest + **all required analytics** + simulator + testthat; Shiny v1 on synthetic data | Every brief analysis renders on simulated + real logs |
| **3. Training data** | Group T sessions with labeled trials; R fits GMM, Mahalanobis, CUSUM, classifier, HMM, calibration → `params_v1.json` | LOPO-CV report; params file loaded by Python |
| **4. Statistical engine** | Python runtime applies params; HMM filter; calibration wizard; alert policy; Black Box; PVT/KSS/Study Runner | Posterior bars live; no hard-coded thresholds remain (grep check) |
| **5. Pre-registration + power** | Simulation-based N; freeze params_v1; write prereg | Signed prereg doc before Group E |
| **6. Main study** | Group E staged + fatigue sessions; double annotation | Complete DB, κ computed |
| **7. Analysis & outputs** | All 5B analyses; Shiny lab complete; Quarto paper + trip reports + website | Paper draft with every figure reproducible from one `quarto render` |
| **8. Challenge & demo** | Challenge Mode + Bayesian posterior; demo rehearsals; fallback replay mode | Two full dry runs; backup recorded numeric replay |

## 12. Team roles (4 people)
- **Vision lead:** MediaPipe face/hands, YOLO, feature extraction, FPS.
- **App lead:** PySide6 UI, runtime engine, HMM filter, alerts, SQLite, study tools (PVT/KSS/Challenge).
- **Statistics lead:** `blinkstats` package, model training, calibration, advanced analyses, simulator, power analysis.
- **Research & reporting lead:** protocol, prereg, consent, recruitment, annotation, Shiny lab, Quarto paper/website, demo script.
(With 3 people, merge App and Vision. The stats lead owns params export, the app lead owns params import, and the JSON schema is the contract between them.)

## 13. Demo script (10 min)
1. **Hook (0:45):** "Every decision you're about to see was estimated in R."
2. **Calibration (1:00):** a volunteer runs the wizard; the Shiny Live tab shows their GMM fit appearing.
3. **Live six behaviors (2:00):** posterior bars move; one escalating alert, not constant beeping.
4. **Black Box (1:00):** click the alert to see the evidence replay and the threshold it crossed.
5. **Science (2:30):** fixed vs personal (McNemar/DeLong), reliability diagram, PERCLOS↔KSS, PVT effect, KM curve.
6. **Challenge Mode (2:00):** the professor tests it, and the Bayesian posterior updates live.
7. **Close (0:45):** one-click Quarto trip report, then limitations and next steps.

## 14. Verification
- **Python:** pytest on EAR/MAR/pose with fixture landmarks, HMM forward filter vs an R reference implementation on the same input (outputs must match within 1e-6), event segmentation (no frame-counted duplicates), plus a grep test that no numeric thresholds exist outside `params.py`.
- **R:** testthat on simulator data with known truth (counts, durations, rates exact; HMM parameter recovery within tolerance; CI coverage ≈95% over 1000 sims).
- **Integration:** an end-to-end run (Python session → SQLite → R analytics → params → Python reload). Run all 16 acceptance tests from the blueprint §27 (camera loss, occlusion → Unknown, phone-on-table ≠ phone use, etc.).
- **Performance:** ≥15 FPS on the demo laptop, with p95 alert latency logged.
- **Reproducibility:** `renv::restore()` + `pip install -r requirements.txt` + `quarto render` rebuilds every figure from the DB on a clean machine.

## 15. First implementation steps (once approved)
1. Scaffold the repo structure above, `schema.sql`, `requirements.txt`, the `blinkstats` package skeleton and `renv`.
2. Python capture + face features (EAR/MAR/pose/gaze) logging to SQLite at 10 Hz.
3. R ingest + simulator + the first required analytics, running on simulated data, so the stats team can start in parallel with the vision team on day one.
