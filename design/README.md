# Blink screens: the reference to build from

Every Blink screen, drawn once, so all of us build the same thing. The rules (colours, fonts, sizes, warning behaviour) are in [DESIGN.md](../DESIGN.md). This page lists each screen with its still, then explains how to build the look by hand in PySide6, Shiny and Quarto.

- `stills/`: one PNG per screen, 1920×1080 (A4 pages at 1240×1754). Open them in any image viewer.
- `blink.pen`: the design file, for whoever changes the design ([pen.dev](https://pen.dev)). You do not need it to build.

**Every number in the stills is example data, not a result.** The camera picture is a synthetic set of face landmark dots, not a person.

## 1. Blink Live (PySide6 window, dark), layout C

| Still | State | What to notice | Requirement |
|---|---|---|---|
| `live-01-normal.png` | Monitoring, nothing wrong | Quiet top band: wordmark and "Watching P03 · no warning" | MONITORING, CLASSIFY |
| `live-02-info.png` | Info (Using Phone, 1.0 s) | Info band on a neutral colour; the event is listed as INFO | SCREEN-WARNING, PHONE |
| `live-03-warning.png` | Warning (Drowsy, 1.8 s) | Amber band, "critical after 4.0 s", Acknowledge | SCREEN-WARNING, DROWSINESS |
| `live-04-critical.png` | Critical (Drowsy, 4.6 s) | Red band that fades slowly (DESIGN.md); sound playing | SCREEN-WARNING, SOUND-ALERT |
| `live-05-unknown-face-lost.png` | No face | State `Unknown` in grey, probabilities `—`, gap in the traces | CLASSIFY |
| `live-06-two-events.png` | Distracted and Using Phone at once *(out of date, see below)* | The warning band names the second open event | DISTRACTION, PHONE |
| `live-07-ready.png` | Before a session | "Ready", Start session (S), Personal set-up (C) | MONITORING |
| `live-08-no-params-fail-closed.png` | No valid params file | Big `UNCALIBRATED`, no detection, how to fix it | STAT-MODELS |
| `live-09-camera-lost.png` | Camera lost | State `Unknown`, "No camera picture" | CLASSIFY |
| `live-10-setup-step.png` | Personal set-up, step 1 of 3 | Prompt band with countdown | CALIBRATION |
| `live-11-setup-fitting-in-r.png` | Waiting for R (at most 30 s) | The window stays live | CALIBRATION |
| `live-12-setup-accepted.png` | Set-up accepted | The personal threshold is shown | CALIBRATION |
| `live-13-setup-not-accepted.png` | R exit code 2 (or 1) | "Not enough clear frames, press C to try again" | CALIBRATION |
| `live-14-trial-prompt.png` | Acted trial 7 of 24 | Prompt band; "X flags this trial" | EXPERIMENT |
| `live-15-trial-flagged.png` | Trial flagged with X | "excluded" in amber | EXPERIMENT |
| `live-16-sleepiness-rating.png` | KSS rating during the boring drive | KSS 1–9 panel | FATIGUE-STUDY |
| `live-17-challenge.png` | Challenge Mode, try 6 | Blink's answer; keys 1–6 in params order | CHALLENGE |
| `live-18-replay.png` | Replay of a recorded session | `REPLAY` badge, "nothing is saved", camera off | MONITORING (backup) |
| `live-19-startup-disclaimer.png` | Start-up | The guide's exact disclaimer text | SAFETY |

**Layout C, from top to bottom:**
1. **Warning band** (72 px).
2. **Prompt band** (study screens only).
3. **Panels floating over the camera:** state panel top-left; probabilities and last events top-right.
4. **Recording strip** bottom-left (the last 65 s: hypnogram, EAR, yaw, pitch); **shortcuts panel** bottom-right.
5. **Status bar:** session, participant, params version, camera fps, clock, and "Example data" in mocks only.

## Out of date with D-019 to D-022

These stills were drawn before [D-019 to D-022](../docs/decisions.md) and are redrawn when pen.dev is available again. Until then, the decisions win over the pictures:

- `live-06-two-events.png`: two behaviours cannot be open at full strength at once (D-020). It becomes "one event ends, the next begins".
- `lab-06-results-confidence-h1-h2-challenge.png`: H1 is the per-person Wilcoxon test on false alarms per Normal hour, not McNemar; H2 gains the time-on-task note (D-020).
- `lab-05-results-accuracy.png`: the model is trained on our volunteers plus DMD (D-019).
- `report-03-session-report.png` and the heat map in `lab-03-analysis.png`: the session is about 39 minutes, with two 2-minute Normal blocks; the boring drive runs at minutes 19–34 ([study.md §2](../docs/study.md#2-the-session-about-39-minutes-seated-no-driving), D-021).
- Missing: the "Just watch the road" screen for the Normal blocks (D-021).

### Words the volunteer reads (English, [D-021](../docs/decisions.md))

These come from the build guides; change them there first.

| Where | Text |
|---|---|
| Disclaimer | Student prototype. Not a safety device. Never use while driving. |
| Set-up step 1 | Look straight ahead at the road |
| Set-up step 2 | Blink normally |
| Set-up step 3 | Close your eyes |
| Trial: Normal | Look at the road |
| Trial: Drowsy | Act tired: let your eyes close slowly |
| Trial: Distracted | Look at the side marker |
| Trial: Using Phone | Use the phone |
| Trial: Eating | Take a bite of the snack |
| Trial: Drinking | Take a sip from the bottle |
| Sleepiness | How sleepy do you feel, from 1 to 9? (1 extremely alert, 9 fighting sleep) |

Leave room for longer translations: the prompt band text wraps.

## 2. Blink Lab (Shiny dashboard, light), layout 2

| Still | Page | What to notice | Requirement |
|---|---|---|---|
| `lab-01-live.png` | Live | Context bar (session, participant, set-up, params), warning line, state, open events, last 65 s | DASHBOARD |
| `lab-02-live-session-picker.png` | Live, picker open | "Change session": search, type filters, newest first; the participant comes from the session | DASHBOARD |
| `lab-03-analysis.png` | Analysis | Rates with exact Poisson intervals, episode lengths, heat map by minute, confidence box plots, rate ratios dim/bright | ANALYSIS |
| `lab-04-black-box.png` | Black Box | Pick an event; 20 s of the six probabilities with the enter/exit cut-offs, EAR, yaw and pitch; why the alert fired | BLACK-BOX |
| `lab-05-results-accuracy.png` | Results: accuracy | Confusion matrix per trial, precision and recall with intervals, accuracy by lighting, limits | ACCURACY, CONDITIONS |
| `lab-06-results-confidence-h1-h2-challenge.png` | Results: confidence and hypotheses | Reliability chart and Brier score, H1 slope chart, H2 repeated-measures plot, Challenge score and curve | CONFIDENCE, FATIGUE-STUDY, CHALLENGE |
| `lab-07-analysis-empty.png` | No study data yet | How to load simulated data, in its own file | SIMULATOR |
| `lab-08-results-empty.png` | No results yet | Run `make_results.R` | ACCURACY |

Every chart has a grey line under it: the method, the interval and the number of people (RULES.md §3).

## 3. Reports (Quarto, light)

| Still | Page |
|---|---|
| `report-01-paper-cover.png` | Paper cover: the title, `[TEAM TO FILL]` authors, the recording strip as cover art, the disclaimer |
| `report-02-paper-results-page.png` | A results page: numbered headings, a three-rule table, a figure with a full caption |
| `report-03-session-report.png` | Session report, page 1: session facts, the whole session lane by lane, event counts |
| `report-04-chart-style.png` | The chart rules shared by Shiny, the paper and the reports |

## 4. Reference sheets and the options not chosen

- `foundations.png`: every colour in both modes, behaviour colours and icons, type sizes, the rules.
- `components-dark.png`: the reusable parts (banners, state block, rows, KSS, badges, keys, wordmark).
- `alt-live-layout-a-side-by-side.png`, `alt-lab-live-layout-1-top-tabs.png`: the layouts we did **not** choose, kept for the record.

## 5. Building the look by hand

### PySide6 (Blink Live)

- **Fonts:** put the `.ttf` files in `python_app/assets/fonts/` and load them at start-up with `QFontDatabase.addApplicationFont(path)`.
- **Colours:** keep the hex values from DESIGN.md in one Qt stylesheet (`python_app/assets/blink.qss`), applied once with `app.setStyleSheet(...)`. These are design values, not decisions, so they may live in Python (D-002 is about thresholds and weights).
- **Square corners and no shadows:** set `border-radius: 0` everywhere, and add no `QGraphicsDropShadowEffect`.
- **CRITICAL fade:** a `QVariantAnimation` from `#E5484D` to `#EF6B6F` and back, 1250 ms per cycle, `QEasingCurve.InOutSine`, repainting only the band.
- **Charts in the window:** draw the recording strip with `QPainter` on a plain `QWidget` (lines and rectangles), fed by the worker thread's signal. Never draw on the worker thread.
- **Icons:** export the Lucide SVGs named in DESIGN.md into `python_app/assets/icons/` (ISC licence) and show them with `QIcon`.

> ☕ **In Java terms.** A `.qss` file is like a CSS file for a Swing look-and-feel: you style widgets by class and object name instead of setting colours in code. `QVariantAnimation` is a `javax.swing.Timer` that interpolates a value for you.

### Shiny (Blink Lab)

- **Theme:** `bslib::bs_theme(bg = "#F4F6F9", fg = "#121A26", primary = "#121A26", base_font = font_google("Inter"), code_font = font_google("Roboto Mono"), "border-radius" = "0")`. For the demo offline, download the fonts once and serve them from `r/shiny/www/`.
- **Navigation:** `page_navbar()` with a left `sidebar`, or `page_sidebar()` with the nav links, styled dark (`#121A26`).
- **Context bar:** one row of `div`s at the top of each page, plus one "Change session" / "Change scope" button that opens a modal or dropdown.
- **Charts:** ggplot2 with one shared theme (proposed name `theme_blink()`, the Analysis lead decides): white panel, horizontal grid `#E6EAF0`, Inter text, the behaviour colours from DESIGN.md through `scale_colour_manual()`.

### Quarto (paper and session report)

- Use the same `theme_blink()` for every figure, so the paper matches the dashboard.
- Fonts: Inter for the text, Atkinson Hyperlegible for headings, Roboto Mono for numbers in tables.
- Tables: three rules (top, under the header, bottom); numbers right-aligned in Roboto Mono.

## 6. Changing the design

Change `blink.pen`, export the changed stills, update DESIGN.md, and open a pull request with before-and-after pictures (RULES.md §2). A change to the look is a team decision.
