# Blink — rules for agents working in this repository

Blink is a university Advanced Statistics project: a driver-monitoring prototype that uses a laptop webcam to detect Normal, Drowsy, Distracted, Using Phone, Eating and Drinking, warns on screen, logs every event, and analyses the logs statistically. Its claim to stand out is that **every decision is a statistical decision**: the detection rules are estimated in R, the confidence is a calibrated probability, and the system is tested in a pre-registered study that includes real fatigue.

**Sources of truth, in order:**
1. The university brief (`docs/reference/university-brief.pdf`) for what is required.
2. `docs/requirements.md` for the IDs that specs and tests cite.
3. `docs/decisions.md` for what the team has decided.
4. `docs/PROJECT_PLAN.md` for the design.

If code and documents disagree, or two documents disagree, stop and report it. Do not pick one silently.

"The team" in these files means the project's 3–4 students. A decision these files call the team's is theirs: propose it with a recommended answer, and record it in `docs/decisions.md` with the next free `D-` number once they agree.

**Statistical integrity, participant privacy and performance are requirements, not clean-up work.** The gates are in [RULES.md](RULES.md) and they bind every change.

## Tech stack

"Decided" means recorded in `docs/decisions.md`. "Proposed" is not settled: do not build on it as if it were, and do not change a decided row without a new decision.

| Part | Choice | Status |
|---|---|---|
| Real-time app | Python 3.11 (MediaPipe does not support 3.14) | Decided (D-001) |
| Statistics, models, analysis | R 4.4 or newer, as the package `r/blinkstats` | Decided (D-001, D-002) |
| Python–R handoff | `models/params_vX.json`, written by R and read by Python; SQLite for logs | Decided (D-002, D-005) |
| Storage | SQLite, `python_app/storage/schema.sql`; WAL mode so R reads while Python writes | Decided (D-005) |
| Camera and image processing | OpenCV | Proposed (named by the brief) |
| Face and hand landmarks | MediaPipe Face Landmarker and Hand Landmarker | Proposed |
| Object evidence | Ultralytics YOLO11n, COCO classes | Proposed |
| Desktop window | PySide6 | Proposed |
| Dashboard | R Shiny with bslib | Proposed |
| Reports | Quarto (paper, per-trip report, website) | Proposed |
| R models | mclust, qcc, nnet, ranger, depmixS4, yardstick, pROC, lme4, ordinal, mgcv, survival | Proposed (`PROJECT_PLAN.md` §2) |
| Python lint and tests | ruff, pytest | Decided (D-006) |
| R tests | testthat, against the simulator's known truth | Decided (D-006) |
| Pipeline | GitHub Actions, `.github/workflows/checks.yml` | Decided (D-006) |
| Environments | Python venv + `requirements.txt`; R `renv` | Proposed |

## Build order

The phases are in `docs/PROJECT_PLAN.md` §11:

0. Setup
1. Sensing MVP
2. R foundation
3. Training data
4. Statistical engine
5. Pre-registration and power analysis
6. Main study
7. Analysis and outputs
8. Challenge Mode and demo

Phase 0 is partly done: the schema, the `brief_export` view and the R simulator exist.

The Python work (phases 1 and 4) and the R work (phase 2) can run in parallel, because the simulator gives R realistic data before real sessions exist.

Every task needs the team's go-ahead. Do not start a task whose dependencies are not done.

## How a task is built: spec-kit

Every task is built through spec-kit. No code is written without a spec, a plan and a task list that the team has seen. The skills are in `.claude/skills/speckit-*`; the principles are in `.specify/memory/constitution.md`.

| Step | Command | What it produces |
|---|---|---|
| 1 | `/speckit-specify` | `specs/NNN-<name>/spec.md`. One task is one feature folder. |
| 2 | `/speckit-clarify` | Open questions answered by the team, not guessed. |
| 3 | `/speckit-plan` | `plan.md`: structure, data, and which statistical-integrity and privacy rules and which performance targets the task touches. |
| 4 | `/speckit-tasks` | `tasks.md`, tests listed before the code they check. |
| 5 | `/speckit-analyze` | Consistency check. Fix findings before step 6. |
| 6 | `/speckit-implement` | The code, tests first. |

A spec links to requirement names (such as `DROWSINESS`, `DASHBOARD`, `SPEED-FPS`, listed in `docs/requirements.md`) and decisions (`D-…`). It never restates or replaces them.

## Before you write code

