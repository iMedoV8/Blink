# Blink — rules that gate every change

Blink makes claims about people: that a driver was drowsy or on the phone, and that the system is right a stated share of the time. A change can be correct code and still be wrong: it tests the model on people it was trained on, counts frames as if they were independent people, stores a face, or makes the live window too slow. None of those changes is done.

These rules apply to everyone. Where this file and another document differ, stop and report it.

## 1. The order of work

1. **Spec first:** a one-page spec in `specs/` for every task ([D-014](docs/decisions.md)); by hand or with any tool.
2. **Tests first:** write the tests, watch them fail, then write the code.
3. **Local gate before every push** (§5). Nothing is pushed red.
4. **Pull request** for all work, including the team lead's.
5. **CI on every pull request** (§6). A failing check blocks the merge.
6. **Squash merge when CI is green.** The author merges their own pull request. A teammate's review is welcome but optional, so work never waits for one ([D-018](docs/decisions.md)). `main` always works.

## 2. Testing

- Never delete, weaken or skip a test to make a task pass.
- A test names the requirement it checks: `test_event_log_brief_export_has_the_seven_brief_columns` in Python, `test_that("ANALYSIS: episodes are counted once", …)` in R. The full list is `docs/testing.md`.
- **Statistical code is tested against known truth:** simulated data (`r/blinkstats/R/simulate.R`) or hand-made rows whose answer is known. A new interval method also gets a coverage check (about 95% over repeated simulations).
- Python measurement code is tested on hand-made face points with hand-computed answers.
- Where Python and R compute the same thing (the ten features, the model's probabilities), a test checks they agree.
- No real participant data in tests or fixtures, ever. Tests never open the camera or use the network.
- Every change to a screen ships screenshots.

## 3. Statistical integrity and participant privacy

**Statistical integrity**
- **Python measures, R decides how to decide (D-002).** No cut-off, model weight or duration is written by hand in Python; each comes from `models/params_vN.json`, whose version is saved on every session and event.
- **The unit of analysis is the trial, event or person, never the frame.** Intervals resample people (cluster bootstrap) or use exact methods on per-person or per-session counts.
- **Fair testing:** every accuracy figure comes from leave-one-person-out; no person's data is used to tune the model that tests them.
- **The analysis plan is fixed before the study:** `docs/statistics.md`, tagged `prereg-v1.0` before the first volunteer. Anything decided later is labelled exploratory.
- **Report honestly:** every result with its denominator, interval and number of people, including failures. A probability is called "calibrated" only after the reliability check.
- **Event counts come from the `events` table;** rates are per valid hour.
- **Missing is NULL and `Unknown`,** never 0 and never `Normal`.

**Participant privacy and safety**
- Each volunteer says yes to the short agreement read out before their session ([study.md §6](docs/study.md#6-the-agreement-read-out-before-each-session)); participants are coded `P01`, `P02`…; names never enter the database or the repository.
- **No video is stored.**
- The database file (`data/*.sqlite`) is never committed. Shared data is an anonymised export the team has reviewed.
- All sessions are seated and stationary. Nothing claims the system is a safety device.
- **Fail closed:** a missing or broken params file means `UNCALIBRATED`, never guessed numbers.

**Per change:** the spec names which of these rules the task touches and the test that covers each. For changes to the analysis plan or to what personal data is stored, ask a teammate to read them before merging if you can.

## 4. Performance

- The targets are `SPEED-FPS` (15+ frames per second) and `SPEED-ALERT` (warning within 1 second), in `docs/requirements.md`. Neither has been measured yet.
- A change that can affect them reports the numbers before and after in its pull request.
- Never block the window with camera, YOLO, database or R work: that runs on the worker thread.
- Measure before optimising.

## 5. Before you push

| Check | Command |
|---|---|
| Python lint, formatting and tests; R tests; documentation check | `make check` |
| Secret scan | `make security` |
| Speed, when a change can affect it | `make perf` (not built yet) |
| The paper rebuilds, when analysis changed | `quarto render` (not set up yet) |

If a check cannot run on your machine, say so in the pull request. Do not report it as passed.

## 6. Pull requests and CI

**Conventions:** branch `task/<role>-<short-name>`; commit summary under 72 characters, imperative; squash merge.

**The body states:** what changed and the spec; how it was tested, with the gate's result; the requirement names that now pass; the rules of §3 touched; speed numbers if relevant; what is not tested; screenshots for visible changes.

**Required checks** (`.github/workflows/checks.yml`, two jobs): *python, docs and secret scan* (Python lint, formatting and tests, the documentation check, a secret scan of the whole history) and *r tests* (the `blinkstats` tests and the Shiny tests). Never merge with a red or skipped check. A review is optional (D-018).

## 7. The e2e framework

`e2e` (tester-army/e2e) can drive browsers, so it can test the Shiny dashboard. It is not set up yet; if a task needs it, set it up in that task, pin its version, set `E2E_TELEMETRY_DISABLED=1`, and never send `npx e2e feedback` without the team's approval.

## 8. Design

Design comes before code for any screen (the live window, the dashboard, the report look): sketch it, show the team still images, agree, then build. The first design task writes `DESIGN.md` (colours, fonts, how warnings look); until then there is no agreed look.
