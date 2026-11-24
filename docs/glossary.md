# Glossary: every concept explained simply

| | |
|---|---|
| Document ID | BLK-DOC-39 |
| Version | 0.3 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Statistics lead, Vision lead |
| Related | [requirements.md](requirements.md), [Project Summary](PROJECT_SUMMARY.md), [Literature Review](01-initiation/05-literature-review.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-23 | Drafted with Claude Code | First draft |
| 0.2 | 2026-11-24 | Drafted with Claude Code | Rewritten in plain language with examples; added the guide to names and codes |
| 0.3 | 2026-11-24 | Drafted with Claude Code | Terms introduced by the Implementation Guide (terminal, venv, commit, tag, fixture, thread, softmax, forward filter…) |

---

If a word in any Blink document is new to you, look it up here. Each entry says what it is, in plain words, and often gives a small example.

## 1. The six behaviours (always written exactly like this)

| Word | Plain meaning |
|---|---|
| **Normal** | Face visible, looking at the road, nothing risky going on. |
| **Drowsy** | Looks sleepy: eyes closed for a while, slow heavy blinks, yawning, head dropping. |
| **Distracted** | Head or eyes turned away from the road for too long (say, looking at a side mirror for 3 seconds). |
| **Using Phone** | Holding a phone and using it: at the ear or typing. A phone just lying on the desk does **not** count. |
| **Eating** | Bringing food to the mouth and chewing. |
| **Drinking** | Raising a cup or bottle to the mouth. |
| **Unknown** | The camera can't see the face well enough to tell. We never call this Normal, because "I couldn't see" is not the same as "everything was fine". |

## 2. How Blink is organised

| Word | Plain meaning |
|---|---|
| **Blink Live** | The Python desktop app: shows the camera, detects behaviours, shows warnings, saves data. |
| **blinkstats** | Our R package: all the statistics live here. |
| **Blink Lab** | The R Shiny dashboard: an interactive web page with live status and all our charts. |
| **Sensing** | The part of the app that turns camera images into numbers (eye openness, head angle, where the hands are). It only measures; it never decides. |
| **Detection engine** | The part that turns those numbers into a decision ("Drowsy") using the rules R calculated. |
| **Params file** (`params_vN.json`) | One file, written by R, holding every number the app needs (thresholds, model weights). "Params" is short for parameters. The **N** is its version: v1, v2… |
| **The boundary rule** (decision D-002) | *Python measures, R decides how to decide.* Python never contains a hand-picked threshold; every such number comes from R through the params file. |
| **UNCALIBRATED** | What the app shows when it has no valid params file. It still runs, but tells you plainly that its rules weren't fitted. |
| **Database** (SQLite) | One file (`data/blink.sqlite`) where Blink Live saves everything and R reads it. It never goes on GitHub. |
| **Brief export** | The brief's 7-column table (Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert), produced from the database. |
| **Spike** | A short throwaway experiment to answer one question before building, e.g. "is the laptop fast enough?" |

## 3. Study words

| Word | Plain meaning |
|---|---|
| **Session** | One recording of one person, from Start to Stop. |
| **Trial** | One short prompted behaviour in a session ("Now drink from the bottle", 10 seconds). Accuracy is measured per trial. |
| **Event** (or episode) | One continuous stretch of a risky behaviour, with a start and an end. A 3-second eye closure is **one** event, even though the camera saw 45 frames of it. |
| **Frame** | One image from the camera. The camera gives about 30 per second. |
| **Observation** | One saved row of measurements; we save about 10 per second. |
| **Valid time** | Time when the face was actually visible. We count "events per hour" using valid time only. |
| **Group T / Group E** | **T**raining people (their data teach the system) and **E**valuation people (their data only test it). Nobody is in both, so the test is fair. |
| **Ground truth** | What really happened in a trial, decided by people watching, not by the system. |
| **Annotator** | A team member who labels what really happened in each trial. Two annotators label independently, and their agreement is measured. |
| **Calibration** (personal) | The 30-second set-up where Blink learns this person's normal eye openness and head position. |
| **Calibration** (of probabilities) | Adjusting the system's confidence numbers so that "80% sure" really means right 80% of the time. The context tells you which calibration is meant. |
| **Staged block** | The part of a session where the person acts out each behaviour when asked. |
| **Fatigue block** | The 25-minute boring drive video, used to get real tiredness. |
| **Pre-registration** | Writing down exactly how we will analyse the data **before** we collect it, so we can't (even accidentally) pick the analysis that looks best afterwards. Ours is the [analysis plan](05-research/28-statistical-analysis-plan.md). |
| **Hypothesis (H1–H4)** | A claim the study tests. H1: personal thresholds cut false alarms. H2: eye closure goes with feeling sleepy. H3: more drowsiness goes with slower reactions. H4: accuracy drops in dim light, at side angles and with glasses. |
| **Latin square / Williams square** | A way to shuffle the order of the behaviours so each one appears in every position equally often across people. That way, "always drinking last" can't bias the results. |
| **Counterbalancing** | The general idea behind the Latin square: spread out order effects evenly. |
| **Pilot** | A small practice run before the real study. |
| **Ethics approval / DPIA** | The university's permission to study people. A DPIA (Data Protection Impact Assessment) is a form showing we protect people's personal data, here face measurements. |

## 4. What the camera measures

| Word | Plain meaning |
|---|---|
| **Landmarks** | Points that software finds on a face (478 of them) or a hand (21). We use their positions to measure things. |
| **EAR** (eye aspect ratio) | Eye height divided by eye width. About 0.3 when the eye is open, close to 0 when closed. One number per eye, every frame. |
| **MAR** (mouth aspect ratio) | The same idea for the mouth; it goes up when yawning or chewing. |
| **Blink** | The eye closes and opens again quickly, roughly a tenth to half a second. Normal, and not a sign of drowsiness on its own. |
| **PERCLOS** | "Percentage of eyelid closure": the share of the last minute the eyes were mostly closed. A well-known drowsiness measure. |
| **Yaw / pitch / roll** | How the head is turned: yaw = left–right (shaking "no"), pitch = up–down (nodding "yes"), roll = tilting towards a shoulder. Measured in degrees. |
| **Gaze ratio** | Where the eyes look inside the eye opening, from the position of the iris (the coloured part). |
| **YOLO** | A fast object-detection program that finds things like a phone, cup, bottle or sandwich in an image. |
| **MediaPipe** | Google's free software that finds the face and hand landmarks. |
| **KSS** (Karolinska Sleepiness Scale) | A 1–9 rating of how sleepy you feel right now: 1 = extremely alert, 9 = fighting to stay awake. |
| **PVT** (psychomotor vigilance task) | A reaction test: press a key as soon as a number appears. Tired people react slower. Ours lasts 3 minutes. |
| **Lapse** | A very slow PVT reaction, a sign of a "mini-blackout" in attention. |
| **Latency** | Delay, e.g. the time between the eyes closing and the warning appearing. |
| **FPS** | Frames per second: how many images the app processes each second. |

## 5. Statistics, explained simply

| Word | Plain meaning |
|---|---|
| **Threshold** | A cut-off value. Example: "if EAR is below 0.2, the eye counts as closed". |
| **Personal threshold** | A cut-off calculated for each person from their own calibration, instead of one number for everyone. |
| **Gaussian mixture model (GMM)** | Imagine a histogram of someone's eye openness with two humps: one for "open", one for "closed". A GMM fits a bell curve to each hump. The personal threshold is where the two curves cross. |
| **Mahalanobis distance** | How unusual a head position is compared with *your* normal forward position, taking into account how much you naturally move. A big distance means you're probably looking away. |
| **χ² (chi-square) threshold** | A standard cut-off for the Mahalanobis distance that gives a known false-alarm rate (we use 1%). |
| **CUSUM** | "Cumulative sum": a running total that grows while the eyes stay more closed than your normal and shrinks when they're open. When the total passes a limit, it signals. Good at catching slow drifts. |
| **ARL** (average run length) | How long, on average, before a CUSUM gives a false alarm when nothing is wrong. We choose its limit so false alarms are rare, e.g. about one per hour. |
| **Logistic regression (multinomial)** | A standard model that takes the measurements and outputs a probability for each of the six states. "Multinomial" just means more than two possible answers. |
| **Softmax** | The arithmetic that turns the model's six scores into six probabilities that are positive and add up to 1. |
| **Random forest** | Another kind of model, built from many decision trees voting. We use it only for comparison. |
| **Hidden Markov model (HMM)** | A model that knows behaviours last a while and don't flip every split second. It smooths the probabilities over time so the label doesn't flicker. |
| **Posterior / probability** | How likely each state is, after looking at the evidence. The six probabilities always add up to 1 (100%). |
| **Forward filter** | The HMM's step-by-step update: predict where the driver probably is now, then correct that guess with the new evidence. |
| **Calibrated probability** | A probability that matches reality: of all the times the system says "80%", it is right about 80% of the time. |
| **Platt scaling / isotonic regression** | Two standard ways to calibrate probabilities. We pick whichever works better. |
| **Reliability diagram** | A chart of "what the system said" against "how often it was right". A perfectly calibrated system follows the diagonal line. |
| **Brier score** | One number for how good the probabilities are: 0 is perfect, lower is better. |
| **Confusion matrix** | A table of true behaviour (rows) against predicted behaviour (columns). The diagonal holds the correct answers; everything else shows exactly which behaviours get mixed up. |
| **Accuracy** | The share of trials the system got right. |
| **Precision** | Of all the times the system said "Drowsy", how many really were drowsy? (Few false alarms means high precision.) |
| **Recall** | Of all the truly drowsy moments, how many did the system catch? (Few misses means high recall.) |
| **F1** | One number combining precision and recall. |
| **False alarm (false positive)** | The system warns when nothing was wrong. |
| **Miss (false negative)** | Something was wrong but the system didn't warn. |
| **ROC curve / AUC** | A chart of the trade-off between catching more and raising more false alarms. AUC (area under the curve) is 1 for perfect, 0.5 for guessing. |
| **Confidence interval** | A range that shows how uncertain an estimate is. "Accuracy 85% (95% CI 78–91%)" means the true value is plausibly anywhere from 78% to 91%. |
| **p-value** | Roughly: how surprising the result would be if there were really no effect. Small (below 0.05) means "probably a real effect". |
| **Bootstrap** | Estimating uncertainty by re-sampling the data many times and seeing how much the result changes. |
| **Cluster bootstrap** | The same, but re-sampling whole **people**, not single trials, because trials from one person are similar to each other. |
| **Pseudo-replication** | The mistake of treating thousands of frames from a few people as thousands of independent people. It makes results look far more certain than they are. We avoid it. |
| **Mixed-effects model** | A regression that knows each person has their own baseline (a "random effect" per participant). |
| **Negative binomial / Poisson model** | Standard models for counts, such as "number of events per hour". |
| **GAM** | A regression that can fit smooth curves, e.g. how risk changes minute by minute through a session. |
| **Survival analysis (Kaplan–Meier, Cox)** | Methods for "how long until something happens", here how long until the first drowsy episode. |
| **Repeated-measures correlation** | A correlation computed *within* each person (does *your* eye closure go up when *you* feel sleepier?), then combined across people. |
| **McNemar test / DeLong test** | Tests for comparing two detectors on the **same** trials: McNemar compares right/wrong counts; DeLong compares AUCs. |
| **Cohen's κ (kappa)** | How much two annotators agree, beyond what chance would give. 1 is perfect agreement; above 0.6 is usually considered good. |
| **Holm correction** | An adjustment when testing several hypotheses, so that one of them doesn't look significant just by luck. |
| **Power analysis** | Working out how many volunteers we need to have a good chance (usually 80%) of detecting a real effect. |
| **Simulation / Monte Carlo** | Generating lots of fake data on the computer to test methods or estimate power. |
| **Clopper–Pearson interval** | An exact confidence interval for a percentage, reliable even with few trials (good for Challenge Mode). |
| **Beta-binomial posterior** | A Bayesian way to update our belief about the accuracy after each new trial; on screen, it is a curve that gets narrower as trials add up. |
| **Leave-one-participant-out cross-validation** | Train on everyone except one person, test on that person, repeat for each person. It shows how well the system works on someone it has never seen. |
| **Overfitting** | A model that memorises its training data and does badly on new people. |
| **Exploratory vs confirmatory** | Confirmatory = planned in advance (pre-registered); exploratory = ideas we got after seeing the data. Exploratory results are labelled as such. |

## 6. Software and workflow words

| Word | Plain meaning |
|---|---|
| **Spec-kit** | Our step-by-step way to build each task: write what it should do (spec), plan it, list the tasks, check consistency, then write the code. |
| **Spec** | A short document saying what a task must do, before any code exists. |
| **Tests first** | Write the test before the code, watch it fail, then write the code that makes it pass. |
| **Local gate** | The checks you run on your own computer before pushing: `make check` and `make security`. |
| **CI** (continuous integration) | GitHub runs the same checks automatically on every pull request. |
| **Pull request (PR)** | A proposed change on GitHub that a teammate reviews before it joins the main code. |
| **Branch** | A separate line of work in Git, so your changes don't disturb others until they're reviewed. |
| **Squash merge** | Joining a pull request into the main code as one tidy commit. |
| **ruff / pytest / testthat** | Python style checker / Python test runner / R test runner. |
| **gitleaks** | A tool that checks we never commit passwords or keys. |
| **Quarto** | Turns R code and text into the paper and reports, so every number in them is calculated, not typed. |
| **Shiny** | R's tool for building interactive web dashboards (Blink Lab). |
| **Mermaid** | A simple text format for diagrams that GitHub draws automatically. |
| **Schema** | The design of the database: which tables and columns exist. |
| **Terminal** | A window where you type commands instead of clicking. |
| **Virtual environment (venv)** | A private box of Python packages just for this project, in the `.venv` folder. |
| **Package** | Code someone else wrote that you install and use (OpenCV, Shiny). In R, also the shape of our own `blinkstats` folder. |
| **Commit** | A saved snapshot of your changes in Git, with a message. |
| **Tag** | A permanent name for one commit, such as `prereg-v1.0`. |
| **Fixture** | Ready-made test data whose correct answer is known, such as hand-placed fake face points. |
| **Thread** | A second line of work running at the same time, so slow work (YOLO, saving) does not freeze the window. |
| **JSON / JSON Schema** | A text format for structured data / a file describing what a valid JSON file must contain. |
| **Spike** | A short throw-away experiment that answers one question before building the real thing. |
| **Reactivity** | Shiny's way of updating outputs automatically when the data they depend on change, like spreadsheet cells. |
| **ERD** | Entity-relationship diagram: a picture of the database tables and how they connect. |

## 7. Guide to names and codes in the documents

| You see | It means | Example | Where to look |
|---|---|---|---|
| A capital name | A requirement | `DROWSINESS`, `DASHBOARD` | [requirements.md](requirements.md) |
| Name + number | One detail of a requirement | `DROWSINESS-3` (detail 3) | [SRS](03-requirements/13-software-requirements-specification.md) |
| `TEST-` + name + number | A test case for that requirement | `TEST-DASHBOARD-1` | [Test cases](06-verification/34-test-case-specification.md) |
| `SPEED-…` | A speed target | `SPEED-FPS` | [requirements.md §3](requirements.md#3-speed-targets-our-goals-not-yet-measured) |
| `D-` + number | A decision the team made | `D-002` (the boundary rule) | [decisions.md](decisions.md) |
| `ADR-` + number | The full write-up of a design decision | `ADR-011` | [ADRs](adr/README.md) |
| `OQ-` + number | An open question waiting for the team | `OQ-09` (ethics route) | [Open questions](00-open-questions.md) |
| `H1`–`H4` | The study's hypotheses | `H1` | [Analysis plan](05-research/28-statistical-analysis-plan.md) |
| `M0`–`M8` | Milestones (one per phase) | `M3` = models trained | [Charter](01-initiation/01-project-charter.md) |
| `UC-` + number | A use case (a story of someone using Blink step by step) | `UC-02` = calibrate a driver | [Use cases](03-requirements/14-use-case-model.md) |
| `US-` + number | A user story ("As a…, I want…, so that…") | `US-18` | [User stories](03-requirements/15-user-stories.md) |
| `SN-` + number | A stakeholder need (what a person needs, in their words) | `SN-31` | [Stakeholder requirements](03-requirements/12-stakeholder-requirements.md) |
| `QS-` + number | A quality scenario (a speed, privacy or reliability goal) | `QS-02` | [Quality scenarios](03-requirements/16-non-functional-requirements.md) |
| `R-` + number | A project risk | `R-05` (too few volunteers) | [Risks](02-planning/08-risk-management-plan.md) |
| `T-`, `PR-`, `SI-` + number | A security, privacy or statistical-integrity threat | `T-01` | [Threat model](04-design/26-threat-model.md) |
| `S1`–`S5` | The five first spikes (quick experiments) | `S1` = speed test | [Feasibility](01-initiation/03-feasibility-study.md) |
| `AC-` + number | An acceptance check (what the professor should see) | `AC-02` | [Acceptance plan](06-verification/35-acceptance-test-plan.md) |
| `BLK-DOC-` + number | A document's ID | `BLK-DOC-13` = the SRS | [Documentation map](README.md) |
| `1.2.3` | A work package in the work breakdown | `1.2.3` = face features | [WBS](02-planning/07-work-breakdown-structure.md) |

## 8. Acronyms

| Acronym | Stands for |
|---|---|
| ADR | Architecture Decision Record |
| CI | Continuous Integration |
| DMP | Data Management Plan |
| DPIA | Data Protection Impact Assessment |
| ERD | Entity–Relationship Diagram |
| FPS | Frames Per Second |
| ICD | Interface Control Document (the Python–R contract) |
| KSS | Karolinska Sleepiness Scale |
| MVP | Minimum Viable Product (the first simple working version) |
| PR | Pull Request |
| PVT | Psychomotor Vigilance Task |
| RACI | Responsible, Accountable, Consulted, Informed (who does what) |
| RTM | Requirements Traceability Matrix (which test covers which requirement) |
| SAP | Statistical Analysis Plan |
| SDD | Software Design Description |
| SPMP | Software Project Management Plan |
| SRS | Software Requirements Specification |
| WBS | Work Breakdown Structure |
