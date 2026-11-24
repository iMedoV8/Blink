# Implementation Guide — Start Here

| | |
|---|---|
| Document ID | BLK-DOC-40 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Research & reporting lead |
| Reviewers | Whole team |
| Related | [Vision lead guide](41-vision-lead.md), [App lead guide](42-app-lead.md), [Statistics lead guide](43-statistics-lead.md), [Research lead guide](44-research-lead.md), [Project Plan](../PROJECT_PLAN.md), [Work Breakdown](../02-planning/07-work-breakdown-structure.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First version: from a fresh laptop to the finished project, for a team new to Python and R |

---

## 0. What this guide is

The other documents say **what** Blink is and **why**. This guide says **how to build it, step by step**, starting from a laptop with nothing installed.

It is written for students who know a little Python and a little R. Every new idea is explained the first time it appears, in a box like this:

> 💡 **New idea: a box like this one.** A short explanation in plain words, usually with an everyday example.

There are five files:

| File | Who reads it |
|---|---|
| **This file** | Everyone, first. Setting up your laptop, Git, how a task is built, the timeline, the rules. |
| [41 — Vision lead](41-vision-lead.md) | The person who turns camera images into numbers (eyes, head, hands, objects). |
| [42 — App lead](42-app-lead.md) | The person who builds the live app: database, detection engine, warnings, window, study tools. |
| [43 — Statistics lead](43-statistics-lead.md) | The person who builds the R package: simulator, analyses, model training, the params file. |
| [44 — Research lead](44-research-lead.md) | The person who runs the study (ethics, volunteers, labelling) and builds the dashboard, paper and demo. |

Each worker file is split into **phases** (the same phases 0–8 as the [Project Plan §11](../PROJECT_PLAN.md#11-the-phases-in-the-order-things-depend-on-each-other)), and each phase into **steps** with a checkbox.

## 1. How to use this guide

### 1.1 The icons

| Icon | Meaning |
|---|---|
| 💡 | **New idea**: a concept explained in plain words |
| ⌨️ | **Type this**: a command or code to type |
| ✅ | **Done when**: how you know the step worked |
| 🤝 | **Hand-off**: someone else is waiting for this, or you are waiting for someone |
| ⚠️ | **Careful**: a project rule you must not break |

### 1.2 What a step looks like

Every step in the worker files has the same shape:

```
Phase 1 · Step 3 — Measure how open the eyes are
Branch: task/vision-eye-openness · Builds: DROWSINESS · Needs: Step 2 · About: 1 day
💡 the new idea
What you will build
Do it (numbered instructions)
Starter code (the key lines, explained)
Task description (what to build and test, ready to paste into your spec)
✅ Done when
🤝 Hand-off
- [ ] checkbox
```

- **Branch** is the Git branch name for the step (see §4). Names are descriptive, not codes.
- **Builds** lists the requirement names from [requirements.md](../requirements.md) that the step helps to meet.
- **About** is a rough effort guess for a beginner, not a promise.
- **Task description** is a short, precise statement of what to build and how to test it. Paste it into your spec (§5). If you use an AI assistant, it is also a good prompt to give it.

### 1.3 Tracking the work

1. The Research lead creates a **GitHub Project board** in Phase 0 (see the [Research lead guide](44-research-lead.md)).
2. The board has four columns: **To do**, **Doing**, **Review**, **Done**.
3. Every step in the worker files becomes one card. The card title is the step title; the card links to the step.
4. When you start a step, move its card to **Doing**. When you open its pull request, move it to **Review**. When it is merged, move it to **Done** and tick the checkbox in your worker file (in that same pull request).
5. At the weekly meeting, each person says: what I finished, what I am doing, what is blocking me.

## 2. The project in one page

Blink is two programs and two files that connect them:

```mermaid
flowchart LR
  CAM[Webcam] --> LIVE
  subgraph LIVE[Blink Live - Python]
    V[Vision: eyes, head,<br/>hands, objects]
    A[App: engine, warnings,<br/>window, study tools]
    V -->|FrameFeatures| A
  end
  A -->|writes| DB[(data/blink.sqlite)]
  DB -->|reads| R
  subgraph R[Blink Lab - R]
    S[blinkstats package:<br/>analyses, training]
    SH[Shiny dashboard,<br/>Quarto paper]
    S -->|functions| SH
  end
  S -->|writes| P[models/params_vN.json]
  P -->|reads| A
```

**Who owns what:**

| Piece | Owner | Language |
|---|---|---|
| Camera and measurements (`python_app/capture.py`, `python_app/vision/`) | Vision lead | Python |
| Database, engine, warnings, window, study tools (`python_app/storage/`, `engine/`, `ui/`, `study/`) | App lead | Python |
| The R package (`r/blinkstats/`), the params file | Statistics lead | R |
| Ethics, sessions, labelling, dashboard (`r/shiny/`), paper (`r/quarto/`), demo | Research lead | R + organisation |

### 2.1 The four hand-offs

The four parts only touch each other in four places. Agree on each one early, write it down, and do not change it without telling the other person.

| # | From → To | What is handed over | Defined in | First needed |
|---|---|---|---|---|
| 1 | Vision → App | `FrameFeatures`: one record of measurements per camera frame | [Vision guide, Phase 1 Step 10](41-vision-lead.md#phase-1--step-10--the-framefeatures-hand-off) | Week 5 |
| 2 | App → Statistics and Research | The database file, structure in `schema.sql` | [Database Design](../04-design/20-database-design.md) | Week 2 |
| 3 | Statistics → App | `models/params_vN.json`: every number the app uses | [Interface Control Document §2](../04-design/22-interface-control-document.md#2-if-1--params-file-params_vnjson) | Week 2 (v0), week 10 (v1) |
| 4 | Statistics → Research | R functions that compute the analyses, used by Shiny and Quarto | [ICD §9](../04-design/22-interface-control-document.md#9-if-6--r-package-interface-exported-functions-summary) | Week 4 |

> 💡 **New idea: an interface (or contract).** When two people build two halves of a machine, they first agree on exactly how the halves join: the shape of the plug and the socket. Then each person can build their half alone. In Blink the "plugs" are the four hand-offs above.

## 3. Phase 0 for everyone: set up your laptop

Everyone does this section, in order. Plan about **half a day**. Where Mac and Windows differ, both are shown.

> ⚠️ **Windows steps were written from official documentation but not tested on a Windows laptop.** If a Windows step fails, write down the exact error, fix it with the team, and correct this guide in a pull request.

### 3.1 Accounts

1. Create a free **GitHub** account at <https://github.com/signup>, if you do not have one.
2. Send your GitHub username to the repository owner, who invites you to the private repository `iMedoV8/Blink`.
3. Accept the invitation from the email GitHub sends you.

### 3.2 Open a terminal

> 💡 **New idea: the terminal.** A window where you type commands instead of clicking. You type a command, press Enter, and the computer replies with text. Every command in this guide is typed in a terminal.
> - **Mac:** open the app called **Terminal** (press ⌘ + Space and type "Terminal").
> - **Windows:** after step 3.3 you will have **Git Bash**. Use Git Bash for every command in this guide, because it understands the same commands as the Mac terminal.

> 💡 **New idea: a path.** The address of a file or folder, like `~/Projects/Blink/README.md`. `~` means your home folder. `cd folder` ("change directory") moves you into a folder; `pwd` prints where you are; `ls` lists what is there.

### 3.3 Install the tools

**Mac.** First install **Homebrew**, the Mac's package installer: follow the one-line command on <https://brew.sh>. Then, in Terminal:

```bash
brew install git gh python@3.11 make gitleaks node
```

```bash
brew install --cask visual-studio-code r-app rstudio quarto
```

**Windows.** Open **PowerShell** (Start menu → type "PowerShell") and install with **winget**, Windows' package installer (already on Windows 10 and 11):

```bash
winget install --id Git.Git -e
```

```bash
winget install --id Python.Python.3.11 -e
```

```bash
winget install --id RProject.R -e
```

```bash
winget install --id RProject.Rtools -e
```

```bash
winget install --id Posit.RStudio -e
```

```bash
winget install --id Posit.Quarto -e
```

```bash
winget install --id Microsoft.VisualStudioCode -e
```

```bash
winget install --id ezwinports.make -e
```

```bash
winget install --id Gitleaks.Gitleaks -e
```

```bash
winget install --id GitHub.cli -e
```

```bash
winget install --id OpenJS.NodeJS.LTS -e
```

Close PowerShell and open **Git Bash** from the Start menu. From now on, use Git Bash.

**What each tool is for:**

| Tool | What it does | Who needs it |
|---|---|---|
| Git | Keeps the history of every file and lets four people work on the same project | Everyone |
| gh | GitHub from the terminal: sign in, open pull requests | Everyone |
| Python 3.11 | Runs the live app | Everyone (the docs checker is Python too) |
| R + RStudio | Runs the statistics. RStudio is a friendly editor for R | Everyone |
| Rtools (Windows only) | Lets R build packages that contain C code | Windows users |
| Quarto | Builds the paper and reports | Research lead, Statistics lead |
| make | Runs the project's shortcut commands (`make check`) | Everyone |
| gitleaks | Scans for passwords or keys committed by accident | Everyone |
| Node.js | Only for `make docs` (draws the diagrams in the Word pack) | Whoever builds the Word pack |
| VS Code | A friendly editor for Python and Markdown | Everyone |

> ⚠️ **Python version.** Use **Python 3.11**, as decided in [D-001](../decisions.md). Newer MediaPipe versions now also support newer Python, but every library in our list is known to work on 3.11 ([OQ-21](../00-open-questions.md)). **Intel Macs:** current MediaPipe only ships for Apple-silicon Macs; see §10 Troubleshooting.

### 3.4 Check the installs

Type each command. Each should print a version number, not "command not found".

```bash
git --version
```

```bash
python3.11 --version
```

(On Windows the Python command is `py -3.11 --version`.)

```bash
R --version
```

```bash
quarto --version
```

```bash
make --version
```

```bash
gitleaks version
```

If one fails, see §10 Troubleshooting ("command not found").

> 💡 **AI assistants are optional.** You can build every step of this guide by hand. If you like to use an AI coding assistant (Claude Code, Codex, GitHub Copilot or another), install it now by following its own instructions. The rules are the same either way: you must understand and be able to explain every line you commit.

### 3.5 Tell Git who you are, and sign in to GitHub

```bash
git config --global user.name "Your Name"
```

```bash
git config --global user.email "the-email-you-use-on-github@example.com"
```

```bash
gh auth login
```

Answer the questions: GitHub.com → HTTPS → "Login with a web browser".

### 3.6 Get the project

> 💡 **New idea: cloning.** The project lives on GitHub. **Cloning** downloads a full copy, with its whole history, to your laptop. You work on your copy and send changes back with a pull request (§4).

```bash
mkdir -p ~/Projects && cd ~/Projects
```

```bash
gh repo clone iMedoV8/Blink
```

```bash
cd Blink
```

Open the folder in VS Code: `code .` (the dot means "this folder"). Install the VS Code extensions it suggests: **Python**, **Ruff**, **Markdown Preview Mermaid Support**.

### 3.7 Create the Python environment

> 💡 **New idea: a virtual environment (venv).** A private box of Python libraries just for this project, kept in the folder `.venv`. Different projects can then use different versions without breaking each other. You "activate" the box before working; your prompt then starts with `(.venv)`.

> 💡 **New idea: pip and packages.** A **package** (or library) is code someone else wrote that you can use, like OpenCV for cameras. **pip** downloads and installs packages. `requirements.txt` lists the packages this project needs, so everyone installs the same ones.

**Mac:**

```bash
python3.11 -m venv .venv
```

```bash
source .venv/bin/activate
```

**Windows (Git Bash):**

```bash
py -3.11 -m venv .venv
```

```bash
source .venv/Scripts/activate
```

**Both:**

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r python_app/requirements.txt -r python_app/requirements-dev.txt
```

This downloads a lot (YOLO pulls in PyTorch, about 1 GB). It can take 10–20 minutes.

> ⚠️ **If the install fails on `simpleaudio`:** that library has no ready-made version for Python 3.11, so pip tries to compile it and fails without a C compiler. It is used only for the warning sound, and the team is replacing it ([OQ-20](../00-open-questions.md)). Until then, remove the `simpleaudio` line from your **local** copy of `python_app/requirements.txt`, run the install again, and do not commit that change.

**Every time you open a new terminal** to work on Blink, go to the folder and activate the environment again (`cd ~/Projects/Blink`, then `source .venv/bin/activate` or `source .venv/Scripts/activate`).

### 3.8 Set up R

Open **RStudio**. In the **Console** pane (bottom left, where you see `>`), type:

```r
install.packages(c("testthat", "devtools", "DBI", "RSQLite", "dplyr", "tidyr", "ggplot2", "jsonlite"))
```

This installs the packages needed now. Each worker file adds the packages for its own steps. The full list is in the [README](../../README.md#setup).

> 💡 **New idea: the R console versus a script.** The **console** runs one line at a time, immediately (good for trying things). A **script** (`.R` file) is a saved list of lines you can run again. In RStudio: File → New File → R Script; select lines and press Ctrl + Enter (Cmd + Enter on Mac) to run them.

### 3.9 Run the checks

The project has one command that checks everything: Python style, Python tests, R tests, and the documents.

```bash
make check PY=.venv/bin/python
```

(On Windows: `make check PY=.venv/Scripts/python`.)

✅ **Done when** the last lines look like this (the numbers grow as the project grows):

```
4 passed in 0.05s
...
[ FAIL 0 | WARN 0 | SKIP 0 | PASS 8 ]
docs-check: 65 documents, 0 problem(s)
```

Then run the secret scan:

```bash
make security
```

✅ **Done when** it says `no leaks found`.

### 3.10 Try the simulator

The R simulator already exists. It creates a fake driver with known behaviour, which you will use a lot:

```bash
Rscript -e 'source("r/blinkstats/R/simulate.R"); s <- simulate_session(seed = 1); print(head(s$observations)); print(s$events)'
```

✅ **Done when** you see a table of numbers (eye openness, head angle…) and a list of events.

### 3.11 Your first pull request (practice)

Everyone does one small, real pull request, to practise the workflow in §4 before writing code:

1. Create a branch: `git switch -c task/team-names-<yourname>`.
2. Open [the stakeholder register](../01-initiation/04-stakeholder-register.md) and replace `[TEAM TO FILL]` next to your role with your name.
3. Follow §4.3 from "commit" to "pull request".
4. Another team member reviews and merges it.

This also answers [OQ-10](../00-open-questions.md) (who holds which role).

- [ ] Accounts and repository access
- [ ] Tools installed and checked
- [ ] Project cloned, Python environment created, packages installed
- [ ] R packages installed
- [ ] `make check` and `make security` pass
- [ ] Simulator runs
- [ ] First pull request merged

## 4. Learn just enough

You do not need to be an expert. This section gives the minimum, with links to free official tutorials for more.

### 4.1 Git in ten minutes

> 💡 **New idea: a commit.** A saved snapshot of your changes, with a message saying what you did. Git keeps every commit, so you can always go back.

> 💡 **New idea: a branch.** A separate line of work. `main` is the shared, always-working version. You make a branch for each step, work there, and only join it back to `main` when it is reviewed. Your half-finished work never breaks anyone else's.

> 💡 **New idea: a pull request (PR).** A request on GitHub to join your branch into `main`. The team sees exactly what changed, the automatic checks run, someone reviews it, then it is **merged**.

> 💡 **New idea: a merge conflict.** When two people change the same lines differently, Git cannot guess which version is right and asks you to choose. See §10.

The commands you will use every day:

| Command | What it does |
|---|---|
| `git status` | Shows which files you changed |
| `git switch main` then `git pull` | Go to `main` and download everyone's latest work |
| `git switch -c task/<name>` | Create a new branch for a step and move onto it |
| `git add <file>` | Choose a file to include in the next commit |
| `git commit -m "Add eye openness measurement"` | Save a snapshot with a message (imperative, under 72 characters) |
| `git push -u origin HEAD` | Upload your branch to GitHub |
| `gh pr create --fill` | Open a pull request for the branch |

More: the free [Pro Git book, chapters 1–3](https://git-scm.com/book/en/v2).

### 4.2 Python in one page

| Idea | Example | In words |
|---|---|---|
| Variable | `ear = 0.27` | A named box holding a value |
| List | `states = ["Normal", "Drowsy"]` | An ordered collection |
| Dictionary | `p = {"Normal": 0.9, "Drowsy": 0.1}` | Values looked up by a name (key) |
| Function | `def mean(xs): return sum(xs) / len(xs)` | A reusable recipe: inputs in, answer out |
| `None` | `ear = None` | "No value". We use it for **missing**, never 0 |
| Import | `import numpy as np` | Use a package |
| Class | `class Camera: ...` | A blueprint that bundles data and the functions that work on it |
| Dataclass | `@dataclass class FaceObs: ear: float` | A simple class that is just a named record of values |
| Test | `def test_ear(): assert ear(points) == 0.3` | A small program that checks your code gives the right answer |

> 💡 **New idea: a test.** A tiny program that runs your code on an input where you already know the right answer, and fails loudly if the answer is wrong. `pytest` finds every function whose name starts with `test_` and runs it. We write the test **first**, watch it fail, then write the code until it passes. That is how we know the code is right, and that it stays right later.

More: the official [Python tutorial](https://docs.python.org/3.11/tutorial/), sections 3–6 and 9; the [pytest getting-started page](https://docs.pytest.org/en/stable/getting-started.html).

### 4.3 R in one page

| Idea | Example | In words |
|---|---|---|
| Vector | `ear <- c(0.31, 0.29, 0.12)` | A list of values of one type. `<-` means "store in" |
| Function | `mean(ear)` | Apply a recipe |
| Data frame | `d <- data.frame(t = 1:3, ear = ear)` | A table: columns are vectors of the same length |
| Column | `d$ear` | One column of a table |
| Filter rows | `d[d$ear < 0.2, ]` or `dplyr::filter(d, ear < 0.2)` | Keep the rows that match |
| Pipe | `d \|> dplyr::filter(ear < 0.2) \|> nrow()` | "Then": pass the result on to the next function |
| Missing | `NA` | R's "no value", the same idea as Python's `None` |
| Your own function | `rate <- function(n, hours) n / hours` | A recipe you write |
| Test | `test_that("ANALYSIS: rate is per hour", expect_equal(rate(6, 2), 3))` | Same idea as a Python test |

> 💡 **New idea: an R package.** A folder with a fixed shape (`DESCRIPTION`, `R/`, `tests/`) that bundles functions, their documentation and their tests. Our package is `r/blinkstats`. `devtools::load_all("r/blinkstats")` loads every function in it while you work; `devtools::test("r/blinkstats")` runs its tests.

More: the free book [R for Data Science (2e)](https://r4ds.hadley.nz/), chapters 1–9; [testthat basics](https://testthat.r-lib.org/articles/testthat.html).

## 5. How every task is built

The project rule ([AGENTS.md](../../AGENTS.md)) is: **no code without a spec, a plan and a task list the team has seen, and tests before code.** These are short documents, and they save time: they make you think before you type, and they let a teammate check your idea before you spend days on it.

> 💡 **New idea: spec, plan and task list.**
> - **Spec** (`spec.md`): **what** the step must do and why, and how we will know it works. No code.
> - **Plan** (`plan.md`): **how** you will build it: which files, which functions, which tests, which project rules (RULES.md §3) and speed targets (`SPEED-…`) it touches, or "none".
> - **Task list** (`tasks.md`): the small steps in order, with each **test listed before** the code it checks.
>
> They live in a folder per step: `specs/NNN-short-name/` (`NNN` is the next free number, such as `004`).

### 5.1 Two ways to write them (your choice)

| | **By hand** | **With an AI assistant** |
|---|---|---|
| How | Copy the three templates from `.specify/templates/overrides/` into your `specs/NNN-short-name/` folder and fill them in. Start the spec from the step's **Task description**. | The repository is set up for **spec-kit**, a tool that drafts the three documents with an AI assistant and then helps write the code, tests first. It is installed for Claude Code (`/speckit-specify`, then `/speckit-clarify`, `/speckit-plan`, `/speckit-tasks`, `/speckit-analyze`, `/speckit-implement`). Spec-kit also supports Codex, Copilot and others; adding one is a small set-up task for the team. Any other assistant works too: give it the Task description and the documents the step links to. |
| You must still | Review what you wrote with the step's links open | **Read every line** the assistant produces. Fix anything wrong or extra. You are the author, not the assistant |

Either way, the result is the same three documents, reviewed by you, and then code with tests.

### 5.2 The loop for every step

1. **Get the latest `main` and make your branch.**
   ```bash
   git switch main && git pull && git switch -c task/vision-eye-openness
   ```
2. **Write the spec, plan and task list** (§5.1). Check:
   - the spec says what the step says, names the right requirements, and adds nothing extra;
   - every open point is answered by the team, never guessed;
   - the plan names the files, the tests, the rules and the speed targets it touches;
   - the task list puts each test before its code.
3. **Write the tests first and run them: they must fail** (the code does not exist yet). That proves the test really checks something.
4. **Write the code** until the tests pass. Keep it to what the step asks: no extra features.
5. **Run the local gate** and read the output:
   ```bash
   make check PY=.venv/bin/python && make security
   ```
6. **Commit and push**, then open the pull request. The body states what changed, the tests and their results, the requirement names, the rules touched, the speed targets and what is not tested ([RULES.md §6](../../RULES.md#6-pull-requests-and-ci)). The template on GitHub lists these fields.
7. **Review.** A different team member reviews, on two separate questions:
   - **Standards:** does it follow AGENTS.md and RULES.md (tests first, no numbers in Python, missing = `None`)?
   - **Spec:** does it do what the step and requirement say, nothing missing, nothing extra?
8. When the checks on GitHub are green and the reviewer approves, **squash merge** on GitHub. Tick the checkbox in your worker file.

You must be able to explain every line of your code in the presentation, however it was written.

### 5.3 A worked example

The Statistics lead starts "Phase 2 · Step 4 — Count episodes and their length". The step's Task description says:

```text
Build blinkstats::episode_summary(events, sessions) for requirement ANALYSIS. For each session
and behaviour it returns the number of episodes, total and median duration, and episodes per
valid hour (valid_seconds / 3600). Episodes come from the events table only, never from counting
observation rows. Missing durations (open events) are excluded and counted separately. Tests use
simulate_session() where the true episodes are known.
```

1. They make the branch `task/stats-episodes` and the folder `specs/004-episode-summary/`.
2. **Spec:** they paste the Task description in, add how to check it ("on `simulate_session(seed = 1)` the counts equal the true episodes"), and notice one open point: do incomplete events count? The [Analysis Plan](../05-research/28-statistical-analysis-plan.md) answers it, so they write the answer in.
3. **Plan:** one function in `R/analytics.R`, one test file `tests/testthat/test-episodes.R`; it touches the rules "events counted once" and "rates per valid hour"; speed targets: none.
4. **Tasks:** write the test with the known simulator answer → run it, see it fail → write the function → run it, see it pass.
5. Gate, pull request, review, merge.

### 5.4 When you are stuck

1. Re-read the step and the documents it links to.
2. Read the error message from the top: the first line that says "error" is usually the real one. Search it online with the package name.
3. For anything broken or wrong, follow the project rule "**no fix before a failing reproduction**" ([AGENTS.md](../../AGENTS.md)): first make one short command that shows the problem every time, then test one idea at a time.
4. Still stuck after an hour? Post the error in the team chat with what you tried. Asking early is good teamwork, not weakness.

## 6. Timeline

There is no fixed deadline ([D-004](../decisions.md)). This is a **suggested** order for four people working part-time, about **16 weeks**. What really sets the pace is the **ethics approval**: no volunteer can be recorded before it (Research lead, Phase 0).

### 6.1 Week by week

| Week | Vision lead | App lead | Statistics lead | Research lead |
|---|---|---|---|---|
| 1 | Phase 0 setup; spikes 1–2 | Phase 0 setup; read the design docs | Phase 0 setup; R practice | Phase 0 setup; board; **send ethics request** |
| 2 | Spikes 3–5 | Schema v2, database writer | **params v0** 🤝, `load_blink` | Consent forms, recruitment plan, design stills |
| 3 | Camera module, face points | Params loader, simple engine | Extend the simulator | Shiny skeleton on simulated data |
| 4 | Eyes (EAR, blinks), mouth | Events and warnings | Frequencies, episodes 🤝 | Shiny Live tab |
| 5 | Head pose, gaze, visibility | Live window MVP | Rates, time of session | Shiny Sessions tab; Group T recruiting |
| 6 | Hands, objects, **FrameFeatures** 🤝 | Wiring, brief CSV, smoke test | Confidence, session comparison, accuracy | Session-day checklist; labelling practice |
| 7 | Help Group T sessions | Study Runner, KSS prompt | Recovery and coverage tests | **Group T sessions** |
| 8 | Fix sensing bugs; speed benchmark | Full params loader | Eye mixture, PERCLOS, head-pose model, CUSUM | Group T sessions, labelling |
| 9 | Speed fixes | Probability model, HMM filter | Classifier, HMM, confidence calibration | Shiny Model Lab draft |
| 10 | Lighting, angle, glasses tests | Calibration wizard, reaction test | **params v1** 🤝, calibration script | Analysis plan co-writing |
| 11 | "Phone on desk" evidence; study set-up | Black Box, bars, no-numbers check; freeze params | **Power analysis**; analysis plan frozen | `prereg-v1.0` tag; Group E recruiting |
| 12–13 | Session support | Session support, bug fixes | Session support; analyses on simulated data | **Group E sessions**, labelling, kappa |
| 14 | Demo laptop set-up | Challenge Mode, replay mode | Accuracy, H1–H4 analyses | Remaining Shiny tabs, Quarto paper |
| 15 | Offline package | Bug fixes | Model card results, Challenge statistics | Trip report, website |
| 16 | Rehearsals | Rehearsals | Rehearsals | Demo script, 2 rehearsals, Word pack, close-out |

```mermaid
gantt
    title Blink - suggested timeline (weeks are relative)
    dateFormat  YYYY-MM-DD
    axisFormat  W%W
    section Everyone
    Phase 0 setup                 :p0, 2027-01-04, 7d
    section Vision
    Spikes                        :v0, after p0, 7d
    Sensing MVP                   :v1, after v0, 28d
    Speed and conditions          :v4, 2027-02-22, 21d
    section App
    Database, engine, alerts, UI  :a1, after p0, 35d
    Study tools                   :a3, after a1, 7d
    Statistical engine            :a4, after a3, 28d
    Challenge and replay          :a8, 2027-04-05, 14d
    section Statistics
    params v0 and R foundation    :s2, after p0, 42d
    Training and params v1        :s3, 2027-02-22, 21d
    Power and pre-registration    :s5, after s3, 7d
    Study analysis                :s7, 2027-04-05, 21d
    section Research
    Ethics request and materials  :r0, 2027-01-04, 28d
    Shiny v1                      :r2, 2027-01-18, 28d
    Group T sessions              :r3, 2027-02-15, 14d
    Group E sessions              :r6, 2027-03-22, 14d
    Paper, dashboard, demo        :r7, 2027-04-05, 28d
```

(The dates in the chart are placeholders; only the order and the lengths matter.)

### 6.2 Who waits for whom

| Waiting person | Waits for | From | Until then, work on |
|---|---|---|---|
| App lead | `params_v0.json` | Statistics lead, week 2 | The database writer (needs nothing) |
| App lead | `FrameFeatures` from the camera | Vision lead, week 6 | Fake `FrameFeatures` made by hand in tests |
| Statistics lead | Real sessions in the database | Group T sessions, week 7–8 | The simulator: every analysis is built on fake data first |
| Research lead | Analysis functions | Statistics lead, from week 4 | Shiny layout on simulated data |
| Everyone (sessions) | **Ethics approval** | University, via Research lead | Everything else; no volunteer is recorded before approval |
| Group E sessions | Frozen analysis plan and `params_v1` | Statistics and App leads, week 11 | Group T labelling, Shiny |

## 7. The rules you must never break

These come from [RULES.md](../../RULES.md). In plain words:

1. ⚠️ **Python measures, R decides how to decide.** Python never contains a hand-picked cut-off, weight or probability. Every such number comes from `models/params_vN.json`, written by R. If you are about to type a number like `0.21` into Python, stop: it belongs in R.
2. ⚠️ **A hidden face is `Unknown`, never `Normal`.** A missing measurement is `None` in Python, `NULL` in the database and `NA` in R, never `0`.
3. ⚠️ **Count episodes, not frames.** "How many drowsy episodes" comes from the `events` table (start and end), never from counting rows of `observations`.
4. ⚠️ **Training people and testing people are different people.** Group T trains, Group E tests. Nothing is tuned on Group E.
5. ⚠️ **No names, no video, no data in Git.** Volunteers are `P01`, `P02`… The database file never goes on GitHub. Tests use the simulator or hand-made rows only.
6. ⚠️ **Seated and stationary only.** Blink is a student prototype, not a safety device. Never test it while driving.
7. ⚠️ **Tests first, and never weaken a test** to make your code pass.
8. ⚠️ **Never invent a result.** If something has not been measured, say "not measured yet".

## 8. Is it finished? The final checklist

The project is finished when every requirement has a step that built it and a test that proves it. Tick this table at the end (it mirrors the [Traceability Matrix](../03-requirements/17-traceability-matrix.md)).

| Requirement | Built by (worker · phase) | Proven by |
|---|---|---|
| MONITORING | Vision · P1 Step 2; App · P1 Step 8 | Camera test with a recorded fixture; acceptance test |
| DROWSINESS | Vision · P1 Steps 4–5; Statistics · P3 Steps 1–4; App · P4 | Measurement fixture tests; recovery tests; acceptance test |
| DISTRACTION | Vision · P1 Steps 6–7; Statistics · P3 Step 3 | Head-pose fixture tests; Mahalanobis test |
| PHONE, EATING, DRINKING | Vision · P1 Steps 8–10, P4 Step 4; Statistics · P3 Steps 5–6 | Distance fixture tests; leave-one-person-out results |
| CLASSIFY | App · P1 Step 3, P4 Steps 2–3 | Engine tests; Python–R agreement test |
| SCREEN-WARNING, SOUND-ALERT | App · P1 Steps 5–6 | Alert policy tests; screenshots |
| EVENT-LOG | App · P1 Steps 1, 4, 7 | Schema and export tests |
| ANALYSIS | Statistics · P2 | testthat on simulated data |
| ACCURACY | Statistics · P2 Step 9, P7 Step 1 | Bootstrap tests; the paper |
| DASHBOARD | Research · P2, P7 | Shiny screenshots; e2e tests |
| CONDITIONS | Vision · P4 Step 3; Statistics · P7 (H4) | Conditions report |
| SAFETY | Everyone | Disclaimers in the app, the README and the paper |
| STAT-MODELS | Statistics · P3; App · P4 Step 9 | Params schema validation; the no-numbers check |
| CONFIDENCE | Statistics · P3 Step 8 | Reliability chart and Brier score |
| FATIGUE-STUDY | App · P3, P4 Step 6; Statistics · P7 | H2 and H3 results |
| EXPERIMENT | Research · P5–P6; Statistics · P5 | Tag `prereg-v1.0`; kappa |
| SIMULATOR | Statistics · P2 Step 2, P5 | Recovery and coverage tests; power curve |
| CALIBRATION | Statistics · P3 Steps 1, 10; App · P4 Step 5 | Calibration tests; wizard screenshots |
| BLACK-BOX | App · P4 Step 8; Research · P7 | Replay test; trip report |
| CHALLENGE | App · P8 Step 1; Statistics · P8; Research · P7 | Challenge tests; rehearsal |
| SPEED-FPS, SPEED-ALERT | Vision · P4 Step 1 | `make perf` numbers on the demo laptop |
| SPEED-DASHBOARD, SPEED-REPORT | Research · P7 | Timed refresh; timed `quarto render` |

## 9. If you have only three people

One person takes **both** the Vision and the App roles ([OQ-14](../00-open-questions.md)). Do the steps in this order, so nothing waits:

1. App P1 Steps 1–2 (database writer, params loader): the Statistics and Research leads need the database early.
2. Vision P0 spikes, then Vision P1 Steps 1–10 (all the measurements).
3. App P1 Steps 3–8 (engine, events, warnings, window, wiring).
4. App P3 (Study Runner) before Group T sessions.
5. Vision P4 and App P4 together, alternating.
6. Skip the optional extras ([Project Plan §9](../PROJECT_PLAN.md#9-optional-extras-only-if-theres-time)). The Research lead takes over the demo laptop set-up (Vision P8).

## 10. Troubleshooting

| Problem | What to do |
|---|---|
| **"command not found"** after installing | Close the terminal and open a new one (it reloads the list of programs). On Windows, check the installer's "Add to PATH" option was ticked; re-run the installer if not. |
| **Camera does not open on Mac** | System Settings → Privacy & Security → Camera → allow Terminal (or VS Code). Restart the terminal. |
| **Camera does not open on Windows** | Settings → Privacy & security → Camera → turn on "Let desktop apps access your camera". Close other apps using the camera (Teams, Zoom). |
| **MediaPipe will not install** | Check `python --version` inside the activated `.venv` says 3.11. If you made the venv with another Python, delete `.venv` and make it again with 3.11. |
| **Intel Mac: no MediaPipe version found** | Current MediaPipe only ships for Apple-silicon Macs. Install the last version with Intel wheels: `pip install "mediapipe==0.10.21"` (the Tasks API used in this guide is the same). Tell the team. |
| **`simpleaudio` fails to build** | See the note in §3.7; it is being replaced ([OQ-20](../00-open-questions.md)). |
| **`make` not found on Windows** | Use Git Bash, not PowerShell. If still missing, re-run `winget install --id ezwinports.make -e` and open a new Git Bash. |
| **`make check` uses the wrong Python** | Always pass `PY=.venv/bin/python` (Mac) or `PY=.venv/Scripts/python` (Windows). |
| **An R package fails to install** | On Windows, install Rtools (§3.3) and restart RStudio. On Mac, run `xcode-select --install` once. Then try again. Read the first line that says "error", not the last. |
| **R cannot find the database** | R's working folder must be the project folder: in RStudio, File → Open Project, or `setwd("~/Projects/Blink")`. |
| **Merge conflict** | `git switch main && git pull`, then `git switch your-branch && git merge main`. Git marks the clashing lines with `<<<<<<<`, `=======`, `>>>>>>>`. Keep the right lines, delete the markers, `git add` the file, `git commit`. Ask the person who wrote the other version if unsure. |
| **I committed a secret or real data by mistake** | Stop. Do not push. Tell the team immediately. If already pushed, the history must be cleaned and the secret changed; a deleted line is still in Git's history. |
| **The checks fail on GitHub but pass on my laptop** | Open the failed check on the pull request page, read the log, and reproduce it locally with the same command. Usually a file you forgot to `git add`. |

Sources for the install steps: [Homebrew](https://brew.sh), [winget](https://learn.microsoft.com/windows/package-manager/winget/), [Python 3.11 venv](https://docs.python.org/3.11/library/venv.html), [CRAN Rtools](https://cran.r-project.org/bin/windows/Rtools/), [Quarto](https://quarto.org/docs/get-started/), [MediaPipe on PyPI](https://pypi.org/project/mediapipe/).
