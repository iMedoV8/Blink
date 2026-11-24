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
| 0.1 | 2026-11-24 | Drafted with Claude Code | Catalogue of TC-001 to TC-223; four already implemented |

---

## 1. How to read this catalogue

- **Level:** U = unit, S = statistical validation, A = cross-language agreement, I = integration, Sys = system (manual, with camera), P = performance, Insp = inspection.
- **Auto:** ✔ automated in the local gate / CI; ◐ automated but run on the study laptop only (vision/camera); ✖ manual.
- **Status:** `Specified` → `Implemented` (test exists) → `Passing`.
- The blueprint's acceptance tests T01–T16 are mapped in §3.

## 2. Catalogue

### F01 — Monitoring and sessions

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-001 | Start and stop a session | F01.1, F01.2 | I | ✔ | Fake camera source; start, 2 s, stop | One `sessions` row with type, code, start/end, params_version; observations written | Specified |
| TC-002 | Camera unavailable or lost | F01.4 | I | ✔ | Fake camera that fails at open, then mid-session | Message shown (signal emitted); no crash; gap not counted in `valid_seconds`; retry works | Specified |
| TC-003 | Monotonic timestamps | F01.3 | U | ✔ | Fake clock that jumps wall time backwards | `t_ms` strictly increasing; durations unaffected | Specified |
| TC-004 | Overlay toggle | F01.6 | Sys | ✖ | Toggle landmarks and boxes | Overlays appear and disappear; FPS logged | Specified |

### F02 — Drowsiness

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-010 | EAR on fixture landmarks | F02.1 | U | ✔ | Hand-placed 6-point eyes (open, half, closed); one eye missing | EAR equals hand-computed value (tol 1e-9); missing eye → None; avg over visible eyes | Specified |
| TC-011 | Blink detection | F02.2 | U | ✔ | Synthetic EAR stream with blinks of 50, 150, 400, 900 ms | Blinks for durations within [min, max]; 900 ms is a closure candidate, not a blink | Specified |
| TC-012 | PERCLOS window | F02.3 | U | ✔ | Synthetic stream, known closed fraction, with gaps | PERCLOS equals known value; NULL when < 50% valid | Specified |
| TC-013 | Prolonged closure opens one Drowsy event | F02.4 | I | ✔ | Recorded stream: closure longer than `closure_min_ms` | Exactly one Drowsy event; correct start, end, duration | Specified |
| TC-014 | Normal blink is not drowsy | F02.5 | I | ✔ | Stream with only normal blinks for 60 s | No Drowsy event | Specified |
| TC-015 | MAR and yawn | F02.6 | U | ✔ | Fixture mouth landmarks; MAR stream with one yawn | MAR equals hand value; one yawn micro-event | Specified |
| TC-016 | Emission model Python = R | F02.7 | A | ✔ | 1,000 random feature vectors; R `predict(type="probs")` reference file | Max abs difference < 1e-9 | Specified |

### F03 — Distraction

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-020 | Head pose recovery | F03.1 | U | ◐ | Synthetic 3D model projected at known yaw/pitch/roll | Angles recovered within 2° | Specified |
| TC-021 | Gaze ratio | F03.2 | U | ✔ | Fixture iris and eye corners | g_x, g_y equal hand values | Specified |
| TC-022 | Mahalanobis look-away rate | F03.3 | S | ✔ | 100,000 in-control MVN samples | False look-away rate within the 99% binomial interval of α | Specified |
| TC-023 | Look away and return | F03.4 | I | ✔ | Stream: 3 s look-away, then forward | One Distracted event matching the look-away (± one step) | Specified |
| TC-024 | Head-pose category | F03.5 | U | ✔ | z-scores in each quadrant and on the boundaries | Forward / Down / Side / Down/Side per Methods §4.3 | Specified |

### F04–F06 — Phone, eating, drinking

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-030 | Phone visible, not used | F04.1–F04.3, F06.3 | I + Sys | ✔ + ✖ | Stream: phone box present, no hand interaction, 30 s; then live staged Normal trial with phone on desk | No Using Phone event | Specified |
| TC-031 | Phone at ear / texting | F04.3 | I + Sys | ✔ + ✖ | Stream with hand–phone IoU and hand–ear proximity past min duration | One Using Phone event | Specified |
| TC-040 | Eating | F05.1, F05.2 | I + Sys | ✔ + ✖ | Stream: food box + hand–mouth cycles + chewing MAR | One Eating event; live staged trials detected (rate recorded, not required to be 100%) | Specified |
| TC-041 | Drinking; cup not raised | F06.1–F06.3 | I + Sys | ✔ + ✖ | Stream: cup to mouth + pitch up; and cup on desk | Drinking event only in the first case | Specified |
| TC-042 | Occluded hands or mouth | F05.3 | I | ✔ | Stream with hands missing during a food trial | No forced Eating; evidence marked insufficient | Specified |

