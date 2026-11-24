# Implementation Guide — Statistics Lead

| | |
|---|---|
| Document ID | BLK-DOC-43 |
| Version | 0.1 |
| Status | Draft — awaiting team review |
| Owner | Statistics lead |
| Reviewers | Research & reporting lead, App lead |
| Related | [Start here](40-implementation-guide.md), [App lead guide](42-app-lead.md), [Research lead guide](44-research-lead.md), [Statistical Methods](../04-design/23-statistical-methods-specification.md), [Statistical Analysis Plan](../05-research/28-statistical-analysis-plan.md), [Interface Control Document](../04-design/22-interface-control-document.md) |
| Last updated | 2026-11-24 |

## Change log

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-11-24 | Drafted with Claude Code | First version |

---

## What you own

You own **every number and every statistic** in the project. That is the heart of an Advanced Statistics project, and the reason Blink stands out. In R, in the package `r/blinkstats`, you:

- **simulate** fake drivers whose true behaviour is known, to test everything before real data exist
- run **every analysis the brief asks for**, with honest uncertainty
- **train the models** that the live app uses, and write them into `models/params_vN.json`
- work out **how many volunteers** we need (power analysis)
- run the **study analysis** (hypotheses H1–H4) and the accuracy evaluation

**Your folders:** `r/blinkstats/` (code in `R/`, tests in `tests/testthat/`, scripts in `inst/scripts/`), and `models/`.

