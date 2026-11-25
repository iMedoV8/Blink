# Build Guide — Statistics Lead

You own **every number and every statistic**: the heart of an Advanced Statistics project. In the R package `r/blinkstats` you build the simulator tests, the personal set-up fit, the six-state model and the params file, every analysis the brief asks for, and the study results.

**Your folders:** `r/blinkstats/` (code in `R/`, tests in `tests/testthat/`, scripts in `inst/scripts/`, settings in `inst/config/`) and `models/`.

**Read first (about an hour):** [Start here](start-here.md) §1–6 (§4.4 if you know Java); [statistics.md](../statistics.md) (keep it open: it is your specification); [design.md §4–5](../design.md#4-the-params-file-modelsparams_vnjson) (the params file and the ten features); `r/blinkstats/R/simulate.R` and its tests.

> ⚠️ **Your rules:** the unit is the trial, event or person, never the frame; intervals resample **people**; the model is always tested on people it never saw; every function is first tested on simulated data or hand-made rows with a known answer.

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Set-up | 1–2 | 1 | [ ] |
| 1 The first params file | 1 | 2 | [ ] |
| 2 Every brief analysis | 1–3 | 3–5 | [ ] |
| 3 Set-up fit, trial orders, sample size | 1–3 | 5–6 | [ ] |
| 4 Freeze the analysis plan | 1 | 7 | [ ] |
| 6 Model and results | 1–4 | 8–11 | [ ] |
| 7 Challenge statistics | 1 | 11 | [ ] |

> 💡 **How to read the code blocks.** The first line names the file. `# r/blinkstats/R/model.R` means "create this file with this code"; `# add to r/blinkstats/R/ingest.R` means "add this to the end of that file". Scripts in `inst/scripts/` are run from the project folder with `Rscript`. Every block with a file name was run, and its tests pass.

---

## Phase 0 — Set-up

### Phase 0 · Step 1 — Set up R

Do [Start here §3](start-here.md#3-set-up-your-laptop-everyone-about-half-a-day). Then in the RStudio console:

```r
install.packages(c("devtools", "testthat", "DBI", "RSQLite", "ggplot2", "jsonlite",
                   "mclust", "nnet", "rmcorr", "yaml", "pkgload"))
```

> 💡 **New idea: CI needs the packages too.** GitHub's checks start from a clean computer. When your code starts using a package, add it to the `Suggests:` line of `r/blinkstats/DESCRIPTION` in the same pull request, or the checks fail on GitHub even though they pass for you. Today the line reads:
>
> ```text
> Suggests: DBI, RSQLite, ggplot2, jsonlite, mclust, nnet, rmcorr, testthat (>= 3.0.0), yaml
> ```

> ☕ **In Java terms.** `DESCRIPTION` is the package's `pom.xml`; `Suggests:` lists dependencies (like `<dependency>` entries); CRAN is Maven Central; `install.packages()` downloads them, but into one library for your whole computer, not per project. `library(x)` is an `import`, and `x::f()` calls one function without importing (like a fully qualified `java.util.Collections.sort()`); inside our package we always write `pkg::f()`.

- [ ] Set-up done

### Phase 0 · Step 2 — Practise on the existing code

> 💡 **New idea: `load_all` and `test`.** `devtools::load_all("r/blinkstats")` loads every function in the package in a second; `devtools::test("r/blinkstats")` runs its tests. Edit → load_all → try in the console → test. (`make check` runs the same tests.)

```r
devtools::load_all("r/blinkstats")
s <- simulate_session(duration_s = 300, seed = 42)
head(s$observations)          # 10 measurements per second
s$events                      # the true episodes: behaviour, start, end, duration
table(s$truth)                # frames per true state
hist(s$observations$ear_avg)  # two bumps: open and closed eyes
devtools::test("r/blinkstats")
```

> 💡 **New idea: a seed.** `seed = 42` makes R draw the same "random" numbers every time, so a test gives the same answer on every laptop.

> ☕ **In Java terms.** `load_all` is like spring-boot-devtools' restart: change code, reload in a second, keep working in the console. `devtools::test()` is `mvn test`. `set.seed(42)` is `new Random(42)`. `s$observations` reads a list element, like `s.get("observations")` on a `Map`; a **data frame** is a table, closest to a `List` of records where you can also take a whole column at once (`d$ear_avg`).

✅ You can explain every column of `s$observations` and `s$events`.

- [ ] Practised

---

## Phase 1 — The first params file

### Phase 1 · Step 1 — `params_v0.json` from simulated data

**Branch:** `task/stats-params-v0` · **Builds:** STAT-MODELS, SIMULATOR · **About:** 3 days

🤝 **The App lead is waiting for this** (week 2): their detector reads every number from the params file. Before real data exist, you give them **v0**: the real shape, numbers fitted on **simulated** data, marked `"calibrated": false` ([D-011](../decisions.md)).

You build five things:
1. `window_features()`: the ten features of [design.md §5](../design.md#5-detection-step-by-step) for every half-second window, **with exactly the formulas the App lead uses** (both test against one shared file).
2. `fit_ear_mixture()` and `population_values()`: the eye-openness cut-off and the normal head position.
3. `train_model()`: `nnet::multinom(state ~ ., decay = 0.01)` on standardised features, and `model_numbers()` to read out its intercepts and weights.
4. `export_params()`: checks every key is there and writes the JSON.
5. `inst/config/settings.yml` (the team's design choices) and `inst/scripts/make_params_v0.R`.

> 💡 **New idea: a Gaussian mixture.** Eye openness has two humps: open (big values) and closed (small). A mixture model draws a bell curve over each and finds its centre, width and size. The **cut-off** is where the two weighted curves cross: below it, "closed" is more likely.

> 💡 **New idea: multinomial logistic regression.** A model that gives a probability for each of several classes (our six states). Each state gets a score = intercept + weights × features; softmax turns scores into probabilities. `nnet::multinom` finds the weights that best fit the labelled windows. Normal is the reference class (its score is always 0), so the export adds a row of zeros for it.

```r
# r/blinkstats/R/model.R
# The ten window features, the personal/population set-up values, and the six-state model.

BLINK_STATES <- c("Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking")
FEATURE_NAMES <- c("ear_z", "closed_frac", "yaw_z", "pitch_z", "mar_max", "hand_mouth_min",
                   "hand_ear_min", "phone_score", "cup_score", "food_score")
# Same table as OBJECT_GROUPS in python_app/vision.py: YOLO class name -> group
OBJECT_GROUPS <- c("cell phone" = "phone", cup = "cup", bottle = "cup", banana = "food",
                   apple = "food", sandwich = "food", orange = "food", "hot dog" = "food",
                   pizza = "food", donut = "food", cake = "food")

#' The ten features of one window (design.md section 5); NULL when too little face is visible
features_of_window <- function(w, me, fill, visibility_floor) {
  visible <- w[!is.na(w$visibility) & w$visibility > 0, ]
  if (nrow(w) == 0 || nrow(visible) / nrow(w) < visibility_floor) return(NULL)
  group <- unname(OBJECT_GROUPS[as.character(w$obj_class)])     # NA for anything not ours
  best <- function(g) {                                        # highest score in the group, or 0
    s <- w$obj_score[!is.na(group) & group == g]
    if (length(s) > 0) max(s) else 0
  }
  nearest <- function(d, if_none) {                            # closest hand, or the fill value
    d <- d[!is.na(d)]
    if (length(d) > 0) min(d) else if_none
  }
  f <- c(ear_z = (mean(visible$ear_avg, na.rm = TRUE) - me$ear_open_mu) / me$ear_open_sd,
         closed_frac = mean(visible$ear_avg < me$ear_threshold, na.rm = TRUE),
         yaw_z = mean(abs(visible$yaw_deg - me$yaw_mu) / me$yaw_sd, na.rm = TRUE),
         pitch_z = (mean(visible$pitch_deg, na.rm = TRUE) - me$pitch_mu) / me$pitch_sd,
         mar_max = suppressWarnings(max(visible$mar, na.rm = TRUE)),
         hand_mouth_min = nearest(w$hand_mouth_d, fill$hand_mouth_min),
         hand_ear_min = nearest(w$hand_ear_d, fill$hand_ear_min),
         phone_score = best("phone"), cup_score = best("cup"), food_score = best("food"))
  if (all(is.finite(f))) f else NULL
}

#' Features for every window of ONE session: one row per window end, every step_ms
window_features <- function(obs, me, fill, timing) {
  ends <- seq(timing$window_ms, max(obs$t_ms), by = timing$step_ms)
  rows <- lapply(ends, function(t_end) {
    w <- obs[obs$t_ms > t_end - timing$window_ms & obs$t_ms <= t_end, ]
    f <- features_of_window(w, me, fill, timing$visibility_floor)
    if (is.null(f)) NULL else data.frame(session_id = obs$session_id[1], t_end_ms = t_end, t(f))
  })
  do.call(rbind, rows)
}

#' The most common true state in a window (simulated data only: real data use the trials)
majority_state <- function(obs, t_end, window_ms) {
  s <- obs$true_state[obs$t_ms > t_end - window_ms & obs$t_ms <= t_end]
  s <- s[s != "Unknown"]
  names(which.max(table(s)))
}

#' Two-curve Gaussian mixture on eye openness; the cut-off is where the weighted curves cross
fit_ear_mixture <- function(ear) {
  ear <- ear[!is.na(ear)]
  mclustBIC <- mclust::mclustBIC   # mclust looks this up by name; without it: "could not find function"
  m <- mclust::Mclust(ear, G = 2, modelNames = "V", verbose = FALSE)   # two curves, own widths
  mu <- unname(m$parameters$mean)
  sd <- unname(sqrt(m$parameters$variance$sigmasq))
  w <- unname(m$parameters$pro)
  c_ <- which.min(mu); o <- which.max(mu)                              # closed = lower mean
  crossing <- function(t) w[c_] * stats::dnorm(t, mu[c_], sd[c_]) - w[o] * stats::dnorm(t, mu[o], sd[o])
  list(ear_threshold = stats::uniroot(crossing, c(mu[c_], mu[o]))$root,
       ear_open_mu = mu[o], ear_open_sd = sd[o], closed_mu = mu[c_], closed_sd = sd[c_])
}

#' Population set-up values: the fallback, and the "fixed" comparison for H1
population_values <- function(ear, forward) {
  e <- fit_ear_mixture(ear)
  list(ear_threshold = e$ear_threshold, ear_open_mu = e$ear_open_mu, ear_open_sd = e$ear_open_sd,
       yaw_mu = mean(forward$yaw_deg, na.rm = TRUE), yaw_sd = stats::sd(forward$yaw_deg, na.rm = TRUE),
       pitch_mu = mean(forward$pitch_deg, na.rm = TRUE),
       pitch_sd = stats::sd(forward$pitch_deg, na.rm = TRUE))
}

#' Standardise the features, then fit the multinomial logistic model (Normal = reference)
train_model <- function(windows, states, feature_names) {
  x <- windows[feature_names]
  center <- colMeans(x)
  scale <- apply(x, 2, stats::sd)
  scale[scale == 0] <- 1                               # a constant feature: avoid dividing by 0
  z <- as.data.frame(base::scale(x, center, scale))
  z$state <- factor(windows$state, levels = states)
  fit <- nnet::multinom(state ~ ., data = z, decay = 0.01, maxit = 500, trace = FALSE)
  list(fit = fit, center = center, scale = scale)
}

#' Intercepts and weights for the params file, with a row of zeros for Normal
model_numbers <- function(model) {
  co <- stats::coef(model$fit)                         # one row per state except Normal
  list(intercept = c(0, unname(co[, 1])), coefficients = rbind(0, unname(co[, -1, drop = FALSE])))
}

#' The model's probabilities for new windows (one column per state)
predict_probs <- function(model, windows) {
  z <- as.data.frame(base::scale(windows[names(model$center)], model$center, model$scale))
  p <- stats::predict(model$fit, newdata = z, type = "probs")
  states <- model$fit$lev
  if (length(states) == 2) p <- cbind(1 - p, p)        # with two states R returns only the second
  matrix(p, ncol = length(states), dimnames = list(NULL, states))   # also for a single row
}

#' Softmax with exported numbers: exactly what Python's probabilities() does
softmax_probs <- function(x, center, scale, intercept, coefficients) {
  z <- (x - center) / scale
  s <- intercept + as.vector(coefficients %*% z)
  e <- exp(s - max(s))
  e / sum(e)
}
```

```r
# r/blinkstats/R/export_params.R
REQUIRED_KEYS <- c("params_version", "created_utc", "trained_on", "calibrated", "states",
                   "population", "features", "model", "events", "alerts", "timing", "head_pose_z")

#' Write models/params_vN.json. Refuses a list with a missing key.
export_params <- function(params, path) {
  missing <- setdiff(REQUIRED_KEYS, names(params))
  if (length(missing) > 0) stop("params missing: ", paste(missing, collapse = ", "), call. = FALSE)
  if (!is.null(params$alerts$critical_states)) {
    params$alerts$critical_states <- I(params$alerts$critical_states)   # a JSON list, even of one
  }
  json <- jsonlite::toJSON(params, auto_unbox = TRUE, digits = NA, pretty = TRUE)
  writeLines(json, path)
  invisible(path)
}
```

> 💡 **New idea: `auto_unbox` and `digits = NA`.** R's single numbers are vectors of length 1, which `jsonlite` would write as `[0.18]`; `auto_unbox = TRUE` writes `0.18`. `digits = NA` keeps full precision so Python gets exactly R's numbers. `I(...)` keeps a one-element vector as a list.

The team's design choices live in one settings file; `export_params` copies them into every params file, so Python never holds them:

```yaml
# r/blinkstats/inst/config/settings.yml
# The team's design choices (not estimated from data). Copied into every params file by R.
alerts:
  warning_after_ms: 1500
  critical_after_ms: 4000
  critical_states: [Drowsy, Distracted]
  cooldown_ms: 10000
timing:
  window_ms: 1000
  step_ms: 500
  observation_hz: 10
  yolo_every_n_frames: 6
  visibility_floor: 0.5
  setup_ms: {forward: 10000, blink: 10000, closed: 3000}
  kss_every_ms: 300000
head_pose_z: 2.58
trials:
  reps: 2
  duration_ms: 10000
  rest_ms: 5000
```

(`trials` is read by the order script in Phase 3; `make_params_v0.R` copies only `alerts`, `timing` and `head_pose_z`.)

```r
# r/blinkstats/inst/scripts/make_params_v0.R
# Run from the project folder: Rscript r/blinkstats/inst/scripts/make_params_v0.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")

sim <- simulate_study(10, duration_s = 600, seed = 2027)
obs <- sim$observations
pop <- population_values(obs$ear_avg, obs[obs$true_state == "Normal", ])   # v0: truth stands in
fill <- list(hand_mouth_min = unname(stats::quantile(obs$hand_mouth_d, 0.95, na.rm = TRUE)),
             hand_ear_min = unname(stats::quantile(obs$hand_ear_d, 0.95, na.rm = TRUE)))

windows <- do.call(rbind, lapply(split(obs, obs$session_id), function(s) {
  w <- window_features(s, pop, fill, settings$timing)
  w$state <- vapply(w$t_end_ms, function(t) majority_state(s, t, settings$timing$window_ms), "")
  w
}))
model <- train_model(windows, BLINK_STATES, FEATURE_NAMES)

params <- c(list(
  params_version = "v0",
  created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  trained_on = "simulated study, 10 people",
  calibrated = FALSE,
  states = BLINK_STATES,
  population = pop,
  features = list(names = FEATURE_NAMES, center = unname(model$center),
                  scale = unname(model$scale), fill = fill),
  model = model_numbers(model),
  events = list(enter_prob = 0.6, exit_prob = 0.4, min_event_ms = 1000)),  # v0 starting values;
  settings[c("alerts", "timing", "head_pose_z")])                         # Phase 6 picks real ones
dir.create("models", showWarnings = FALSE)
export_params(params, "models/params_v0.json")
cat("wrote models/params_v0.json from", nrow(windows), "windows\n")
```

```r
# r/blinkstats/tests/testthat/test-model.R
test_that("STAT-MODELS: probabilities from the exported numbers equal predict()", {
  set.seed(1)
  states <- c("Normal", "Drowsy", "Distracted")
  n <- 300
  w <- data.frame(a = rnorm(n), b = rnorm(n, 5, 2), state = sample(states, n, replace = TRUE))
  w$a[w$state == "Drowsy"] <- w$a[w$state == "Drowsy"] + 2
  model <- train_model(w, states, c("a", "b"))
  nums <- model_numbers(model)
  # through JSON and back, like the real params file
  json <- jsonlite::toJSON(list(center = unname(model$center), scale = unname(model$scale),
                                intercept = nums$intercept, coefficients = nums$coefficients),
                           digits = NA)
  back <- jsonlite::fromJSON(json)
  x <- unlist(w[5, c("a", "b")])
  mine <- softmax_probs(x, back$center, back$scale, back$intercept, back$coefficients)
  expect_equal(mine, as.vector(predict_probs(model, w[5, ])), tolerance = 1e-9)
})

test_that("STAT-MODELS: export_params refuses a list with a missing key", {
  expect_error(export_params(list(params_version = "v0"), tempfile()), "params missing")
})

test_that("STAT-MODELS: single numbers are written without brackets", {
  params <- stats::setNames(rep(list(list()), length(REQUIRED_KEYS)), REQUIRED_KEYS)
  params$calibrated <- FALSE
  params$head_pose_z <- 2.58
  path <- tempfile(fileext = ".json")
  export_params(params, path)
  text <- paste(readLines(path), collapse = "")
  expect_match(text, '"calibrated": false')
  expect_match(text, '"head_pose_z": 2.58')
})

test_that("STAT-MODELS: R's features match the shared fixture file used by Python", {
  path <- "../../../../python_app/tests/fixtures/window_case.json"
  skip_if_not(file.exists(path))                     # the App lead adds it in their Step 3
  case <- jsonlite::fromJSON(path)
  f <- features_of_window(case$frames, case$setup, case$fill, case$visibility_floor)
  expect_equal(f[names(case$expected)], unlist(case$expected), tolerance = 1e-9)
})

test_that("CALIBRATION: the mixture finds known open and closed eye values", {
  set.seed(3)
  ear <- c(rnorm(900, 0.30, 0.02), rnorm(100, 0.10, 0.02))
  e <- fit_ear_mixture(ear)
  expect_equal(e$ear_open_mu, 0.30, tolerance = 0.1)        # within 10%
  expect_equal(e$closed_mu, 0.10, tolerance = 0.1)
  expect_true(e$ear_threshold > 0.10 && e$ear_threshold < 0.30)
})
```

> ☕ **In Java terms.** An R `list(a = 1, b = "x")` is a `Map<String, Object>`, and nested lists become nested JSON objects; `jsonlite::toJSON` is Jackson's `writeValueAsString`. `settings.yml` plays the role of `application.yml`. `function(t) ...` creates a lambda; `lapply(xs, f)` is `xs.stream().map(f).toList()`, and `do.call(rbind, pieces)` glues the resulting tables together (like `flatMap` then `collect`). R vectors start at **1**, not 0. A function returns its **last value**; `return()` is only needed to leave early.

**Task description:**

```text
Build window_features(), fit_ear_mixture(), population_values(), train_model(), model_numbers(),
predict_probs(), softmax_probs() and export_params() in r/blinkstats for STAT-MODELS and SIMULATOR
(TEST-STAT-MODELS-1, -3), plus inst/config/settings.yml and inst/scripts/make_params_v0.R,
following Phase 1 Step 1 of docs/guide/statistics-lead.md and docs/design.md sections 4-5. v0 is
trained on simulate_study() windows and written with calibrated = false. Tests: probabilities
from the exported numbers equal predict(type = "probs") within 1e-9; export_params refuses a list
with a missing key; features match the shared fixture.
```

✅ **Done when** `Rscript r/blinkstats/inst/scripts/make_params_v0.R` writes `models/params_v0.json` and the App lead's loader accepts it as "UNCALIBRATED: trained on simulated data (v0)". Commit the JSON file (it holds no personal data).

- [ ] Step 1 merged; App lead informed

---

## Phase 2 — Every analysis the brief asks for

Every function is built and tested on **simulated data** with a known answer; when real data arrive it runs unchanged.

### Phase 2 · Step 1 — Read the data, valid time, a fake database

**Branch:** `task/stats-load-and-sim-db` · **Builds:** ANALYSIS, SIMULATOR · **About:** 2 days

`load_blink()` already exists (`R/ingest.R`). Add the exposure, and a way to write a simulated study into a real SQLite file built from the Python app's `schema.sql`, so every function and the dashboard can be tried end to end.

> 💡 **New idea: exposure, "per valid hour".** Five phone uses in 10 minutes is very different from five in 2 hours. Rates are per hour of time the face was actually visible (`valid_seconds`).

```r
# add to r/blinkstats/R/ingest.R

#' Hours with a visible face per session: the exposure for every rate
#' @export
valid_hours <- function(sessions) {
  stats::setNames(sessions$valid_seconds / 3600, sessions$session_id)
}

#' An empty Blink database from the same schema.sql the Python app uses (returns a connection)
create_blink_db <- function(path, schema = "python_app/storage/schema.sql") {
  if (file.exists(path)) file.remove(path)
  con <- DBI::dbConnect(RSQLite::SQLite(), path)
  sql <- gsub("--[^\n]*", "", paste(readLines(schema), collapse = "\n"))   # drop the comments
  for (statement in strsplit(sql, ";")[[1]]) {
    if (nzchar(trimws(statement)) && !grepl("^\\s*PRAGMA", statement)) {
      DBI::dbExecute(con, statement)
    }
  }
  con
}

#' Write a simulate_study() result into a real database file (for tests and the dashboard)
#' @export
write_sim_db <- function(sim, path, schema = "python_app/storage/schema.sql") {
  con <- create_blink_db(path, schema)
  on.exit(DBI::dbDisconnect(con))
  obs <- sim$observations
  ids <- unique(obs$session_id)
  codes <- sub("-S01$", "", ids)
  step_s <- (obs$t_ms[2] - obs$t_ms[1]) / 1000
  DBI::dbAppendTable(con, "participants", data.frame(participant_code = codes, consent = 1L))
  DBI::dbAppendTable(con, "sessions", data.frame(
    session_id = ids, participant_code = codes, session_type = "synthetic",
    lighting = rep_len(c("bright", "dim"), length(ids)), started_utc = "2027-01-01T09:00:00Z",
    valid_seconds = vapply(ids, function(s) sum(obs$visibility[obs$session_id == s] > 0) * step_s,
                           numeric(1), USE.NAMES = FALSE),
    params_version = "simulated"))
  obs$primary_state <- obs$true_state      # stand-in: the simulator's truth plays the model's answer
  obs$alert_level <- "OFF"
  obs$true_state <- NULL
  DBI::dbAppendTable(con, "observations", obs)
  ev <- sim$events
  ev$event_id <- sprintf("%s-E%04d", ev$session_id,
                         stats::ave(seq_len(nrow(ev)), ev$session_id, FUN = seq_along))
  ev$start_utc <- format(as.POSIXct("2027-01-01 09:00:00", tz = "UTC") + ev$start_t_ms / 1000,
                         "%Y-%m-%dT%H:%M:%SZ", tz = "UTC")
  ev$peak_prob <- stats::runif(nrow(ev), 0.6, 1)   # stand-in until a model runs on these data
  ev$params_version <- "simulated"
  DBI::dbAppendTable(con, "events", ev)
  invisible(path)
}
```

```r
# r/blinkstats/tests/testthat/test-ingest.R
schema <- "../../../../python_app/storage/schema.sql"

test_that("SIMULATOR: a simulated study goes into a real database and back", {
  skip_if_not(file.exists(schema))
  sim <- simulate_study(2, duration_s = 60, seed = 1)
  path <- tempfile(fileext = ".sqlite")
  write_sim_db(sim, path, schema)
  d <- load_blink(path)
  expect_equal(nrow(d$sessions), 2)
  expect_equal(nrow(d$events), nrow(sim$events))
  hidden <- d$observations$visibility == 0
  expect_true(any(hidden) && all(is.na(d$observations$ear_avg[hidden])))   # NA, never 0
})

test_that("ANALYSIS: valid hours come from valid_seconds", {
  s <- data.frame(session_id = c("S1", "S2"), valid_seconds = c(3600, 1800))
  expect_equal(valid_hours(s), c(S1 = 1, S2 = 0.5))
})
```

Make the database for everyone (the file is git-ignored; anyone can rebuild it with the same seed):

```r
devtools::load_all("r/blinkstats")
write_sim_db(simulate_study(10, seed = 1), "data/sim.sqlite")
```

> ☕ **In Java terms.** `DBI` is R's JDBC: `dbConnect` is `DriverManager.getConnection`, `dbGetQuery` is `executeQuery` (but you get a data frame, not a `ResultSet`), `dbAppendTable` is a batch insert of a whole table. `on.exit(DBI::dbDisconnect(con))` is a `finally { con.close(); }`. `vapply(ids, f, numeric(1))` is a `map` that promises each answer is one number (it fails loudly otherwise).

✅ **Done when** the tests pass and `load_blink("data/sim.sqlite")` reads the file, with `NA` (never 0) for missing values.

🤝 Tell the Research lead about `data/sim.sqlite`.

- [ ] Step 1 merged

### Phase 2 · Step 2 — The brief's analyses

**Branch:** `task/stats-brief-analyses` · **Builds:** ANALYSIS, BLACK-BOX · **About:** 4 days

One function per row of [statistics.md §8](../statistics.md#8-what-the-brief-asks-for-analysis), plus `event_window()` for the Black Box chart (the 10 seconds before and after an event).

> 💡 **New idea: a confidence interval.** A range showing how sure we are: "phone uses 3.0 per hour (95% CI 1.1 to 6.5)". More data, narrower range. Every number we report has one.

> 💡 **New idea: the Poisson interval.** Counts of rare events in a fixed time follow a Poisson distribution. With n events in T hours, `poisson.test(n, T)$conf.int` gives an **exact** interval, honest even for small counts.

> 💡 **New idea: Poisson regression with an offset.** To compare sessions fairly, model the event **count** with `offset(log(valid_hours))`, so the model compares **rates**. If the counts vary more than Poisson allows (dispersion above 1), use `quasipoisson`. `exp(coef(fit))` reads as "×1.8 as many events per hour in dim light".

```r
# r/blinkstats/R/analysis.R
# The analyses the brief asks for (statistics.md section 8). Episodes ALWAYS come from `events`.

#' Events per valid hour with an exact Poisson 95% interval
rate_per_hour <- function(n_events, valid_hours) {
  ci <- stats::poisson.test(n_events, T = valid_hours)$conf.int
  data.frame(n = n_events, hours = valid_hours, rate = n_events / valid_hours,
             lower = ci[1], upper = ci[2])
}

#' Count and median duration (with quartiles) per session and behaviour
episode_summary <- function(events) {
  groups <- split(events, list(events$session_id, events$behavior), drop = TRUE)
  do.call(rbind, lapply(groups, function(g) data.frame(
    session_id = g$session_id[1], behavior = g$behavior[1], n = nrow(g),
    median_s = stats::median(g$duration_ms) / 1000,
    q1_s = stats::quantile(g$duration_ms, 0.25, names = FALSE) / 1000,
    q3_s = stats::quantile(g$duration_ms, 0.75, names = FALSE) / 1000)))
}

#' Episodes per valid hour for each behaviour, over all sessions
rates_by_behaviour <- function(events, sessions) {
  hours <- sum(sessions$valid_seconds) / 3600
  do.call(rbind, lapply(split(events, events$behavior), function(g)
    cbind(behavior = g$behavior[1], rate_per_hour(nrow(g), hours))))
}

#' Do sessions in dim light have more events per hour? Poisson regression with exposure
compare_sessions <- function(events, sessions, behavior) {
  n <- table(factor(events$session_id[events$behavior == behavior], levels = sessions$session_id))
  d <- data.frame(sessions, n = as.vector(n))
  fit <- stats::glm(n ~ lighting + offset(log(valid_seconds / 3600)),
                    family = stats::poisson, data = d)
  dispersion <- sum(stats::residuals(fit, type = "pearson")^2) / stats::df.residual(fit)
  if (is.finite(dispersion) && dispersion > 1) {
    fit <- stats::update(fit, family = stats::quasipoisson)   # more spread than Poisson allows
  }
  list(fit = fit, dispersion = dispersion,
       rate_ratios = exp(cbind(ratio = stats::coef(fit), stats::confint.default(fit))))
}

#' The Black Box: the measurements from `seconds` before an event to `seconds` after it
event_window <- function(obs, event, seconds = 10) {
  pad <- seconds * 1000
  end <- if (is.na(event$end_t_ms)) max(obs$t_ms) else event$end_t_ms
  obs[obs$session_id == event$session_id &
        obs$t_ms >= event$start_t_ms - pad & obs$t_ms <= end + pad, ]
}
```

```r
# r/blinkstats/tests/testthat/test-analysis.R
events <- data.frame(session_id = c("S1", "S1", "S1", "S2"),
                     behavior = c("Drowsy", "Drowsy", "Using Phone", "Drowsy"),
                     start_t_ms = c(0, 10000, 20000, 0), end_t_ms = c(2000, 14000, 30000, 3000),
                     duration_ms = c(2000, 4000, 10000, 3000))

test_that("ANALYSIS: episodes are counted from events with their median duration", {
  s <- episode_summary(events)
  s1 <- s[s$session_id == "S1" & s$behavior == "Drowsy", ]
  expect_equal(s1$n, 2)
  expect_equal(s1$median_s, 3)
})

test_that("ANALYSIS: rate per valid hour with an exact Poisson interval", {
  r <- rate_per_hour(6, 2)
  expect_equal(r$rate, 3)
  expect_equal(c(r$lower, r$upper), poisson.test(6, 2)$conf.int[1:2])
})

test_that("ANALYSIS: dim light with twice the rate gives a rate ratio near 2", {
  set.seed(4)
  sessions <- data.frame(session_id = sprintf("S%02d", 1:40), valid_seconds = 3600,
                         lighting = rep(c("bright", "dim"), 20))
  n <- rpois(40, ifelse(sessions$lighting == "dim", 20, 10))
  ev <- data.frame(session_id = rep(sessions$session_id, n), behavior = "Using Phone")
  rr <- compare_sessions(ev, sessions, "Using Phone")$rate_ratios
  expect_equal(unname(rr["lightingdim", "ratio"]), 2, tolerance = 0.2)
})

test_that("BLACK-BOX: the event window covers 10 s either side", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 60000, by = 1000))
  w <- event_window(obs, events[2, ])                 # event from 10 s to 14 s
  expect_equal(range(w$t_ms), c(0, 24000))
})
```

> ☕ **In Java terms.** `split(events, list(session, behaviour))` then `lapply` is `Collectors.groupingBy(e -> key)` followed by a map over the groups. `glm(...)` fits a whole regression in one line, something Java has no standard library for. Formulas such as `n ~ lighting + offset(...)` are a small language for "count explained by lighting", read by the model function.

**Task description:**

```text
Build the brief's analyses in r/blinkstats/R/analysis.R for ANALYSIS and BLACK-BOX (TEST-ANALYSIS-1
to -3, TEST-BLACK-BOX-1) as in Phase 2 Step 2 of docs/guide/statistics-lead.md, one function per row
of docs/statistics.md section 8, plus event_window(). Episodes only from the events table; rates per
valid hour with exact Poisson intervals; session comparison by Poisson regression with an offset.
Tests on hand-made rows and simulated counts with a known answer.
```

✅ **Done when** every analysis returns the known counts, durations and rates.

🤝 Give the Research lead the list of functions and what each returns; they show them in Shiny.

- [ ] Step 2 merged

### Phase 2 · Step 3 — Accuracy, leave-one-person-out, and the cluster bootstrap

**Branch:** `task/stats-accuracy` · **Builds:** ACCURACY, EXPERIMENT · **About:** 3 days

> 💡 **New idea: leave-one-person-out (LOPO).** To know how well the model works on **new** people: train on everyone but one, test on that one, repeat for each person. Leaving out frames instead would let the model "recognise" people and look better than it is.

> 💡 **New idea: the confusion matrix.** Rows: what really happened; columns: what Blink said; the diagonal is right. From it: **accuracy** (share right), **precision** (when it said "phone", how often was it?), **recall** (of the real phone uses, how many did it catch?). Definitions: [statistics.md §5](../statistics.md#5-fair-accuracy-leave-one-person-out-accuracy-experiment).

> 💡 **New idea: the cluster bootstrap.** Pretend to redo the study many times: draw **people** at random with replacement, keep all their trials, recompute the accuracy; repeat 2,000 times; the middle 95% is the interval. People, not trials, because one person's trials are related.

```r
# r/blinkstats/R/accuracy.R
# Fair accuracy (statistics.md section 5): leave-one-person-out, per trial, intervals over people.

#' Window probabilities, each from a model that never saw that person
lopo_predict <- function(windows, states, feature_names, trainer = train_model) {
  people <- unique(windows$participant_code)
  keep <- intersect(c("participant_code", "session_id", "t_end_ms", "state"), names(windows))
  pieces <- lapply(people, function(p) {
    model <- trainer(windows[windows$participant_code != p, ], states, feature_names)
    test <- windows[windows$participant_code == p, ]
    cbind(test[keep], predict_probs(model, test))
  })
  do.call(rbind, pieces)
}

#' One answer per trial: the highest mean probability, ignoring the first half second.
#' Unknown when fewer than half the trial's windows had a visible face.
trial_predictions <- function(window_probs, trials, states, step_ms, skip_ms = 500) {
  pred <- vapply(seq_len(nrow(trials)), function(i) {
    tr <- trials[i, ]
    w <- window_probs[window_probs$session_id == tr$session_id &
                        window_probs$t_end_ms > tr$start_t_ms + skip_ms &
                        window_probs$t_end_ms <= tr$end_t_ms, states, drop = FALSE]
    expected <- (tr$end_t_ms - tr$start_t_ms - skip_ms) / step_ms
    if (nrow(w) < expected / 2) return("Unknown")
    states[which.max(colMeans(w))]
  }, character(1))
  data.frame(trials[c("trial_id", "session_id", "instructed")], predicted = pred)
}

#' Confusion matrix, accuracy, and precision / recall / F1 per state (Unknown counts as wrong)
accuracy_table <- function(pred, states) {
  cm <- table(true = factor(pred$instructed, levels = states),
              predicted = factor(pred$predicted, levels = c(states, "Unknown")))
  correct <- diag(cm[, states, drop = FALSE])
  precision <- correct / colSums(cm[, states, drop = FALSE])
  recall <- correct / rowSums(cm)
  list(confusion = cm, accuracy = sum(correct) / sum(cm),
       by_state = data.frame(state = states, precision = as.vector(precision),
                             recall = as.vector(recall),
                             f1 = as.vector(2 * precision * recall / (precision + recall))))
}

#' 95% interval for any metric, resampling PEOPLE (all their trials together)
cluster_boot_ci <- function(trials, metric, B = 2000, seed = 1) {
  set.seed(seed)
  people <- unique(trials$participant_code)
  stats <- replicate(B, {
    pick <- sample(people, replace = TRUE)
    resample <- do.call(rbind, lapply(pick, function(p) trials[trials$participant_code == p, ]))
    metric(resample)
  })
  stats::quantile(stats, c(0.025, 0.975), na.rm = TRUE)
}
```

```r
# r/blinkstats/tests/testthat/test-accuracy.R
test_that("ACCURACY: metrics from a hand-made confusion matrix", {
  pred <- data.frame(instructed = c("Normal", "Normal", "Drowsy", "Drowsy"),
                     predicted = c("Normal", "Drowsy", "Drowsy", "Unknown"))
  a <- accuracy_table(pred, c("Normal", "Drowsy"))
  expect_equal(a$accuracy, 0.5)
  expect_equal(a$by_state$precision, c(1, 0.5))       # Normal: 1 of 1; Drowsy: 1 of 2
  expect_equal(a$by_state$recall, c(0.5, 0.5))
})

test_that("ACCURACY: leave-one-person-out never trains on the person it tests", {
  set.seed(2)
  people <- c("P1", "P2", "P3")
  w <- data.frame(participant_code = rep(people, each = 60), session_id = rep(people, each = 60),
                  t_end_ms = rep(1:60, 3) * 500, a = rnorm(180),
                  state = sample(c("Normal", "Drowsy"), 180, replace = TRUE))
  seen <- list()
  spy <- function(train, ...) {                     # records who each model was trained on
    seen[[length(seen) + 1]] <<- unique(train$participant_code)
    train_model(train, ...)
  }
  out <- lopo_predict(w, c("Normal", "Drowsy"), "a", trainer = spy)
  expect_equal(nrow(out), 180)
  for (k in 1:3) expect_false(people[k] %in% seen[[k]])
})

test_that("ACCURACY: trial prediction uses the highest mean probability", {
  wp <- data.frame(session_id = "S1", t_end_ms = seq(500, 10000, by = 500),
                   Normal = 0.3, Drowsy = 0.7)
  trials <- data.frame(trial_id = "T1", session_id = "S1", instructed = "Drowsy",
                       start_t_ms = 0, end_t_ms = 10000)
  expect_equal(trial_predictions(wp, trials, c("Normal", "Drowsy"), 500)$predicted, "Drowsy")
  expect_equal(trial_predictions(wp[1:3, ], trials, c("Normal", "Drowsy"), 500)$predicted,
               "Unknown")
})

test_that("ACCURACY: the cluster bootstrap covers close to 95% (slow)", {
  skip_if_not(Sys.getenv("BLINK_SLOW_TESTS") == "1")
  set.seed(7)
  covered <- replicate(200, {
    acc_p <- stats::rbeta(10, 16, 4)                  # true mean accuracy 0.8
    trials <- data.frame(participant_code = rep(sprintf("P%02d", 1:10), each = 24),
                         correct = stats::rbinom(240, 1, rep(acc_p, each = 24)))
    ci <- cluster_boot_ci(trials, function(d) mean(d$correct), B = 500, seed = sample.int(1e6, 1))
    ci[1] <= 0.8 && 0.8 <= ci[2]
  })
  expect_gt(mean(covered), 0.85)     # with 10 people it is below 95%: report the measured value
})
```

Run the slow test now and then (it takes a few minutes): `BLINK_SLOW_TESTS=1 make check-r`.

> ⚠️ **An honest limit.** With only about 10 people, the percentile cluster bootstrap covers **less than 95%**: when this guide was tested, 200 simulated studies gave about 88%. Print `mean(covered)` and write the number you get into [statistics.md §11](../statistics.md#11-limits-we-will-state) ("our 95% intervals are probably a little too narrow"). Never quietly tune the test until it passes.

> ☕ **In Java terms.** `trainer = train_model` passes a function as an argument (like a `BiFunction` parameter), so the test can pass a spy instead. `seen[[...]] <<- ...` changes a variable **outside** the function (R normally copies; `<<-` reaches out, like a lambda writing into an `AtomicReference` it captured). `replicate(B, {...})` runs a block B times and collects the results, like `IntStream.range(0, B).mapToDouble(i -> ...)`.

**Task description:**

```text
Build lopo_predict(), trial_predictions() (highest mean probability over the trial window,
ignoring its first 0.5 s; Unknown under half the expected windows), accuracy_table() and
cluster_boot_ci() in r/blinkstats/R/accuracy.R for ACCURACY and EXPERIMENT (TEST-ACCURACY-1 to -3),
per docs/statistics.md section 5. Tests: metrics on a hand-made confusion matrix; LOPO never trains
on the tested person; bootstrap coverage about 95% in simulation (slow, BLINK_SLOW_TESTS=1).
```

- [ ] Step 3 merged

---

## Phase 3 — Set-up fit, trial orders, sample size

### Phase 3 · Step 1 — Each person's set-up, and the script the app runs

**Branch:** `task/stats-setup-fit` · **Builds:** CALIBRATION · **About:** 2–3 days

`fit_ear_mixture()` exists since Phase 1. Now wrap it for one person: eye-openness cut-off, normal head position from "look forward", and the **quality** rule of [statistics.md §3](../statistics.md#3-the-personal-set-up-calibration) (at least 100 valid frames, at least 10 closed, the two means clearly apart).

```r
# r/blinkstats/R/setup_fit.R
#' One person's set-up values from their set-up rows (setup_step = forward / blink / closed)
fit_setup <- function(setup_obs) {
  ear <- setup_obs$ear_avg[!is.na(setup_obs$ear_avg)]
  fwd <- setup_obs[setup_obs$setup_step == "forward" & !is.na(setup_obs$yaw_deg), ]
  out <- list(ear_threshold = NA_real_, ear_open_mu = NA_real_, ear_open_sd = NA_real_,
              yaw_mu = mean(fwd$yaw_deg), yaw_sd = stats::sd(fwd$yaw_deg),
              pitch_mu = mean(fwd$pitch_deg), pitch_sd = stats::sd(fwd$pitch_deg),
              quality = "insufficient")
  if (length(ear) < 100) return(out)
  e <- tryCatch(fit_ear_mixture(ear), error = function(err) NULL)
  if (is.null(e)) return(out)
  out[c("ear_threshold", "ear_open_mu", "ear_open_sd")] <- e[c("ear_threshold", "ear_open_mu",
                                                               "ear_open_sd")]
  enough_closed <- sum(ear < e$ear_threshold) >= 10
  apart <- (e$ear_open_mu - e$closed_mu) > 2 * max(e$ear_open_sd, e$closed_sd)
  if (enough_closed && apart) out$quality <- "accepted"
  out
}
```

The script the app runs ([design.md §6](../design.md#6-the-personal-set-up-call)). It prints **one JSON line** and ends with exit code 0 (accepted), 2 (insufficient) or 1 (error):

```r
# r/blinkstats/inst/scripts/calibrate.R
# Run by the app: Rscript r/blinkstats/inst/scripts/calibrate.R --db data/blink.sqlite --session S0007
main <- function() {
  args <- commandArgs(trailingOnly = TRUE)
  db <- args[which(args == "--db") + 1]
  session <- args[which(args == "--session") + 1]
  pkgload::load_all("r/blinkstats", quiet = TRUE)
  con <- DBI::dbConnect(RSQLite::SQLite(), db)
  on.exit(DBI::dbDisconnect(con))
  rows <- DBI::dbGetQuery(con, "SELECT * FROM observations WHERE session_id = ? AND setup_step IS NOT NULL",
                          params = list(session))
  who <- DBI::dbGetQuery(con, "SELECT participant_code FROM sessions WHERE session_id = ?",
                         params = list(session))$participant_code
  if (length(who) != 1) stop("unknown session ", session)
  fit <- fit_setup(rows)
  DBI::dbAppendTable(con, "calibrations", data.frame(
    participant_code = who, session_id = session,
    created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"), fit))
  id <- DBI::dbGetQuery(con, "SELECT last_insert_rowid() AS id")$id
  cat(jsonlite::toJSON(list(calibration_id = id, quality = fit$quality), auto_unbox = TRUE), "\n")
  if (fit$quality == "accepted") 0L else 2L
}
status <- tryCatch(main(), error = function(e) {
  message("calibrate.R: ", conditionMessage(e))      # goes to stderr; the app shows it
  1L
})
quit(save = "no", status = status)
```

```r
# r/blinkstats/tests/testthat/test-setup.R
fake_setup <- function(n_closed = 30, seed = 1) {
  set.seed(seed)
  step <- c(rep("forward", 100), rep("blink", 100), rep("closed", n_closed))
  closed <- step == "closed"
  data.frame(setup_step = step,
             ear_avg = ifelse(closed, rnorm(length(step), 0.10, 0.02), rnorm(length(step), 0.30, 0.02)),
             yaw_deg = rnorm(length(step), 2, 3), pitch_deg = rnorm(length(step), -4, 3))
}

test_that("CALIBRATION: a good set-up is accepted with values near the truth", {
  fit <- fit_setup(fake_setup())
  expect_equal(fit$quality, "accepted")
  expect_equal(fit$ear_open_mu, 0.30, tolerance = 0.1)
  expect_true(fit$ear_threshold > 0.10 && fit$ear_threshold < 0.30)
  expect_equal(fit$yaw_mu, 2, tolerance = 0.5)
})

test_that("CALIBRATION: too few closed frames is insufficient", {
  expect_equal(fit_setup(fake_setup(n_closed = 3))$quality, "insufficient")
})

test_that("CALIBRATION: calibrate.R exits 0, 2 and 1 as promised", {
  root <- normalizePath("../../../..")
  skip_if_not(file.exists(file.path(root, "r/blinkstats/inst/scripts/calibrate.R")))
  db <- tempfile(fileext = ".sqlite")
  con <- create_blink_db(db, file.path(root, "python_app/storage/schema.sql"))
  DBI::dbAppendTable(con, "sessions", data.frame(
    session_id = c("GOOD", "POOR"), participant_code = NA, session_type = "setup",
    started_utc = "2027-01-01T09:00:00Z"))
  DBI::dbAppendTable(con, "observations", cbind(session_id = "GOOD", t_ms = 1:230, fake_setup()))
  DBI::dbAppendTable(con, "observations", cbind(session_id = "POOR", t_ms = 1:203, fake_setup(3)))
  DBI::dbDisconnect(con)
  run <- function(session) {
    old <- setwd(root)
    on.exit(setwd(old))
    out <- suppressWarnings(system2("Rscript", c("r/blinkstats/inst/scripts/calibrate.R",
                                                 "--db", db, "--session", session),
                                    stdout = TRUE, stderr = FALSE))
    status <- attr(out, "status")
    if (is.null(status)) 0L else status
  }
  expect_equal(run("GOOD"), 0L)
  expect_equal(run("POOR"), 2L)
  expect_equal(run("MISSING"), 1L)
})
```

> 💡 **New idea: exit codes.** Every program ends with a number: 0 = success, anything else = a problem. The app reads it to know what happened.

> ☕ **In Java terms.** `commandArgs(trailingOnly = TRUE)` is `main(String[] args)`; `quit(status = 2)` is `System.exit(2)`; `tryCatch(main(), error = function(e) ...)` is `try { main(); } catch (Exception e) { ... }`; `message()` writes to `System.err`, `cat()` to `System.out`. `system2("Rscript", ...)` in the test is `ProcessBuilder`. `?` in SQL with `params = list(session)` is a `PreparedStatement` parameter.

**Task description:**

```text
Build fit_setup() (eye-openness mixture, head-pose mean and SD, quality rule of docs/statistics.md
section 3) and inst/scripts/calibrate.R (docs/design.md section 6) in r/blinkstats for CALIBRATION
(TEST-CALIBRATION-1 to -3) as in Phase 3 Step 1 of docs/guide/statistics-lead.md. Tests: recovers
known open/closed values within 10% with the cut-off between them; too few closed frames gives
insufficient; the script exits 0, 2 and 1 as promised on a temporary database.
```

- [ ] Step 1 merged

### Phase 3 · Step 2 — Trial order files

**Branch:** `task/stats-trial-orders` · **Builds:** EXPERIMENT · **About:** half a day

> 💡 **New idea: randomising the order.** If everyone did "drink" right after "eat", practice or tiredness could be mistaken for a behaviour effect. A random order per person spreads such effects out. Half the volunteers start in dim light, half in bright light (counterbalancing).

```r
# r/blinkstats/R/orders.R
#' One participant's 24 trials: each behaviour `reps` times per light, random within each block
make_order <- function(participant_number, settings, seed) {
  set.seed(seed)
  tr <- settings$trials
  block <- function(light) {
    data.frame(instructed = sample(rep(BLINK_STATES, each = tr$reps)), lighting = light)
  }
  lights <- if (participant_number %% 2 == 1) c("bright", "dim") else c("dim", "bright")
  d <- rbind(block(lights[1]), block(lights[2]))
  d$order_index <- seq_len(nrow(d))
  d$duration_ms <- tr$duration_ms
  d$rest_ms <- tr$rest_ms
  d[c("order_index", "instructed", "lighting", "duration_ms", "rest_ms")]
}
```

```r
# r/blinkstats/inst/scripts/make_orders.R
# Run from the project folder: Rscript r/blinkstats/inst/scripts/make_orders.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
dir.create("data/orders", recursive = TRUE, showWarnings = FALSE)
for (i in 1:14) {                                    # a few spare codes beyond 12
  code <- sprintf("P%02d", i)
  utils::write.csv(make_order(i, settings, seed = 1000 + i),
                   file.path("data/orders", paste0(code, ".csv")), row.names = FALSE)
}
cat("wrote data/orders/P01.csv ... P14.csv\n")
```

```r
# r/blinkstats/tests/testthat/test-orders.R
settings <- list(trials = list(reps = 2, duration_ms = 10000, rest_ms = 5000))

test_that("EXPERIMENT: each behaviour twice per light, random within blocks, reproducible", {
  a <- make_order(1, settings, seed = 1001)
  expect_equal(nrow(a), 24)
  expect_true(all(table(a$instructed, a$lighting) == 2))
  expect_equal(a$lighting[1:12], rep("bright", 12))   # odd numbers start in bright light
  expect_equal(make_order(2, settings, seed = 1002)$lighting[1], "dim")
  expect_identical(a, make_order(1, settings, seed = 1001))
})
```

> ☕ **In Java terms.** `sample(x)` shuffles, like `Collections.shuffle(list, new Random(seed))`. `%%` is Java's `%`. `rep(states, each = 2)` repeats each element twice.

- [ ] Step 2 merged (TEST-EXPERIMENT-1)

### Phase 3 · Step 3 — How precise will we be? (sample size)

**Branch:** `task/stats-ci-width` · **Builds:** SIMULATOR · **About:** 1 day

> 💡 **New idea: precision by simulation.** Instead of a formula, simulate our study many times on the computer and see how wide the interval comes out. It tells us honestly what 10 or 12 people can show.

```r
# r/blinkstats/R/precision.R
#' Average width of the 95% cluster-bootstrap interval of accuracy, for each study size.
#' mean_acc and acc_sd are GUESSES: update them after the pilot and say so in statistics.md.
ci_width_by_n <- function(n_grid = c(8, 10, 12, 14), reps = 200, trials = 24, mean_acc = 0.8,
                          acc_sd = 0.08, B = 1000, seed = 1) {
  set.seed(seed)
  k <- mean_acc * (1 - mean_acc) / acc_sd^2 - 1        # Beta shape from the mean and SD
  width <- function(n) {
    correct <- stats::rbinom(n, trials, stats::rbeta(n, mean_acc * k, (1 - mean_acc) * k))
    idx <- matrix(sample.int(n, n * B, replace = TRUE), nrow = B)    # B resamples of people
    acc <- rowSums(matrix(correct[idx], nrow = B)) / (n * trials)
    unname(diff(stats::quantile(acc, c(0.025, 0.975))))
  }
  data.frame(n_people = n_grid,
             mean_ci_width = vapply(n_grid, function(n) mean(replicate(reps, width(n))), numeric(1)))
}
```

```r
# r/blinkstats/tests/testthat/test-precision.R
test_that("SIMULATOR: more people give a narrower interval", {
  w <- ci_width_by_n(c(8, 14), reps = 50, B = 400)
  expect_gt(w$mean_ci_width[1], w$mean_ci_width[2])
})
```

Run `ci_width_by_n()` and write the table into [statistics.md §9](../statistics.md#9-simulator-and-sample-size-simulator) (it replaces `[TO FILL ...]`). When Phase 2 Step 3 works on simulated studies, you can replace the inner `width()` with the real pipeline.

- [ ] Step 3 merged; table in statistics.md

---

## Phase 4 — Freeze the analysis plan

### Phase 4 · Step 1 — Tag `prereg-v1.0` (with the Research lead)

Fill in the open parts of [statistics.md](../statistics.md), write and test the analysis code for §5–7 on simulated data, get a teammate's review, merge, and tag `prereg-v1.0` **before the first volunteer** ([Research guide, Phase 4](research-lead.md#phase-4--freeze-the-analysis-plan)). Nothing may be left to fill (this must print nothing):

```bash
grep -n "TO FILL" docs/statistics.md
```

> 💡 **New idea: pre-registration.** Writing down how we will analyse the data before seeing it, so nobody (even honestly) picks the analysis that looks best. Later ideas are labelled exploratory.

- [ ] Plan frozen

---

## Phase 6 — Model and results

### Phase 6 · Step 1 — The final model, `params_v1.json`

**Branch:** `task/stats-params-v1` · **Builds:** STAT-MODELS · **About:** 2 days

On the study data (flagged trials excluded): fit everyone's set-up values and the population values; compute and label the windows; pick the event settings (small grid, best event F1 from LOPO predictions, at most one false event per Normal hour; [statistics.md §4](../statistics.md#4-the-six-state-model-stat-models)); train the model on everyone; export `models/params_v1.json` with `"calibrated": true`.

First three helpers. `events_from_probs` is **the same rule** as the App lead's `EventTracker`; `label_windows` labels windows from the trials (rest periods between trials are Normal):

```r
# r/blinkstats/R/events.R
#' Events from one state's window probabilities, the same rule as Python's EventTracker
events_from_probs <- function(t_ms, prob, enter, exit, min_ms) {
  starts <- c(); ends <- c(); above <- NA; open <- NA
  for (i in seq_along(t_ms)) {
    p <- prob[i]; t <- t_ms[i]
    if (is.na(p)) next                                  # no face: change nothing
    if (is.na(open)) {
      if (p >= enter) {
        if (is.na(above)) above <- t
        if (t - above >= min_ms) open <- above          # backdated to the real start
      } else {
        above <- NA
      }
    } else if (p < exit) {
      starts <- c(starts, open); ends <- c(ends, t); open <- NA; above <- NA
    }
  }
  if (!is.na(open)) { starts <- c(starts, open); ends <- c(ends, max(t_ms)) }
  data.frame(start_t_ms = as.numeric(starts), end_t_ms = as.numeric(ends))
}

#' Label windows from the trials: the instructed behaviour inside a trial (after skip_ms),
#' Normal in the rest between two trials, otherwise dropped. Excluded trials are dropped.
label_windows <- function(windows, trials, skip_ms = 500) {
  windows$state <- NA_character_
  for (s in unique(trials$session_id)) {
    tr <- trials[trials$session_id == s, ]
    tr <- tr[order(tr$start_t_ms), ]
    here <- windows$session_id == s
    for (i in seq_len(nrow(tr))) {
      inside <- here & windows$t_end_ms > tr$start_t_ms[i] + skip_ms &
        windows$t_end_ms <= tr$end_t_ms[i]
      windows$state[inside] <- if (tr$excluded[i] == 1) NA else tr$instructed[i]
      if (i < nrow(tr)) {
        rest <- here & windows$t_end_ms > tr$end_t_ms[i] + skip_ms &
          windows$t_end_ms <= tr$start_t_ms[i + 1]
        windows$state[rest] <- "Normal"
      }
    }
  }
  windows[!is.na(windows$state), ]
}

#' Event-level F1 and false events per Normal hour for one choice of event settings
event_scores <- function(window_probs, trials, states, enter_prob, exit_prob, min_event_ms) {
  overlaps <- function(start, end, b) any(start < b$end_t_ms & end > b$start_t_ms)
  hits <- function(a, b) sum(vapply(seq_len(nrow(a)), function(i)
    overlaps(a$start_t_ms[i], a$end_t_ms[i], b), logical(1)))
  tp <- 0; n_pred <- 0; found <- 0; n_true <- 0; false_normal <- 0
  ok <- trials[trials$excluded == 0, ]
  for (s in unique(window_probs$session_id)) {
    w <- window_probs[window_probs$session_id == s, ]
    tr <- ok[ok$session_id == s, ]
    for (k in setdiff(states, "Normal")) {
      ev <- events_from_probs(w$t_end_ms, w[[k]], enter_prob, exit_prob, min_event_ms)
      truth <- tr[tr$instructed == k, ]
      n_pred <- n_pred + nrow(ev); n_true <- n_true + nrow(truth)
      tp <- tp + hits(ev, truth); found <- found + hits(truth, ev)
      false_normal <- false_normal + hits(ev, tr[tr$instructed == "Normal", ])
    }
  }
  normal_hours <- sum((ok$end_t_ms - ok$start_t_ms)[ok$instructed == "Normal"]) / 3.6e6
  precision <- tp / n_pred; recall <- found / n_true
  c(f1 = 2 * precision * recall / (precision + recall),
    false_per_normal_hour = false_normal / normal_hours)
}
```

```r
# r/blinkstats/tests/testthat/test-events.R
test_that("STAT-MODELS: R's event rule gives the same events as Python's EventTracker", {
  t <- seq(0, 3500, by = 500)
  ev <- events_from_probs(t, c(0.1, 0.9, 0.9, 0.9, 0.5, 0.65, 0.3, 0.1), 0.6, 0.4, 1000)
  expect_equal(ev$start_t_ms, 500)                    # same start as the Python test
  expect_equal(ev$end_t_ms, 3000)                     # closes when it drops below 0.4
  expect_equal(nrow(events_from_probs(t, c(0.1, 0.9, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1),
                                      0.6, 0.4, 1000)), 0)
})

test_that("EXPERIMENT: windows are labelled from trials and rests; excluded trials dropped", {
  windows <- data.frame(session_id = "S1", t_end_ms = c(800, 5000, 11000, 13000, 21000))
  trials <- data.frame(session_id = "S1", instructed = c("Drinking", "Eating"),
                       start_t_ms = c(0, 15000), end_t_ms = c(10000, 25000), excluded = c(0, 1))
  out <- label_windows(windows, trials)
  expect_equal(out$t_end_ms, c(800, 5000, 11000, 13000))
  expect_equal(out$state, c("Drinking", "Drinking", "Normal", "Normal"))
})
```

Then the script. It is a starting point: run it on the **pilot** data first and adapt it.

```r
# r/blinkstats/inst/scripts/make_params_v1.R
# After the study: Rscript r/blinkstats/inst/scripts/make_params_v1.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
d <- load_blink("data/blink.sqlite")
study <- d$sessions[d$sessions$session_type == "study", ]
obs <- d$observations[d$observations$session_id %in% study$session_id, ]
trials <- d$trials[d$trials$session_id %in% study$session_id, ]

setup_rows <- obs[!is.na(obs$setup_step), ]
pop <- population_values(setup_rows$ear_avg, setup_rows[setup_rows$setup_step == "forward", ])
fill <- list(hand_mouth_min = unname(stats::quantile(obs$hand_mouth_d, 0.95, na.rm = TRUE)),
             hand_ear_min = unname(stats::quantile(obs$hand_ear_d, 0.95, na.rm = TRUE)))
setup_for <- function(session) {                     # this session's accepted set-up, or population
  row <- d$calibrations[d$calibrations$session_id == session & d$calibrations$quality == "accepted", ]
  if (nrow(row) == 0) pop else as.list(row[nrow(row), names(pop)])
}

windows <- do.call(rbind, lapply(split(obs, obs$session_id), function(s)
  window_features(s[is.na(s$setup_step), ], setup_for(s$session_id[1]), fill, settings$timing)))
windows <- label_windows(windows, trials)
windows$participant_code <- study$participant_code[match(windows$session_id, study$session_id)]
lopo <- lopo_predict(windows, BLINK_STATES, FEATURE_NAMES)        # for choosing event settings
saveRDS(lopo, "data/lopo_windows.rds")                            # reused by make_results.R

grid <- expand.grid(enter_prob = c(0.5, 0.6, 0.7), exit_prob = c(0.3, 0.4),
                    min_event_ms = c(500, 1000, 1500))
grid <- grid[grid$exit_prob < grid$enter_prob, ]
scores <- t(mapply(function(e, x, m) event_scores(lopo, trials, BLINK_STATES, e, x, m),
                   grid$enter_prob, grid$exit_prob, grid$min_event_ms))
allowed <- scores[, "false_per_normal_hour"] <= 1
best <- grid[allowed, ][which.max(scores[allowed, "f1"]), ]
print(cbind(grid, scores))                                         # keep this table for the paper

model <- train_model(windows, BLINK_STATES, FEATURE_NAMES)        # the deployed model: everyone
params <- c(list(
  params_version = "v1", created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  trained_on = sprintf("study sessions, %d participants", length(unique(windows$participant_code))),
  calibrated = TRUE, states = BLINK_STATES, population = pop,
  features = list(names = FEATURE_NAMES, center = unname(model$center),
                  scale = unname(model$scale), fill = fill),
  model = model_numbers(model),
  events = as.list(best)),
  settings[c("alerts", "timing", "head_pose_z")])
export_params(params, "models/params_v1.json")
```

✅ The app loads it and shows "CALIBRATED (v1)". 🤝 Tell the App lead to change `PARAMS_FILE` in `main.py`.

- [ ] Step 1 merged

### Phase 6 · Step 2 — Accuracy and the confidence check

**Builds:** ACCURACY, CONFIDENCE · The LOPO confusion matrix and metrics with cluster-bootstrap intervals; the reliability chart and Brier score ([statistics.md §6](../statistics.md#6-checking-the-confidence-confidence)).

> 💡 **New idea: the reliability chart and Brier score.** Group predictions by their probability (all the "about 80%" ones together) and plot how often they were right; points on the diagonal mean "80% means 80%". The Brier score is the squared gap between the probabilities and what happened (1 for the true state, 0 for the others), added over the states and averaged over predictions: lower is better.

```r
# r/blinkstats/R/confidence.R
#' Reliability table: predictions grouped by probability, with how often they were right
reliability_table <- function(prob, correct, bins = 5) {
  bin <- cut(prob, breaks = seq(0, 1, length.out = bins + 1), include.lowest = TRUE)
  groups <- split(data.frame(prob, correct), bin, drop = TRUE)
  do.call(rbind, lapply(groups, function(g) {
    ci <- stats::binom.test(sum(g$correct), nrow(g))$conf.int
    data.frame(mean_prob = mean(g$prob), share_right = mean(g$correct),
               lower = ci[1], upper = ci[2], n = nrow(g))
  }))
}

#' Brier score: squared gaps added over the states, averaged over predictions (lower is better)
brier_score <- function(probs, truth, states) {
  outcome <- outer(truth, states, "==") * 1             # 1 in the true state's column, else 0
  mean(rowSums((as.matrix(probs[, states]) - outcome)^2))
}

#' The reliability chart (for the dashboard and the paper)
plot_reliability <- function(rel) {
  ggplot2::ggplot(rel, ggplot2::aes(mean_prob, share_right)) +
    ggplot2::geom_abline(linetype = "dashed") +
    ggplot2::geom_pointrange(ggplot2::aes(ymin = lower, ymax = upper)) +
    ggplot2::coord_equal(xlim = c(0, 1), ylim = c(0, 1)) +
    ggplot2::labs(x = "Blink's probability", y = "Share that was right")
}
```

```r
# r/blinkstats/tests/testthat/test-confidence.R
test_that("CONFIDENCE: Brier score of perfect and coin-flip predictions", {
  states <- c("Normal", "Drowsy")
  sure <- data.frame(Normal = c(1, 0), Drowsy = c(0, 1))
  coin <- data.frame(Normal = c(0.5, 0.5), Drowsy = c(0.5, 0.5))
  expect_equal(brier_score(sure, c("Normal", "Drowsy"), states), 0)
  expect_equal(brier_score(coin, c("Normal", "Drowsy"), states), 0.5)
})

test_that("CONFIDENCE: honest probabilities sit on the diagonal", {
  set.seed(5)
  p <- runif(5000)
  rel <- reliability_table(p, rbinom(5000, 1, p) == 1)
  expect_equal(rel$share_right, rel$mean_prob, tolerance = 0.05)
})
```

The **results script** runs everything once and saves it, so the dashboard and paper only read the answers (they compute nothing themselves). A starting point to complete with the hypotheses of Steps 3–4:

```r
# r/blinkstats/inst/scripts/make_results.R
# After params_v1: Rscript r/blinkstats/inst/scripts/make_results.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
d <- load_blink("data/blink.sqlite")
lopo <- readRDS("data/lopo_windows.rds")                 # saved by make_params_v1.R
trials <- d$trials[d$trials$excluded == 0, ]
pred <- trial_predictions(lopo, trials, BLINK_STATES, settings$timing$step_ms)
pred$participant_code <- d$sessions$participant_code[match(pred$session_id, d$sessions$session_id)]
acc <- accuracy_table(pred, BLINK_STATES)
acc_ci <- cluster_boot_ci(pred, function(x) mean(x$instructed == x$predicted))

probs <- as.matrix(lopo[BLINK_STATES])
top <- BLINK_STATES[max.col(probs, ties.method = "first")]       # each window's most probable state
rel <- reliability_table(apply(probs, 1, max), top == lopo$state)
saveRDS(list(accuracy = acc, accuracy_ci = acc_ci, reliability = rel,
             brier = brier_score(lopo, lopo$state, BLINK_STATES),
             n_trials = nrow(pred), n_people = length(unique(pred$participant_code))),
        "data/results.rds")
```

`data/` is git-ignored, so results never enter Git; the paper and dashboard rebuild from them.

- [ ] Step 2 merged (TEST-CONFIDENCE-1)

### Phase 6 · Step 3 — H1: personal versus population set-up

**Builds:** CALIBRATION, EXPERIMENT · Run LOPO twice (windows computed with each person's own set-up values, and with the population values for everyone); compare on the same trials.

> 💡 **New idea: the McNemar test.** Both versions are judged on **the same trials**. McNemar looks only at the trials where they disagree: if personal is right where population is wrong much more often than the reverse, personal is better.

```r
# r/blinkstats/R/hypotheses.R
#' H1: McNemar test on paired trial outcomes (personal vs population set-up)
h1_mcnemar <- function(personal, population) {
  both <- merge(personal, population, by = c("trial_id", "instructed"),
                suffixes = c("_personal", "_population"))
  tab <- table(personal = factor(both$predicted_personal == both$instructed, c(TRUE, FALSE)),
               population = factor(both$predicted_population == both$instructed, c(TRUE, FALSE)))
  list(table = tab, test = stats::mcnemar.test(tab))
}

#' H2: eye closure (share of frames below the person's cut-off) in the minutes before each rating
eye_closure_before <- function(obs, kss, threshold_by_session, minutes = 5) {
  kss$eye_closure <- vapply(seq_len(nrow(kss)), function(i) {
    end <- kss$t_min[i] * 60000
    e <- obs$ear_avg[obs$session_id == kss$session_id[i] &
                       obs$t_ms > end - minutes * 60000 & obs$t_ms <= end]
    mean(e < threshold_by_session[[kss$session_id[i]]], na.rm = TRUE)
  }, numeric(1))
  kss
}
```

```r
# r/blinkstats/tests/testthat/test-hypotheses.R
test_that("CALIBRATION: McNemar counts only the trials where the two versions disagree", {
  personal <- data.frame(trial_id = 1:20, instructed = "Drowsy",
                         predicted = c(rep("Drowsy", 18), rep("Normal", 2)))
  population <- data.frame(trial_id = 1:20, instructed = "Drowsy",
                           predicted = c(rep("Drowsy", 8), rep("Normal", 12)))
  h <- h1_mcnemar(personal, population)
  expect_equal(h$table["TRUE", "FALSE"], 10)           # personal right, population wrong
  expect_equal(h$table["FALSE", "TRUE"], 0)
  expect_lt(h$test$p.value, 0.05)
})

test_that("FATIGUE-STUDY: eye closure is measured in the 5 minutes before each rating", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 600000, by = 1000),
                    ear_avg = c(rep(0.3, 301), rep(0.1, 300)))   # eyes closed after 5 minutes
  kss <- data.frame(session_id = "S1", t_min = c(5, 10), score = c(3, 7))
  out <- eye_closure_before(obs, kss, c(S1 = 0.2))
  expect_equal(out$eye_closure, c(0, 1))
})
```

Run it on the study (personal and population trial predictions come from two `lopo_predict` runs on windows made with `setup_for()` and with `pop`):

```r
h1 <- h1_mcnemar(pred_personal, pred_population)
h1$table
h1$test
```

Plus the difference in false alarms per hour (`event_scores(...)["false_per_normal_hour"]` for each version), with a cluster-bootstrap interval.

- [ ] Step 3 merged

### Phase 6 · Step 4 — H2 (fatigue) and conditions

**Builds:** FATIGUE-STUDY, CONDITIONS

> 💡 **New idea: within-person correlation.** People with small eyes might always look "more closed" without being sleepier. Repeated-measures correlation asks the real question: when **this** person gets sleepier, does **their** eye closure rise?

```r
thresholds <- sapply(study$session_id, function(s) setup_for(s)$ear_threshold)
k <- eye_closure_before(obs, d$kss, thresholds)
k$participant_code <- factor(study$participant_code[match(k$session_id, study$session_id)])
h2 <- rmcorr::rmcorr(participant = participant_code, measure1 = eye_closure, measure2 = score,
                     dataset = k)
h2$r; h2$CI; h2$p

by_light <- split(pred, pred$lighting)                      # add lighting from the trials table
lapply(by_light, function(x) c(accuracy = mean(x$instructed == x$predicted),
                               cluster_boot_ci(x, function(y) mean(y$instructed == y$predicted))))
```

```r
# add to r/blinkstats/tests/testthat/test-hypotheses.R
test_that("FATIGUE-STUDY: rmcorr finds a within-person rise hidden by people's differences", {
  set.seed(6)
  k <- do.call(rbind, lapply(1:8, function(p) {
    score <- 2:5 + p                                 # sleepier people rate higher overall...
    data.frame(participant_code = factor(p, levels = 1:8), score = score,
               eye_closure = 0.5 - 0.05 * p + 0.03 * (score - p) + rnorm(4, 0, 0.005))
  }))
  fit <- rmcorr::rmcorr(participant = participant_code, measure1 = eye_closure, measure2 = score,
                        dataset = k)
  expect_gt(fit$r, 0.8)                              # ...but within each person closure rises
})
```

Also list where eating and drinking fail (which trials, which light), honestly.

- [ ] Step 4 merged (TEST-FATIGUE-STUDY-2, TEST-CONDITIONS-1)

---

## Phase 7 — Challenge statistics

### Phase 7 · Step 1 — `challenge_score()`

**Branch:** `task/stats-challenge` · **Builds:** CHALLENGE · **About:** 1 day

> 💡 **New idea: Bayesian updating.** Start with a belief about the accuracy (a Beta curve: flat, or centred on our study's result). After x right out of n tries, Beta(a, b) becomes Beta(a + x, b + n − x). The curve narrows with every try, so the audience watches the evidence build up.

```r
# r/blinkstats/R/challenge.R
#' Challenge Mode: accuracy with its exact interval and the Beta posterior
challenge_score <- function(correct, prior_a = 1, prior_b = 1) {
  x <- sum(correct); n <- length(correct)
  list(accuracy = x / n,
       exact_ci = stats::binom.test(x, n)$conf.int,                 # Clopper-Pearson
       posterior = c(a = prior_a + x, b = prior_b + n - x),
       credible = stats::qbeta(c(0.025, 0.975), prior_a + x, prior_b + n - x))
}
```

```r
# r/blinkstats/tests/testthat/test-challenge.R
test_that("CHALLENGE: 8 right of 10 gives the exact interval and Beta(9, 3)", {
  s <- challenge_score(c(rep(TRUE, 8), rep(FALSE, 2)))
  expect_equal(s$accuracy, 0.8)
  expect_equal(unname(s$posterior), c(9, 3))
  expect_equal(s$exact_ci[1:2], binom.test(8, 10)$conf.int[1:2])
  expect_equal(s$credible, qbeta(c(0.025, 0.975), 9, 3))
})
```

The curve for the dashboard: `curve(dbeta(x, s$posterior["a"], s$posterior["b"]), 0, 1)`.

- [ ] Step 1 merged (TEST-CHALLENGE-1)

Sources: [R Packages (2e)](https://r-pkgs.org/), [mclust](https://cran.r-project.org/package=mclust), [nnet](https://cran.r-project.org/package=nnet), [rmcorr](https://cran.r-project.org/package=rmcorr), [jsonlite](https://cran.r-project.org/package=jsonlite), [DBI](https://dbi.r-dbi.org/), [Bakdash & Marusich 2017](https://doi.org/10.3389/fpsyg.2017.00456), [Field & Welsh 2007](https://doi.org/10.1111/j.1467-9868.2007.00593.x).