### F07 — Classification and events

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-050 | Posterior sums to 1 | F07.1 | U | ✔ | Random emissions through the filter | Each step sums to 1 (tol 1e-12), all in [0,1] | Specified |
| TC-051 | Missing face → Unknown | F07.2 | I | ✔ | Stream with no face for 5 s | State Unknown; measures NULL; not valid time; never Normal | Specified |
| TC-052 | Multi-label and priority | F07.3 | U | ✔ | Overlapping Distracted + Using Phone events | Both flags stored; primary = Using Phone | Specified |
| TC-053 | Event counted once | F07.4 | U | ✔ | Synthetic posterior with flicker around thresholds | One event per true episode; exact durations; hysteresis respected | Specified |
| TC-054 | Incomplete event at stop or crash | F07.5 | I | ✔ | Stop during an open event; simulate crash and restart | Event closed with `incomplete = 1`; session ended on recovery | Specified |

### F08–F09 — Warnings and sound

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-060 | Warning shown with reason | F08.1, F08.2 | I + Sys | ✔ + ✖ | Event opens | Alert signal within the step; card shows behaviour, severity, reason | Specified |
| TC-061 | Escalation, cooldown, acknowledgement | F08.3, F08.4 | U | ✔ | Long Drowsy event; second event within cooldown; acknowledge | INFO → WARNING → CRITICAL at policy times; no new alert in cooldown; ack logged, sound silenced | Specified |
| TC-062 | Sound and mute | F09.1, F09.2 | U | ✔ | Sound on/off with a fake player | Played only for WARNING/CRITICAL when on; `sound_played` recorded | Specified |

### F10 — Logging and export

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-070 | Brief export has the brief's columns | F10.1, F10.3 | U | ✔ | Fresh database | `brief_export` columns as the brief (implemented as `test_f10_brief_export_has_the_seven_brief_columns`; extend with `Timestamp_UTC` after schema v2) | **Implemented** |
| TC-071 | Alert ON / OFF in export | F10.3 | U | ✔ | One event with alert, one without | ON and OFF rows (`test_f10_event_with_alert_exports_as_on_and_without_as_off`) | **Implemented** |
| TC-072 | Invalid label rejected | F10.7 | U | ✔ | Insert behaviour "Sleeping" | IntegrityError (`test_f07_unknown_label_is_rejected_for_events`) | **Implemented** |
| TC-073 | Normal intervals and CSV export | F10.3, F10.4 | U | ✔ | Session with events and gaps | CSV includes Normal rows, local `HH:MM:SS`, `Timestamp_UTC` (needs OQ-03/04, schema v2) | Specified |
| TC-074 | params_version recorded | F10.5 | I | ✔ | Session with params v1, then UNCALIBRATED | Version on session and every event | Specified |
| TC-075 | Writer never blocks; batching | F10.2, F10.6 | I | ✔ | Push 10 Hz records while the database is held by a reader | Producer never blocks > 1 ms; rows committed in batches; queue-full drops only observations, logged | Specified |

### F11–F12 — Statistics (R)

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-080 | Frequencies and percentages | F11.1 | U | ✔ | Hand-made events and valid times | Counts, % of valid time and Wilson intervals equal hand values | Specified |
| TC-081 | Episodes counted once with durations | F11.2 | U | ✔ | Hand-made state sequence | `episodes_from_states` gives exact counts and durations (R test "F11: episodes are counted once…") | **Implemented** |
| TC-082 | Rates per valid hour | F11.3 | U | ✔ | 6 events in 30 valid minutes | 12 per valid hour; exact Poisson interval matches `poisson.test` | Specified |
| TC-083 | Time pattern outputs | F11.4 | U | ✔ | Simulated study with rising drowsy hazard | Heatmap table correct; GAM curve increasing | Specified |
| TC-084 | Confidence distributions | F11.5 | U | ✔ | Hand-made events | Summary table and plot object built; Kruskal–Wallis result matches `stats::kruskal.test` | Specified |
| TC-085 | Session comparison recovers rate ratio | F11.6 | S | ✔ | Simulated sessions with known rate ratio 2 | NB GLM estimate's 95% interval covers 2 in ≥ 93% of 200 simulations | Specified |
| TC-090 | Confusion matrix with Unknown | F12.1, F12.3 | U | ✔ | Hand-made trials incl. Unknown predictions | Matrix and accuracy equal hand values; Unknown column present | Specified |
| TC-091 | Precision, recall, F1, macro | F12.1 | U | ✔ | Hand-made trials | Equal hand values; NA where undefined | Specified |
| TC-092 | Cluster bootstrap coverage | F12.2 | S | ✔ (slow) | Simulated clustered trials with known accuracy | 95% intervals cover truth in 93–97% of 1,000 simulations | Specified |

