# Blink — The Project Plan
*"Every alert is a statistical decision."*

> **New here?** Read the [Project Summary](PROJECT_SUMMARY.md) first. Any word you don't know is explained in the [Glossary](glossary.md). This plan keeps its section numbers (§1, §2, …) because other documents refer to them.

## Context

- **What the university asks for** (the [brief](reference/university-brief.pdf)): a driver monitor that runs on a laptop with a webcam. It must:
  - detect six states (Normal, Drowsy, Distracted, Using Phone, Eating, Drinking)
  - show warnings and optionally play a sound
  - save every event
  - analyse the saved data with statistics
- **The course rule:** R must do the statistics and the maths.
- **What we decided:** a team of 3–4, no fixed deadline, Python for the live detection and R for the analysis, and a study with both acted behaviours and real tiredness.
- **Where we started:** an earlier ChatGPT plan ("SENTINEL AI", kept in `docs/reference/`) had good ideas: personal set-up, alert replay, a testing lab, Challenge Mode. Its weakness: the detector still used hand-picked cut-off numbers, R only drew charts at the end, and drowsiness was only ever acted.
- **Our upgrade:** most teams will build "webcam + one fixed cut-off + a few charts". We build a system where:
  - **every decision comes from a statistical model calculated in R**
  - every confidence number is **trustworthy**
  - the detector is **tested against real tiredness** in a fair, pre-planned experiment

  That makes it an Advanced Statistics project, not just a computer-vision demo.

### The boundary rule: how Python and R share the work

> **Python measures, R decides how to decide.**
> - **Python** turns the camera image into numbers: eye openness, mouth opening, head angle, where the hands and objects are. Then it applies the rules.
> - **R** calculates every rule from data: every cut-off, every model weight, every probability adjustment. It saves them all in one file, `models/params_vX.json`, which Python loads. Python never makes up a number.

This keeps the app fast and follows the course rule. It is also a strong answer in the presentation: "There isn't a single hand-picked number in our app. Everything came from R."

---

## 1. The 8 features that make us stand out

Each feature has a short name used in all our documents ([requirements.md](requirements.md)).

| # | Name | Feature, in plain words | New or improved | Why it matters |
|---|---|---|---|---|
| P1 | `STAT-MODELS` | **Statistical detectors.** The rules come from models fitted in R: a two-curve model of each person's eye openness, a "how unusual is this head position" score, a running-total alarm for slow drift (CUSUM), a probability model for the six states, and time smoothing (HMM) | New | Replaces guessed numbers with models, which is the heart of a statistics course |
| P2 | `CONFIDENCE` | **Trustworthy confidence.** The confidence number is adjusted so "80%" really means right 80% of the time; shown with a reliability chart and a Brier score | New | Makes the brief's "Confidence" column actually mean something |
| P3 | `FATIGUE-STUDY` | **Real tiredness.** A boring 25-minute drive video, sleepiness ratings every 5 minutes (KSS), and a reaction test (PVT) before and after | New | Nobody else checks their drowsiness detector against real sleepiness |
| P4 | `EXPERIMENT` | **A fair, pre-planned experiment.** The analysis is written down in advance; behaviour order is shuffled fairly (Latin square); results come with honest uncertainty | Improved | Proves how reliable the system is |
| P5 | `SIMULATOR` | **Fake drivers with known answers** in R, to test every analysis and work out how many volunteers we need | New | Justifies the sample size and checks our code before real data exist |
| P6 | `CALIBRATION` | **Personal set-up.** 30 seconds to learn each person's eyes and head position; the cut-off is where their "open" and "closed" curves cross | Improved | A principled personal threshold instead of a rule of thumb |
| P7 | `BLACK-BOX` | **Explainable alerts.** Replay the evidence behind any warning; one-click report for each session | Improved | Every alert can be checked |
| P8 | `CHALLENGE` | **Professor Challenge Mode.** The professor tests the system live, and an accuracy curve updates after each try | Improved | An unforgettable demo moment |

All seven ideas from the ChatGPT plan still have a home. Smarter alerts are part of P1 and P7. "State transitions" became the HMM smoothing in P1. "Predicting risk ahead" is an optional extra (§9).

---

## 2. How the system fits together

