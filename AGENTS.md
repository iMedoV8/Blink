# Blink — rules for anyone (person or AI assistant) working in this repository

Blink is a university Advanced Statistics project: a driver-monitoring prototype that uses a laptop webcam to detect Normal, Drowsy, Distracted, Using Phone, Eating and Drinking, warns on screen, logs every event, and analyses the logs statistically in R. Its claim to stand out: **every decision is a statistical decision**: the rules the live app uses are estimated in R, each driver gets a personal set-up, the confidence is checked, and the system is tested fairly on people it never saw. The project was deliberately kept simple ([D-009](docs/decisions.md)): every feature in its simplest honest form.

**Sources of truth, in order:**
1. The university brief (`docs/reference/university-brief.pdf`, a local copy that is not in the repository; without it, start from the requirements).
2. `docs/requirements.md`: the requirement names that specs and tests cite.
3. `docs/decisions.md`: what the team has decided.
4. `docs/PROJECT_PLAN.md`, then `docs/design.md` and `docs/statistics.md`.

If code and documents disagree, or two documents disagree, stop and report it. Do not pick one silently.

"The team" means the project's 3–4 students. A decision that is the team's is proposed with a recommended answer and recorded in `docs/decisions.md` with the next free `D-` number once they agree. Open ones wait in `docs/00-open-questions.md`.

The rules that gate every change are in [RULES.md](RULES.md).

## Tech stack

| Part | Choice | Decision |
|---|---|---|
| Live app | Python 3.11; OpenCV (`opencv-contrib-python`), MediaPipe, Ultralytics YOLO26n (`python_app/models/yolo26n.pt`), PySide6 (one window, one worker thread) | D-001, D-012, D-031 |
| Statistics | R 4.4+, the package `r/blinkstats` (mclust, nnet, rmcorr, ggplot2) | D-001, D-002 |
| Python–R handoff | `models/params_vN.json` (R writes, Python reads); SQLite for logs | D-002, D-005 |
| Storage | SQLite, `python_app/storage/schema.sql`, WAL mode | D-005 |
| Detection | Personal set-up (Gaussian mixture) + one multinomial logistic model with 13 features (`models/params_v0_2.json` before the study) + events with two cut-offs | D-011, D-031 |
| Dashboard and reports | R Shiny (3 tabs); Quarto (paper, session report) | D-009 |
| Tests and pipeline | ruff, pytest, testthat; GitHub Actions `checks.yml` | D-006 |

## Build order

The phases and the week-by-week plan are in `docs/PROJECT_PLAN.md` §11 and `docs/team-plan.md` §2; each person's steps are in `docs/guide/`. Phase 0 is partly done: the schema, the `brief_export` view and the R simulator exist. Python work and R work run in parallel, because the simulator gives R test data before real sessions exist. Do not start a step whose dependencies are not done.

## How a task is built

1. Branch `task/<role>-<short-name>` from an up-to-date `main`.
2. A **one-page spec** in `specs/NNN-<name>/spec.md` (template: `.specify/templates/overrides/spec-template.md`): what it does, which requirement names, how it is tested. Written by hand or with any tool; spec-kit (`/speckit-*`) is optional ([D-014](docs/decisions.md)). A spec links to requirement names and decisions; it never rewords them.
3. Tests first, named after the requirement; see them fail.
4. The code, only what the spec asks.
5. The local gate (`make check`, `make security`), then a pull request; when CI is green, squash merge. A teammate's review is optional ([D-018](docs/decisions.md)).

## Before you write code

1. Read the requirements your task covers in `docs/requirements.md` and the brief's wording.
2. Read the parts of `docs/design.md` and `docs/statistics.md` your module touches, and the step in `docs/guide/`.
3. Use the behaviour labels exactly as the brief writes them: `Normal`, `Drowsy`, `Distracted`, `Using Phone`, `Eating`, `Drinking`, plus `Unknown`. Use the column names of `schema.sql`.
4. If something is unclear or contradictory, ask. Do not guess.

## Rules of this repository (do not break these)

- **Python measures, R decides how to decide (D-002).** Python never holds a hand-picked cut-off, weight, probability or duration; every such number comes from `models/params_vN.json`, written by `r/blinkstats`. Numbers that are not decisions (a file-size limit, a timeout, an index) are fine. Without a valid params file the app shows `UNCALIBRATED`.
- **Every statistic is computed in R.** Python computes measurements (EAR, angles, distances) and applies R's numbers; it does not fit, test or summarise.
- **Never label a missing face as Normal.** The state is `Unknown` and the value is NULL, never 0.
- **An event is counted once,** from the `events` table, never by counting frames.
- **Test on people the model never saw** (leave-one-person-out). The unit is the trial, event or person, never the frame.
- **No video, no names** (participants are `P01`, `P02`…), **no real participant data in the repository** (the database is git-ignored; tests use the simulator or hand-made rows).
- **Safety:** all testing seated and stationary; nothing claims Blink is a safety device.
- **Reproducible:** every number in the paper is rebuilt from the database by `quarto render`; nothing pasted by hand.
- **Never invent** results, participants or accuracy figures. Say what is not measured yet.

## Working principles

- **Keep it simple.** The smallest design that meets the requirement. No abstraction until two real uses exist.
- **No fix before a failing reproduction.** For a bug, first a fast command that shows it every time; then change one thing at a time; the regression test comes before the fix. For speed, measure before changing.
- **When reviewing (optional), check two axes:** does it follow these rules and RULES.md? Does it do what the spec says, nothing missing, nothing extra?
- **Think like a sceptical examiner:** could this leak a person's data into their own test? Treat frames as independent? Call a raw score a probability without checking it? Hide a failure case?
- **Cite primary sources** (official documentation, package manuals, the original papers) and say plainly what was not verified.

## Commands

- `make check`: Python lint, formatting and tests; R tests; documentation check (what CI runs)
- `make security`: secret scan
- `make docs-check`: links, every requirement has a test in `docs/testing.md`, every document in the map
- `make docs`: the Word documentation pack (needs pandoc and Node.js)
- `python python_app/storage/db.py`: create `data/blink.sqlite`

- `python -m python_app.main --session-type demo`: Blink Live (opens on the Ready screen; S start or stop, C set-up, T trials, X flag, K rating, Space acknowledge, M mute, ? all keys)
- `make perf PY=.venv/bin/python`: the speed benchmark (frames per second, p50/p95 per frame, the SPEED-ALERT bound)
- `make demo`: simulated study database, params v1 and results in `data/demo/` (example data, never a result)
- `Rscript -e 'shiny::runApp("r/shiny")'`: Blink Lab; add `BLINK_DB="$PWD/data/demo/study.sqlite"` for the demo data
- `make export`: the brief's 7-column event log as CSV
- `QT_QPA_PLATFORM=offscreen .venv/bin/python tools/live_stills.py`: redraw the Blink Live stills in `docs/screens/live/`

Needs Quarto installed: `quarto render r/quarto/paper.qmd` and the session-report PDF.

## When you finish

State plainly: what you built, which requirement names now pass, what you ran and its result, and what is not done or not tested.
