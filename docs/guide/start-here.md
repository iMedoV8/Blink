# Build Guide — Start Here

This guide takes each of us **from a laptop with nothing installed to the finished project**, step by step. It is written for students who know a little Python and a little R. Every new idea is explained the first time it appears:

> 💡 **New idea: a box like this one.** A short explanation in plain words.

| File | Who reads it |
|---|---|
| **This file** | Everyone, first: laptop set-up, Git, how a task is built, the rules |
| [Vision lead](vision-lead.md) | Camera images → numbers (eyes, mouth, head, hands, objects) |
| [App lead](app-lead.md) | The live app: database, detector, events, warnings, window, worker thread |
| [Model lead](model-lead.md) | R: the features, personal set-up, the six-state model, params file, fair accuracy, H1 |
| [Analysis lead](analysis-lead.md) | R: the brief's analyses, fatigue (H2), Challenge statistics, dashboard, paper results |

Everyone also shares the non-coding jobs (recruiting, running sessions, the paper, the demo); who coordinates each is in [team-plan.md §1](../team-plan.md#1-roles).

The plan itself is in [PROJECT_PLAN.md](../PROJECT_PLAN.md); the week-by-week timeline is in [team-plan.md §2](../team-plan.md#2-timeline-suggested-about-12-weeks-part-time).

## 1. How to use this guide

| Icon | Meaning |
|---|---|
| 💡 | **New idea**, explained simply |
| ✅ | **Done when**: how you know the step worked |
| 🤝 | **Hand-off**: someone is waiting for this, or you wait for someone |
| ⚠️ | **Careful**: a project rule |
| ☕ | **In Java terms**: the same idea in Java and Spring Boot (see §4.4) |

**Phase numbers mean the same in every guide** (Phase 4 is always freezing the analysis plan, Phase 5 the study, Phase 7 the demo), so each guide skips the phases that have no work for that role.

Every step has: a **branch** name (§4), the **requirements** it builds (names from [requirements.md](../requirements.md)), what to build, **code** (usually the whole file and its tests, explained), a **task description** (paste it into your spec; if you use an AI assistant, it is also a good prompt), a ✅ check and a checkbox.

**The code blocks.** The first line of a block names its file. `# python_app/measures.py` means "create this file"; `# add to python_app/measures.py` means "add this at the end of that file" (move its `import` lines up to the top of the file); `# add inside class Vision (python_app/vision.py)` means "add these methods inside that class". A block without such a line is a piece to fit into code you already have. Every block with a file name was run and its tests passed when the guide was written. Type the code yourself rather than pasting it: you will understand it, and you must be able to explain every line you commit. Before committing Python, run `ruff check --fix .` (it puts the `import` lines in the order the checks expect) and then `ruff format .` (it lays the code out).

**Tracking:** the team lead (see [team-plan.md §1](../team-plan.md#1-roles)) makes a GitHub Project board (To do / Doing / Review / Done) with one card per step. Move your card as you go; tick the checkbox in your guide file in the same pull request that finishes the step.

## 2. The four parts and how they connect

| Part | Owner | Folder |
|---|---|---|
| Camera, measurements, study screens | Vision lead | `python_app/camera.py`, `measures.py`, `vision.py`, `study.py` |
| Detector, events, warnings, database, window | App lead | `python_app/detector.py`, `storage/db.py`, `window.py`, `main.py`, `replay.py` |
| The model and the params file | Model lead | `r/blinkstats/` (model, set-up, accuracy files), `models/` |
| Analyses, dashboard, reports | Analysis lead | `r/blinkstats/` (analysis, fatigue, Challenge files), `r/shiny/`, `r/quarto/` |

**The three hand-offs:**

| From → to | What | Defined in | Needed by |
|---|---|---|---|
| Vision → App | `FrameFeatures`, one record per frame | [design.md §2](../design.md#2-the-python-app) | Week 4 (fake records until then) |
| Model → App | `models/params_vN.json` | [design.md §4](../design.md#4-the-params-file-modelsparams_vnjson) | Week 2 (`v0`) |
| App → Model and Analysis | The database (`schema.sql`) | [design.md §3](../design.md#3-the-database) | Already exists |

> 💡 **New idea: an interface.** When two people build two halves of a machine, they first agree exactly how the halves join. Then each builds alone. If you need to change a hand-off, tell the other person first.

## 3. Set up your laptop (everyone, about half a day)

> ⚠️ The Windows steps come from official documentation but were not tried on a Windows laptop. If one fails, write down the exact error and fix this guide in a pull request.

### 3.1 Accounts

1. Create a free **GitHub** account (<https://github.com/signup>).
2. Send your username to the repository owner, who invites you to the private repository `iMedoV8/Blink`; accept the email invitation.

### 3.2 The terminal

> 💡 **New idea: the terminal.** A window where you type commands instead of clicking. **Mac:** the Terminal app. **Windows:** use **Git Bash** (installed in 3.3) for every command in this guide. `cd folder` moves into a folder, `pwd` shows where you are, `ls` lists what is there. `~` is your home folder.

### 3.3 Install the tools

**Mac** (first install Homebrew from <https://brew.sh>):

```bash
brew install git gh python@3.11 make gitleaks node
```

```bash
brew install --cask visual-studio-code r-app rstudio quarto
```

**Windows** (in PowerShell, one at a time; then close it and use Git Bash):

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

| Tool | What for |
|---|---|
| Git, gh | History of every file; working with GitHub |
| Python 3.11 | The live app (version decided in [D-001](../decisions.md)) |
| R, RStudio (+ Rtools on Windows) | The statistics; RStudio is a friendly R editor |
| Quarto | The paper and reports |
| make | The shortcut commands (`make check`) |
| gitleaks | Checks no password or key is committed |
| Node.js | Only for `make docs` (the Word pack) |
| VS Code | A friendly editor for Python and Markdown |

> 💡 **AI assistants are optional.** You can build every step by hand. If you like an AI coding assistant (Claude Code, Codex, Copilot or another), install it by its own instructions. Either way, you must understand and be able to explain every line you commit.

Check each install prints a version: `git --version`, `python3.11 --version` (Windows: `py -3.11 --version`), `R --version`, `quarto --version`, `make --version`, `gitleaks version`. If one says "command not found", see §9.

### 3.4 Git and the project

```bash
git config --global user.name "Your Name"
```

```bash
git config --global user.email "the-email-you-use-on-github@example.com"
```

```bash
gh auth login
```

```bash
mkdir -p ~/Projects && cd ~/Projects && gh repo clone iMedoV8/Blink && cd Blink
```

Open it in VS Code with `code .` and install the suggested extensions (Python, Ruff).

### 3.5 The Python environment

> 💡 **New idea: a virtual environment.** A private box of Python packages just for this project, in the `.venv` folder. "Activate" it before working; your prompt then starts with `(.venv)`. **pip** installs packages; `requirements.txt` lists the ones we need.

**Mac:**

```bash
python3.11 -m venv .venv && source .venv/bin/activate
```

**Windows (Git Bash):**

```bash
py -3.11 -m venv .venv && source .venv/Scripts/activate
```

**Both:**

```bash
pip install -r python_app/requirements.txt -r python_app/requirements-dev.txt
```

This downloads about 1 GB (YOLO brings PyTorch); 10–20 minutes. Every time you open a new terminal for Blink: `cd ~/Projects/Blink` and activate again.

### 3.6 R

In RStudio: File → New Project → Existing Directory → the `Blink` folder. Then, in the **Console** (bottom left):

```r
install.packages(c("testthat", "devtools", "DBI", "RSQLite", "ggplot2", "jsonlite"))
```

Each worker file adds the packages for its own steps.

> 💡 **New idea: console versus script.** The console runs one line at once (for trying things). A script (`.R` file) is saved lines you can run again: select them and press Ctrl + Enter (Cmd + Enter on Mac).

### 3.7 Run the checks

```bash
make check PY=.venv/bin/python
```

(Windows: `make check PY=.venv/Scripts/python`.) ✅ **Done when** the end looks like:

```
5 passed
[ FAIL 0 | WARN 0 | SKIP 0 | PASS 8 ]
docs-check: ... 0 problem(s)
```

Then `make security` → ✅ `no leaks found`.

### 3.8 Try the simulator

```bash
Rscript -e 'source("r/blinkstats/R/simulate.R"); s <- simulate_session(seed = 1); print(head(s$observations)); print(s$events)'
```

✅ A table of fake measurements and a list of fake events appears.

### 3.9 Your first pull request (practice)

1. `git switch -c task/team-names-yourname`
2. In [team-plan.md §1](../team-plan.md#1-roles), replace `[TEAM TO FILL]` next to your role with your name.
3. Commit, push, open a pull request (§4); when the checks are green, merge it yourself.

- [ ] Accounts, tools, project, Python and R ready
- [ ] `make check` and `make security` pass
- [ ] First pull request merged

## 4. Learn just enough

### 4.1 Git

> 💡 **New ideas.** A **commit** is a saved snapshot with a message. A **branch** is a separate line of work; `main` is the shared, always-working version. A **pull request** asks to join your branch into `main`: the team sees the changes, the checks run, and when they are green it is merged (a teammate may review, but does not have to). A **merge conflict** is when two people changed the same lines; you choose which to keep (§9).

| Command | What it does |
|---|---|
| `git status` | Which files you changed |
| `git switch main` then `git pull` | Go to `main` and download everyone's latest work |
| `git switch -c task/<name>` | Make a new branch for a step |
| `git add <file>` then `git commit -m "Add eye openness"` | Save a snapshot (message in the imperative, short) |
| `git push -u origin HEAD` | Upload your branch |
| `gh pr create --fill` | Open a pull request |

More: [Pro Git, chapters 1–3](https://git-scm.com/book/en/v2).

### 4.2 Python in one page

| Idea | Python | In words | Java |
|---|---|---|---|
| Variable | `ear = 0.27` | A named box holding a value; no type written | `double ear = 0.27;` |
| List / dictionary | `["Normal", "Drowsy"]` / `{"Normal": 0.9}` | An ordered collection / values looked up by a name | `List.of(...)` / `Map.of(...)` |
| Function | `def mean(xs): return sum(xs) / len(xs)` | A recipe: inputs in, answer out | a `static` method |
| `None` | `ear = None` | "No value". We use it for **missing**, never 0 | `null` |
| Import | `import numpy as np` | Use a package | `import` |
| Class / dataclass | `class Camera: ...` / `@dataclass class FrameFeatures: ...` | A blueprint bundling data and functions / a simple named record | `class` / `record` |
| Test | `def test_ear(): assert ear(pts) == 0.3` | Checks the code gives a known right answer | a JUnit `@Test` method |

> 💡 **New idea: a test.** A tiny program that runs your code on an input whose answer you already know, and fails loudly if it is wrong. `pytest` runs every function whose name starts with `test_`. We write the test **first**, watch it fail, then write the code.

More: the [Python tutorial](https://docs.python.org/3.11/tutorial/), sections 3–6 and 9; [pytest getting started](https://docs.pytest.org/en/stable/getting-started.html).

### 4.3 R in one page

| Idea | R | In words | Java |
|---|---|---|---|
| Vector | `ear <- c(0.31, 0.29, 0.12)` | Values of one type; `<-` means "store in" | `double[]`, but maths works on all of it at once |
| Data frame | `d <- data.frame(t = 1:3, ear = ear)` | A table | a `List` of records |
| Column / rows | `d$ear` / `d[d$ear < 0.2, ]` | One column / the rows that match | `map(R::ear)` / `filter(...)` |
| Missing | `NA` | R's "no value" | `null` |
| Function | `rate <- function(n, hours) n / hours` | A recipe you write; the last value is returned | a lambda or method |
| List | `list(a = 1, b = "x")` | Named values of any type | `Map<String, Object>` |
| Test | `test_that("ANALYSIS: rate is per hour", expect_equal(rate(6, 2), 3))` | Same idea as in Python | a JUnit `@Test` |

> 💡 **New idea: an R package.** A folder with a fixed shape (`DESCRIPTION`, `R/`, `tests/`) bundling functions and their tests. Ours is `r/blinkstats`. `devtools::load_all("r/blinkstats")` loads it while you work.

More: [R for Data Science (2e)](https://r4ds.hadley.nz/), chapters 1–9; [testthat](https://testthat.r-lib.org/articles/testthat.html).

### 4.4 Coming from Java and Spring Boot

You already know most of the ideas in this project: you only need new words for them. The worker guides repeat the relevant line in a ☕ box where it first matters.

| You know (Java / Spring Boot) | Python here | R here |
|---|---|---|
| Maven / Gradle, `pom.xml` | `pip`, `requirements.txt`, `pyproject.toml` | `install.packages()`, `DESCRIPTION` |
| A project's own JDK and libraries | the `.venv` folder (activate it first) | one library for the whole computer |
| `package com.blink;` | a folder with `__init__.py` | the `r/blinkstats` package |
| `record`, Lombok `@Value` | `@dataclass(frozen=True)` | `list(...)` or a one-row data frame |
| `interface` | nothing needed: any object with the right methods fits (duck typing); `typing.Protocol` if you want to write it down | functions passed as arguments |
| Constructor injection (`@Autowired`) | pass the object in: `Camera(source)` | pass the function in: `trainer = train_model` |
| `@Bean` factory method | `@classmethod def create(cls)` | a plain function |
| JUnit 5, `@Test`, `assertEquals` | pytest, `def test_...`, `assert` | testthat, `test_that`, `expect_equal` |
| `@ParameterizedTest` | `@pytest.mark.parametrize` | a `for` loop inside `test_that` |
| `@TempDir`, `@BeforeEach` | pytest fixtures (`tmp_path`, `conftest.py`) | `setup.R`, `tempfile()` |
| Mockito stub | a small fake class or `SimpleNamespace` | a small fake function |
| `java.time.Clock.fixed()` | pass `now_ms` in as an argument | the same |
| JDBC, `PreparedStatement`, `?` | `sqlite3`, `conn.execute(sql, values)`, `?` | `DBI`, `dbGetQuery(con, sql, params = ...)` |
| `JdbcTemplate.batchUpdate` | `executemany` | `dbAppendTable` |
| Flyway `V1__init.sql` | `schema.sql`, run by `init_db()` | the same file, read by `create_blink_db()` |
| `application.yml`, `@ConfigurationProperties`, `@Validated` | `load_params()` reading the JSON, failing closed | `settings.yml`, `export_params()` checking keys |
| Jackson `ObjectMapper` | `json.loads` / `json.dumps` | `jsonlite::fromJSON` / `toJSON` |
| Streams: `map`, `filter`, `collect` | list comprehensions `[f(x) for x in xs if ...]` | vector maths, `lapply`, `vapply`, `do.call(rbind, ...)` |
| `Optional.orElse` | `x if x is not None else y`, `a or b` | `if (is.na(x)) y else x` |
| `Thread`, `ExecutorService` | `QThread` | none (R runs one thing at a time) |
| Swing Event Dispatch Thread, listeners | Qt event loop, signals and slots | Shiny reactivity |
| `ApplicationEventPublisher` / `@EventListener` | `Signal.emit()` / `signal.connect(slot)` | `reactive()`, `observe()` |
| `ProcessBuilder`, `System.exit(2)` | `subprocess.run`, `returncode` | `system2()`, `quit(status = 2)` |
| `public static void main` | `if __name__ == "__main__": main()` | an `Rscript` file |
| Thymeleaf template | (no web pages in Python here) | Shiny UI; Quarto `.qmd` |
| `@Scheduled(fixedRate = 1000)` | a `QTimer` | `reactivePoll(1000, ...)` |

**Five differences that catch Java programmers:**

1. **Indentation is the code.** Python has no braces: the indented lines after `if ...:` *are* the block. Mixing tabs and spaces breaks it (VS Code and `ruff format` handle this).
2. **Types are optional.** `def ear(points: np.ndarray) -> float | None:` documents the types, but Python does not check them when it runs. Tests are what catch mistakes.
3. **`None` and `NA` mean missing, everywhere.** Never use 0 or -1 for "no value" (rule 2 of §6). `x is None` (not `== None`) checks it in Python; `is.na(x)` in R.
4. **R counts from 1 and copies on change.** `x[1]` is the first element. Changing a data frame inside a function changes a copy; the caller's data frame stays the same (no shared mutable objects, unlike a Java `List` passed to a method). Return the new value instead.
5. **R works on whole vectors.** `ear < 0.2` gives a vector of `TRUE`/`FALSE` for every element at once; `mean(ear < 0.2)` is the share below 0.2. You rarely need a `for` loop.

The same tiny thing in all three languages: a record with a computed value, and its test.

```java
// Java
record Eye(double width, double height) {
    double ear() { return height / width; }
}
@Test void earOfAnOpenEye() { assertEquals(0.3, new Eye(10, 3).ear(), 1e-9); }
```

```python
# Python
from dataclasses import dataclass

from pytest import approx


@dataclass(frozen=True)
class Eye:
    width: float
    height: float

    def ear(self) -> float:
        return self.height / self.width


def test_ear_of_an_open_eye():
    assert Eye(10, 3).ear() == approx(0.3)
```

```r
# R
eye_ear <- function(width, height) height / width
test_that("ear of an open eye", expect_equal(eye_ear(10, 3), 0.3))
```

## 5. How every task is built

The rule ([D-014](../decisions.md), [D-018](../decisions.md)): **a one-page spec before code, tests before code, and a pull request that passes CI.** A review is optional.

1. **Branch:** `git switch main && git pull && git switch -c task/vision-eye-openness`
2. **Spec:** make `specs/NNN-short-name/spec.md` (`NNN` = next free number) from the template in `.specify/templates/overrides/spec-template.md`. Start from the step's **task description**; add how you will test it and which requirement names it covers. Unclear? Ask the team; never guess. (Spec-kit can draft the spec, plan and task list with an AI assistant; it is optional.)
3. **Test first:** write the test and run it: it must **fail** (the code doesn't exist yet).
4. **Code** until the test passes. Only what the step asks; nothing extra.
5. **Gate:** `ruff check --fix .` and `ruff format .` (sort the imports and lay out the Python), then `make check PY=.venv/bin/python && make security`
6. **Pull request:** `git add`, `git commit`, `git push -u origin HEAD`, `gh pr create`. The template lists what to write (what changed, tests, requirement names, rules touched, speed numbers if relevant, what is not tested).
7. **Merge:** checks green → squash merge it yourself on GitHub; tick your checkbox.
8. **Review (optional):** if you want a second pair of eyes, ask a teammate. They check two things: does it follow the rules (§6), and does it do what the spec says, nothing more? Nobody waits for a review.

**When stuck:** re-read the step and its links; read the first line of the error that says "error" and search it with the package name; for a bug, first make one short command that shows it every time, then change one thing at a time; after an hour, ask in the team chat with what you tried.

## 6. The rules you must never break

1. ⚠️ **Python measures, R decides.** No hand-picked cut-off, weight or duration in Python; every such number comes from the params file. About to type `0.21` in Python? Stop: it belongs in R. (Numbers that are not decisions are fine: a file-size limit, a timeout, a list position.)
2. ⚠️ **A hidden face is `Unknown`, never `Normal`.** Missing is `None` / `NULL` / `NA`, never `0`.
3. ⚠️ **Count episodes from the `events` table**, never by counting rows of measurements.
4. ⚠️ **Test on people the model never saw** (leave-one-person-out). The unit is the trial or the person, never the frame.
5. ⚠️ **No names, no video, no real data in Git.** Volunteers are `P01`, `P02`…; tests use simulated or hand-made data.
6. ⚠️ **Seated and stationary only.** A student prototype, never a safety device.
7. ⚠️ **Never weaken or delete a test** to make your code pass.
8. ⚠️ **Never invent a result.** Not measured yet? Say so.

## 7. Is it finished?

| Requirement | Built in | Proven by ([testing.md](../testing.md)) |
|---|---|---|
| MONITORING | Vision P1 Step 2; App P1 Step 8 | TEST-MONITORING-1, -2 |
| DROWSINESS | Vision P1 Step 4; App P1 Steps 3–5 | TEST-DROWSINESS-1, -2 |
| DISTRACTION | Vision P1 Step 6; App P1 Step 3 | TEST-DISTRACTION-1, -2 |
| PHONE, EATING, DRINKING | Vision P1 Steps 7–8; App P1 Step 3 | TEST-PHONE-1, -2; TEST-EATING-1; TEST-DRINKING-1 |
| CLASSIFY | App P1 Steps 4–5 | TEST-CLASSIFY-1, -2, -3 |
| SCREEN-WARNING, SOUND-ALERT | App P1 Steps 6–7 | TEST-SCREEN-WARNING-1; TEST-SOUND-ALERT-1 |
| EVENT-LOG | App P1 Step 1 | TEST-EVENT-LOG-1 to -5 |
| ANALYSIS | Analysis P2 Step 1 | TEST-ANALYSIS-1 to -3 |
| ACCURACY | Model P2 Step 2, P6 Step 2 | TEST-ACCURACY-1 to -3 |
| DASHBOARD | Analysis P2 Steps 2–4, P6 Step 2 | TEST-DASHBOARD-1 |
| CONDITIONS | Vision P3 Step 3; Analysis P6 Step 1 | TEST-CONDITIONS-1 |
| SAFETY | App P1 Step 7 | TEST-SAFETY-1 |
| STAT-MODELS | Model P1, P6 Step 1; App P1 Steps 2–4 | TEST-STAT-MODELS-1 to -3 |
| CONFIDENCE | Model P6 Step 2 | TEST-CONFIDENCE-1 |
| FATIGUE-STUDY | Vision P3 Step 6; Analysis P6 Step 1 | TEST-FATIGUE-STUDY-1, -2 |
| EXPERIMENT | Model P3 Step 2, P4; Analysis P4; Vision P3 Step 5 | TEST-EXPERIMENT-1; tag `prereg-v1.0` |
| SIMULATOR | Model P2 Step 1, P3 Step 3 | TEST-SIMULATOR-1, -2 |
| CALIBRATION | Model P3 Step 1, P6 Step 3; Vision P3 Step 4 | TEST-CALIBRATION-1 to -3 |
| BLACK-BOX | Analysis P2 Step 4, P6 Step 4; App P7 Step 2 | TEST-BLACK-BOX-1, -2 |
| CHALLENGE | App P7 Step 1; Analysis P7 Step 1 | TEST-CHALLENGE-1 |
| SPEED-FPS, SPEED-ALERT | Vision P3 Step 1 | TEST-SPEED-1, -2; measured numbers |

## 8. With only three people

One person holds Vision **and** App. Order: App P1 Steps 1–2 (others need the database and the loader) → Vision P0 and P1 → App P1 Steps 3–8 → Vision P3 (speed, then the study screens). Skip the optional extras. The Analysis lead takes the demo-laptop set-up.

## 9. Troubleshooting

| Problem | What to do |
|---|---|
| "command not found" after installing | Open a new terminal. On Windows, re-run the installer with "Add to PATH" ticked. |
| Camera does not open (Mac) | System Settings → Privacy & Security → Camera → allow Terminal or VS Code; restart it. |
| Camera does not open (Windows) | Settings → Privacy & security → Camera → allow desktop apps; close Teams or Zoom. |
| MediaPipe will not install | Inside the activated `.venv`, `python --version` must say 3.11; otherwise delete `.venv` and recreate it with 3.11. |
| Intel Mac: no MediaPipe found | Current MediaPipe is only built for Apple-silicon Macs: `pip install "mediapipe==0.10.21"` (same API). Tell the team. |
| `make` not found (Windows) | Use Git Bash, not PowerShell; re-run `winget install --id ezwinports.make -e`. |
| `make check` uses the wrong Python | Pass `PY=.venv/bin/python` (Mac) or `PY=.venv/Scripts/python` (Windows). |
| An R package fails to install | Windows: install Rtools and restart RStudio. Mac: run `xcode-select --install` once. Read the first "error" line. |
| R can't find the database | Open the RStudio project (the working folder must be `Blink`). |
| Merge conflict | `git switch main && git pull && git switch your-branch && git merge main`; fix the lines between `<<<<<<<` and `>>>>>>>`, then `git add` and `git commit`. |
| I committed a secret or real data | Stop; don't push; tell the team now. A deleted line stays in Git history, so it must be cleaned. |
| Checks fail on GitHub but pass locally | Open the failed check, read its log, run the same command locally. Often a file you forgot to `git add`. |

Sources: [Homebrew](https://brew.sh), [winget](https://learn.microsoft.com/windows/package-manager/winget/), [Python venv](https://docs.python.org/3.11/library/venv.html), [Rtools](https://cran.r-project.org/bin/windows/Rtools/), [Quarto](https://quarto.org/docs/get-started/), [MediaPipe on PyPI](https://pypi.org/project/mediapipe/).
