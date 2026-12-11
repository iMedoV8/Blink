# Live Instrument HUD and Personal Calibration Lab

**Branch** `task/lead-calibration-lab-hud` · **Created** 2026-12-11 · Decisions [D-002, D-026, D-029](../../docs/decisions.md)

Visualizes the personal set-up and live R-fitted thresholds side by side during live demos without changing the SQLite schema or inventing any number in Python.

## User scenarios and testing

**A. Blink Live — Live Instrument HUD (`python_app`)**
- While Blink Live runs (on the Ready preview or during monitoring), a compact dark Instrument HUD sits in the open top-center corridor above the face and never overlaps any floating panel at 1024×640, 1280×800 or 1920×1080.
- The HUD displays three live readouts driven solely by R's `params_vN.json` (or R's accepted personal calibration):
  - **Eye Openness (EAR) Gauge:** live EAR bar with R's `ear_threshold` tick mark; turns Drowsy magenta when EAR drops below the threshold and shows `—` when the face is lost.
  - **Head Target Radar:** 2D yaw × pitch plot with R's safe rectangle (`± head_pose_z · sd`) and a live dot that turns Distracted amber outside the safe box.
  - **Blink Rate & Mode Pill:** live `blinks/min` readout (D-029), a subtle pulse on each completed blink crossing, and a `POPULATION` / `PERSONAL` pill that flips to `PERSONAL` when the 23-second set-up (`C`) is accepted.
- Pressing `H` toggles the HUD on and off with a short toast; `?` lists `H` in the help overlay.

**B. Blink Lab — Personal Calibration Lab (`r/blinkstats`, `r/shiny`)**
- Opening **Calibration** (sub-page under Analysis in the left nav) lets the operator inspect any session's 23-second personal set-up:
  - **Your eyes vs. everyone else:** histogram of the session's `setup_step` EAR observations overlaid with the two fitted weighted Gaussian mixture curves (closed vs. open eyes), the personal Bayes crossing line (`uniroot`), and the dashed population cut-off.
  - **Your normal head target:** 2D scatter of the 10-second forward `(yaw_deg, pitch_deg)` measurements inside the personal 95% confidence ellipse and safe box compared with the population safe box.
  - **Counterfactual H1 replay:** replays the session's non-setup observations through R's model and event rule twice — once with personal set-up values and once with population values — showing per-behaviour event counts side by side.
- Sessions without set-up rows or without post-setup monitoring frames display clear plain-English empty states; simulated sessions display `"Example data, not a result"`.

## Requirements covered

| Requirement | Defined in | Shown to be met by |
|---|---|---|
| CALIBRATION | [Requirements](../../docs/requirements.md) | `test_calibration_hud_bounds_come_from_params_and_flip_to_personal`; `test-calibration-lab.R` (known-truth GMM crossing, weights, head region, counterfactual replay) |
| MONITORING | [Requirements](../../docs/requirements.md) | `test_monitoring_hud_toggle_and_non_overlap_at_three_sizes` |
| STAT-MODELS | [Requirements](../../docs/requirements.md) | HUD bounds test proving all thresholds come from R's params; R counterfactual replay parity test |
| DASHBOARD | [Requirements](../../docs/requirements.md) | Shiny `testServer` tests for populated, uncalibrated and missing-DB Calibration tab |

## Rules of RULES.md §3 touched

- **D-002:** every threshold, mean, SD and z-multiplier drawn by the HUD comes from `models/params_vN.json` or R's accepted personal calibration.
- **Missing is NULL and `Unknown`:** missing measurements draw `—` on the HUD and hide the radar dot, never 0.
- **No video stored:** the HUD is drawn live on the canvas and never saved.
- **Report honestly:** simulated sessions are labelled `"Example data, not a result"`; sessions without post-setup frames never fabricate counterfactual differences.

## Success criteria

- `QT_QPA_PLATFORM=offscreen make check PY=.venv/bin/python` and `make security` pass.
- Updated Blink Live stills in `docs/screens/live/` and `docs/screens/blink-lab-calibration.png` show clean, non-overlapping layouts.
