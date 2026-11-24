# Requirements

This is the list of everything Blink must do. Each requirement has a **short name** in capitals (such as `DROWSINESS` or `DASHBOARD`). We use these names everywhere: in specs, in tests, and in the other documents. If you see a name like `DROWSINESS-3`, that is detail number 3 of the `DROWSINESS` requirement, spelled out in the [SRS](03-requirements/13-software-requirements-specification.md).

**How the names are used**
- A test says which requirement it checks in its name: `test_event_log_...` in Python, `test_that("ANALYSIS: ...")` in R.
- Test cases are named after the requirement too: `TEST-DROWSINESS-2` is the second test for `DROWSINESS` ([Test Cases](06-verification/34-test-case-specification.md)).
- A spec never rewords a requirement. If a task needs something that is missing or unclear here, the task stops and the team decides. Record the decision in [decisions.md](decisions.md).

**Where they come from**
- *From the brief:* the university's project brief ([reference/university-brief.pdf](reference/university-brief.pdf)).
- *Our extra features:* the ideas that make Blink stand out ([PROJECT_PLAN.md](PROJECT_PLAN.md) §1).
- *Speed targets:* our own goals; nothing has been measured yet.

**Status:** drafted 2026-11-23; the team has not confirmed it yet.

## 1. Required by the brief

| Name | What it means | Brief |
|---|---|---|
| MONITORING | Watch the driver live through a webcam plugged into the laptop. An operator can start and stop a recording session. | p.1, objective 1 |
| DROWSINESS | Notice sleepiness: eyes closed for too long, or blinking too much. We measure eye openness with the EAR (eye aspect ratio, see the [Glossary](glossary.md)). | p.1, objective 2 |
| DISTRACTION | Notice when the driver turns their head or looks away from the road for too long. | p.1, objective 3 |
| PHONE | Notice when the driver is using a phone (holding it to the ear or looking down at it), not just when a phone is visible. | p.1, objective 4 |
| EATING | Notice eating, when the camera can see it. | p.1, objective 5 |
| DRINKING | Notice drinking, when the camera can see it. | p.1, objective 5 |
| CLASSIFY | At every moment, say which of the six states the driver is in: Normal, Drowsy, Distracted, Using Phone, Eating, Drinking. | p.2, objective 6 |
| SCREEN-WARNING | Show a clear warning on the screen when a risky behaviour is detected. | p.2, objective 7 |
| SOUND-ALERT | Optionally play a warning sound. | p.1–2 |
| EVENT-LOG | Save every detected event: when it happened, what it was, how sure the system was, and which session. The brief gives a 7-column table for this: Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert. | p.2, objective 8 and table |
| ANALYSIS | Analyse the saved data statistically: how often each behaviour happens and what share of time; how many drowsy and distracted episodes per session and how long they last; how often phone, eating and drinking happen; at what times risky behaviour happens most; how confident the system was for each behaviour; how sessions compare. | p.2, "Expected Analysis" |
| ACCURACY | Measure how often the system is right, against labelled test data: accuracy, precision, recall and a confusion matrix (all explained in the [Glossary](glossary.md)). | p.3 |
| DASHBOARD | Optional: a live screen showing the current state, the behaviour detected, the event history and whether a warning is on. | p.3 |
| CONDITIONS | Test in different lighting, camera positions and driver movements, and write down honestly where eating and drinking detection fails. | p.3, implementation notes |
| SAFETY | Software only, on the laptop itself. It is a student prototype: it must not distract a real driver or replace safe driving. | p.1 and p.3 |

## 2. Our extra features (what makes us stand out)

| Name | What it means | Plan |
|---|---|---|
| STAT-MODELS | **No guessed numbers.** Every threshold and rule the detector uses is calculated from data by statistical models in R, saved in one file (`models/params_vX.json`), and loaded by the Python app. | §1, §3 |
| CONFIDENCE | **A confidence you can trust.** When the system says it is 80% sure, it is right about 80% of the time. We prove this with a reliability diagram and a Brier score ([Glossary](glossary.md)). | §1, §3 |
| FATIGUE-STUDY | **Real tiredness, not only acting.** Volunteers watch a boring 25-minute drive video while rating how sleepy they feel (KSS), and do a short reaction-time test (PVT) before and after. | §1, §6 |
| EXPERIMENT | **A fair experiment.** We write down the analysis before collecting the main data (pre-registration), and test only on people whose data were never used to train the system. | §1, §5B, §6 |
| SIMULATOR | **Fake drivers with known answers.** R generates realistic made-up sessions so we can check every analysis before real data exist, and work out how many volunteers we need (power analysis). | §1, §5C |
| CALIBRATION | **Fitted to each person.** A 30-second set-up learns each driver's own eye openness and normal head position, so the thresholds fit them. | §1, §3 |
| BLACK-BOX | **Every alert explains itself.** Click any warning to replay the 20 seconds of evidence behind it; get a one-click report for each session. | §1, §7 |
| CHALLENGE | **The professor can test it.** The professor acts out behaviours, and the screen scores the system live with an honest uncertainty range. | §1, §8 |

## 3. Speed targets (our goals, not yet measured)

| Name | What we measure | Goal |
|---|---|---|
| SPEED-FPS | How many camera frames per second the live app processes on the demo laptop | 15 or more |
| SPEED-ALERT | Time from the moment the evidence crosses a threshold to the warning appearing on screen | Under half a second in 95% of cases |
| SPEED-DASHBOARD | How quickly the live dashboard shows new data | Within 1 second |
| SPEED-REPORT | How long it takes to rebuild the whole paper and all reports from the data | Under 5 minutes |
