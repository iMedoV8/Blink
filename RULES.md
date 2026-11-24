# Blink — rules that gate every change

Blink makes claims about people: that a driver was drowsy, distracted or on the phone, and that the system is right a stated share of the time. A change can be correct code and still be wrong in other ways:
- it leaks training data into the evaluation
- it counts frames as if they were independent people
- it stores a participant's face
- it makes the live window too slow to react

None of those changes is done.

These rules apply to every agent and every person. Where this file and another document differ, stop and report it.

Some checks named here do not exist yet. Each one says so. The rules themselves apply from the first line of code.

## 1. The order of work

1. **Spec first.** Every task goes through spec-kit before code (see `AGENTS.md`).
2. **Tests first.** Write the tests, watch them fail, then write the code.
3. **Local gate before every push.** Section 5. Nothing is pushed red.
4. **Pull request.** All work reaches `main` through a pull request, including the team lead's own.
5. **CI gate on every pull request.** Section 6. A failing check blocks the merge.
6. **Review, then squash merge.** `main` always runs and always rebuilds the analysis.

## 2. Testing

- Never delete, weaken or skip a test to make a task pass. No skipping without a recorded decision.
- A test names the requirement it checks: `test_event_log_brief_export_has_seven_columns` in Python, `test_that("ANALYSIS: events are counted once", …)` in R (IDs in `docs/requirements.md`).
- **Statistical code is tested against known truth.**
  - R functions are tested on simulator data (`r/blinkstats/R/simulate.R`) or hand-made rows whose correct answer is known in advance: counts, durations, rates.
  - A new estimator also gets a recovery test: fit it to simulated data and check it recovers the true parameters within a stated tolerance.
  - A new interval method gets a coverage check: about 95% over repeated simulations.
- Python measurement code (EAR, MAR, head angles, distances) is tested on fixed landmark fixtures with hand-computed answers.
- When the same calculation exists in both languages (for example the HMM forward filter), a test runs both on the same input and requires agreement within 1e-6.
- No real participant data in tests or fixtures, ever: no frames, faces, landmarks or logs from a real session.
- Automated tests never open the camera and never call a paid or cloud model.
- Every interface change ships screenshots, light and dark.

## 3. Statistical integrity and participant privacy

Never break these. If a task seems to need it, stop and ask.

**Statistical integrity**
- **Python measures, R decides how to decide (D-002).** No threshold, coefficient, transition matrix or calibration map is written by hand in Python. Each one is estimated in R and loaded from `models/params_vX.json`, whose version is logged on every session and event.
- **The unit of analysis is the trial, event or participant, never the frame.** Uncertainty is computed by resampling or modelling by participant: cluster bootstrap, mixed models.
- **Training and evaluation are separate people.** Group T trains, Group E evaluates. Nothing is tuned on Group E. Cross-validation leaves out whole participants.
- **The analysis plan is fixed before the main study** in the statistical analysis plan (`docs/05-research/28-statistical-analysis-plan.md`, frozen and tagged `prereg-v1.0`): hypotheses, metrics, tests and sample size. Anything decided after seeing the data is labelled exploratory.
- **Report every result honestly:** with its denominator, its interval and the number of participants, and including failures. A raw model score is never called a probability until it has been calibrated and checked.
- **Event counts come from the `events` table.** Rates are per valid monitoring hour, never per wall-clock hour and never per frame.
- **Missing is NULL and `Unknown`,** never 0 and never `Normal`.

**Participant privacy and safety**
- Written consent before any session. Participants are coded `P01`, `P02`, …; names never enter the database or the repository.
- No raw video is stored by default. A clip is kept only with written consent for that session, outside the repository, and deleted at the end of the project.
- The database file (`data/*.sqlite`) is never committed. Shared data is an anonymised export the team has reviewed.
- All sessions are seated and stationary. Nothing claims the system is a certified safety device or predicts crashes (brief, SAFETY).
- Secrets (none exist yet) never go in logs, tests, fixtures or the repository.
- **Fail closed:** if the params file is missing, malformed or of the wrong version, the app says it is `UNCALIBRATED` and does not present its labels as calibrated.

**Second review.** Changes to the train/evaluation split, the pre-registration, the evaluation metrics, or what personal data is stored need a second review by another team member before merge.

**Per change.** The plan for every task names which of the rules above it touches and the test that covers each.

**Scans on every change:** a secret scan (`gitleaks`). Not wired in yet: a Python dependency vulnerability check (`pip-audit`) and R linting (`lintr`).

## 4. Performance

- The targets are in `docs/requirements.md` (`SPEED-FPS` to `04`). All are proposed and none has been measured.
- The plan for every task states which targets it can affect, or says "none" with a reason.
- A task that touches a target reports the number before and after in the pull request.
- A measured regression blocks the merge, unless a recorded decision accepts the miss.
- Never block the live window on inference, file, database or R work.
- Measure before optimising. No performance change without a baseline number.

## 5. Before you push

Run the full local gate and read the output. Push only when all of it passes.

| Check | Command |
|---|---|
| Python lint, formatting and tests; R tests | `make check` |
| Secret scan of the repository | `make security` |
| Live app runs on the demo laptop, when it changed | Not built yet |
| Benchmarks for the targets the change touches | Not set up yet (`make perf`) |
| Paper and reports rebuild, when analysis changed | Not set up yet (`quarto render`) |

If a check cannot run on your machine, say so in the pull request. Do not report it as passed.

## 6. Pull requests and CI

**Conventions:** branch `task/<task-id>-<short-name>`; commit summary under 72 characters, imperative; squash merge.

**The body states:**
- what changed, and the spec it implements
- how it was tested, with the results of the local gate
- the requirement IDs that now pass
- the statistical-integrity and privacy rules touched
- the performance targets touched, with numbers
- what is not tested
- screenshots or plots for visible changes
- whether the change is reversible

**Required checks on every pull request** (`.github/workflows/checks.yml`):

| Check | Runs on |
|---|---|
| Secret scan of the whole history | Linux |
| Python lint, formatting and tests | Linux |
| R tests | Linux |

Never merge with a red or skipped required check. Never bypass a hook or a check to get a change in.

## 7. The e2e framework

`e2e` (tester-army/e2e) drives browsers. The Shiny dashboard and the Quarto website are web surfaces; the PySide6 window is not. Its skill is in `.claude/skills/e2e`.

- It is not set up here yet. It is set up with `npx e2e init` in the task that first needs it, not before.
- Set `E2E_TELEMETRY_DISABLED=1` wherever it runs.
- Never run `npx e2e feedback` without the team's approval: it sends a report to a third party.
- Model keys for agent steps come from the environment, never from the repository.
- It is pre-1.0. Pin the version and read the changelog before upgrading.

## 8. Design

Before any interface work (the live window, the Shiny dashboard, the Quarto report theme), use the `impeccable` skill. The first design task writes `DESIGN.md`; until then there is no agreed look. New screens are shown to the team as stills before they are built in code.