**Read first (about 2 hours):**
1. [Start here](40-implementation-guide.md), sections 0–7.
2. [Project Plan §5](../PROJECT_PLAN.md#5-the-statistics-the-heart-of-the-project): the analyses in plain words.
3. [Statistical Methods](../04-design/23-statistical-methods-specification.md): the exact formulas. Keep it open while you work.
4. [Statistical Analysis Plan](../05-research/28-statistical-analysis-plan.md): the study analysis, H1–H4.
5. `r/blinkstats/R/simulate.R` and `r/blinkstats/tests/testthat/test-simulate.R`: the code that already exists.

> ⚠️ **Your rules** ([RULES.md §3](../../RULES.md#3-statistical-integrity-and-participant-privacy)):
> - **The unit is the trial, the event or the person, never the frame.** Ten thousand frames from one person are not ten thousand independent facts. Uncertainty comes from resampling **people** (cluster bootstrap) or from models with a term per person (mixed models).
> - **Group E never trains or tunes anything.** Only Group T.
> - **Every statistical function is tested against a known truth**: on simulated data, or on hand-made rows whose answer you worked out on paper.
> - **Report every result with its denominator, its interval and the number of people.** Never call a raw score a probability until it is calibrated and checked.

## Your phases at a glance

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Setup | 1–2 | 1 | [ ] |
| 1 First params file for the app | 1 | 2 | [ ] |
| 2 R foundation: every brief analysis | 1–10 | 2–7 | [ ] |
| 3 Training the models | 1–10 | 8–10 | [ ] |
| 5 Power analysis and pre-registration | 1–2 | 11 | [ ] |
| 7 Study analysis | 1–6 | 14–15 | [ ] |
| 8 Challenge statistics | 1 | 15 | [ ] |

In phase 6 you help run sessions and, on **simulated** data, prepare the code for phase 7, so the real analysis is one command when the data arrive.

---

## Phase 0 — Setup

### Phase 0 · Step 1 — Set up your laptop and R

1. Do [Start here §3](40-implementation-guide.md#3-phase-0-for-everyone-set-up-your-laptop) completely.
2. Install the packages for your whole job (in the RStudio console; it takes a while):
   ```r
   install.packages(c("devtools", "testthat", "DBI", "RSQLite", "dplyr", "tidyr", "ggplot2",
     "jsonlite", "jsonvalidate", "mclust", "robustbase", "MASS", "nnet", "ranger", "mgcv",
     "fitdistrplus", "boot", "pROC", "yardstick", "lme4", "ordinal", "rmcorr", "irr", "survival"))
   ```
3. Open the project in RStudio: File → New Project → Existing Directory → choose the `Blink` folder. RStudio now starts in the project folder every time.

> 💡 **New idea: CI needs the packages too.** The automatic checks on GitHub (`.github/workflows/checks.yml`) start from a clean computer. Whenever your code starts using a new package, add it in two places in the same pull request: the `Imports:` (or `Suggests:`) line of `r/blinkstats/DESCRIPTION`, and the R install step of `checks.yml`. Otherwise the checks fail on GitHub even though they pass on your laptop.

- [ ] Setup done; packages installed; `make check` passes

### Phase 0 · Step 2 — Learn the package workflow on the existing code

> 💡 **New idea: `load_all` and `test`.** While you work, `devtools::load_all("r/blinkstats")` loads every function in the package as if it were installed, in one second. `devtools::test("r/blinkstats")` runs all its tests. Edit → `load_all` → try in the console → `test`. The project's gate (`make check`) runs the same tests with `r/blinkstats/tests/run_tests.R`.

Practise on the simulator:

```r
devtools::load_all("r/blinkstats")
s <- simulate_session(duration_s = 300, seed = 42)
head(s$observations)          # the 10-per-second measurements
s$events                      # the true episodes: behaviour, start, end, duration
table(s$truth)                # how many frames of each true state
hist(s$observations$ear_avg)  # two bumps: open eyes and closed eyes
devtools::test("r/blinkstats")
```

> 💡 **New idea: a seed.** Simulations use random numbers. `seed = 42` makes R produce the **same** random numbers every time, so a test gives the same answer on every laptop. Different seeds give different, equally valid fake sessions.

✅ **Done when** you can explain, in your own words, what each column of `s$observations` and `s$events` means, and you have read every test in `test-simulate.R`.

- [ ] Workflow practised

---

## Phase 1 — The first params file for the app

### Phase 1 · Step 1 — `params_v0.json` from simulated data

**Branch:** `task/stats-params-v0` · **Builds:** STAT-MODELS, SIMULATOR · **About:** 2–3 days

🤝 **The App lead is waiting for this** (week 2). Their engine reads every number from the params file and is not allowed to make one up (D-002). Before real data exist, you give them a **v0** file: real structure, numbers fitted on **simulated** data, clearly marked as not calibrated.

> ⚠️ **Open question first ([OQ-19](../00-open-questions.md)).** The params schema currently demands `training_group: "T"`. The recommendation is to allow `"SIM"` for v0, so the file is honest about where its numbers came from. Get the team's decision, and update [params.schema.json](../04-design/params.schema.json) in this pull request if they agree.

> 💡 **New idea: the params file is a contract.** The [ICD §2](../04-design/22-interface-control-document.md#2-if-1--params-file-params_vnjson) fixes its sections and the [schema](../04-design/params.schema.json) fixes its exact shape. You write it **only** through one function, `export_params()`, which checks it against the schema before saving. Nobody edits it by hand.

**What you will build:**
1. `R/export_params.R` with `export_params(models, path, version)`: builds the list, writes JSON, validates it against the schema, and refuses to save an invalid file.
2. A first, simple model fitted on simulated sessions: a multinomial logistic regression on per-frame features (`ear_avg`, `mar`, `yaw_deg`, `pitch_deg`, `hand_mouth_d`, `hand_ear_d`, an indicator for each object type), plus the `policy` section from a reviewed configuration file (`inst/config/policy.yml`, [Methods Spec §9](../04-design/23-statistical-methods-specification.md#9-policy-parameters-design-choices-not-estimates)).
3. `models/params_v0.json`, written by a script `inst/scripts/make_params_v0.R`.

**Starter code — writing and checking the file:**

```r
# r/blinkstats/R/export_params.R
export_params <- function(params, path, schema = "docs/04-design/params.schema.json") {
  json <- jsonlite::toJSON(params, auto_unbox = TRUE, digits = NA, pretty = TRUE)
  ok <- jsonvalidate::json_validate(json, schema, engine = "ajv", verbose = TRUE)
  if (!ok) {
    print(attr(ok, "errors"))                  # show exactly which field is wrong
    stop("params do not match the schema; nothing written", call. = FALSE)
  }
  writeLines(json, path)
  invisible(path)
}
```

> 💡 **New idea: `auto_unbox` and `digits = NA`.** In R, a single number is a vector of length 1, which `jsonlite` would write as `[0.18]`. `auto_unbox = TRUE` writes `0.18`. `digits = NA` keeps full precision: the App lead's agreement tests compare to 1e-6, so rounding would break them.

**Task description:**

```text
Build blinkstats::export_params() and inst/scripts/make_params_v0.R for
STAT-MODELS and SIMULATOR, following Phase 1 Step 1 of
docs/08-implementation/43-statistics-lead.md and IF-1 in
docs/04-design/22-interface-control-document.md. export_params validates against
docs/04-design/params.schema.json with jsonvalidate (ajv) and writes nothing when invalid. v0
fits nnet::multinom on per-frame features from simulate_study(), with params_version "v0",
training_group "SIM" (after the team decides OQ-19), and policy values read from
inst/config/policy.yml. Tests: a valid list is written and re-read identically; an invalid one
is refused; the probabilities computed from the exported coefficients equal predict(type =
"probs") within 1e-9 on 100 simulated rows.
```

✅ **Done when** `models/params_v0.json` exists, passes the schema, and the App lead's loader accepts it as "loaded, not calibrated".

- [ ] Step 1 merged; App lead informed

---

## Phase 2 — R foundation: every analysis the brief asks for

Every function in this phase is built and tested **on simulated data**, where the right answer is known. When real data arrive, the same functions run unchanged.

> 💡 **New idea: testing against known truth.** The simulator knows the true episodes. If it made exactly 7 drowsy episodes totalling 21.4 seconds, your counting function must say 7 and 21.4. If it does not, the function is wrong, not the data. This is how a statistics project proves its code is correct.

### Phase 2 · Step 1 — Read the database, and "valid monitoring time"

**Branch:** `task/stats-load-blink` · **Builds:** ANALYSIS · **About:** 1 day

`load_blink()` already exists in `R/ingest.R`. Add:
- a test that writes a tiny database with hand-made rows (using `schema.sql`) and checks `load_blink()` reads them, with `NULL` arriving as `NA` (never 0);
- `valid_hours(sessions)`: monitoring time with a visible face, from `sessions.valid_seconds`, in hours.

> 💡 **New idea: exposure, or "per valid hour".** Five phone uses in a 10-minute session is very different from five in 2 hours. So we count events **per hour of time the face was actually visible** (rule: rates per valid monitoring hour, never per frame and never per wall-clock hour). The time is the **exposure**.

✅ **Done when** the tests pass and you have run `load_blink()` on a database the App lead's writer produced.

- [ ] Step 1 merged

### Phase 2 · Step 2 — Extend the simulator

**Branch:** `task/stats-simulator-v2` · **Builds:** SIMULATOR · **About:** 3 days

The simulator must exercise everything you will analyse. Add, following [Methods Spec §12](../04-design/23-statistical-methods-specification.md#12-monte-carlo-simulator-simulator):
1. `gaze_x`, `gaze_y`, `roll_deg`, `obj_mouth_d`, so every `observations` column is simulated.
2. Conditions (bright/dim light, centre/side camera, glasses) that change measurement noise and the share of missing frames.
3. Per-person effects for all measurements, not only eye openness.
4. KSS ratings every 5 minutes and PVT reaction times before and after, linked to the simulated fatigue.
5. Trials: prompted behaviour windows like the real Study Runner produces.
6. `write_sim_db(sim, path)`: write a simulated study into a real SQLite file with `schema.sql`, so the dashboard and every function can be tried end to end.

**Task description:**

```text
Extend r/blinkstats/R/simulate.R for SIMULATOR as listed in Phase 2 Step 2 of
docs/08-implementation/43-statistics-lead.md: every observations column, conditions, per-person
effects, KSS and PVT linked to fatigue, prompted trials, and write_sim_db() writing a simulated
study into a SQLite file built from python_app/storage/schema.sql. Keep the existing tests
passing. New tests: each new column exists with sensible ranges, missing frames are NA (never 0),
dim light raises the missing share, and write_sim_db() output is readable by load_blink().
```

✅ **Done when** tests pass and `write_sim_db(simulate_study(10, seed = 1), "data/sim.sqlite")` produces a database the Research lead can point the dashboard at.

🤝 **Hand-off:** tell the Research lead about `data/sim.sqlite` (git-ignored; each person regenerates it with the seed).

- [ ] Step 2 merged

### Phase 2 · Step 3 — How often, and what share of time

**Branch:** `task/stats-frequency-share` · **Builds:** ANALYSIS · **About:** 2 days

For each behaviour: the number of episodes, and the **share of valid time** spent in it, each with a 95% confidence interval.

> 💡 **New idea: a confidence interval (CI).** A range that shows how sure we are. "Phone share 6% (95% CI 4% to 9%)" means: given our data, the true share is very likely between 4% and 9%. More data gives a narrower range. Every number we report comes with one.

> ⚠️ Frames inside one session are not independent, so a simple binomial interval on frame counts is **too narrow**. Compute the share **per session**, then summarise across sessions or people (a cluster bootstrap, Step 9, or a mixed model).

✅ **Done when** a test on simulated data with a known true share finds it inside the interval, and the interval is computed by person or session.

- [ ] Step 3 merged

### Phase 2 · Step 4 — Count episodes and their length

**Branch:** `task/stats-episodes` · **Builds:** ANALYSIS · **About:** 2 days

Per session and behaviour: number of episodes, total and median duration, from the **`events` table only** (rule 3). Then compare shapes for how long episodes last.

> 💡 **New idea: fitting a distribution.** Episode lengths are never negative and have a long right tail (most are short, a few are long). Shapes like **gamma**, **lognormal** or **Weibull** describe that. `fitdistrplus::fitdist(x, "gamma")` finds the best-fitting gamma; comparing shapes by AIC tells which describes our data best.

This is the worked example in [Start here §5.2](40-implementation-guide.md#53-a-worked-example).

✅ **Done when** counts and durations exactly match the simulator's true episodes, and a recovery test fits a gamma to simulated gamma durations and gets the shape back within 10%.

- [ ] Step 4 merged

### Phase 2 · Step 5 — Rates per valid hour

**Branch:** `task/stats-rates` · **Builds:** ANALYSIS · **About:** 1–2 days

Phone, eating and drinking episodes **per valid hour**, with exact intervals.

> 💡 **New idea: the Poisson distribution.** Counts of rare, independent events in a fixed time (calls per hour, typos per page). With n events in T hours, the rate is n / T, and `poisson.test(n, T)$conf.int` gives an **exact** interval, honest even for small counts.

```r
rate_per_hour <- function(n_events, valid_hours) {
  ci <- poisson.test(n_events, T = valid_hours)$conf.int
  data.frame(rate = n_events / valid_hours, lower = ci[1], upper = ci[2])
}
rate_per_hour(6, 2)    # 3 per hour, with its exact 95% interval
```

✅ **Done when** tests check a hand-computed example and that intervals cover the true simulated rate about 95% of the time (a coverage check, Step 10).

- [ ] Step 5 merged

### Phase 2 · Step 6 — When does risky behaviour happen?

**Branch:** `task/stats-time-of-session` · **Builds:** ANALYSIS · **About:** 2 days

A minute-by-minute heat map (minute of session × behaviour), and a smooth curve of risk over the session.

> 💡 **New idea: a GAM (generalised additive model).** A regression that lets the data draw a smooth curve instead of forcing a straight line. `mgcv::gam(risky ~ s(minute) + s(session, bs = "re"), family = binomial)` estimates how the chance of risky behaviour changes over the minutes, with a term per session so sessions are not treated as one long stream.

✅ **Done when** on simulated data with the built-in fatigue (drowsiness rising over time), the curve rises, and the test checks the slope is positive.

- [ ] Step 6 merged

### Phase 2 · Step 7 — How confident was the system, per behaviour?

**Branch:** `task/stats-confidence-by-behaviour` · **Builds:** ANALYSIS, CONFIDENCE · **About:** 1 day

Distribution plots of `peak_posterior` per behaviour, and a test of whether they differ (Kruskal–Wallis, by event, with a note that events from one person are clustered).

✅ **Done when** the function returns the summary table and the plot, with tests on hand-made events.

- [ ] Step 7 merged

### Phase 2 · Step 8 — Compare sessions

**Branch:** `task/stats-compare-sessions` · **Builds:** ANALYSIS · **About:** 2 days

> 💡 **New idea: a negative binomial model with an offset.** Like a Poisson model for counts, but it allows counts to vary more than Poisson expects (some people are just more distractible). The **offset** `log(valid_hours)` makes it model the **rate**, so a long session is not "worse" just for being long. The result reads: "fatigue sessions have 2.1 times (95% CI 1.4–3.2) as many drowsy episodes per hour as staged sessions".

```r
fit <- MASS::glm.nb(n_events ~ session_type + offset(log(valid_hours)), data = per_session)
exp(cbind(rate_ratio = coef(fit), confint(fit)))
```

✅ **Done when** a recovery test on simulated sessions with a known rate ratio finds it inside the interval.

- [ ] Step 8 merged

### Phase 2 · Step 9 — Accuracy, precision, recall and the confusion matrix

**Branch:** `task/stats-accuracy` · **Builds:** ACCURACY · **About:** 3 days

> 💡 **New idea: the confusion matrix.** A table: rows are what really happened (from the trials' true labels), columns are what Blink said. The diagonal is "right". From it: **accuracy** (share right overall), **precision** for a behaviour (when Blink said "phone", how often was it phone?), **recall** (of all real phone uses, how many did Blink catch?). Exact definitions: [Methods Spec §11](../04-design/23-statistical-methods-specification.md#11-metric-definitions-used-by-accuracy-and-the-sap).

> 💡 **New idea: the cluster bootstrap.** To get a confidence interval for accuracy, we pretend to redo the study many times: draw **people** at random, with replacement, keep **all** their trials, recompute the accuracy, and repeat 2,000 times. The middle 95% of those accuracies is the interval. Drawing people (not trials) respects that one person's trials are related.

**Starter code:**

```r
cluster_boot_ci <- function(trials, metric, B = 2000, seed = 1) {
  set.seed(seed)
  people <- unique(trials$participant_code)
  stats <- replicate(B, {
    pick <- sample(people, replace = TRUE)                       # draw people, with replacement
    resample <- do.call(rbind, lapply(pick, function(p) trials[trials$participant_code == p, ]))
    metric(resample)                                             # e.g. accuracy of this resample
  })
  quantile(stats, c(0.025, 0.975), na.rm = TRUE)
}
```

✅ **Done when** metrics are right on a hand-made confusion matrix, `Unknown` is its own column, and the bootstrap interval passes the coverage check of Step 10.

🤝 **Hand-off:** with Steps 3–9 done, give the Research lead a list of the functions and what each returns; they show them in Shiny.

- [ ] Step 9 merged

### Phase 2 · Step 10 — Recovery and coverage tests

**Branch:** `task/stats-validation-tests` · **Builds:** SIMULATOR, ANALYSIS · **About:** 2 days

> 💡 **New idea: a coverage check.** A 95% interval method should contain the true value in about 95% of repeated studies. Simulate 1,000 studies with a known truth, compute the interval each time, and count how often it contains the truth. Between about 93% and 97% means the method is honest. Much lower means it is overconfident.

> 💡 **New idea: a recovery test.** Simulate data from a model with known parameters, fit the model, and check the fitted parameters are close to the known ones. If a method cannot recover the truth from its own model, it cannot be trusted on real data.

Add a coverage check for the rate interval (Step 5) and the cluster bootstrap (Step 9), and recovery tests for Steps 4 and 8. These can be slow: put them behind an environment variable so `make check` stays fast, and run them before each milestone.

✅ **Done when** coverage is in the 93–97% band and the results are noted in the pull request.

- [ ] Step 10 merged — **Phase 2 complete: every brief analysis works on simulated data**

---

## Phase 3 — Training the models

Group T sessions are in the database. Now you fit every number the app uses, following the [Statistical Methods Spec](../04-design/23-statistical-methods-specification.md) section by section. Every function first gets a recovery test on simulated data, then runs on Group T.

> ⚠️ **Only Group T.** Every function in this phase filters `participants.study_group == "T"` and stops with an error if it sees Group E data. Write that test first.

> 💡 **New idea: leave-one-person-out cross-validation (LOPO-CV).** To know how well a model works on **new** people, train it on all Group T people but one, test it on the one left out, and repeat for each person. The average over the left-out people is an honest estimate. Leaving out frames instead of people would let the model "recognise" the person and look better than it is.

### Phase 3 · Step 1 — Each person's eye-openness model (GMM)

**Branch:** `task/stats-ear-mixture` · **Builds:** CALIBRATION, DROWSINESS · **About:** 3 days

> 💡 **New idea: a Gaussian mixture model (GMM).** During set-up, eye openness has two bumps: a big one (eyes open) and a small one (eyes closed). A GMM describes the data as two bell curves added together, and finds each curve's centre, width and size. The **personal cut-off** is where the two curves cross: below it, "closed" is more likely than "open" for this person.

**Starter code** ([Methods Spec §3.1](../04-design/23-statistical-methods-specification.md#31-personal-ear-mixture-calibration)):

```r
fit_ear_mixture <- function(ear) {
  ear <- ear[!is.na(ear)]
  mclustBIC <- mclust::mclustBIC   # mclust looks this up by name; without it: "could not find function"
  m <- mclust::Mclust(ear, G = 2, modelNames = "V", verbose = FALSE)   # two curves, own widths
  mu <- m$parameters$mean
  sd <- sqrt(m$parameters$variance$sigmasq)
  w  <- m$parameters$pro
  c_ <- which.min(mu); o <- which.max(mu)                              # closed = lower mean
  crossing <- function(t) w[c_] * dnorm(t, mu[c_], sd[c_]) - w[o] * dnorm(t, mu[o], sd[o])
  list(closed_mu = mu[c_], closed_sd = sd[c_], open_mu = mu[o], open_sd = sd[o],
       closed_weight = w[c_],
       threshold = uniroot(crossing, c(mu[c_], mu[o]))$root)           # where the curves cross
}
```

Add the **quality rating** (enough samples, enough in each curve, clean separation: Ashman's D > 2) and the population version pooled over Group T.

✅ **Done when** TEST-CALIBRATION-1 (recover known parameters within 10% at n = 300) and TEST-CALIBRATION-2 (too few closed samples → "insufficient") pass.

- [ ] Step 1 merged

### Phase 3 · Step 2 — PERCLOS, blinks and yawns

**Branch:** `task/stats-eye-mouth-params` · **Builds:** DROWSINESS · **About:** 2 days

Estimate, per [Methods Spec §3.2–3.4](../04-design/23-statistical-methods-specification.md#32-eye-closure-and-perclos-p80): the PERCLOS window and P80 closure rule, the blink duration range (1st and 99th percentiles of closed runs in the "blink normally" step), and the yawn threshold (maximising Youden's J on a ROC curve of labelled yawns versus speech and chewing).

> 💡 **New idea: a ROC curve and Youden's J.** For every possible cut-off, plot the share of real yawns caught (sensitivity) against the share of non-yawns wrongly flagged (false-positive rate). **Youden's J** = sensitivity − false-positive rate; the cut-off with the largest J balances the two. `pROC::roc()` and `pROC::coords(..., "best")` do it.

✅ **Done when** each estimate has a recovery test on simulated data.

- [ ] Step 2 merged

### Phase 3 · Step 3 — "How unusual is this head position?"

**Branch:** `task/stats-forward-pose` · **Builds:** DISTRACTION · **About:** 2 days

Fit each person's forward-looking distribution of (yaw, pitch, gaze_x) with a **robust** covariance (`robustbase::covMcd`), the χ² look-away threshold, the minimum look-away duration, and the head-pose categories ([Methods Spec §4](../04-design/23-statistical-methods-specification.md#4-level-1--head-and-gaze-evidence)).

> 💡 **New idea: robust estimation.** If a person glanced at the mirror a few times while "looking forward", an ordinary covariance would be inflated by those glances. A **robust** method (minimum covariance determinant) finds the core of the data and ignores the few outliers.

> 💡 **New idea: the χ² cut-off.** If head positions really follow a normal distribution, the squared Mahalanobis distance follows a **χ² (chi-squared) distribution** with 3 degrees of freedom (one per measurement). `qchisq(0.99, df = 3)` = 11.34 is the value exceeded only 1% of the time by a person truly looking forward: our false look-away rate.

✅ **Done when** TEST-DISTRACTION-3 passes: on simulated normal data, the false look-away rate is within the 99% binomial interval of 1%.

- [ ] Step 3 merged

### Phase 3 · Step 4 — The slow-drift alarm (CUSUM)

**Branch:** `task/stats-cusum` · **Builds:** DROWSINESS, STAT-MODELS · **About:** 3 days

> 💡 **New idea: average run length (ARL).** How long a CUSUM alarm stays quiet, on average, while everything is normal. We want about one false alarm per hour of normal driving, which at 15 measurements per second is ARL₀ = 54,000 samples. The limit `h` is chosen to give that.

> ⚠️ Eye openness from one frame to the next is strongly related (autocorrelated), so textbook ARL tables are wrong here. Find `h` **by simulation**: resample blocks of real Normal Group T data (a **block bootstrap**, blocks of about 2 seconds, so the frame-to-frame relationship is kept), run the CUSUM, and search `h` by bisection until the average run length matches ([Methods Spec §3.5](../04-design/23-statistical-methods-specification.md#35-cusum-on-the-ear-deficit)).

✅ **Done when** TEST-SIMULATOR-3 passes: on simulated AR(1) data the `h` found gives a run length within ±10% of the target.

- [ ] Step 4 merged

### Phase 3 · Step 5 — Window features (the same as Python's)

**Branch:** `task/stats-window-features` · **Builds:** STAT-MODELS · **About:** 3 days · **Do it with:** the App lead

Compute, in R, exactly the window features the App lead computes in Python ([Methods Spec §5.1](../04-design/23-statistical-methods-specification.md#51-window-features)), from stored observations. Your models train on them; Python computes them live. If the two versions differ, the model sees different numbers live than in training.

✅ **Done when** an agreement test passes: R and Python give the same features (within 1e-6) on a shared simulated fixture file.

- [ ] Step 5 merged

### Phase 3 · Step 6 — The six-state probability model

**Branch:** `task/stats-emission-model` · **Builds:** CLASSIFY, PHONE, EATING, DRINKING, STAT-MODELS · **About:** 3 days

Fit a multinomial logistic regression (`nnet::multinom`, with weight decay chosen by LOPO-CV on log-loss) on Group T windows labelled by the trials. Compare it with a random forest (`ranger`, 500 trees) under the same LOPO-CV ([Methods Spec §5.2](../04-design/23-statistical-methods-specification.md#52-model)).

> 💡 **New idea: log-loss.** A score for probability predictions that punishes being **confidently wrong**: saying "99% phone" when it was eating costs far more than saying "40% phone". Lower is better. We choose the model settings that give the lowest log-loss on left-out people.

> ⚠️ The deployed model is the logistic one, because its coefficients fit in the params file; the random forest is reported in the paper as a comparison ([OQ-16](../00-open-questions.md)).

✅ **Done when** LOPO-CV results (per-person log-loss and accuracy) are saved for the paper, and TEST-DROWSINESS-7 passes: probabilities from the exported coefficients equal `predict(type = "probs")` within 1e-9.

- [ ] Step 6 merged

### Phase 3 · Step 7 — The HMM transition matrix and the reference filter

**Branch:** `task/stats-hmm` · **Builds:** CLASSIFY, STAT-MODELS · **About:** 2 days

Count state-to-state transitions in Group T labels, smooth them, and check the implied episode lengths ([Methods Spec §6.3](../04-design/23-statistical-methods-specification.md#63-estimating-a)). Write the R reference forward filter, and export a fixture file of simulated inputs and outputs for the App lead's agreement test (`python_app/tests/fixtures/hmm_reference.json`).

```r
hmm_forward <- function(probs, initial, A, priors) {   # probs: one row per step, NA row = invalid
  alpha <- initial
  out <- matrix(NA_real_, nrow(probs), ncol(probs))
  for (t in seq_len(nrow(probs))) {
    pred <- as.vector(alpha %*% A)                       # predict
    if (anyNA(probs[t, ])) {
      alpha <- pred                                      # invalid step: predict only
    } else {
      upd <- pred * probs[t, ] / priors                  # update with scaled likelihood
      alpha <- upd / sum(upd)
    }
    out[t, ] <- alpha
  }
  out
}
```

✅ **Done when** a recovery test gets back a known transition matrix from simulated sequences, and the App lead's TEST-PYTHON-R-MATCH-1 passes with your fixture.

- [ ] Step 7 merged

### Phase 3 · Step 8 — Make the confidence trustworthy

**Branch:** `task/stats-probability-calibration` · **Builds:** CONFIDENCE · **About:** 3 days

Fit Platt scaling and isotonic regression per state on the LOPO-CV predictions, keep the one with the lower Brier score (or none if both make it worse), and draw the **reliability diagram** ([Methods Spec §7](../04-design/23-statistical-methods-specification.md#7-level-4--probability-calibration-confidence)).

> 💡 **New idea: the Brier score and the reliability diagram.** The **Brier score** is the average squared difference between the predicted probability and what happened (1 or 0): lower is better. The **reliability diagram** groups predictions (all the "about 80%" ones together) and plots how often they were actually right. A trustworthy model sits on the diagonal: its "80%" predictions are right 80% of the time.

✅ **Done when** TEST-CONFIDENCE-2 passes (perfectly calibrated simulated scores give an ECE near 0 and the analytic Brier score), and you give the App lead a fixture for TEST-CONFIDENCE-1.

- [ ] Step 8 merged

### Phase 3 · Step 9 — Event settings and `params_v1.json`

**Branch:** `task/stats-params-v1` · **Builds:** STAT-MODELS, CLASSIFY · **About:** 3 days

1. Choose the event settings (`enter_prob`, `exit_prob`, `min_event_ms`, `min_gap_ms`) by a grid search on Group T, maximising event-level F1 with at most one false event per valid hour ([Methods Spec §8](../04-design/23-statistical-methods-specification.md#8-level-5--event-segmentation)).
2. Write `train_models(data, group = "T")`, which runs Steps 1–9 in order and returns everything.
3. Export `models/params_v1.json` with `export_params()`, with full provenance: the Git commit, the data export's SHA-256 fingerprint, `training_group = "T"`, the number of people, the R version.

> 💡 **New idea: a SHA-256 fingerprint.** A 64-character code computed from a file's exact contents (`digest::digest(file = path, algo = "sha256")`). Change one byte and the code changes completely. Storing it proves exactly which data the models were trained on.

✅ **Done when** the App lead's app loads `params_v1.json` and shows "calibrated".

🤝 **Hand-off:** `params_v1.json` to the App lead.

- [ ] Step 9 merged

### Phase 3 · Step 10 — The calibration script the app calls

**Branch:** `task/stats-calibration-script` · **Builds:** CALIBRATION · **About:** 2 days

Write `r/blinkstats/inst/scripts/calibrate.R`, the command the App lead's set-up wizard runs ([ICD §4](../04-design/22-interface-control-document.md#4-if-3--calibration-call)):
- input: `--db data/blink.sqlite --session S0007`
- runs `fit_calibration()` (Steps 1 and 3) on that session's set-up observations
- writes one `calibrations` row in a short transaction
- prints one line of JSON, `{"calibration_id": 12, "quality": "accepted"}`
- exits with 0 (accepted), 2 (insufficient) or 1 (error)

> 💡 **New idea: exit codes.** Every program ends with a number: 0 means success, anything else means a problem. The App lead's code reads this number to know what happened, without parsing text. In R: `quit(status = 2)`.

✅ **Done when** tests run the script on a simulated database for each exit code, and the App lead's wizard works with it end to end.

- [ ] Step 10 merged — **Phase 3 complete: every number in the app comes from R**

---

## Phase 5 — Power analysis and pre-registration

### Phase 5 · Step 1 — How many volunteers do we need?

**Branch:** `task/stats-power-analysis` · **Builds:** SIMULATOR, EXPERIMENT · **About:** 3 days

> 💡 **New idea: statistical power.** The chance that the study detects an effect **if it really exists**. A study with too few people can miss a real effect: a waste of everyone's time. We want at least 80% power for the main hypothesis H1 (personal cut-offs cause fewer false alarms).

> 💡 **New idea: power by simulation.** There is no simple formula for our design. So: pick a number of people N, simulate the whole study 1,000 times with a realistic effect (for example, 30% fewer false alarms, sized from Group T), run the planned H1 test each time, and count how often it is significant. That share is the power at N. Repeat for N = 6, 8, 10, 12, 14, 16 and plot the **power curve**.

```r
power_at_n <- function(n, effect, n_sim = 1000, alpha = 0.05) {
  hits <- replicate(n_sim, {
    sim <- simulate_h1_study(n_participants = n, effect = effect)  # you write this, from the SAP
    h1_test(sim)$p_value < alpha                                     # the pre-registered test
  })
  mean(hits)                                                         # share of significant studies
}
```

✅ **Done when** the power curve is plotted, the chosen N is written into the [Analysis Plan §9](../05-research/28-statistical-analysis-plan.md) with its justification, and the team agrees N is recruitable ([OQ-13](../00-open-questions.md)).

- [ ] Step 1 merged

### Phase 5 · Step 2 — Freeze the analysis plan

With the Research lead ([Research lead guide, Phase 5](44-research-lead.md#phase-5--pre-registration)):
1. Finish every section of the [Analysis Plan](../05-research/28-statistical-analysis-plan.md): N, every test, the code that will run it (written and tested on simulated data).
2. A second team member reviews it (RULES §3, second review).
3. Merge it and tag it `prereg-v1.0` **before** the first Group E session.

> 💡 **New idea: pre-registration.** Writing down exactly how you will analyse the data **before** you see it. It stops anyone, even honestly, choosing the analysis that gives the nicest result. Anything decided later is labelled **exploratory**.

- [ ] Analysis plan frozen; tag pushed

---

## Phase 7 — Study analysis

Your Phase 6 work (the analysis code tested on simulated data) now runs on the real Group E data. Each step adds a section to the paper's results through a function the Research lead calls from Quarto.

### Phase 7 · Step 1 — Accuracy on Group E

**Builds:** ACCURACY · `evaluate_trials()`: the confusion matrix, accuracy, per-state precision, recall and F1, Unknown rate, detection latency, all with cluster-bootstrap intervals ([Methods Spec §11](../04-design/23-statistical-methods-specification.md#11-metric-definitions-used-by-accuracy-and-the-sap)).

- [ ] Step 1 merged

### Phase 7 · Step 2 — H1: personal versus fixed cut-offs

**Builds:** EXPERIMENT, CALIBRATION · Replay both detectors offline in R on the same trials (`replay_detector()`, [Methods Spec §10](../04-design/23-statistical-methods-specification.md#10-offline-replay-detectors-for-h1-r)), then run the pre-registered tests: false alarms per valid hour (difference with interval), **McNemar** on paired trial outcomes, and **DeLong** on the two ROC curves.

> 💡 **New idea: paired tests.** Both detectors are judged on **exactly the same trials**, so we compare them trial by trial. McNemar's test looks only at the trials where they disagree; DeLong's test compares two ROC curves measured on the same cases. Paired tests are more powerful than comparing two separate groups.

- [ ] Step 2 merged

### Phase 7 · Step 3 — H2 and H3: real tiredness

**Builds:** FATIGUE-STUDY · H2: does eye closure (PERCLOS) go with sleepiness (KSS) **within** each person? Use repeated-measures correlation (`rmcorr`) and an ordinal mixed model (`ordinal::clmm`). H3: is more detected drowsy time linked to slower reaction times after the drive (PVT post − pre)?

> 💡 **New idea: within-person versus between-person.** Sleepy people may simply have smaller eyes (a between-person difference) without that meaning anything about tiredness. **Repeated-measures correlation** asks the real question: when **this** person gets sleepier, does **their** eye closure rise?

- [ ] Step 3 merged

### Phase 7 · Step 4 — H4 and the conditions report

**Builds:** CONDITIONS, EXPERIMENT · Exploratory: accuracy by light, camera angle and glasses, with a mixed-effects logistic model (`lme4::glmer(correct ~ light + angle + glasses + (1 | participant), family = binomial)`), plus the honest list of where eating and drinking detection fails.

> 💡 **New idea: a mixed-effects model.** A regression with a **random effect** per person: each person gets their own baseline accuracy, and the model estimates the effect of light **within** people. It respects that trials from the same person are related.

- [ ] Step 4 merged

### Phase 7 · Step 5 — Annotator agreement and blinks

**Builds:** EXPERIMENT, DROWSINESS · Cohen's κ between the two annotators (`irr::kappa2`), with the Research lead. Then the blink analyses: do blinks arrive at random like a Poisson process, and does the blink rate change with sleepiness ([Project Plan §5B](../PROJECT_PLAN.md#5b-the-advanced-analyses-our-upgrade))?

> 💡 **New idea: Cohen's kappa (κ).** Agreement between two people labelling the same trials, corrected for the agreement they would reach by chance. κ = 1 is perfect, 0 is no better than chance; above about 0.6 is usually called substantial.

- [ ] Step 5 merged

### Phase 7 · Step 6 — Model card results

Fill in the results sections of the [Model Card and Datasheet](../05-research/32-model-card-and-datasheet.md): the metrics, the conditions where it fails, and the intended and out-of-scope uses.

- [ ] Step 6 merged

---

## Phase 8 — Challenge statistics

### Phase 8 · Step 1 — `challenge_update()`

**Branch:** `task/stats-challenge` · **Builds:** CHALLENGE · **About:** 1–2 days

After each of the professor's tries, compute: the confusion matrix so far, the accuracy with an **exact** Clopper–Pearson interval, and a **Bayesian** accuracy curve ([Project Plan §8](../PROJECT_PLAN.md#8-professor-challenge-mode-the-demo-highlight)).

> 💡 **New idea: Bayesian updating with a Beta distribution.** Start with a belief about the accuracy (the **prior**), for example centred on what our study found. After each try, right or wrong, update the belief: with x right out of n, a Beta(a, b) prior becomes Beta(a + x, b + n − x). The curve starts wide and narrows with every try. Live, the audience sees the evidence accumulate.

```r
challenge_update <- function(correct, prior_a = 1, prior_b = 1) {
  x <- sum(correct); n <- length(correct)
  list(accuracy = x / n,
       exact_ci = binom.test(x, n)$conf.int,                          # Clopper-Pearson
       posterior = c(a = prior_a + x, b = prior_b + n - x),
       credible = qbeta(c(0.025, 0.975), prior_a + x, prior_b + n - x))
}
```

✅ **Done when** tests check hand-computed values, and the Research lead's Shiny Challenge tab uses it.

- [ ] Step 1 merged

Sources: [R Packages (2e), Wickham & Bryan](https://r-pkgs.org/), [mclust](https://cran.r-project.org/package=mclust), [jsonvalidate](https://cran.r-project.org/package=jsonvalidate), [fitdistrplus](https://cran.r-project.org/package=fitdistrplus), [mgcv](https://cran.r-project.org/package=mgcv), [MASS::glm.nb](https://cran.r-project.org/package=MASS), [robustbase](https://cran.r-project.org/package=robustbase), [pROC](https://cran.r-project.org/package=pROC), [rmcorr](https://cran.r-project.org/package=rmcorr), [lme4](https://cran.r-project.org/package=lme4), [irr](https://cran.r-project.org/package=irr), [Page 1954, continuous inspection schemes](https://doi.org/10.1093/biomet/41.1-2.100), [DeLong et al. 1988](https://doi.org/10.2307/2531595), [Bakdash & Marusich 2017, repeated measures correlation](https://doi.org/10.3389/fpsyg.2017.00456), [Morris, White & Crowther 2019, using simulation studies](https://doi.org/10.1002/sim.8086).
