# Team Plan

Who does what, in which order, how we work together, what could go wrong, and the demo. Step-by-step instructions for each person are in the [build guide](guide/start-here.md).

## 1. Roles

| Role | Name | Owns |
|---|---|---|
| **Vision lead** | `[TEAM TO FILL]` | Camera, face and hand points, objects, measurements (`camera.py`, `measures.py`, `vision.py`), speed |
| **App lead** | `[TEAM TO FILL]` | Detector, events, warnings, database, window, study tools (`detector.py`, `storage/db.py`, `window.py`, `study.py`, `main.py`) |
| **Statistics lead** | `[TEAM TO FILL]` | The R package `blinkstats`: simulator, set-up fitting, model, params file, every analysis |
| **Research & reporting lead** | `[TEAM TO FILL]` | Ethics, volunteers, sessions, Shiny dashboard, Quarto paper and reports, demo, the project board |

**With three people:** one person holds Vision and App. They do the database writer and the params loader first (others need them), then the measurements, then the rest of the app.

**The two hand-offs that need an agreement early:**
- **Vision → App:** the `FrameFeatures` record ([design.md §2](design.md#2-the-python-app)).
- **Statistics → App:** the params file ([design.md §4](design.md#4-the-params-file-modelsparams_vnjson)).

Whoever changes one tells the other person first.

## 2. Timeline (suggested, about 12 weeks part-time)

There is no fixed deadline ([D-004](decisions.md)). The slowest part is the **ethics approval**: no volunteer before it.

| Week | Vision lead | App lead | Statistics lead | Research lead |
|---|---|---|---|---|
| 1 | Laptop set-up; speed spikes | Laptop set-up; database writer | Laptop set-up; R practice | Set-up; project board; **ethics request** |
| 2 | Camera, face points | Params loader, softmax | **`params_v0`** from simulated data | Consent forms, recruitment plan |
| 3 | Eyes, mouth, head angles | Window features, events | Brief analyses on simulated data | Design stills; Shiny skeleton |
| 4 | Hands, objects, `FrameFeatures` | Warnings, sound, window | Brief analyses, accuracy functions | Shiny Live tab |
| 5 | Speed benchmark | Wiring, CSV export, smoke test | Personal set-up fitting, set-up script | Shiny Analysis tab |
| 6 | Speed fixes; conditions check on yourself | Set-up wizard, trial prompts, sleepiness ratings | Trial orders; CI-width simulation | Pilot sessions; analysis plan |
| 7 | Session support | Fixes from the pilot; **freeze the app** | **Tag `prereg-v1.0`** with the Research lead | Volunteer sessions |
| 8–9 | Session support | Session support | Model training, `params_v1` | Volunteer sessions |
| 10 | Demo laptop | Challenge Mode, replay mode | Accuracy, H1, H2, reliability | Shiny Results tab, paper |
| 11 | Offline check | Fixes | Challenge statistics, results for the paper | Paper, session report |
| 12 | Rehearsals | Rehearsals | Rehearsals | Demo script, rehearsals, Word pack, close-out |

```mermaid
gantt
    title Blink - suggested timeline (dates are placeholders; order and length matter)
    dateFormat  YYYY-MM-DD
    axisFormat  W%W
    section Everyone
    Set-up and ethics request     :2027-01-04, 7d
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
5. Open a pull request (the template lists what to write). **Another team member reviews**: does it follow the rules, and does it do what the spec says, nothing more?
6. CI green + approval → **squash merge**. Move the card to Done.

**Weekly meeting (30 minutes):** each person says done / doing / blocked; decisions needed; risks that changed. Short notes in `docs/meetings/YYYY-MM-DD.md`.

**Decisions:** proposed with a recommended answer, decided at the meeting, written in [decisions.md](decisions.md). Open ones wait in [00-open-questions.md](00-open-questions.md).

**Project board:** a GitHub Project with To do / Doing / Review / Done; one card per guide step.

## 4. Versions

| What | How it is versioned |
|---|---|
| Code | Git; `main` always passes the checks; tags at milestones |
| Params file | `models/params_v0.json`, `params_v1.json`…; a released file is never changed; a new version gets a new number |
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
| Ethics approval is slow | Medium | Sessions are late | Ask in week 1; build everything on simulated data meanwhile |
| Too few volunteers | Medium | Wide intervals | Recruit early; report the honest interval; the plan works with 8 |
| The laptop is too slow (< 15 FPS) | Medium | Laggy warnings | Measure in week 1; lower resolution; run YOLO less often |
| Eating and drinking are hard to see | High | Low accuracy for them | Report it honestly (CONDITIONS); it is an expected limit |
| Someone is stuck or leaves | Medium | A part stops | Weekly meeting; pair up; the three-person plan in §1 |
| Python and R compute features differently | Medium | Model wrong live | The shared-fixture test (TEST-STAT-MODELS-3) |
| Real data committed to GitHub | Low | Privacy breach | Database git-ignored; secret scan; review |
| Camera fails during the demo | Low | Demo breaks | Replay mode; screenshots |

## 7. The demo laptop

- One laptop for the study and the demo ([OQ-12](00-open-questions.md)). Install from scratch with the [build guide](guide/start-here.md) once, and fix the guide if anything is wrong.
- Before the demo, with Wi-Fi **off**: the MediaPipe models, `yolo11n.pt`, every Python and R package and the latest params file are already on the laptop; the full demo runs.
- Record the measured speed (`make perf`) in [testing.md §4](testing.md#4-speed-checks).

## 8. The demo (10 minutes)

| Time | Part | Who | Backup |
|---|---|---|---|
| 0:45 | **Hook:** "Every decision you're about to see was calculated in R." | Research | — |
| 1:00 | **Personal set-up:** a volunteer's cut-off appears | App | Pre-recorded set-up |
| 2:00 | **Live behaviours:** probability bars move; one calm warning | Vision | Replay mode |
| 1:00 | **Black Box:** pick the warning, see the evidence | Research | Screenshot |
| 2:30 | **The science:** accuracy on unseen people, personal vs population, reliability chart, eye closure vs sleepiness | Statistics | The paper's figures |
| 2:00 | **Challenge Mode:** the professor tests it; the accuracy curve updates | All | Replay mode |
| 0:45 | **Close:** the one-click session report; our limits | Research | PDF ready |

**Likely questions** (everyone should be able to answer):
- *Why is there no number in the Python code?* The boundary rule: R estimates them all, from data.
- *How do you know the accuracy is honest?* Each person was tested on a model trained without them, and the intervals resample people, not frames.
- *What does 80% confidence mean?* The reliability chart shows how often 80% predictions were right.
- *Is this a safety device?* No: a student prototype, tested seated.

**Close-out:** final pull requests merged; tag `v1.0`; hand in the paper and the Word pack (`make docs`); delete identifiable data as in [study.md §9](study.md#9-data-handling-privacy); write `docs/lessons-learned.md` together.