```
 Webcam ──► BLINK LIVE  (Python app, live, ~15–30 images per second)
            ├─ Read camera images, with exact timestamps
            ├─ Face points (MediaPipe, 478 points) → eye openness (EAR), mouth (MAR),
            │    where the eyes look, head angle
            ├─ Hand points (MediaPipe) → how close the hands are to the mouth and ear
            ├─ Objects (YOLO, about 5 times a second): phone, cup, bottle, food
            ├─ Detection engine: applies R's rules from the params file
            │    → a probability for each of the six states
            ├─ Warnings that escalate calmly (INFO → WARNING → CRITICAL), with optional sound
            ├─ Study tools: personal set-up, reaction test, sleepiness prompt, Challenge Mode
            └─ Saves everything to the database (~10 rows per second)
                         │                                 ▲
                         ▼                                 │ params file (models/params_vX.json)
            ┌──────────────── R  "BLINK LAB" ─────────────┴───────────┐
            │ blinkstats (our R package): reads the database           │
            │  → trains the models → writes the params file            │
            │  → runs every analysis the brief asks for                │
            │  → runs the study analysis and the simulator             │
            │ Shiny dashboard: live view, refreshed every second       │
            │ Quarto: the paper, a report per session, a project site  │
            └───────────────────────────────────────────────────────────┘
```

**Tools.**
- **Python 3.11:** OpenCV (camera), MediaPipe (face and hand points), Ultralytics YOLO (objects), PySide6 (the window), SQLite (the database).
- **R 4.4+:** tidyverse, DBI/RSQLite (reading the database), mclust (mixture models), qcc (CUSUM), nnet and ranger (classifiers), depmixS4 (HMM), yardstick and pROC (accuracy), boot (bootstrap), lme4, ordinal and mgcv (mixed models and smooth curves), survival, rmcorr, irr (annotator agreement), fitdistrplus, DALEX, simr, shiny, bslib, plotly, quarto, renv, testthat.

**Why the live dashboard is in R (Shiny):** the brief's optional "real-time dashboard" then runs in R too. It reads the database every second and shows R statistics updating live, next to the Python camera window.

Full design: [Architecture](04-design/18-software-architecture-document.md).

---

## 3. How each behaviour is detected

Python measures; R fitted the rule. Every number in the right-hand column comes from R, not from us guessing.

| Behaviour | What Python measures | How the decision is made (rule fitted in R) |
|---|---|---|
| **Drowsy** | Eye openness (EAR) for both eyes; blinks and how long they last; PERCLOS (share of the last minute with eyes mostly closed); yawns (mouth opening, MAR); head dropping | (a) **Personal cut-off:** a two-curve model (Gaussian mixture) of this person's eye openness; the cut-off is where the "open" and "closed" curves cross. (b) **Slow-drift alarm (CUSUM):** a running total of how much more closed the eyes are than normal, with its limit set for about one false alarm per hour. (c) A model combining PERCLOS, yawns and blink length |
| **Distracted** | Head angles (yaw, pitch, roll) and where the eyes look (iris position) | **How unusual is this head position for *you*?** (Mahalanobis distance from your normal forward position.) Alarm when it passes a standard cut-off (χ², 1% false-alarm rate) for longer than a duration fitted from data |
| **Using Phone** | Phone seen by YOLO; phone overlapping a hand; hand near the ear or face; head tilted down | A probability model (multinomial logistic regression), compared against a random forest, trained in R on our own labelled recordings |
| **Eating** | Food seen; hand-to-mouth distance over time; chewing rhythm in the mouth opening | Same model |
| **Drinking** | Cup or bottle seen; object near the mouth; head tilted back | Same model |
| **Normal** | Everything else, with the face clearly visible | Default. Never used when the face is hidden: that is `Unknown` |

**Smoothing over time (HMM).** Behaviours last for seconds, not single frames. A hidden Markov model, with "how likely is one state to follow another" estimated in R, smooths the probabilities so the label doesn't flicker. The smoothed probability is the confidence we save.

**Trustworthy confidence.** R adjusts the probabilities (Platt scaling or isotonic regression) so "0.88" really means right about 88% of the time. We prove it with a reliability chart and a Brier score.

**Two things at once.** If someone is distracted *and* on the phone, both are saved. The screen shows one main state, by a fixed priority: Drowsy > Using Phone > Distracted > Drinking > Eating > Normal. If the face is hidden, the state is `Unknown`, never Normal.

**The 30-second personal set-up:**
1. Look forward.
2. Blink normally.
3. Close your eyes for 3 seconds.
4. Look at the left mirror, the right mirror, and down at a "phone".

R fits the personal curves, checks the quality (enough clear samples), and saves the result.

