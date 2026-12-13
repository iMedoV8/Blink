# Team Plan

Who does what, in which order, how we work together, what could go wrong, and the demo. Step-by-step instructions for each person are in the [build guide](guide/start-here.md).

## 1. Roles

Four technical roles ([D-015](decisions.md)). Nobody trains a model in Python: MediaPipe and YOLO come already trained; the one model Blink trains is the Model lead's, in R.

| Role | Name | Owns | Guide |
|---|---|---|---|
| **Vision lead** | Ammar | Camera, face and hand points, objects, measurements, speed; then the study screens (personal set-up, trial prompts, sleepiness ratings) (`camera.py`, `measures.py`, `vision.py`, `bench.py`, `study.py`) | [vision-lead.md](guide/vision-lead.md) |
| **App lead** | Yasmine | The live app: database, detector (applies R's model), events, warnings, window, worker thread, Challenge Mode, replay (`storage/db.py`, `detector.py`, `ui/`, `main.py`, `replay.py`) | [app-lead.md](guide/app-lead.md) |
| **Model lead** | Ahmed | R: the 13 features, personal set-up fit, the six-state model, `params_vN.json`, the simulated database, fair accuracy (leave-one-person-out), confidence check, H1; **the outside data** (DMD request, a Python batch measurement, the R mapping, the UTA-RLDD test; [D-019](decisions.md)) | [model-lead.md](guide/model-lead.md) |
| **Analysis lead** | Omar | R: the brief's analyses, fatigue (H2), conditions, Challenge statistics; the Shiny dashboard, the session report and the paper's results | [analysis-lead.md](guide/analysis-lead.md) |

**Shared jobs.** The non-coding work is everyone's; one person coordinates each so it does not fall through the cracks.

| Job | Coordinator | Everyone |
|---|---|---|
| Project board and the weekly meeting | Team lead (the repository owner unless the team picks someone else) | Keep your own cards up to date |
| Open questions, one per meeting | Team lead | Come with an opinion |
| Recruiting 10–12 volunteers (not team members) | Model lead (keeps the list of codes) | Each person brings about three |
| Pilot sessions (2) | Vision lead (camera and chair marks) | Two team members are the pilots |
| Running the study sessions | Rota: two people per session (operator and assistant) | About three sessions each |
| The paper | Analysis lead (puts it together, writes the results) | Each writes the methods of what they built |
| The demo | App lead (runs the live part) | Each presents their own part |
| Demo laptop and offline check | Vision lead | — |
| Word pack and hand-in | Analysis lead | Final review |

**With three people:** one person holds Vision and App. They do the database writer and the params loader first (others need them), then the measurements, then the rest of the app, then the study screens.

**The two hand-offs that need an agreement early:**
- **Vision → App:** the `FrameFeatures` record ([design.md §2](design.md#2-the-python-app)).
- **Model → App:** the params file ([design.md §4](design.md#4-the-params-file-modelsparams_vnjson)).

Whoever changes one tells the other person first.

## 2. Timeline (suggested, about 12 weeks part-time)

There is no fixed deadline ([D-004](decisions.md)). Volunteers take part from week 7, once the app is frozen and the analysis plan is tagged; everything before that runs on simulated data. **The tag also waits for DMD** ([D-019](decisions.md)): it must be approved, measured, mapped and tested first. The Model lead sends the DMD request in week 1, so the wait overlaps with the build; if access comes late, week 7 moves.

| Week | Vision lead | App lead | Model lead | Analysis lead |
|---|---|---|---|---|
| 1 | Laptop set-up; speed spike | Laptop set-up; database writer | Laptop set-up; R practice; **send the DMD request** | Laptop set-up; R practice |
| 2 | Camera, face points | Params loader, softmax | **`params_v0`** from simulated data | Design stills (`DESIGN.md`) |
| 3 | Eyes, mouth, head angles | Window features, events | Simulated database | The brief's analyses on simulated data |
| 4 | Hands, objects, `FrameFeatures` | Warnings, sound, window | Accuracy: leave-one-person-out, bootstrap | Brief analyses; Shiny Live tab |
| 5 | Speed benchmark | Wiring, CSV export, smoke test | Personal set-up fit, `calibrate.R` | Shiny Analysis tab and Black Box |
| 6 | Speed fixes; conditions; **study screens** | Review the study screens; pilot | Trial orders; CI-width simulation; outside data (DMD, UTA-RLDD) | Pilot check; analysis plan |
| 7 | Session rota | **Freeze the app**; session rota | **Tag `prereg-v1.0`** with the Analysis lead | Tag with the Model lead; session rota |
| 8–9 | Session rota | Session rota | Session rota; `params_v1` | Session rota; H2 and conditions on the pilot data |
| 10 | Demo laptop | Challenge Mode, replay mode | Accuracy, reliability, H1, results script | H2, conditions, Results tab |
| 11 | Offline check | Fixes | Paper: methods of the model | Paper results, session report, Challenge statistics |
| 12 | Rehearsals | Rehearsals | Rehearsals | Demo script, rehearsals, Word pack |

```mermaid
gantt
    title Blink - suggested timeline (dates are placeholders; order and length matter)
    dateFormat  YYYY-MM-DD
    axisFormat  W%W
    section Everyone
    Laptop set-up                 :2027-01-04, 7d
    section Python
    Live app v1                   :2027-01-11, 28d
    Set-up and study tools        :2027-02-08, 14d
    Challenge and replay          :2027-03-08, 14d
    section R
    params v0 and brief analyses  :2027-01-11, 28d
    Set-up fitting, plan, tag     :2027-02-08, 14d
    Model and results             :2027-02-22, 28d
    section Study and outputs
    Dashboard v1                  :2027-01-18, 28d
    Pilot and volunteer sessions  :2027-02-15, 21d
    Paper and demo                :2027-03-08, 21d
```

## 3. How we work

**Every task, the same loop** ([D-006](decisions.md), [D-014](decisions.md)):
1. `git switch main && git pull && git switch -c task/<role>-<short-name>` (for example `task/vision-eye-openness`).
2. Write a **one-page spec** in `specs/NNN-short-name/spec.md` from the template in `.specify/templates/overrides/`: what it does, which requirement names, how it is tested. (By hand or with any tool; spec-kit is optional.)
3. **Tests first**, see them fail; then the code until they pass.
4. `make check` and `make security` pass on your laptop.
5. Open a pull request (the template lists what to write).
6. CI green → **squash merge it yourself**. Move the card to Done. A teammate's review is welcome but optional ([D-018](decisions.md)): ask for one when you want a second pair of eyes, for example on a hand-off or the analysis plan.

**Weekly meeting (30 minutes),** run by the team lead, with the same agenda every time; short notes in `docs/meetings/YYYY-MM-DD.md`:

```text
Blink weekly meeting — <date> — 30 minutes
1. Board: what moved to Done, what is stuck (5 min)
2. Each person: done / next / blocked (10 min)
3. One open question from docs/00-open-questions.md: decide and record it (10 min)
4. Anything someone wants a second look at (5 min)
```

**Decisions:** proposed with a recommended answer, decided at the meeting, written in [decisions.md](decisions.md) with the next free number; the question then moves to "Closed" in [00-open-questions.md](00-open-questions.md) with "Closed by D-0NN".

**Session log,** one paper sheet per study session (**no names**; the code–name list stays on paper, locked away):

```text
Session S______ · Participant P__ · Date ________ · Operator initials ___ · Assistant ___
Lighting order: bright -> dim / dim -> bright        Glasses: yes / no
Set-up result shown by the app: accepted / insufficient / error
Problems (time on the app's clock, what happened):
Trials flagged with X (number and reason):
check_session(): observations ______ trials ___ ratings ___
```

**Project board:** a GitHub Project with To do / Doing / Review / Done; one card per guide step.

## 4. Versions

| What | How it is versioned |
|---|---|
| Code | Git; `main` always passes the checks; tags at milestones |
| Params file | `models/params_v0.json` (simulation), `models/params_v0_2.json` (public clips, D-031), `params_v1.json`…; a released file is never changed; a new version gets a new number |
| The study | The app and params used for sessions are tagged (`v0.9-study`); only agreed bug fixes during the study |
| The analysis plan | Tag `prereg-v1.0` before the first volunteer |
| Python packages | `python_app/requirements.txt` |
| R packages | The list in the root `README.md` |

## 5. Coding style (short)

- **Python:** `ruff` formats and checks it; type hints on functions; short docstrings; `None` for missing values.
- **R:** tidyverse style (`snake_case`, `<-`); one function per job; a roxygen comment above each exported function.
- **Both:** names in plain English; no numbers typed into Python code (they come from the params file); no commented-out code; tests named after the requirement.

## 6. Risks

| Risk | Chance | Effect | What we do |
|---|---|---|---|
| Too few volunteers | Medium | A small sample, wide intervals | Each person brings about three; start asking in week 5 |
| Too few volunteers | Medium | Wide intervals | Recruit early; report the honest interval; the plan works with 8 |
| The laptop is too slow (< 15 FPS) | Medium | Laggy warnings | Measure in week 1; lower resolution; run YOLO less often |
| Eating and drinking are hard to see | High | Low accuracy for them | Report it honestly (CONDITIONS); it is an expected limit |
| Someone is stuck or leaves | Medium | A part stops | Weekly meeting; pair up; the three-person plan in §1 |
| Python and R compute features differently | Medium | Model wrong live | The shared-fixture test (TEST-STAT-MODELS-3) |
| Real data committed to GitHub | Low | Privacy breach | Database git-ignored; secret scan in CI |
| Camera fails during the demo | Low | Demo breaks | Replay mode; screenshots |
| DMD access is slow or never answered | Medium | The tag and the study wait, with no deadline (a risk the team accepted, [D-019](decisions.md)) | Send the request in week 1; ask again after two weeks; if refused, UTA-RLDD takes DMD's place (40 train, 20 test) |
| DMD's car camera does not match our webcam | Medium | The model gets worse on our volunteers | The paper reports it either way; the main result is still tested only on our volunteers |

## 7. The demo laptop

Use the selected Mac ([D-025](decisions.md)).

- One laptop for the study and the demo ([OQ-12](00-open-questions.md)). Install from scratch with the [build guide](guide/start-here.md) once, and fix the guide if anything is wrong.
- Before the demo, with Wi-Fi **off**: the MediaPipe models, `python_app/models/yolo26n.pt`, every Python and R package and the latest params file are already on the laptop; the full demo runs.
- Record the measured speed (`make perf`) in [testing.md §4](testing.md#4-speed-checks).

## 8. The demo (10 minutes)

| Time | Part | Who | Backup |
|---|---|---|---|
| 0:45 | **Hook:** "Every decision you're about to see was calculated in R." | Analysis | — |
| 1:00 | **Personal set-up:** a volunteer's cut-off appears | App | Pre-recorded set-up |
| 2:00 | **Live behaviours:** probability bars move; one calm warning | Vision | Replay mode |
| 1:00 | **Black Box:** pick the warning, see the evidence | Analysis | Screenshot |
| 2:30 | **The science:** accuracy on unseen people, personal vs population, reliability chart, eye closure vs sleepiness | Model (accuracy, H1, reliability) and Analysis (H2) | The paper's figures |
| 2:00 | **Challenge Mode:** the professor tests it; the accuracy curve updates | All | Replay mode |
| 0:45 | **Close:** the one-click session report; our limits | Analysis | PDF ready |

**Likely questions** (everyone should be able to answer):
- *Why is there no number in the Python code?* The boundary rule: R estimates them all, from data.
- *How do you know the accuracy is honest?* Each person was tested on a model trained without them, and the intervals resample people, not frames.
- *What does 80% confidence mean?* The reliability chart shows how often 80% predictions were right.
- *Is this a safety device?* No: a student prototype, tested seated.

**Close-out:** final pull requests merged; tag `v1.0`; hand in the paper and the Word pack (`make docs`); delete the study database and the paper code list; write `docs/lessons-learned.md` together.
