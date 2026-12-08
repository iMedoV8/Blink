# Requirements

Everything Blink must do. Each requirement has a **short name** in capitals (such as `DROWSINESS`). We use these names everywhere: in specs, in test names (`test_drowsiness_...` in Python, `test_that("DROWSINESS: ...")` in R) and in the other documents. The tests that prove each one are listed in [testing.md](testing.md).

A spec never rewords a requirement. If a task needs something missing or unclear here, stop and ask the team; record the answer in [decisions.md](decisions.md).

**Status:** simplified 2026-11-25 ([D-009](decisions.md)); confirmed by the team 2026-11-26.

## 1. Required by the university brief

| Name | What it means | Done when |
|---|---|---|
| MONITORING | Watch the driver live through the laptop webcam. The operator starts and stops a session. | A session starts and the live view shows the state within 10 seconds. |
| DROWSINESS | Notice sleepiness: eyes closed too long (using eye openness, EAR). | Closing the eyes for a few seconds gives a Drowsy warning; a normal blink does not. |
| DISTRACTION | Notice when the head turns away from the road for too long. | Looking at a side marker gives one Distracted event that ends when you look back. |
| PHONE | Notice phone **use** (at the ear or looked at), not just a phone in view. | Phone at the ear gives Using Phone; a phone lying on the desk does not. |
| EATING | Notice eating, when the camera can see it. | A bite of a snack gives Eating, or the miss is explained with the measured rate. |
| DRINKING | Notice drinking, when the camera can see it. | A sip from a bottle gives Drinking, or the miss is explained with the measured rate. |
| CLASSIFY | At every moment, give one of the six states, or `Unknown` when the face is not visible. | Covering the face shows `Unknown`, never `Normal`. |
| SCREEN-WARNING | Show a clear warning on screen when a risky behaviour is detected. | The banner appears and escalates calmly (INFO → WARNING → CRITICAL). |
| SOUND-ALERT | Optionally play a warning sound. | The sound plays for serious warnings and can be muted. |
| EVENT-LOG | Save every event: session, time, behaviour, eye openness, head pose, confidence, alert (the brief's 7-column table). | The CSV export has the brief's seven fields plus `Timestamp_UTC` ([D-022](decisions.md)). |
| ANALYSIS | Analyse the saved data in R: how often and what share of time for each behaviour; number and length of drowsy and distracted episodes; how often phone, eating, drinking happen; when risky behaviour happens; confidence per behaviour; comparing sessions. | Every analysis appears in the dashboard and the paper, computed in R, with intervals. |
| ACCURACY | Measure accuracy, precision, recall and a confusion matrix on labelled data. | Present, per trial, tested on people the model never saw, with intervals. |
| DASHBOARD | A live screen with the current state, the history and whether a warning is on. | The Shiny Live tab updates within about a second. |
| CONDITIONS | Test in different lighting, camera positions and movements; say honestly where eating and drinking fail. | Accuracy per lighting level is reported, plus a short limitations list. |
| SAFETY | Software only, on the laptop. A student prototype that must not distract a real driver or replace safe driving. | A disclaimer at start-up; all testing seated; no network use. |

## 2. Our extra features (light versions)

| Name | What it means | Done when |
|---|---|---|
| STAT-MODELS | **No guessed numbers.** Every cut-off and model weight the app uses is calculated in R and saved in `models/params_vN.json`; Python only applies them. | The app shows the params version; the numbers come from an R script anyone can re-run. |
| CONFIDENCE | **A confidence you can check.** The confidence is the model's probability, and R shows whether "80%" really means right about 80% of the time (reliability chart, Brier score). | Reliability chart and Brier score on left-out people in the paper. |
| FATIGUE-STUDY | **Real tiredness, not only acting.** Volunteers watch a boring 15-minute drive video and rate their sleepiness (KSS) every 5 minutes. | The paper reports whether eye closure rises with sleepiness, whatever the result. |
| EXPERIMENT | **A fair test.** The analysis plan is written and tagged before the sessions; every person is tested on a model trained without them (leave-one-person-out). | Tag `prereg-v1.0` dated before the first session; accuracy from leave-one-person-out. |
| SIMULATOR | **Fake drivers with known answers.** R makes realistic fake sessions to test every analysis before real data exist, and to show how precise our results will be with our number of volunteers. | Every R analysis has a test on simulated data; the precision table is in [statistics.md](statistics.md). |
| CALIBRATION | **Fitted to each person.** A 23-second set-up learns each driver's own eye openness and normal head position. | A new person completes the set-up and their personal threshold is shown. |
| BLACK-BOX | **Every alert can be explained.** Pick any event to see the 20 seconds of measurements around it; a one-click report per session. | The dashboard shows the event's chart; the session report renders. |
| CHALLENGE | **The professor can test it live.** The professor acts out behaviours; the system is scored live with an honest uncertainty range. | Each try updates the score, its exact interval and the accuracy curve. |

## 3. Speed targets (our goals, not yet measured)

| Name | What we measure | Goal |
|---|---|---|
| SPEED-FPS | Camera frames processed per second on the demo laptop | 15 or more |
| SPEED-ALERT | Time from the moment the event rule is met to when the first INFO banner is visible | Under 1 second |