> *Later refinement (proposed in the design, [ADR-011](adr/ADR-011-layered-detection-pipeline.md)):* these pieces are combined into one pipeline. Personal measurements feed one six-state probability model, which is then smoothed, adjusted and turned into events. Details: [Statistical Methods](04-design/23-statistical-methods-specification.md).

---

## 4. What we save (the database)

| Table | What's in it |
|---|---|
| `participants` | Code (P01, P02…), glasses yes/no, consent given. **No names.** |
| `sessions` | One row per recording: who, what type (calibration, training, staged, fatigue, challenge), lighting, camera angle, start and end time, which params version |
| `observations` | About 10 rows per second: eye openness, mouth, head angles, gaze, hand and object distances, the six probabilities, the main state, how visible the face was, the alert level |
| `events` | One row per episode: behaviour, start, end, how long, highest probability, the reason, the evidence values, params version |
| `alerts` | Each warning: how serious, when on and off, acknowledged or not, sound played or not |
| `trials` | Each prompted behaviour: what was asked, what two annotators saw, the agreed label, start and end |
| `kss`, `pvt` | Sleepiness ratings and reaction times |
| `calibrations` | Each person's fitted set-up values |

The brief's 7-column table is produced directly from `events`, so we meet the brief exactly. Missing values are left empty (NULL), never written as 0. No video is saved by default.

Full details, with a diagram: [Database design](04-design/20-database-design.md).

---

## 5. The statistics (the heart of the project)

### 5A. What the brief asks for, done properly

| The brief asks for | How we do it |
|---|---|
| How often, and what share, for each behaviour | Count episodes **and** share of visible time, with confidence intervals; a test of whether the behaviours appear as often as planned |
| Number and length of drowsy and distracted episodes per session | Count episodes properly (not frames); fit and compare shapes for how long they last; median length with an uncertainty range |
| How often phone, eating and drinking happen | Episodes per hour of visible time, with confidence intervals |
| When risky behaviour happens | Minute-by-minute heat map; a smooth curve of risk over the session (GAM) |
| Confidence for each behaviour | Distribution plots; a test of whether they differ; a reliability chart |
| Compare sessions | A count model that adjusts for session length (negative binomial), giving "X times more often" with an interval |
| Accuracy, precision, recall, confusion matrix | Per trial (not per frame), for each behaviour, with uncertainty computed by re-sampling **people** |

### 5B. The advanced analyses (our upgrade)

1. **Personal vs fixed cut-off:** are personal thresholds better? Compared on exactly the same trials (McNemar and DeLong tests), plus the difference in false alarms per hour with an interval.
2. **Effect of conditions:** does accuracy drop in dim light, at side angles or with glasses? A mixed-effects model that gives each person their own baseline.
3. **Which model is best** for phone, eating and drinking: logistic regression vs random forest, tested by leaving one person out at a time.
4. **Do our annotators agree?** Cohen's kappa, to show our "true labels" are trustworthy.
5. **Real tiredness:**
   - Does eye closure (PERCLOS) go with feeling sleepy (KSS) *within* each person?
   - Does eye closure rise during the boring drive?
   - Do reactions get slower after the drive, and is that linked to detected drowsiness?
   - How long until the first drowsy episode?
6. **Blinks:** do blinks arrive at random (like a Poisson process)? Does blink rate change with sleepiness?
7. **Alarm design:** how the CUSUM limit trades fast detection against false alarms, checked by simulation.

### 5C. The driver simulator

`simulate_session()` in R creates realistic fake sessions (eye openness, head angle and so on) where we **know the true behaviour at every moment**. We use it to:
- **test our code:** every analysis must give the known right answer on fake data
- **plan the study:** simulate it many times to find how many volunteers we need, e.g. to detect a 30% drop in false alarms with an 80% chance (power analysis)
- **check our models:** fitting a model to fake data should recover the true values
- **demo the dashboard** before we have real data

The first version already exists: `r/blinkstats/R/simulate.R`.

Full study analysis: [Analysis plan](05-research/28-statistical-analysis-plan.md). Every method's maths: [Statistical Methods](04-design/23-statistical-methods-specification.md).

---

## 6. The study

**We write the analysis plan before the main study** (pre-registration): the hypotheses, the measures, the tests, and the number of volunteers from the simulator. Professors value this, because it shows we didn't pick the analysis after seeing the results.