1. Read the requirements your task covers in `docs/requirements.md`, and the brief's wording for them.
2. Read the sections of `docs/PROJECT_PLAN.md` that mention the module you touch.
3. Use the behaviour labels exactly as the brief writes them: `Normal`, `Drowsy`, `Distracted`, `Using Phone`, `Eating`, `Drinking`, plus `Unknown` for "not observable". Use the same column names as `schema.sql`.
4. If something is unclear or contradictory, ask. Do not guess.

## How to work

- Tests first. Name each test after the requirement it checks. Show it failing.
- Build only what your task covers. No extra features, no drive-by refactors.
- Never delete, weaken or skip an existing test. If one looks wrong, report it.
- Keep changes inside the paths your task names. Touching anything else needs a reason in the pull request.
- One task, one pull request, on branch `task/<task-id>-<short-name>`.
- Never invent results, participants, accuracy figures or p-values. Say what is unverified or not yet measured.

## Rules of this repository (do not break these)

- **Python measures, R decides how to decide (D-002).** Python never holds a hand-tuned threshold, coefficient or probability. Every such number comes from `models/params_vX.json`, written by `r/blinkstats`. A fallback value used before R has run is marked `UNCALIBRATED` in the logs and the interface.
- **Every statistic in the project is computed in R**: the brief's analyses, the evaluation metrics, calibration, model training and the study analysis. Python may compute measurements (EAR, angles, distances) and apply R's parameters; it does not fit, test or summarise.
- **Never label a missing face as Normal.** When the face or eyes are not visible, the state is `Unknown` and the value is NULL, never 0.
- **An event is counted once.** Event counts and durations come from the `events` table (start and end), never from counting frames.
- **Evaluation never sees training data.** Group T participants train; Group E participants evaluate. No threshold or model is tuned on evaluation trials. The split is by participant, never by frame.
- **No raw video is stored** unless the participant consented to it in writing for that session. No names: participants are `P01`, `P02`, …
- **No real participant data in the repository.** The database file is ignored by git. Tests and fixtures use the simulator or hand-written rows.
- **Safety.** All testing is seated and stationary. The interface and documents never claim the system is a safety device or predicts crashes.
- **All results are reproducible**: every figure and number in the paper is rebuilt from the database by one `quarto render`. Nothing is pasted in by hand.

## Working principles

These hold on every task, whether or not a skill is invoked.

- **Design deep modules.** Put a lot of behaviour behind a small interface. Test through the interface only. Do not add an abstraction until two real uses exist.
- **No fix before a failing reproduction.** For any bug or slowdown, first build one fast, repeatable command that fails on the exact symptom. Then write three to five ranked hypotheses and test one variable at a time. Write the regression test before the fix. For performance, measure a baseline before changing anything. Remove all debug output before finishing.
- **Review on two separate axes.** Standards: does the change follow these rules and `RULES.md`? Spec: does it do what the requirement says, nothing missing and nothing extra? Report the two separately.
- **Think like a sceptical examiner on every change.** Could this leak training data into evaluation? Treat thousands of correlated frames as independent? Report a raw score as a probability? Hide a failure case? Also think like an attacker: what can a malformed params file or database row do? Fail closed: when a check cannot run, deny.
- **Research from primary sources.** Official documentation, package manuals, source code and the original papers for each method (EAR, PERCLOS, KSS, PVT, CUSUM, DeLong), with a link for every claim. Say plainly what was not verified.
- **Ask about decisions, look up facts.** Put each decision to the team with a recommended answer first. Never ask for something you could read yourself.
- **Pull request body.** Summary, evidence (before and after: screenshots or plots, then test output), merge danger (reversible or not, and what could break), plus the fields in `RULES.md` §6.

## Orchestrator and helper

When two coding programs work together here, one orchestrates and plans and the other helps. Claude Code orchestrates; Codex can help through the `codex-delegate` skill, inside the task's branch. The helper never claims a task, commits, pushes or merges. The orchestrator reads every diff and runs the local gate before committing.

## Commands

- `make check` — Python lint, formatting and tests, R tests, and the documentation check (what the pipeline runs)
- `make docs-check` — documentation consistency: headers, links, traceability, index
- `make docs` — build the Word documentation pack (`docs/build/out/Blink-Documentation-Pack.docx`; needs pandoc and Node.js)
- `make security` — secret scan of the repository
- `python python_app/storage/db.py` — create `data/blink.sqlite` from the schema

Not built yet: the live app, the Shiny dashboard, `quarto render`, benchmarks (`make perf`), R linting, and the check that no number is hard-coded in Python (D-002).

Setup for each system: `README.md`.

## When you finish

State plainly: what you built, which requirement IDs now pass, what you ran and its result, and what is not done or not tested.