### F13 — Dashboard

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-100 | Live tab shows and refreshes | F13.1, F13.2 | Sys (+ e2e later) | ✖ | Running session | State, history and warning shown; refresh ≤ 1 s | Specified |
| TC-102 | Live app works without R/Shiny | F13.3 | Sys | ✖ | Run a session with R not installed or Shiny closed | Detection, alerts and logging unchanged | Specified |

### Q01–Q02 — Conditions, scope and safety

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-110 | Condition design executed | Q01.1 | Insp | ✖ | Study records | Every Group E participant has 4 conditions; counterbalancing per protocol | Specified |
| TC-111 | Limits documented | Q01.2 | Insp | ✖ | Paper | Eating/drinking failure rates and examples reported | Specified |
| TC-120 | No network, no external hardware | F01.5, Q02.1 | Sys + Insp | ✖ | Network monitor during a session; code review for network calls | Zero outbound connections | Specified |
| TC-121 | Disclaimer and alert comfort | Q02.2, Q02.3 | Insp | ✖ | Start-up; alert visuals | Disclaimer shown; no flashing > 3 Hz; moderate volume | Specified |
| TC-122 | No frames on disk; no data in Git | F01.5, QS-20, QS-21 | I + CI | ✔ | Session with `video_consent = 0`; gitleaks; `.gitignore` check | No image/video files created; gitleaks clean | Specified |

### X01–X02 — Params and calibrated confidence

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-130 | Params validation | X01.1, X01.2, QS-24 | U | ✔ | Valid file; wrong types; missing section; extra key; > 1 MB; wrong schema_version | Valid loads; every invalid one rejected without crash | Specified |
| TC-131 | UNCALIBRATED fallback | X01.3 | I | ✔ | No params file | Banner signal; session params_version = UNCALIBRATED | Specified |
| TC-132 | No hard-coded thresholds in Python | X01.4 | Insp (scripted) | ✔ | Static scan of `python_app/` (AST) for numeric literals in engine/vision outside an allow-list (0, 1, indices) | No unexplained literals | Specified |
| TC-140 | Calibration map Python = R | X02.1, X02.2 | A | ✔ | Platt and isotonic maps on a grid of 1,001 points | Max abs difference < 1e-9 | Specified |
| TC-141 | Brier and reliability on known-calibrated data | X02.3 | S | ✔ | Simulated perfectly calibrated scores | ECE ≈ 0 (within simulation error); Brier equals analytic value | Specified |

### X03–X04 — Study tools and annotation

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-150 | Fatigue block and KSS | X03.1, X03.2 | I + Sys | ✔ + ✖ | Short test block (1 min, prompts every 20 s) | Prompts at the right times; KSS rows with times; 1–9 enforced | Specified |
| TC-151 | PVT-B timing | X03.3 | I + Sys | ◐ | Scripted key presses with known delays | Reaction times within ±5 ms on the study laptop; false starts flagged | Specified |
| TC-152 | PVT summaries in R | X03.4 | U | ✔ | Hand-made reaction times | Median RT and lapses (threshold parameter) equal hand values | Specified |
| TC-160 | Order assignment | X04.1 | U | ✔ | Participants 1–12 | Williams and condition rows as protocol §6.1; each column balanced | Specified |
| TC-161 | Trial logging and blind annotation | X04.1, X04.2, QS-23 | I | ✔ | Run a short staged block; open annotation form as B | Trials with start/end/order; form data contain no instructed label or prediction | Specified |
| TC-162 | Cohen's κ | X04.3 | U | ✔ | Hand-made label pairs | κ equals hand value and `irr::kappa2` | Specified |
| TC-163 | Group split enforced | X01.5, X04.4 | U | ✔ | Training data containing a Group E code | `train_models()` stops with an error | Specified |