**What we test (hypotheses):**
- **H1:** personal cut-offs give fewer false drowsiness alarms per hour than one fixed cut-off for everyone, without missing noticeably more real drowsiness.
- **H2:** within each person, more eye closure (PERCLOS) goes with feeling sleepier (KSS).
- **H3:** people with more detected drowsy time get slower on the reaction test after the drive.
- **H4** (exploratory): accuracy is lower in dim light and with glasses.

**Who:**
- **Group T** (training, ~6 people) only teaches the system.
- **Group E** (evaluation, ~10–12 people, the number set by the power analysis) only tests it.
- Nobody is in both, so the test is fair.

**What a Group E volunteer does** (~45–55 minutes, seated, no driving):
1. Consent, get a code, 3-minute reaction test.
2. 30-second personal set-up.
3. **Acted behaviours:** each of the six behaviours, in a fairly shuffled order (Latin square), under bright and dim light and two camera angles. The app says "Now: drink from the bottle" and records the start and end.
4. **Boring drive:** 25 minutes of a calm motorway video, ideally after lunch. A sleepiness rating (1–9) every 5 minutes.
5. Reaction test again.

> *Proposed update ([OQ-18](00-open-questions.md)):* to cover every light and camera combination for every person, the acted part becomes 4 rounds × 6 behaviours = 24 trials, making sessions about 55 minutes. Details: [Study Protocol](05-research/27-study-protocol.md).

**True labels:** each trial's window comes from the app's prompt. Two team members label what really happened, and we report how well they agree (kappa).

**Ethics:** information sheet and consent form, codes instead of names, no video by default, the right to stop at any time, seated only. Blink is a student prototype, not a safety device.

---

## 7. The screens

**Blink Live (Python window):**
- the camera picture with optional face and hand points drawn on it
- a big state card (green, amber or red) with probability bars for all six states
- small live charts of eye openness and head angle
- a warning banner that escalates, with sound and an acknowledge button
- tabs for set-up, reaction test, study runner, sleepiness prompt and Challenge Mode
- an event list: click an event to open its Black Box replay

**Blink Lab (R Shiny dashboard):**
1. *Live:* current state, probabilities, events, warnings (updates every second)
2. *Sessions:* every analysis the brief asks for, with filters
3. *Black Box:* replay of any event: the 10 seconds before and after, the thresholds, and the reason
4. *Model Lab:* ROC curves, confusion matrices with intervals, reliability chart, personal vs fixed, which measurements matter most
5. *Fatigue Study:* eye closure vs sleepiness, reaction test before and after, time to first drowsy episode, risk over time
6. *Simulator:* move sliders to change the fake drivers and watch how many volunteers we'd need
7. *Challenge:* the live scoreboard and accuracy curve

**Quarto:** the research paper; a "trip report" PDF for each session; a project website with everything.

Wireframes: [UI/UX design](04-design/24-ui-ux-design-specification.md).

---

## 8. Professor Challenge Mode (the demo highlight)

The professor picks any behaviour and acts it out. Blink makes its guess, and the operator types in what the professor really did. After each try, R updates:
- the confusion matrix and an **exact** confidence interval (Clopper–Pearson), which stays honest even with only a few tries
- a **Bayesian accuracy curve** (Beta-binomial) that starts wide and gets narrower after every try. It can start from what our study found, to show "our study predicted this; let's see if your tries agree".

## 9. Optional extras (only if there's time)

1. **Predicting risk ahead:** estimate the chance of a drowsy episode in the next 15 seconds from the last few seconds.
2. **Automatic change detection** (Bayesian changepoint) as an alternative to CUSUM, compared head to head.
3. **Behaviour fingerprint:** the mix of states per session and how they follow each other.
4. **A simple driving game** instead of the video, for more realism.
5. **Pre-training on public datasets** (State Farm, RLDD), and checking how well that carries over to our webcam.
6. **Micro-sleep detection** from the rhythm of head nodding.

---

## 10. Folder structure

```
AdvStatisticsProject/
  README.md                    setup, how to run, demo, disclaimer
  docs/                        all documents (start at docs/README.md)
  python_app/
    main.py
    capture.py                 the camera
    vision/                    face, hands, objects, measurements
    engine/                    params loader, detectors, HMM smoothing, alerts
    study/                     set-up, reaction test, sleepiness, study runner, challenge
    storage/                   database, schema, CSV export
    ui/                        the windows
    tests/
  r/
    blinkstats/                our R package (ingest, simulate, calibrate, train,
                               export params, analyses, evaluation, fatigue)
    shiny/                     Blink Lab
    quarto/                    paper, trip report, website
  models/params_vX.json        R → Python handover (versioned)
  data/                        the database (never on GitHub), fake data, test files
```

