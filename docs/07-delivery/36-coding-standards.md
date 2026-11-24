# Coding Standards & Development Environment

| | |
|---|---|
| Document ID | BLK-DOC-36 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | App lead |
| Reviewers | Statistics lead, Vision lead |
| Related | [AGENTS.md](../../AGENTS.md), [RULES.md](../../RULES.md), [QA Plan](../02-planning/11-quality-assurance-plan.md), [CM Plan](../02-planning/10-configuration-management-plan.md), [README](../../README.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First draft |

---

## 1. Development environment

| Tool | Version | Setup |
|---|---|---|
| Python | 3.11 (3.12 allowed); **not 3.14** (MediaPipe) | `python3.11 -m venv .venv && source .venv/bin/activate` |
| Python packages | Pinned in `python_app/requirements.txt`, `requirements-dev.txt` | `pip install -r python_app/requirements.txt -r python_app/requirements-dev.txt` |
| R | 4.4 or newer | Install from CRAN or Homebrew |
| R packages | Pinned in `r/renv.lock` (to create in phase 0) | `renv::restore()` |
| Quarto | Current release | `brew install --cask quarto` |
| gitleaks | 8.30.x | `brew install gitleaks` |
| Editor | Any; settings below | — |

**Before every push:** `make check PY=.venv/bin/python` and `make security` (RULES §5).

## 2. Rules for all code

1. **Boundary rule (D-002):** no threshold, coefficient or statistic in Python. If a number is needed, add it to the params file through R (ICD §2).
2. **Tests first,** named after requirement IDs (RULES §2).
3. **No real participant data** in code, tests, fixtures, comments, logs or commit messages.
4. **Small, deep modules:** a small interface over a lot of behaviour; no speculative abstraction.
5. **No dead or commented-out code** in `main`; no debug prints left behind.
6. **Errors fail closed:** invalid input is rejected with a clear message, never silently patched.

## 3. Python

| Topic | Standard |
|---|---|
| Style | PEP 8, enforced by `ruff format` and `ruff check` (config in `pyproject.toml`: line length 100, rules E, F, W, I, B, UP, S) |
| Types | Type hints on all public functions and classes; `X | None` for optional; no `Any` in engine code |
| Docstrings | One-line summary; for public functions, arguments, returns and the requirement IDs served |
| Naming | `snake_case` functions and variables, `PascalCase` classes, `UPPER_CASE` only for true constants that are not algorithm parameters (e.g. landmark index tables) |
| Data classes | `@dataclass(frozen=True)` for observations and params (immutable) |
| Missing values | `None` in Python, NULL in SQLite; never 0 or NaN for "not observable" |
| Time | `time.monotonic_ns()` for durations; `datetime.now(timezone.utc)` for wall clock |
| Threads | Only through the designed threads (SDD §7); Qt signals to the UI; no blocking calls on the UI thread |
| Subprocess | Arguments as a list; never `shell=True`; timeouts always set |
| Logging | `logging` module; codes and IDs only, no personal data |
| Tests | `pytest`; files `test_<module>.py`; tests named `test_<reqid>_<behaviour>`; markers `vision`, `camera`, `slow` |

## 4. R

| Topic | Standard |
|---|---|
| Style | tidyverse style guide; `lintr` to be wired in (RULES §3: not yet) |
| Package | All functions in `r/blinkstats/R/`; exported ones in `NAMESPACE` with roxygen docs |
| Functions | Pure where possible; validate inputs (`stopifnot` or `rlang::abort`); return data frames or named lists |
| Randomness | Every function using random numbers takes a `seed` argument |
| Naming | `snake_case`; verbs for functions (`fit_calibration`, `evaluate_trials`) |
| Database | Read-only connections except the calibration entry point (ICD §3) |
| Statistics | Unit of analysis stated in a comment at the top of each analysis function; no frame-level inference |
| Tests | `testthat` edition 3; `test_that("<ReqID>: <behaviour>", …)`; known-truth or recovery tests for every estimator |
| Shiny | Modules call package functions only; no statistics inside UI code |
| Quarto | No hand-typed numbers; inline values with `` `r ` `` expressions |

## 5. SQL

- Schema changes only through numbered migration files; the data dictionary is updated in the same pull request.
- Column names as in `schema.sql`; labels as in the brief.
- CHECK constraints for vocabularies; foreign keys on.

## 6. Git

| Item | Standard |
|---|---|
| Branch | `task/<task-id>-<short-name>` from `main` |
| Commit | Imperative summary under 72 characters; body explains why; one logical change |
| Pull request | One task; the body has the RULES §6 fields; the `pr` skill helps |
| Merge | Squash, after green CI and review |
| Never commit | `data/*.sqlite*`, video, exports with personal data, `.venv/`, `renv/library/`, secrets |

## 7. Review checklist

Use the checklist in the [QA Plan §3](../02-planning/11-quality-assurance-plan.md#review-checklist-paste-into-pr-reviews), and review on two axes: standards and spec.
