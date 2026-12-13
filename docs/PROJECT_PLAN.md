# Blink — The Project Plan
*"Every alert is a statistical decision."*

> **New here?** This page is the whole project. Words you don't know are in the [Glossary](glossary.md). Ready to build? Go to the [build guide](guide/start-here.md).

## In one minute

- **What:** a laptop webcam watches a (seated) driver and detects six states: **Normal, Drowsy, Distracted, Using Phone, Eating, Drinking**. It warns on screen (and with a sound), saves every event, and the saved data is analysed with statistics in R.
- **Why it stands out:** most teams build "webcam + one guessed cut-off + a few charts". In Blink, **every number the detector uses is calculated in R from data**, each driver gets a **personal set-up**, the confidence is **checked**, and we test it on **real tiredness** in a **fair, pre-planned** small study.
- **Who:** a team of 3–4 students, no fixed deadline ([D-004](decisions.md)).
- **How:** Python runs the live app; R does every statistic and writes the numbers the app uses.

### The boundary rule: how Python and R share the work

> **Python measures, R decides how to decide** ([D-002](decisions.md)).
> - **Python** turns each camera image into numbers (eye openness, mouth opening, head angle, hands, objects) and applies R's rules.
> - **R** calculates every rule from data and saves them in one file, `models/params_vN.json`, which Python loads. Python never makes up a number.

In the presentation: "There isn't a single hand-picked number in our app. Everything came from R."

---

## 1. Features

**Required by the brief** (details in [requirements.md](requirements.md)): live monitoring, the six behaviours, a warning on screen and an optional sound, an event log in the brief's 7-column format, the statistical analysis, accuracy measures, an optional live dashboard, testing in different conditions, and safety.

**Our eight extras, in their simple form** ([D-009](decisions.md)):

| Name | In plain words |
|---|---|
| `STAT-MODELS` | One statistical model, fitted in R, decides the state. Python only applies its numbers. |
| `CONFIDENCE` | The confidence shown is the model's probability, and we **check** in R that "80%" means right about 80% of the time. |
| `FATIGUE-STUDY` | Volunteers watch a boring 15-minute drive and rate their sleepiness every 5 minutes. Does eye closure rise with sleepiness? |
| `EXPERIMENT` | The analysis plan is written before the sessions, and each person is tested on a model that never saw them. |
| `SIMULATOR` | Fake drivers with known answers, made in R, test every analysis before real data exist. |
| `CALIBRATION` | A 23-second personal set-up learns each driver's own eye openness and normal head position. |
| `BLACK-BOX` | Pick any warning to see the 20 seconds of measurements behind it; a one-click report per session. |
| `CHALLENGE` | The professor acts out behaviours and the system is scored live, with an honest uncertainty range. |

## 2. How it fits together

```mermaid
flowchart LR
  CAM[Webcam] --> LIVE
  subgraph LIVE[Blink Live - Python]
    M[Measure: eyes, mouth,<br/>head, hands, objects]
    D[Decide with R's model:<br/>six probabilities, events]
    W[Window: state,<br/>warnings, sound]
    M --> D --> W
  end
  D -->|saves| DB[(data/blink.sqlite)]
  DB -->|reads| R
  subgraph R[Blink Lab - R]
    S[blinkstats package:<br/>set-up, model, analyses]
    SH[Shiny dashboard,<br/>Quarto paper]
    S --> SH
  end
  S -->|writes| P[models/params_vN.json]
  P -->|reads| D
```

**Tools:** Python 3.11 with OpenCV (camera), MediaPipe (face and hand points), YOLO (objects), PySide6 (the window), SQLite (the database). R 4.4+ with a small set of packages (mclust, nnet, rmcorr, ggplot2, shiny, quarto). Full design: [design.md](design.md).

## 3. How each behaviour is detected

1. **Personal set-up (23 seconds):** look forward, blink normally, close your eyes for 3 seconds. R fits this person's **eye-openness cut-off** (where their "open" and "closed" values separate, using a two-curve Gaussian mixture) and their **normal head position** (average and spread). If the set-up fails, the app uses the population values.
2. **Measure, every frame:** eye openness (EAR), mouth opening (MAR), head angles (yaw, pitch), how close the hands are to the mouth and the ear, and which object YOLO sees (phone, cup or bottle, food).
3. **Summarise, every second:** about ten features over the last second, such as "share of frames with eyes closed", "how far the head is turned compared with *your* normal", "closest hand to the ear", "phone score".
4. **Decide:** one **multinomial logistic model**, fitted in R on our recordings plus an outside dataset (DMD; [D-019](decisions.md)), turns the features into a probability for each of the six states. It is always tested on our own volunteers it never saw; a second outside dataset (UTA-RLDD) tests it on people filmed by someone else.
5. **Events and warnings:** an event opens when a risky state's probability stays above one cut-off and closes when it drops below a lower one (so it does not flicker). The warning escalates calmly with time. All these numbers come from R.
6. **Hidden face:** the state is `Unknown`, never `Normal`.

The maths, step by step: [statistics.md](statistics.md).

## 4. What we save

A local SQLite database: participants (codes only), sessions, about 10 measurement rows per second, events (one row per episode, with its warning), acted trials, sleepiness ratings, personal set-ups and Challenge tries. The brief's 7-column table comes straight from the events. Missing values are empty (NULL), never 0. **No video, no names.** Details: [design.md §3](design.md#3-the-database).

## 5. The statistics

- **What the brief asks:** counts and share of time per behaviour, number and length of episodes, rates per hour, when risky behaviour happens, confidence per behaviour, comparing sessions, and accuracy with a confusion matrix. Every result comes with a confidence interval, computed **per person or per session, never per frame**.
- **Our additions:** a fair accuracy estimate by **leave-one-person-out**; personal versus population cut-offs (**H1**); eye closure versus sleepiness within each person (**H2**); accuracy by lighting; a reliability chart for the confidence; Challenge Mode statistics.

