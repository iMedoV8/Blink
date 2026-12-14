# Testing

How we know Blink works. Three kinds of checks: **automatic tests** (run on every pull request), **acceptance checks** (what the professor sees, run before the demo), and **speed checks** (on the demo laptop).

## 1. Automatic tests

**How to run them:** `make check` runs Python style and tests, R tests and the documentation check; GitHub runs the same on every pull request. `make security` scans for secrets.

**Rules** ([RULES.md §2](../RULES.md#2-testing)):
- Write the test first and see it fail.
- Name it after the requirement: `test_drowsiness_ear_of_a_hand_made_eye_is_0_3` in Python, `test_that("ANALYSIS: episodes are counted once", …)` in R.
- **Known answers only:** Python measurements on hand-made face points; R analyses on simulated data or hand-made rows.
- Tests never open the camera, never use real participant data, and never call the internet.

## 2. Test list by requirement

`Status`: **exists** (in the repository now), **manual** (a check done by hand, not automated) or **to build** (the step in the [build guide](guide/start-here.md) that writes it).

| ID | Requirement | What it checks | Where | Status |
|---|---|---|---|---|
| TEST-MONITORING-1 | MONITORING | A lost camera gives `None` and sets the "lost" flag | `python_app/tests/test_camera.py` | exists |
| TEST-MONITORING-2 | MONITORING | Smoke test: scripted measurements run through the whole live chain into a test database | `python_app/tests/test_pipeline.py` | exists |
| TEST-MONITORING-3 | MONITORING | Ready previews without recording. Start, stop and restart create and close separate sessions with their own clocks. Stop also returns to Ready during camera loss. | `python_app/tests/test_worker.py` | exists |
| TEST-MONITORING-4 | MONITORING | At most one display frame is pending. All captured frames still reach the pipeline and the log. | `python_app/tests/test_worker.py` | exists |
| TEST-MONITORING-5 | MONITORING | Typed status identifies an unavailable camera or vision model, missing params and replay. Camera loss keeps measurements missing until recovery. | `python_app/tests/test_worker.py`, `python_app/tests/test_pipeline.py`, `python_app/tests/test_camera.py` | exists |
| TEST-MONITORING-6 | MONITORING | Overlay points use normalized FaceMesh contours and disappear when the face is lost. | `python_app/tests/test_vision.py`, `python_app/tests/test_worker.py` | exists |
| TEST-MONITORING-7 | MONITORING | Unavailable shortcuts explain why, and M reports the new sound state. | `python_app/tests/test_worker.py` | exists |
| TEST-DROWSINESS-1 | DROWSINESS | EAR of a hand-made eye is 0.3; a closed eye is 0; a broken eye is `None` | `python_app/tests/test_measures.py` | exists |
| TEST-DROWSINESS-2 | DROWSINESS | A few seconds of closed eyes opens one Drowsy event; a 150 ms blink does not | `python_app/tests/test_events.py` | exists |
| TEST-DISTRACTION-1 | DISTRACTION | Head angles come back from known rotations | `python_app/tests/test_measures.py` | exists |
| TEST-DISTRACTION-2 | DISTRACTION | `yaw_z` and `pitch_z` are right for known personal values | `python_app/tests/test_window_features.py` | exists |
| TEST-PHONE-1 | PHONE | Hand-to-ear distance on hand-made points | `python_app/tests/test_measures.py` | exists |
| TEST-PHONE-2 | PHONE | `phone_near` uses the best distance-weighted score. `hand_ear_near` uses the closest hand or the fill value | `python_app/tests/test_window_features.py` | exists |
| TEST-EATING-1 | EATING | `hand_mouth_near` without a hand, `food_near`, `mouth_open` and `mouth_motion` | `python_app/tests/test_window_features.py` | exists |
| TEST-DRINKING-1 | DRINKING | `cup_near` covers cup and bottle | `python_app/tests/test_window_features.py` | exists |
| TEST-CLASSIFY-1 | CLASSIFY | Softmax gives probabilities that add up to 1 and match a hand computation | `python_app/tests/test_probabilities.py` | exists |
| TEST-CLASSIFY-2 | CLASSIFY | Too few visible frames gives `Unknown`, never `Normal` | `python_app/tests/test_window_features.py` | exists |
| TEST-CLASSIFY-3 | CLASSIFY | A probability wobbling around one cut-off does not create extra events (two cut-offs) | `python_app/tests/test_events.py` | exists |
| TEST-CLASSIFY-4 | CLASSIFY | Clear actions open the right events. Desk objects, talking, sitting still and normal blinks open none | `python_app/tests/test_clip_model.py` | exists |
| TEST-PHONE-3 | PHONE | Texting low in the hand opens Using Phone | `python_app/tests/test_clip_model.py` | exists |
| TEST-DROWSINESS-3 | DROWSINESS | Sleeping gives CRITICAL and one sound. Yawning never gives CRITICAL. Both keep their reason under Drowsy | `python_app/tests/test_clip_model.py` | exists |
| TEST-STAT-MODELS-4 | STAT-MODELS | Python rejects a bad class map. R combines exported classes into six replay states | `python_app/tests/test_clip_model.py` and `r/blinkstats/tests/testthat/test-model.R` | exists |
| TEST-DROWSINESS-4 | DROWSINESS | Completed blinks match Python. Simulated v0 detects closed eyes with population and personal values | `r/blinkstats/tests/testthat/test-model.R` | exists |
| TEST-SIMULATOR-3 | SIMULATOR | Webcam cues, the winning object and missing measurements agree | `r/blinkstats/tests/testthat/test-simulate.R` | exists |
| TEST-CALIBRATION-8 | CALIBRATION | A still set-up keeps personal means and uses the minimum spreads | `r/blinkstats/tests/testthat/test-setup.R` | exists |
| TEST-EXPERIMENT-2 | EXPERIMENT | All clips from a source video stay in the same fold | `r/blinkstats/tests/testthat/test-clips.R` | exists |
| TEST-DISTRACTION-3 | DISTRACTION | A clear head turn changes Normal to Distracted. Unclear turns are dropped | `test-clips.R` | exists |
| TEST-CALIBRATION-9 | CALIBRATION | Clip set-up needs open eyes and scales the eye cut-off | `test-clips.R` | exists |
| TEST-DROWSINESS-5 | DROWSINESS | Closed-eye copies preserve measurements other than EAR and pitch | `test-clips.R` | exists |
| TEST-ACCURACY-6 | ACCURACY | A caught action and a false event each count once | `test-clips.R` | exists |
| TEST-CLASSIFY-5 | CLASSIFY | Adding Yawning to Drowsy preserves the total probability | `test-clips.R` | exists |
| TEST-SCREEN-WARNING-1 | SCREEN-WARNING | INFO → WARNING → CRITICAL at the right times; cooldown; acknowledge | `python_app/tests/test_alerts.py` | exists |
| TEST-SCREEN-WARNING-2 | SCREEN-WARNING | An INFO result displays the first banner with the state and, when provided, the configured escalation time | `python_app/tests/test_window.py` | exists |
| TEST-SCREEN-WARNING-3 | SCREEN-WARNING | The warning names the highest-level open event and reports its age, including when the face is lost or the primary state returns to Normal. Ties follow the existing priority. | `python_app/tests/test_detector.py` | exists |
| TEST-SOUND-ALERT-1 | SOUND-ALERT | Sound is requested once on entry to CRITICAL, subject to cooldown and mute. Unmuting during an already critical event stays quiet. | `python_app/tests/test_detector.py` | exists |
| TEST-EVENT-LOG-1 | EVENT-LOG | The export has the brief's seven columns | `python_app/tests/test_schema.py` | exists |
| TEST-EVENT-LOG-2 | EVENT-LOG | An event with a warning exports `ON`, without one `OFF` | `python_app/tests/test_schema.py` | exists |
| TEST-EVENT-LOG-3 | EVENT-LOG | A behaviour outside the brief's list is rejected | `python_app/tests/test_schema.py` | exists |
| TEST-EVENT-LOG-4 | EVENT-LOG | A missing EAR stays empty (NULL) in the export | `python_app/tests/test_schema.py` | exists |
| TEST-EVENT-LOG-5 | EVENT-LOG | Rows written in batches arrive complete, with NULLs kept | `python_app/tests/test_storage.py` | exists |
| TEST-EVENT-LOG-6 | EVENT-LOG | The export adds a `Normal` row (`Alert = OFF`) for each gap between risky events, shows `Timestamp` as local `HH:MM:SS` and keeps `Timestamp_UTC` ([D-022](decisions.md)) | `python_app/tests/test_schema.py` | exists |
| TEST-EVENT-LOG-7 | EVENT-LOG | The CLI and Make target export the brief columns plus `Timestamp_UTC`. The CLI can filter to one session. | `python_app/tests/test_export.py` | exists |
| TEST-ANALYSIS-1 | ANALYSIS | Episodes are counted once with exact durations | `r/blinkstats/tests/testthat/test-simulate.R` | exists |
| TEST-ANALYSIS-2 | ANALYSIS | Rates per valid hour and their exact interval on hand-made numbers | `r/blinkstats/tests/testthat/test-analysis.R` | exists |
| TEST-ANALYSIS-3 | ANALYSIS | Every brief analysis runs on a simulated study and returns the true counts | `r/blinkstats/tests/testthat/test-brief-time.R` | exists |
| TEST-ACCURACY-1 | ACCURACY | Accuracy, precision, recall and F1 on a hand-made confusion matrix | `test-accuracy.R` | exists |
| TEST-ACCURACY-2 | ACCURACY | Leave-one-person-out never trains on the person it tests | `test-accuracy.R` | exists |
| TEST-ACCURACY-3 | ACCURACY | The cluster bootstrap interval covers the truth about 95% of the time in simulation | `test-accuracy.R` (slow; before milestones) | exists |
| TEST-ACCURACY-4 | ACCURACY | Refit leave-one-person-out: the tested person never reaches the population values or the model, and nested tuning never lets them help choose the event settings ([D-020](decisions.md)) | `test-folds.R` | exists |
| TEST-ACCURACY-5 | ACCURACY | Outside rows are mapped to our labels (unmapped classes dropped) and only ever appear in training sets, never in a test fold ([D-019](decisions.md)) | `test-outside.R` | exists |
| TEST-ACCURACY-7 | ACCURACY | The report's clip table counts actions of two seconds or more with the exact interval, and shows nothing to score as missing, never 0 | `test-clips.R` | exists |
| TEST-ACCURACY-8 | ACCURACY | The report says in its summary and before its results that the study is simulated, and no percentage is typed by hand | `test-paper.R` | exists |
| TEST-DASHBOARD-1 | DASHBOARD | The Live tab reads new rows (Shiny `testServer`) | `r/shiny/tests/testthat/test-live.R` | exists |
| TEST-DASHBOARD-2 | DASHBOARD | A missing database shows empty states, not errors; the PDF button says why when Quarto is missing ([D-026](decisions.md)) | `r/shiny/tests/testthat/test-polish.R` | exists |
| TEST-DASHBOARD-3 | DASHBOARD | The Personal Calibration Lab renders EAR mixture curves, head target and counterfactual H1 replay for calibrated sessions, and honest empty states otherwise | `r/shiny/tests/testthat/test-calibration.R` | exists |
| TEST-SCREEN-WARNING-4 | SCREEN-WARNING | Blink Live's panels fit and never overlap at 1024×640, 1280×800 and 1920×1080; the band names the open event when the face is lost; the CRITICAL band fades ([D-026](decisions.md)) | `python_app/tests/test_live_ui.py` | exists |
| TEST-MONITORING-9 | MONITORING | The Ready screen shows its checks, S starts and stops, the preview records nothing, `?` lists every key ([D-027](decisions.md)) | `python_app/tests/test_live_ui.py` | exists |
| TEST-MONITORING-10 | MONITORING | The Live Instrument HUD toggles with H, fits cleanly between panels with zero overlap at three window sizes, and handles missing face frames | `python_app/tests/test_live_ui.py` | exists |
| TEST-CONDITIONS-1 | CONDITIONS | Accuracy per lighting level runs on simulated data with a known difference | `r/blinkstats/tests/testthat/test-study-results.R` | exists |
| TEST-SAFETY-1 | SAFETY | The start-up window shows the disclaimer. | `python_app/tests/test_pipeline.py` | exists |
| TEST-SAFETY-2 | SAFETY | A scripted pipeline session runs with socket creation and connections disabled. | `python_app/tests/test_detector.py` | exists |
| TEST-SAFETY-3 | SAFETY | The report source holds no student ID; they stay in a file Git ignores ([spec 033](../specs/033-open-source/spec.md)) | `test-paper.R` | exists |
| TEST-STAT-MODELS-1 | STAT-MODELS | Probabilities from the exported numbers equal `predict(type = "probs")` within 1e-9 | `test-model.R` | exists |
| TEST-STAT-MODELS-2 | STAT-MODELS | A missing, too large, broken or incomplete params file gives `UNCALIBRATED` | `python_app/tests/test_params.py` | exists |
| TEST-STAT-MODELS-3 | STAT-MODELS | R and Python compute the same 13 features, including cues older than the short window on the same fixture | `test_window_features.py` and `test-model.R` | exists |
| TEST-CONFIDENCE-1 | CONFIDENCE | Perfectly calibrated simulated scores give a reliability chart on the diagonal and the expected Brier score | `test-confidence.R` | exists |
| TEST-FATIGUE-STUDY-1 | FATIGUE-STUDY | Sleepiness ratings outside 1–9 are refused; ratings are saved at the right minutes | `python_app/tests/test_study.py` | exists |
| TEST-FATIGUE-STUDY-2 | FATIGUE-STUDY | `h2_fatigue()` finds a known within-person correlation in simulated data | `r/blinkstats/tests/testthat/test-study-results.R` | exists |
| TEST-FATIGUE-STUDY-3 | FATIGUE-STUDY | The worker saves a due study rating once. Replay gives feedback for K and keeps the rating dialog closed. | `python_app/tests/test_worker.py` | exists |
| TEST-EXPERIMENT-1 | EXPERIMENT | The trial order file is balanced (each behaviour twice per lighting), starts each lighting block with a 2-minute Normal block, alternates the first light by participant number, and is reproducible from its seed ([D-021](decisions.md)) | `test-orders.R` | exists |
| TEST-SIMULATOR-1 | SIMULATOR | Simulated sessions are reproducible and match the observations columns | `test-simulate.R` | exists |
| TEST-SIMULATOR-2 | SIMULATOR | Drowsy frames have lower eye openness than Normal frames | `test-simulate.R` | exists |
| TEST-CALIBRATION-1 | CALIBRATION | The mixture recovers known open/closed values within 10% and its cut-off lies between them | `test-setup.R` | exists |
| TEST-CALIBRATION-2 | CALIBRATION | Too few closed-eye frames gives "insufficient" | `test-setup.R` | exists |
| TEST-CALIBRATION-3 | CALIBRATION | The set-up script exits 0 / 2 / 1 as promised | `test-setup.R` | exists |
| TEST-CALIBRATION-4 | CALIBRATION | H1 uses one difference per person, drops people with 0 − 0 and reports how many, on hand-made numbers ([D-020](decisions.md)) | `test-hypotheses.R` | exists |
| TEST-CALIBRATION-5 | CALIBRATION | The worker continues to emit frames and advance fitting progress while R is blocked. | `python_app/tests/test_worker.py` | exists |
| TEST-CALIBRATION-6 | CALIBRATION | Live HUD thresholds come solely from R's params and flip from population to personal when set-up is applied (D-002) | `python_app/tests/test_detector.py` | exists |
| TEST-CALIBRATION-7 | CALIBRATION | `calibration_summary()` recovers bimodal EAR mixture and 95% head ellipse; `counterfactual_calibration_replay()` shows fewer false Drowsy events under personal cut-offs | `r/blinkstats/tests/testthat/test-calibration-lab.R` | exists |
| TEST-BLACK-BOX-1 | BLACK-BOX | The 20-second window around an event is selected correctly | `r/blinkstats/tests/testthat/test-analysis.R` | exists |
| TEST-BLACK-BOX-2 | BLACK-BOX | The session report renders for a simulated session (a manual check: `quarto render r/quarto/session_report.qmd`; not automated) | `r/quarto/session_report.qmd` | manual |
| TEST-BLACK-BOX-3 | BLACK-BOX | An event id that no longer exists after Reload is ignored quietly | `r/shiny/tests/testthat/test-polish.R` | exists |
| TEST-EVENT-LOG-8 | EVENT-LOG | Blink Lab's export has the brief's seven columns | `r/shiny/tests/testthat/test-polish.R` | exists |
| TEST-CHALLENGE-1 | CHALLENGE | The exact interval and the Beta curve (from the flat Beta(1, 1) prior) match hand-computed values | `r/blinkstats/tests/testthat/test-challenge.R` | exists |
| TEST-SPEED-1 | SPEED-FPS | The benchmark's summary is right on a fake pipeline with known delays | `python_app/tests/test_bench.py` | exists |
| TEST-SPEED-2 | SPEED-ALERT | The time from crossing the cut-off to the warning signal is measured | `python_app/tests/test_bench.py` | exists |

## 3. Acceptance checks (before the demo)

Two full dry runs on the demo laptop, in the demo room if possible. For each requirement, do its **"Done when"** check in [requirements.md](requirements.md) and record pass or fail in the [acceptance report](acceptance-report.md) with the date, the code version and the params version. Each failure is either fixed or written honestly into the paper's limitations.

**If the camera fails during the demo:** use the replay mode (recorded measurements, clearly labelled as a replay).

## 4. Speed checks

On the demo laptop, with `make perf` (built by the Vision lead):

| Target | Goal | Measured |
|---|---|---|
| SPEED-FPS | 15 frames per second or more | `[to measure]` |
| SPEED-ALERT | Warning within 1 second of the cut-off being crossed | `[to measure]` |

SPEED-ALERT counts from the moment the event rule is met (probability at or above `enter_prob` for the required duration `min_event_ms`) to the first (INFO) banner. `make perf` prints the bound `step_ms + 1000 / observation_hz + p95 frame time + one 60 Hz screen refresh`. See [D-024](decisions.md).

A change that makes these worse must say so in its pull request with numbers before and after.
