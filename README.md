# Blink
*Every alert is a statistical decision.*

A driver-monitoring prototype for the Advanced Statistics course. A laptop webcam is used to detect **Normal / Drowsy / Distracted / Using Phone / Eating / Drinking**, warn on screen, log every event, and analyse the logs in **R**. Every number the detector uses is estimated in R.

> **Educational prototype, not a safety system.** All testing is done seated and stationary. Never use it while driving.

## The boundary rule
**Python measures, R decides how to decide.**
- `python_app/` reads the camera, measures (eye openness, mouth, head angles, hands, objects), applies R's model, warns, and saves everything to SQLite.
- `r/blinkstats/` reads SQLite, fits each driver's personal set-up and the six-state model, writes `models/params_vN.json`, and runs every statistical analysis.
- `r/shiny/` is the Blink Lab dashboard; `r/quarto/` holds the paper and the session report.

**Start here:** [docs/README.md](docs/README.md) (the documentation map), then [the project plan](docs/PROJECT_PLAN.md) and [the build guide](docs/guide/start-here.md).

## How we work
- One-page spec, tests first, pull request, green CI, squash merge (review optional) ([AGENTS.md](AGENTS.md), [RULES.md](RULES.md)).
- Requirements are named in [docs/requirements.md](docs/requirements.md); decisions are in [docs/decisions.md](docs/decisions.md).
- Before every push: `make check` and `make security`. CI runs the same checks on every pull request.

## Layout
```
docs/            plan, requirements, design, statistics, study, testing, team plan; docs/guide/ = build guide
python_app/      the live app (camera, measures, vision, detector, storage/, window, study) + tests/
r/blinkstats/    R package: ingest, simulate, set-up fit, model, params export, analyses
r/shiny/         Blink Lab dashboard
r/quarto/        paper and session report
models/          params_vN.json, the R -> Python handoff
data/            blink.sqlite (never committed)
```

## Setup
Full step-by-step instructions for Mac and Windows: [docs/guide/start-here.md](docs/guide/start-here.md#3-set-up-your-laptop-everyone-about-half-a-day). In short:

**Python 3.11** ([D-001](docs/decisions.md)):
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r python_app/requirements.txt -r python_app/requirements-dev.txt
python python_app/storage/db.py          # creates data/blink.sqlite from schema.sql
make check PY=.venv/bin/python           # the local gate
```

**R 4.4 or newer:**
```r
install.packages(c("devtools", "testthat", "DBI", "RSQLite", "ggplot2", "jsonlite",
  "mclust", "nnet", "rmcorr", "yaml", "shiny", "bslib", "quarto", "pkgload"))
```

**Quarto** and **gitleaks:** `brew install --cask quarto` and `brew install gitleaks` (Windows: see the guide).

## Quick check (base R only)
```bash
Rscript -e 'source("r/blinkstats/R/simulate.R"); s <- simulate_session(seed=1); print(head(s$observations)); print(s$events)'
```

## Run Blink

From the repository root:

```bash
.venv/bin/python -m python_app.main --session-type demo
Rscript -e 'shiny::runApp("r/shiny", host = "127.0.0.1", port = 3838)'
```

Blink Lab opens on port 3838 and follows the latest Live observations. Both apps use `data/blink.sqlite` by default. For a separate database, give Live `--db PATH` and set `BLINK_DB=PATH` for Lab. Use absolute paths for Lab. Live uses the checked-in simulated v0 params by default. Select another R-generated file with `--params PATH`.

Choose a session in Lab's Analysis page to download its PDF. Install the Quarto CLI for PDF export. In Live, `--session-type challenge` enables labels 1–6 in params order. For an offline replay, use `--replay SESSION_ID` and point `--db` at the source measurements.

When macOS offers an iPhone as a webcam, append `--camera-device "MacBook Air Camera"` to select the laptop webcam by its exact name. Use your Mac's camera name. OpenCV versions without camera-name support accept a numeric capture index.

## Run the simulated study

```bash
make demo-data
BLINK_DB="$PWD/data/demo/study.sqlite" BLINK_RESULTS="$PWD/data/demo/results.rds" \
  Rscript -e 'shiny::runApp("r/shiny", host = "127.0.0.1", port = 3838)'
quarto render r/quarto/session_report.qmd -P db:../../data/demo/study.sqlite -P session_id:S-P01
```

The generated model, study, and outside records are simulated. For a fresh run, choose another ignored output path, for example `make demo-data DEMO_DIR=data/demo2`.

## Build the final report

Put the clip results (`data/clips_results.rds`) and a copy of the demo database (`demo.sqlite`) in `data/report/`, then:

```bash
make report
```

It simulates the study if `data/report/sim/` is empty, refits every model, and writes `Blink-Final-Report.pdf` in the project folder.