Full list and methods: [statistics.md](statistics.md).

## 6. The study

**About 10–12 volunteers, one group, about 39 minutes each, seated, no driving** ([D-010](decisions.md), [D-021](decisions.md)):
1. The short agreement read out, and a code (P01, P02…).
2. The 23-second set-up.
3. **24 short acted trials:** each behaviour twice in bright light and twice in dim light, in random order; each lighting block starts with a 2-minute "just watch the road" Normal block, and half the volunteers start in dim light. The app prompts "Now: drink from the bottle" and records the start and end.
4. **A 15-minute boring drive video**, with a sleepiness rating (1–9) asked out loud every 5 minutes.
5. Thank you.

**Hypotheses:** **H1:** personal cut-offs give fewer false alarms than population cut-offs (one number per person, Wilcoxon signed-rank test). **H2:** within each person, more eye closure goes with feeling sleepier. Conditions (lighting) are explored without a formal test.

The agreement and the session script: [study.md](study.md).

## 7. The screens

- **Blink Live (Python window):** the camera picture, a big state card (green / amber / red), six probability bars, the warning banner with sound and an acknowledge button, the event list, and keyboard shortcuts for the set-up, the study prompts, sleepiness ratings and Challenge Mode.
- **Blink Lab (Shiny dashboard), three tabs:** **Live** (current state, updated every second), **Analysis** (every brief analysis, plus the Black Box chart of any event), **Results** (accuracy, reliability chart, personal vs population, fatigue, Challenge).
- **Quarto:** the paper, and a one-click report per session.

## 8. Professor Challenge Mode

The professor acts out any behaviour; Blink guesses; the operator presses the key for what really happened. After each try, R updates the score with an **exact confidence interval** (Clopper–Pearson) and a **Bayesian accuracy curve** that starts flat (no head start from our own results) and narrows with every try.

## 9. Optional extras (only if there is time)

Gaze direction (eyes looking away without turning the head); a simple driving game instead of the video; trying a random forest against the logistic model; predicting drowsiness a few seconds ahead.

## 10. Folder structure

```
README.md            setup and how to run
docs/                these documents; the build guide is in docs/guide/
python_app/          the live app (flat: main, camera, measures, vision, detector, storage, window, study) + tests/
r/blinkstats/        our R package: ingest, simulate, set-up, model, analyses, params export + tests
r/shiny/             Blink Lab
r/quarto/            paper and session report
models/              params_vN.json (R -> Python)
data/                blink.sqlite (never on GitHub)
```

## 11. The phases

| Phase | Goal | Done when |
|---|---|---|
| **0. Setup** | Laptops ready, roles chosen | `make check` passes on every laptop |
| **1. Live app v1** | Measurements, a first model from simulated data (`params_v0`), events, warnings, saving, the brief's CSV | All six behaviours tried live; CSV exported |
| **2. R foundation** | Every brief analysis on simulated data; dashboard v1 | Every analysis works on simulated data |
| **3. Set-up and study tools** | Personal set-up, trial prompts, sleepiness ratings; a pilot session with a team member | A full pilot session is saved correctly |
| **4. Analysis plan** | Written and tagged `prereg-v1.0` | Tag pushed before the first volunteer |
| **5. Study** | 10–12 sessions | All sessions saved; flagged trials noted |
| **6. Model and results** | R fits the final model (`params_v1`), leave-one-person-out accuracy, H1, H2, dashboard and paper | The paper rebuilds with one command |
| **7. Challenge and demo** | Challenge Mode, two rehearsals | Two full dry runs done |

Phases 1 and 2 run at the same time. Week-by-week plan and roles: [team-plan.md](team-plan.md).

## 12. Team roles

- **Vision lead:** camera, face and hand points, objects, measurements, speed; then the study screens (set-up, trial prompts, sleepiness ratings).
- **App lead:** the window, the detector (applying R's model), events, warnings, database, worker thread, Challenge Mode, replay.
- **Model lead (R):** features, personal set-up fit, the six-state model, params file, simulated database, fair accuracy, confidence check, H1.
- **Analysis lead (R):** the brief's analyses, fatigue (H2), conditions, Challenge statistics, the dashboard, session reports, the paper's results.

The non-coding jobs (recruiting, running sessions, the paper, the demo) are shared, each with a coordinator ([team-plan.md §1](team-plan.md#1-roles), [D-015](decisions.md)).

With three people, one person takes both Vision and App.

## 13. The 10-minute demo

1. **Hook:** "Every decision you're about to see was calculated in R."
2. **Personal set-up:** a volunteer does the 23-second set-up; their cut-off appears.
3. **Live behaviours:** the probability bars move; one calm warning, no constant beeping.
4. **Black Box:** pick the warning and see the evidence.
5. **The science:** accuracy on unseen people, personal vs population, the reliability chart, eye closure vs sleepiness.
6. **Challenge Mode:** the professor tests it; the accuracy curve updates live.
7. **Close:** the one-click session report; our limits.

**The talk as given ([spec 031](../specs/031-presentation/spec.md)):** an offline animated deck in `presentation/` (about 17 minutes; Ahmed, Yasmine, Ammar, Omar). Steps 2–5 are replays inside the deck with simulated numbers; the talk ends on a four-answer summary, and Challenge Mode (step 6) is an optional backup slide for a live demo if asked.

## 14. How we check it works

Python measurement code is tested on hand-made face points with known answers; R analyses are tested on simulated data with known answers; a smoke test runs fake measurements through the whole live chain into a test database; speed is measured on the demo laptop. Details: [testing.md](testing.md).
