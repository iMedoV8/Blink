# Glossary: every concept explained simply

If a word in any Blink document is new to you, look it up here.

## 1. The six behaviours (always written exactly like this)

| Word | Plain meaning |
|---|---|
| **Normal** | Face visible, looking at the road, nothing risky going on. |
| **Drowsy** | Looks sleepy: eyes closed for a while, heavy blinks, head dropping. |
| **Distracted** | Head turned away from the road for too long (say, looking at a side mirror for 3 seconds). |
| **Using Phone** | Holding a phone and using it: at the ear or looking at it. A phone lying on the desk does **not** count. |
| **Eating** | Bringing food to the mouth. |
| **Drinking** | Raising a cup or bottle to the mouth. |
| **Unknown** | The camera can't see the face well enough. Never called Normal: "I couldn't see" is not "everything was fine". |

## 2. How Blink is organised

| Word | Plain meaning |
|---|---|
| **Blink Live** | The Python desktop app: shows the camera, detects behaviours, warns, saves data. |
| **blinkstats** | Our R package: all the statistics live here. |
| **Blink Lab** | The R Shiny dashboard. |
| **Params file** (`params_vN.json`) | One file, written by R, with every number the app needs (cut-offs, model weights). **N** is its version: v0, v1… |
| **The boundary rule** (D-002) | *Python measures, R decides how to decide.* Python never contains a hand-picked number. |
| **UNCALIBRATED** | What the app shows when its params file is missing, broken, or made from simulated data. It still runs, but says so. |
| **Database** (SQLite) | One file (`data/blink.sqlite`) where the app saves everything and R reads it. Never on GitHub. |
| **WAL mode** | A SQLite setting that lets R read while Python writes. |
| **Brief export** | The brief's 7-column table (Session_ID, Timestamp, Behavior, EAR, Head_Pose, Confidence, Alert). |
| **`FrameFeatures`** | The record of measurements for one camera frame, passed from the vision code to the detector. |

## 3. Study words

| Word | Plain meaning |
|---|---|
| **Session** | One recording of one person, from Start to Stop. |
| **Trial** | One short prompted behaviour ("Now drink from the bottle", about 10 seconds). Accuracy is measured per trial. |
| **Event** (episode) | One continuous stretch of a risky behaviour, with a start and an end. A 3-second eye closure is **one** event, even though the camera saw 45 frames. |
| **Frame** | One camera image (about 30 per second). |
| **Observation** | One saved row of measurements (about 10 per second). |
| **Valid time** | Time when the face was visible. Rates such as "events per hour" use valid time. |
| **Ground truth** | What really happened in a trial: here, the prompted behaviour, unless the operator flagged the trial. |
| **Personal set-up** (calibration) | The 23-second start ([D-023](decisions.md)) where Blink learns this person's eye openness and head position. |
| **Pilot** | A practice session by team members before the real study. |
| **Pre-registration** | Writing down how we will analyse the data **before** collecting it, so we can't pick the analysis that looks best afterwards. Ours is [statistics.md](statistics.md), tagged `prereg-v1.0`. |
| **H1, H2** | The two claims we test. H1: personal set-up values cause fewer false alarms. H2: eye closure rises with sleepiness. |

## 4. What the camera measures

| Word | Plain meaning |
|---|---|
| **Landmarks** | Points that software finds on a face (478) or a hand (21). |
| **EAR** (eye aspect ratio) | Eye height ÷ eye width. About 0.3 open, near 0 closed. |
| **MAR** (mouth aspect ratio) | The same idea for the mouth. |
| **Yaw / pitch / roll** | Head turned left–right ("no") / up–down ("yes") / tilted to a shoulder. In degrees. |
| **Blink** | The eye closes and opens quickly (about a tenth to half a second). Normal, not drowsiness. |
| **PERCLOS** | The share of time the eyes were mostly closed. A well-known drowsiness measure; we compute it in R for H2. |
| **YOLO** | A fast program that finds objects (phone, cup, bottle, food) in an image, with a score from 0 to 1. |
| **MediaPipe** | Google's free software that finds face and hand landmarks. |
| **KSS** (Karolinska Sleepiness Scale) | A 1–9 rating of how sleepy you feel: 1 = extremely alert, 9 = fighting sleep. |
| **FPS** | Frames per second processed. |
| **Latency** | Delay, e.g. from eyes closing to the warning. |

## 5. Statistics, explained simply

