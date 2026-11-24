# Blink
*Every alert is a statistical decision.*

A driver-monitoring prototype for the Advanced Statistics course. A laptop webcam is used to detect
**Normal / Drowsy / Distracted / Using Phone / Eating / Drinking**. Every data-driven threshold,
model coefficient and probability is estimated in **R**.

> **Educational prototype, not a certified safety system.** All testing is done seated and stationary.
> Never use it while driving.

## The boundary rule
**Python measures, R decides how to decide.**
- `python_app/` captures frames, extracts features (EAR, MAR, head pose, gaze, hand/object distances),
  applies the parameters, raises alerts and logs everything to SQLite.
- `r/blinkstats/` reads SQLite, fits every model (GMM calibration, Mahalanobis, CUSUM,
  classifier, HMM, confidence calibration) and writes `models/params_vX.json`. It also runs all
  the statistical analyses, the simulator and the power analysis.
- `r/shiny/` is the live and analytical dashboard. `r/quarto/` holds the research paper, trip reports and website.

The full plan is in [docs/PROJECT_PLAN.md](docs/PROJECT_PLAN.md).

## How we work
- **Workflow:** every task goes through spec-kit: specify, clarify, plan, tasks, analyze, implement. Tests come first.
- **Rules:** [AGENTS.md](AGENTS.md) (how to work) and [RULES.md](RULES.md) (the gates).
- **Requirements:** IDs are in [docs/requirements.md](docs/requirements.md). Decisions are in [docs/decisions.md](docs/decisions.md).
- **Documentation:** the full pre-code documentation suite (39 documents: charter, SRS, architecture, ERD, test plans, study protocol, ethics) starts at [docs/README.md](docs/README.md). `make docs` builds it into one Word pack.
- **Before every push:** `make check` and `make security`. CI (`.github/workflows/checks.yml`) runs the same checks on every pull request.
- **Branches and merging:** one task, one pull request, on branch `task/<task-id>-<short-name>`, squash merged.

## Layout
```
docs/            plan, protocol, pre-registration, consent, data dictionary
python_app/      real-time app (vision/, engine/, study/, storage/, ui/, tests/)
r/blinkstats/    R package: ingest, simulate, calibrate, train, analytics, evaluate
r/shiny/         Blink Lab dashboard
r/quarto/        paper, trip report, website
models/          params_vX.json, the R -> Python handoff
data/            blink.sqlite (not committed), synthetic/, fixtures/
```

## Setup
**Python.** MediaPipe needs Python 3.11 or 3.12, not 3.14:
```bash
brew install python@3.11
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r python_app/requirements.txt -r python_app/requirements-dev.txt
python python_app/storage/db.py          # creates data/blink.sqlite from schema.sql
make check PY=.venv/bin/python           # the local gate
```

**R** (4.4 or newer):
```r
install.packages("renv"); renv::init()   # once, from the r/ folder
install.packages(c("DBI","RSQLite","dplyr","tidyr","ggplot2","jsonlite","mclust","qcc","nnet",
  "ranger","depmixS4","yardstick","rsample","pROC","boot","lme4","ordinal","mgcv","survival",
  "rmcorr","irr","fitdistrplus","DALEX","simr","shiny","bslib","plotly","testthat","devtools"))
```

**Quarto:** `brew install --cask quarto`

**Secret scan:** `brew install gitleaks`, then run `make security`.

## Quick check (works with base R alone)
```bash
Rscript -e 'source("r/blinkstats/R/simulate.R"); s <- simulate_session(seed=1); print(head(s$observations)); print(s$events)'
```