---

## 11. The phases (in the order things depend on each other)

| Phase | Goal | Done when |
|---|---|---|
| **0. Setup** | Repository, Python and R environments, database design, roles, draft consent forms | Camera opens, empty database created, R can read it |
| **1. Sensing MVP** | Face, hand and object measurements; simple placeholder rules for all six states; events; a basic warning; saving to the database; the brief's CSV | All six behaviours tried live; brief CSV produced |
| **2. R foundation** | The R package reads the data and runs **every analysis the brief asks for**; the simulator; tests; dashboard version 1 on fake data | Every brief analysis works on fake and real logs |
| **3. Training data** | Group T sessions with labelled trials; R fits all the models → `params_v1.json` | Leave-one-person-out results; Python loads the params file |
| **4. Statistical engine** | Python uses the R rules; HMM smoothing; set-up wizard; calm alerts; Black Box; study tools | Live probability bars; no hand-picked numbers left in Python |
| **5. Pre-registration + power** | Simulator decides the number of volunteers; params frozen; analysis plan written | Analysis plan agreed before Group E starts |
| **6. Main study** | Group E sessions (acted + fatigue); two annotators | Complete database; kappa computed |
| **7. Analysis & outputs** | All the advanced analyses; dashboard complete; paper, reports, website | The whole paper rebuilds with one `quarto render` |
| **8. Challenge & demo** | Challenge Mode with the accuracy curve; rehearsals; backup replay mode | Two full dry runs; backup ready |

Phases 1 and 2 run at the same time: Python people build sensing while R people build analyses on simulated data. Detailed tasks and effort: [Work breakdown](02-planning/07-work-breakdown-structure.md).

## 12. Team roles (4 people)

- **Vision lead:** face and hand points, object detection, measurements, speed.
- **App lead:** the desktop window, detection engine, HMM smoothing, alerts, database, study tools (reaction test, sleepiness prompt, Challenge Mode).
- **Statistics lead:** the R package, model training, probability adjustment, advanced analyses, simulator, power analysis.
- **Research & reporting lead:** study protocol, pre-registration, consent, recruiting, labelling, dashboard, paper and website, demo script.

With 3 people, one person takes both App and Vision. The Statistics lead owns writing the params file and the App lead owns reading it; the file's format is the agreement between them. Who does what for every deliverable: [RACI table](01-initiation/04-stakeholder-register.md#3-raci-matrix).

## 13. The 10-minute demo

1. **Hook (0:45):** "Every decision you're about to see was calculated in R."
2. **Personal set-up (1:00):** a volunteer does the 30-second set-up; the dashboard shows their two curves appear.
3. **Live six behaviours (2:00):** the probability bars move; one calm escalating warning, no constant beeping.
4. **Black Box (1:00):** click the alert to see the evidence and the threshold it crossed.
5. **The science (2:30):** personal vs fixed results, reliability chart, eye closure vs sleepiness, reaction-test effect, time to first drowsy episode.
6. **Challenge Mode (2:00):** the professor tests it, and the accuracy curve updates live.
7. **Close (0:45):** one-click trip report, then our limits and next steps.

Full script and backup plans: [Demo plan](07-delivery/38-demo-plan.md).

## 14. How we check everything works

- **Python:** tests on hand-made face points with known answers (eye openness, mouth, head angle). The Python HMM smoothing must match R's to within 0.000001. Episodes are never double-counted. A check confirms no numbers are hard-coded outside the params loader.
- **R:** tests on simulated data with known answers: counts, lengths and rates exact; fitted models recover the true values; 95% intervals contain the truth about 95% of the time.
- **Whole system:** run a session in Python → database → R analysis → params file → Python reloads it. Plus the 16 acceptance checks (camera unplugged, face hidden → Unknown, phone on the desk is not phone use, and so on).
- **Speed:** at least 15 images per second on the demo laptop; warning delay measured.
- **Reproducible:** on a fresh computer, install the packages and run `quarto render`, and every figure is rebuilt from the data.

Full test plan: [Master Test Plan](06-verification/33-master-test-plan.md).

## 15. First steps

1. Set up the folders, the database design, the Python requirements, the R package skeleton and the R environment. *(Done.)*
2. Python: camera and face measurements (eye openness, mouth, head angle, gaze), saved to the database 10 times a second.
3. R: read the database, extend the simulator, and run the first brief analyses on fake data, so the statistics people can start on day one alongside the camera people.