| Word | Plain meaning |
|---|---|
| **Cut-off (threshold)** | A value that splits "yes" from "no", e.g. eye openness below 0.19 counts as closed. |
| **Gaussian mixture** | Imagine a histogram of someone's eye openness with two humps, one for open and one for closed. A mixture model draws a bell curve over each hump. The personal cut-off is where the curves cross. |
| **z-score** | How far a value is from your normal, in units of your normal spread. "Yaw z = 3" means the head is turned three times further than you usually move. |
| **Feature** | One number summarising the last second, e.g. "share of frames with eyes closed". The model uses ten. |
| **Multinomial logistic regression** | A standard model that takes the features and gives a probability for each of the six states. |
| **Softmax** | The arithmetic that turns the model's six scores into six probabilities that add up to 1. |
| **Probability / confidence** | How likely each state is. The confidence saved with an event is the highest probability during it. |
| **Reliability chart** | A chart of "what the model said" against "how often it was right". Points on the diagonal mean "80% sure" really is right 80% of the time. |
| **Brier score** | One number for how good the probabilities are: 0 is perfect, lower is better. |
| **Hysteresis** | Two cut-offs, a higher one to start an event and a lower one to end it, so the label doesn't flicker. A thermostat works the same way. |
| **Confusion matrix** | A table of true behaviour (rows) against predicted behaviour (columns). The diagonal is "right". |
| **Accuracy / precision / recall / F1** | Share right overall / when it said "phone", how often it was / of all real phone uses, how many it caught / one number combining the last two. |
| **False alarm** | A warning when nothing was wrong. |
| **Leave-one-person-out** | Train on everyone except one person, test on that person, repeat for everyone. Every test is on someone the model never saw. |
| **Confidence interval** | A range showing how uncertain an estimate is: "accuracy 85% (95% CI 78–91%)". |
| **Cluster bootstrap** | Estimating uncertainty by re-drawing whole **people** at random many times and recomputing. People, not trials, because one person's trials are related. |
| **Poisson interval** | An exact interval for a rate of rare events, such as phone uses per hour. |
| **Poisson regression with an offset** | A model for counts that compares **rates** (per valid hour), so long sessions aren't "worse" just for being long. |
| **Wilcoxon signed-rank test** | Takes one difference per person (here: false alarms with personal minus population values) and asks whether the differences are mostly below zero, using their signs and sizes, without assuming a bell curve. Used for H1 ([D-020](decisions.md)). |
| **Nested leave-one-person-out** | Leave-one-person-out inside leave-one-person-out: the settings used on a tested person are chosen by a smaller leave-one-person-out over the others only, so that person never helps choose them. |
| **Outside data** | Recordings from other research groups (DMD, UTA-RLDD). DMD is added to the training data; UTA-RLDD is a test on people filmed by someone else ([D-019](decisions.md)). |
| **Repeated-measures correlation** | A correlation **within** each person: when *you* get sleepier, does *your* eye closure rise? Used for H2. |
| **p-value** | Roughly: how surprising the result would be if there were no real effect. Below 0.05 is called significant. |
| **Clopper–Pearson interval** | An exact confidence interval for a percentage, honest even with few tries. Used in Challenge Mode. |
| **Beta posterior** | A Bayesian way to update our belief about the accuracy after each try; it narrows as tries add up. |
| **Simulation** | Making fake data on the computer, where we know the true answer, to test methods. |
| **Overfitting** | A model that memorises its training data and does badly on new people. Leave-one-person-out catches it. |
| **Exploratory** | An analysis not planned in advance. Allowed, but labelled as such. |

## 6. Software and workflow words

| Word | Plain meaning |
|---|---|
| **Terminal** | A window where you type commands instead of clicking. |
| **Virtual environment (venv)** | A private box of Python packages for this project, in the `.venv` folder. |
| **Package** | Code someone else wrote that you install and use (OpenCV, Shiny). Our own R package is `blinkstats`. |
| **Git, commit** | Git keeps the history of every file; a commit is a saved snapshot with a message. |
| **Branch** | A separate line of work, so your changes don't disturb others until they are merged. |
| **Pull request (PR)** | A proposed change on GitHub; the checks run on it before it joins the main code. |
| **Squash merge** | Joining a pull request into `main` as one tidy commit. |
| **Tag** | A permanent name for one commit, such as `prereg-v1.0`. |
| **Spec** | A one-page description of what a task must do and how it is tested, written before the code. |
| **Tests first** | Write the test, watch it fail, then write the code that makes it pass. |
| **Fixture** | Test data with a known answer, such as hand-placed fake face points. |
| **Smoke test** | A test that runs fake input through the whole chain to check the pieces fit. |
| **Local gate** | The checks you run before pushing: `make check` and `make security`. |
| **CI** | GitHub runs the same checks on every pull request. |
| **ruff / pytest / testthat** | Python style checker / Python test runner / R test runner. |
| **gitleaks** | Checks we never commit passwords or keys. |
| **Thread** | A second line of work running at the same time, so the window never freezes. |
| **Signal (Qt)** | How the worker thread safely sends results to the window. |
| **JSON** | A text format for structured data, readable by Python and R. |
| **Shiny / reactivity** | R's tool for interactive dashboards / its way of updating outputs automatically when data change. |
| **Quarto** | Turns R code and text into the paper and reports, so every number is calculated, not typed. |
| **Spike** | A short throw-away experiment that answers one question, e.g. "is the laptop fast enough?" |

## 7. Names and codes in the documents

| You see | It means | Where |
|---|---|---|
| A capital name (`DROWSINESS`) | A requirement | [requirements.md](requirements.md) |
| `TEST-` + name + number | A test for that requirement | [testing.md](testing.md) |
| `SPEED-…` | A speed target | [requirements.md §3](requirements.md#3-speed-targets-our-goals-not-yet-measured) |
| `D-` + number | A decision the team made | [decisions.md](decisions.md) |
| `OQ-` + number | An open question | [00-open-questions.md](00-open-questions.md) |
| `H1`, `H2` | The study's hypotheses | [statistics.md §7](statistics.md#7-hypotheses) |