### X05–X06 — Simulator, power, calibration

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-170 | Simulator schema and reproducibility | X05.1 | U | ✔ | `simulate_session(seed)` twice | Identical output; schema columns; NA for Unknown (R test "X05: simulated session…") | **Implemented** |
| TC-171 | Simulator known truth | X05.1 | U | ✔ | Long simulated session | Drowsy EAR lower than Normal (R test "X05: drowsy frames…") | **Implemented** |
| TC-172 | Recovery: CUSUM ARL and HMM matrix | X05.2 | S | ✔ (slow) | Simulated AR(1) in-control data; simulated HMM sequences | ARL within ±10% of target; transition matrix within stated tolerance | Specified |
| TC-173 | Power analysis reproducible | X05.3 | S | ✔ (slow) | `power_h1(seed)` twice | Identical power table | Specified |
| TC-180 | GMM calibration recovery; Rscript contract | X06.1, X06.2 | S + I | ✔ | Simulated mixtures; call the entry point with a test database; hostile session ID | Parameters within 10% (n = 300); row written; JSON stdout; exit 0; invalid ID rejected | Specified |
| TC-181 | Insufficient calibration | X06.3 | U | ✔ | Too few closed-eye samples | quality = insufficient; exit 2; population params used | Specified |

### X07–X08 — Black Box, reports, Challenge Mode

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-190 | Black Box window and triggers | X07.1, X07.2 | I | ✔ | Recorded event | Replay data cover −10 s to +10 s; thresholds and reason codes match `trigger_json` | Specified |
| TC-191 | Reports render from data only | F11.7, X07.3 | I | ✔ | Render trip report and paper on simulated database | Render succeeds; no hand-entered numbers (all inline values computed) | Specified |
| TC-200 | Clopper–Pearson | X08.2 | U | ✔ | k successes of n | Equals `binom.test()$conf.int` | Specified |
| TC-201 | Beta posterior update | X08.3 | U | ✔ | Prior Beta(1,1), sequence of results | Posterior parameters equal hand values | Specified |
| TC-202 | Truth entered after lock | X08.1 | I | ✔ | Challenge trial | Truth input disabled until prediction locked | Specified |

### Cross-language and performance

| TC | Title | Req | Level | Auto | Input / steps | Expected | Status |
|---|---|---|---|---|---|---|---|
| TC-210 | HMM filter and full replay Python = R | F07.1, SI-05 | A | ✔ | Simulated sequences with missing steps; a recorded test session | Max abs difference < 1e-6 | Specified |
| TC-220 | Frame rate and memory | NFR-PERF-01, QS-14 | P | ◐ | 10-minute (and 45-minute) session on the study laptop | Median ≥ 15 FPS; memory growth < 10% | Specified |
| TC-221 | Alert latency | NFR-PERF-02 | P | ◐ | Scripted closures; timestamps at threshold crossing and on-screen paint | p95 < 500 ms | Specified |
| TC-222 | Dashboard refresh | NFR-PERF-03 | P | ✖ | Session running; Shiny open | p95 ≤ 1 s from write to display | Specified |
| TC-223 | Render time | NFR-PERF-04 | P | ✖ | `quarto render` on full study data | < 5 minutes | Specified |

## 3. Blueprint acceptance tests T01–T16 → test cases

| Blueprint | Description | Test cases |
|---|---|---|
| T01 | Camera absent or permission denied | TC-002 |
| T02 | Normal face in stable light | TC-014, TC-051 |
| T03 | Prolonged closure | TC-013 |
| T04 | Ordinary short blink | TC-014 |
| T05 | Look away then return | TC-023 |
| T06 | Phone nearby but unused | TC-030 |
| T07 | Phone held in use | TC-031 |
| T08 | Drink/eat simulated | TC-040, TC-041 |
| T09 | Occluded / no face | TC-051, TC-042 |
| T10 | Multi-label moment | TC-052 |
| T11 | Start/stop / abrupt exit | TC-054 |
| T12 | R service absent | TC-102 |
| T13 | R counts and durations | TC-080, TC-081 |
| T14 | Ground truth vs predictions | TC-090 |
| T15 | Report export | TC-191 |
| T16 | Privacy controls | TC-122 |

## 4. Summary

| Count | Value |
|---|---|
| Test cases specified | 79 |
| Already implemented | 6 (TC-070, TC-071, TC-072 in pytest; TC-081, TC-170, TC-171 in testthat) |
| Automated in CI | The unit, statistical, agreement and integration cases marked ✔ |
| Study laptop only | Vision, camera and performance cases (◐ and ✖) |

Every test case cited in the SRS and the RTM exists in this catalogue (checked by `make docs-check`).
