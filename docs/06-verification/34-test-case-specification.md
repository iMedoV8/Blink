# Test Case Specification

| | |
|---|---|
| Document ID | BLK-DOC-34 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead and Statistics lead |
| Reviewers | Whole team |
| Related | [Master Test Plan](33-master-test-plan.md), [SRS](../03-requirements/13-software-requirements-specification.md), [RTM](../03-requirements/17-traceability-matrix.md), [Methods Spec](../04-design/23-statistical-methods-specification.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | Catalogue of every test case; four already implemented |

---

## 1. How to read this catalogue

- **Level:** U = unit, S = statistical validation, A = cross-language agreement, I = integration, Sys = system (manual, with camera), P = performance, Insp = inspection.
- **Auto:** ✔ automated in the local gate / CI; ◐ automated but run on the study laptop only (vision/camera); ✖ manual.
- **Status:** `Specified` → `Implemented` (test exists) → `Passing`.
- The blueprint's acceptance tests T01–T16 are mapped in §3.

## 2. Catalogue

### MONITORING — Monitoring and sessions

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-MONITORING-1 | Start and stop a session | MONITORING-1, MONITORING-2 | I | ✔ | Fake camera source; start, 2 s, stop | One `sessions` row with type, code, start/end, params_version; observations written | Specified |
| TEST-MONITORING-2 | Camera unavailable or lost | MONITORING-4 | I | ✔ | Fake camera that fails at open, then mid-session | Message shown (signal emitted); no crash; gap not counted in `valid_seconds`; retry works | Specified |
| TEST-MONITORING-3 | Monotonic timestamps | MONITORING-3 | U | ✔ | Fake clock that jumps wall time backwards | `t_ms` strictly increasing; durations unaffected | Specified |
| TEST-MONITORING-4 | Overlay toggle | MONITORING-6 | Sys | ✖ | Toggle landmarks and boxes | Overlays appear and disappear; FPS logged | Specified |

### DROWSINESS — Drowsiness

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-DROWSINESS-1 | EAR on fixture landmarks | DROWSINESS-1 | U | ✔ | Hand-placed 6-point eyes (open, half, closed); one eye missing | EAR equals hand-computed value (tol 1e-9); missing eye → None; avg over visible eyes | Specified |
| TEST-DROWSINESS-2 | Blink detection | DROWSINESS-2 | U | ✔ | Synthetic EAR stream with blinks of 50, 150, 400, 900 ms | Blinks for durations within [min, max]; 900 ms is a closure candidate, not a blink | Specified |
| TEST-DROWSINESS-3 | PERCLOS window | DROWSINESS-3 | U | ✔ | Synthetic stream, known closed fraction, with gaps | PERCLOS equals known value; NULL when < 50% valid | Specified |
| TEST-DROWSINESS-4 | Prolonged closure opens one Drowsy event | DROWSINESS-4 | I | ✔ | Recorded stream: closure longer than `closure_min_ms` | Exactly one Drowsy event; correct start, end, duration | Specified |
| TEST-DROWSINESS-5 | Normal blink is not drowsy | DROWSINESS-5 | I | ✔ | Stream with only normal blinks for 60 s | No Drowsy event | Specified |
| TEST-DROWSINESS-6 | MAR and yawn | DROWSINESS-6 | U | ✔ | Fixture mouth landmarks; MAR stream with one yawn | MAR equals hand value; one yawn micro-event | Specified |
| TEST-DROWSINESS-7 | Emission model Python = R | DROWSINESS-7 | A | ✔ | 1,000 random feature vectors; R `predict(type="probs")` reference file | Max abs difference < 1e-9 | Specified |

### DISTRACTION — Distraction

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-DISTRACTION-1 | Head pose recovery | DISTRACTION-1 | U | ◐ | Synthetic 3D model projected at known yaw/pitch/roll | Angles recovered within 2° | Specified |
| TEST-DISTRACTION-2 | Gaze ratio | DISTRACTION-2 | U | ✔ | Fixture iris and eye corners | g_x, g_y equal hand values | Specified |
| TEST-DISTRACTION-3 | Mahalanobis look-away rate | DISTRACTION-3 | S | ✔ | 100,000 in-control MVN samples | False look-away rate within the 99% binomial interval of α | Specified |
| TEST-DISTRACTION-4 | Look away and return | DISTRACTION-4 | I | ✔ | Stream: 3 s look-away, then forward | One Distracted event matching the look-away (± one step) | Specified |
| TEST-DISTRACTION-5 | Head-pose category | DISTRACTION-5 | U | ✔ | z-scores in each quadrant and on the boundaries | Forward / Down / Side / Down/Side per Methods §4.3 | Specified |

### PHONE, EATING, DRINKING — Phone, eating, drinking

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-PHONE-1 | Phone visible, not used | PHONE-1 to PHONE-3, DRINKING-3 | I + Sys | ✔ + ✖ | Stream: phone box present, no hand interaction, 30 s; then live staged Normal trial with phone on desk | No Using Phone event | Specified |
| TEST-PHONE-2 | Phone at ear / texting | PHONE-3 | I + Sys | ✔ + ✖ | Stream with hand–phone IoU and hand–ear proximity past min duration | One Using Phone event | Specified |
| TEST-EATING-1 | Eating | EATING-1, EATING-2 | I + Sys | ✔ + ✖ | Stream: food box + hand–mouth cycles + chewing MAR | One Eating event; live staged trials detected (rate recorded, not required to be 100%) | Specified |
| TEST-DRINKING-1 | Drinking; cup not raised | DRINKING-1 to DRINKING-3 | I + Sys | ✔ + ✖ | Stream: cup to mouth + pitch up; and cup on desk | Drinking event only in the first case | Specified |
| TEST-EATING-2 | Occluded hands or mouth | EATING-3 | I | ✔ | Stream with hands missing during a food trial | No forced Eating; evidence marked insufficient | Specified |

### CLASSIFY — Classification and events

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-CLASSIFY-1 | Posterior sums to 1 | CLASSIFY-1 | U | ✔ | Random emissions through the filter | Each step sums to 1 (tol 1e-12), all in [0,1] | Specified |
| TEST-CLASSIFY-2 | Missing face → Unknown | CLASSIFY-2 | I | ✔ | Stream with no face for 5 s | State Unknown; measures NULL; not valid time; never Normal | Specified |
| TEST-CLASSIFY-3 | Multi-label and priority | CLASSIFY-3 | U | ✔ | Overlapping Distracted + Using Phone events | Both flags stored; primary = Using Phone | Specified |
| TEST-CLASSIFY-4 | Event counted once | CLASSIFY-4 | U | ✔ | Synthetic posterior with flicker around thresholds | One event per true episode; exact durations; hysteresis respected | Specified |
| TEST-CLASSIFY-5 | Incomplete event at stop or crash | CLASSIFY-5 | I | ✔ | Stop during an open event; simulate crash and restart | Event closed with `incomplete = 1`; session ended on recovery | Specified |

### SCREEN-WARNING, SOUND-ALERT — Warnings and sound

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-SCREEN-WARNING-1 | Warning shown with reason | SCREEN-WARNING-1, SCREEN-WARNING-2 | I + Sys | ✔ + ✖ | Event opens | Alert signal within the step; card shows behaviour, severity, reason | Specified |
| TEST-SCREEN-WARNING-2 | Escalation, cooldown, acknowledgement | SCREEN-WARNING-3, SCREEN-WARNING-4 | U | ✔ | Long Drowsy event; second event within cooldown; acknowledge | INFO → WARNING → CRITICAL at policy times; no new alert in cooldown; ack logged, sound silenced | Specified |
| TEST-SOUND-ALERT-1 | Sound and mute | SOUND-ALERT-1, SOUND-ALERT-2 | U | ✔ | Sound on/off with a fake player | Played only for WARNING/CRITICAL when on; `sound_played` recorded | Specified |

### EVENT-LOG — Logging and export

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-EVENT-LOG-1 | Brief export has the brief's columns | EVENT-LOG-1, EVENT-LOG-3 | U | ✔ | Fresh database | `brief_export` columns as the brief (implemented as `test_event_log_brief_export_has_the_seven_brief_columns`; extend with `Timestamp_UTC` after schema v2) | **Implemented** |
| TEST-EVENT-LOG-2 | Alert ON / OFF in export | EVENT-LOG-3 | U | ✔ | One event with alert, one without | ON and OFF rows (`test_event_log_event_with_alert_exports_as_on_and_without_as_off`) | **Implemented** |
| TEST-EVENT-LOG-3 | Invalid label rejected | EVENT-LOG-7 | U | ✔ | Insert behaviour "Sleeping" | IntegrityError (`test_event_log_unknown_label_is_rejected_for_events`) | **Implemented** |
| TEST-EVENT-LOG-4 | Normal intervals and CSV export | EVENT-LOG-3, EVENT-LOG-4 | U | ✔ | Session with events and gaps | CSV includes Normal rows, local `HH:MM:SS`, `Timestamp_UTC` (needs OQ-03/04, schema v2) | Specified |
| TEST-EVENT-LOG-5 | params_version recorded | EVENT-LOG-5 | I | ✔ | Session with params v1, then UNCALIBRATED | Version on session and every event | Specified |
| TEST-EVENT-LOG-6 | Writer never blocks; batching | EVENT-LOG-2, EVENT-LOG-6 | I | ✔ | Push 10 Hz records while the database is held by a reader | Producer never blocks > 1 ms; rows committed in batches; queue-full drops only observations, logged | Specified |

### ANALYSIS, ACCURACY — Statistics (R)

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-ANALYSIS-1 | Frequencies and percentages | ANALYSIS-1 | U | ✔ | Hand-made events and valid times | Counts, % of valid time and Wilson intervals equal hand values | Specified |
| TEST-ANALYSIS-2 | Episodes counted once with durations | ANALYSIS-2 | U | ✔ | Hand-made state sequence | `episodes_from_states` gives exact counts and durations (R test "ANALYSIS: episodes are counted once…") | **Implemented** |
| TEST-ANALYSIS-3 | Rates per valid hour | ANALYSIS-3 | U | ✔ | 6 events in 30 valid minutes | 12 per valid hour; exact Poisson interval matches `poisson.test` | Specified |
| TEST-ANALYSIS-4 | Time pattern outputs | ANALYSIS-4 | U | ✔ | Simulated study with rising drowsy hazard | Heatmap table correct; GAM curve increasing | Specified |
| TEST-ANALYSIS-5 | Confidence distributions | ANALYSIS-5 | U | ✔ | Hand-made events | Summary table and plot object built; Kruskal–Wallis result matches `stats::kruskal.test` | Specified |
| TEST-ANALYSIS-6 | Session comparison recovers rate ratio | ANALYSIS-6 | S | ✔ | Simulated sessions with known rate ratio 2 | NB GLM estimate's 95% interval covers 2 in ≥ 93% of 200 simulations | Specified |
| TEST-ACCURACY-1 | Confusion matrix with Unknown | ACCURACY-1, ACCURACY-3 | U | ✔ | Hand-made trials incl. Unknown predictions | Matrix and accuracy equal hand values; Unknown column present | Specified |
| TEST-ACCURACY-2 | Precision, recall, F1, macro | ACCURACY-1 | U | ✔ | Hand-made trials | Equal hand values; NA where undefined | Specified |
| TEST-ACCURACY-3 | Cluster bootstrap coverage | ACCURACY-2 | S | ✔ (slow) | Simulated clustered trials with known accuracy | 95% intervals cover truth in 93–97% of 1,000 simulations | Specified |

### DASHBOARD — Dashboard

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-DASHBOARD-1 | Live tab shows and refreshes | DASHBOARD-1, DASHBOARD-2 | Sys (+ e2e later) | ✖ | Running session | State, history and warning shown; refresh ≤ 1 s | Specified |
| TEST-DASHBOARD-2 | Live app works without R/Shiny | DASHBOARD-3 | Sys | ✖ | Run a session with R not installed or Shiny closed | Detection, alerts and logging unchanged | Specified |

### CONDITIONS, SAFETY — Conditions, scope and safety

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-CONDITIONS-1 | Condition design executed | CONDITIONS-1 | Insp | ✖ | Study records | Every Group E participant has 4 conditions; counterbalancing per protocol | Specified |
| TEST-CONDITIONS-2 | Limits documented | CONDITIONS-2 | Insp | ✖ | Paper | Eating/drinking failure rates and examples reported | Specified |
| TEST-SAFETY-1 | No network, no external hardware | MONITORING-5, SAFETY-1 | Sys + Insp | ✖ | Network monitor during a session; code review for network calls | Zero outbound connections | Specified |
| TEST-SAFETY-2 | Disclaimer and alert comfort | SAFETY-2, SAFETY-3 | Insp | ✖ | Start-up; alert visuals | Disclaimer shown; no flashing > 3 Hz; moderate volume | Specified |
| TEST-SAFETY-3 | No frames on disk; no data in Git | MONITORING-5, QS-20, QS-21 | I + CI | ✔ | Session with `video_consent = 0`; gitleaks; `.gitignore` check | No image/video files created; gitleaks clean | Specified |

### STAT-MODELS, CONFIDENCE — Params and calibrated confidence

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-STAT-MODELS-1 | Params validation | STAT-MODELS-1, STAT-MODELS-2, QS-24 | U | ✔ | Valid file; wrong types; missing section; extra key; > 1 MB; wrong schema_version | Valid loads; every invalid one rejected without crash | Specified |
| TEST-STAT-MODELS-2 | UNCALIBRATED fallback | STAT-MODELS-3 | I | ✔ | No params file | Banner signal; session params_version = UNCALIBRATED | Specified |
| TEST-STAT-MODELS-3 | No hard-coded thresholds in Python | STAT-MODELS-4 | Insp (scripted) | ✔ | Static scan of `python_app/` (AST) for numeric literals in engine/vision outside an allow-list (0, 1, indices) | No unexplained literals | Specified |
| TEST-CONFIDENCE-1 | Calibration map Python = R | CONFIDENCE-1, CONFIDENCE-2 | A | ✔ | Platt and isotonic maps on a grid of 1,001 points | Max abs difference < 1e-9 | Specified |
| TEST-CONFIDENCE-2 | Brier and reliability on known-calibrated data | CONFIDENCE-3 | S | ✔ | Simulated perfectly calibrated scores | ECE ≈ 0 (within simulation error); Brier equals analytic value | Specified |

### FATIGUE-STUDY, EXPERIMENT — Study tools and annotation

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-FATIGUE-STUDY-1 | Fatigue block and KSS | FATIGUE-STUDY-1, FATIGUE-STUDY-2 | I + Sys | ✔ + ✖ | Short test block (1 min, prompts every 20 s) | Prompts at the right times; KSS rows with times; 1–9 enforced | Specified |
| TEST-FATIGUE-STUDY-2 | PVT-B timing | FATIGUE-STUDY-3 | I + Sys | ◐ | Scripted key presses with known delays | Reaction times within ±5 ms on the study laptop; false starts flagged | Specified |
| TEST-FATIGUE-STUDY-3 | PVT summaries in R | FATIGUE-STUDY-4 | U | ✔ | Hand-made reaction times | Median RT and lapses (threshold parameter) equal hand values | Specified |
| TEST-EXPERIMENT-1 | Order assignment | EXPERIMENT-1 | U | ✔ | Participants 1–12 | Williams and condition rows as protocol §6.1; each column balanced | Specified |
| TEST-EXPERIMENT-2 | Trial logging and blind annotation | EXPERIMENT-1, EXPERIMENT-2, QS-23 | I | ✔ | Run a short staged block; open annotation form as B | Trials with start/end/order; form data contain no instructed label or prediction | Specified |
| TEST-EXPERIMENT-3 | Cohen's κ | EXPERIMENT-3 | U | ✔ | Hand-made label pairs | κ equals hand value and `irr::kappa2` | Specified |
| TEST-EXPERIMENT-4 | Group split enforced | STAT-MODELS-5, EXPERIMENT-4 | U | ✔ | Training data containing a Group E code | `train_models()` stops with an error | Specified |

### SIMULATOR, CALIBRATION — Simulator, power, calibration

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-SIMULATOR-1 | Simulator schema and reproducibility | SIMULATOR-1 | U | ✔ | `simulate_session(seed)` twice | Identical output; schema columns; NA for Unknown (R test "SIMULATOR: simulated session…") | **Implemented** |
| TEST-SIMULATOR-2 | Simulator known truth | SIMULATOR-1 | U | ✔ | Long simulated session | Drowsy EAR lower than Normal (R test "SIMULATOR: drowsy frames…") | **Implemented** |
| TEST-SIMULATOR-3 | Recovery: CUSUM ARL and HMM matrix | SIMULATOR-2 | S | ✔ (slow) | Simulated AR(1) in-control data; simulated HMM sequences | ARL within ±10% of target; transition matrix within stated tolerance | Specified |
| TEST-SIMULATOR-4 | Power analysis reproducible | SIMULATOR-3 | S | ✔ (slow) | `power_h1(seed)` twice | Identical power table | Specified |
| TEST-CALIBRATION-1 | GMM calibration recovery; Rscript contract | CALIBRATION-1, CALIBRATION-2 | S + I | ✔ | Simulated mixtures; call the entry point with a test database; hostile session ID | Parameters within 10% (n = 300); row written; JSON stdout; exit 0; invalid ID rejected | Specified |
| TEST-CALIBRATION-2 | Insufficient calibration | CALIBRATION-3 | U | ✔ | Too few closed-eye samples | quality = insufficient; exit 2; population params used | Specified |

### BLACK-BOX, CHALLENGE — Black Box, reports, Challenge Mode

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-BLACK-BOX-1 | Black Box window and triggers | BLACK-BOX-1, BLACK-BOX-2 | I | ✔ | Recorded event | Replay data cover −10 s to +10 s; thresholds and reason codes match `trigger_json` | Specified |
| TEST-BLACK-BOX-2 | Reports render from data only | ANALYSIS-7, BLACK-BOX-3 | I | ✔ | Render trip report and paper on simulated database | Render succeeds; no hand-entered numbers (all inline values computed) | Specified |
| TEST-CHALLENGE-1 | Clopper–Pearson | CHALLENGE-2 | U | ✔ | k successes of n | Equals `binom.test()$conf.int` | Specified |
| TEST-CHALLENGE-2 | Beta posterior update | CHALLENGE-3 | U | ✔ | Prior Beta(1,1), sequence of results | Posterior parameters equal hand values | Specified |
| TEST-CHALLENGE-3 | Truth entered after lock | CHALLENGE-1 | I | ✔ | Challenge trial | Truth input disabled until prediction locked | Specified |

### Cross-language and performance

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TEST-PYTHON-R-MATCH-1 | HMM filter and full replay Python = R | CLASSIFY-1, SI-05 | A | ✔ | Simulated sequences with missing steps; a recorded test session | Max abs difference < 1e-6 | Specified |
| TEST-SPEED-1 | Frame rate and memory | SPEED-FPS, QS-14 | P | ◐ | 10-minute (and 45-minute) session on the study laptop | Median ≥ 15 FPS; memory growth < 10% | Specified |
| TEST-SPEED-2 | Alert latency | SPEED-ALERT | P | ◐ | Scripted closures; timestamps at threshold crossing and on-screen paint | p95 < 500 ms | Specified |
| TEST-SPEED-3 | Dashboard refresh | SPEED-DASHBOARD | P | ✖ | Session running; Shiny open | p95 ≤ 1 s from write to display | Specified |
| TEST-SPEED-4 | Render time | SPEED-REPORT | P | ✖ | `quarto render` on full study data | < 5 minutes | Specified |

## 3. Blueprint acceptance tests T01–T16 → test cases

| Blueprint | Description | Test cases |
|---|---|---|
| T01 | Camera absent or permission denied | TEST-MONITORING-2 |
| T02 | Normal face in stable light | TEST-DROWSINESS-5, TEST-CLASSIFY-2 |
| T03 | Prolonged closure | TEST-DROWSINESS-4 |
| T04 | Ordinary short blink | TEST-DROWSINESS-5 |
| T05 | Look away then return | TEST-DISTRACTION-4 |
| T06 | Phone nearby but unused | TEST-PHONE-1 |
| T07 | Phone held in use | TEST-PHONE-2 |
| T08 | Drink/eat simulated | TEST-EATING-1, TEST-DRINKING-1 |
| T09 | Occluded / no face | TEST-CLASSIFY-2, TEST-EATING-2 |
| T10 | Multi-label moment | TEST-CLASSIFY-3 |
| T11 | Start/stop / abrupt exit | TEST-CLASSIFY-5 |
| T12 | R service absent | TEST-DASHBOARD-2 |
| T13 | R counts and durations | TEST-ANALYSIS-1, TEST-ANALYSIS-2 |
| T14 | Ground truth vs predictions | TEST-ACCURACY-1 |
| T15 | Report export | TEST-BLACK-BOX-2 |
| T16 | Privacy controls | TEST-SAFETY-3 |

## 4. Summary

| Count | Value |
|---|---|
| Test cases specified | 79 |
| Already implemented | 6 (TEST-EVENT-LOG-1, TEST-EVENT-LOG-2, TEST-EVENT-LOG-3 in pytest; TEST-ANALYSIS-2, TEST-SIMULATOR-1, TEST-SIMULATOR-2 in testthat) |
| Automated in CI | The unit, statistical, agreement and integration cases marked ✔ |
| Study laptop only | Vision, camera and performance cases (◐ and ✖) |

Every test case cited in the SRS and the RTM exists in this catalogue (checked by `make docs-check`).
