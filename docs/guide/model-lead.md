# Build Guide — Model Lead

You build **the statistical brain of Blink**: the model that decides Normal, Drowsy, Distracted, Using Phone, Eating or Drinking, and the proof that it works on people it never saw. In the R package `r/blinkstats` you build the ten features, each person's personal set-up, the six-state model and the params file the live app reads, the simulated database, fair accuracy (leave-one-person-out), the confidence check and the main hypothesis (H1).

**Your folders:** `r/blinkstats/` (code in `R/`, tests in `tests/testthat/`, scripts in `inst/scripts/`, settings in `inst/config/`) and `models/`. The Analysis lead works in the same package (the brief's analyses, fatigue, Challenge): agree who owns which file.

**Read first (about an hour):** [Start here](start-here.md) §1–6 (§4.4 if you know Java); [statistics.md](../statistics.md) §3–7 (keep it open: it is your specification); [design.md §4–5](../design.md#4-the-params-file-modelsparams_vnjson) (the params file and the ten features); `r/blinkstats/R/simulate.R` and its tests.

> ⚠️ **Your rules:** the unit is the trial, event or person, never the frame; intervals resample **people**; the model is always tested on people it never saw; every function is first tested on simulated data or hand-made rows with a known answer.

| Phase | Steps | Weeks | Done |
|---|---|---|---|
| 0 Set-up | 1–2 | 1 | [ ] |
| 1 The first params file | 1 | 2 | [ ] |
| 2 A simulated database and fair accuracy | 1–2 | 3–4 | [ ] |
| 3 Set-up fit, trial orders, sample size | 1–3 | 5–6 | [ ] |
| 4 Freeze the analysis plan | 1 | 7 | [ ] |
| 6 The final model and fair results | 1–3 | 8–11 | [ ] |

You also take your turn in the shared jobs ([team-plan.md §1](../team-plan.md#1-roles)): you keep the list of volunteer codes and run sessions on the rota.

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
  empty <- states[table(z$state) == 0]
  if (length(empty) > 0) stop("no training windows for: ", paste(empty, collapse = ", "),
                              call. = FALSE)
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
  normal_block_ms: 120000   # the 2-minute "just watch the road" block before each light (D-021)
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

test_that("STAT-MODELS: the exported model has one row per state and one weight per feature", {
  set.seed(2)
  states <- c("Normal", "Drowsy", "Distracted", "Using Phone", "Eating", "Drinking")
  n <- 180
  w <- data.frame(a = rnorm(n), b = rnorm(n), c = rnorm(n), state = rep(states, each = 30))
  nums <- model_numbers(train_model(w, states, c("a", "b", "c")))
  expect_length(nums$intercept, 6)
  expect_equal(dim(nums$coefficients), c(6, 3))
  expect_equal(nums$coefficients[1, ], c(0, 0, 0))
  expect_equal(nums$intercept[1], 0)
})

test_that("STAT-MODELS: train_model refuses a state with no training windows", {
  set.seed(4)
  states <- c("Normal", "Drowsy", "Distracted")
  w <- data.frame(a = rnorm(60), b = rnorm(60), state = rep(states[1:2], each = 30))
  expect_error(train_model(w, states, c("a", "b")), "no training windows for: Distracted")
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
following Phase 1 Step 1 of docs/guide/model-lead.md and docs/design.md sections 4-5. v0 is
trained on simulate_study() windows and written with calibrated = false. Tests: probabilities
from the exported numbers equal predict(type = "probs") within 1e-9; export_params refuses a list
with a missing key; features match the shared fixture.
```

✅ **Done when** `Rscript r/blinkstats/inst/scripts/make_params_v0.R` writes `models/params_v0.json` and the App lead's loader accepts it as "UNCALIBRATED: trained on simulated data (v0)". Commit the JSON file (it holds no personal data).

- [ ] Step 1 merged; App lead informed

---

## Phase 2 — A simulated database and fair accuracy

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
  ev$params_version <- rep("simulated", nrow(ev))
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

🤝 Tell the Analysis lead about `data/sim.sqlite`: their analyses and dashboard run on it.

- [ ] Step 1 merged

### Phase 2 · Step 2 — Accuracy, leave-one-person-out, and the cluster bootstrap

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
#' Unknown (and NA probabilities) when fewer than half the trial's windows had a visible face.
#' Also returns each state's mean probability over the trial (for the confidence check).
trial_predictions <- function(window_probs, trials, states, step_ms, skip_ms = 500) {
  rows <- lapply(seq_len(nrow(trials)), function(i) {
    tr <- trials[i, ]
    w <- window_probs[window_probs$session_id == tr$session_id &
                        window_probs$t_end_ms > tr$start_t_ms + skip_ms &
                        window_probs$t_end_ms <= tr$end_t_ms, states, drop = FALSE]
    expected <- (tr$end_t_ms - tr$start_t_ms - skip_ms) / step_ms
    if (nrow(w) < expected / 2) {
      m <- stats::setNames(rep(NA_real_, length(states)), states)
      return(data.frame(as.list(m), predicted = "Unknown", check.names = FALSE))
    }
    m <- colMeans(w)
    data.frame(as.list(m), predicted = states[which.max(m)], check.names = FALSE)
  })
  cbind(trials[c("trial_id", "session_id", "instructed")], do.call(rbind, rows))
}

#' Confusion matrix, accuracy (with Unknown counted as wrong and with Unknown excluded),
#' the Unknown count, and precision / recall / F1 per state.
accuracy_table <- function(pred, states) {
  cm <- table(true = factor(pred$instructed, levels = states),
              predicted = factor(pred$predicted, levels = c(states, "Unknown")))
  correct <- diag(cm[, states, drop = FALSE])
  precision <- correct / colSums(cm[, states, drop = FALSE])
  recall <- correct / rowSums(cm)
  list(confusion = cm, accuracy = sum(correct) / sum(cm),
       accuracy_known = sum(correct) / sum(cm[, states, drop = FALSE]),
       n_unknown = sum(cm[, "Unknown"]),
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
  expect_equal(a$accuracy_known, 2 / 3)   # without the Unknown trial: 2 right of 3
  expect_equal(a$n_unknown, 1)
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
  p <- trial_predictions(wp, trials, c("Normal", "Drowsy"), 500)
  expect_equal(p$predicted, "Drowsy")
  expect_equal(p$Drowsy, 0.7)                         # the trial's mean probability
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

> ⚠️ **An honest limit.** With only about 10 people, the percentile cluster bootstrap covers **less than 95%**: when this guide was tested, 200 simulated studies gave about 88%. Print `mean(covered)` and write the number you get into [statistics.md §12](../statistics.md#12-limits-we-will-state) ("our 95% intervals are probably a little too narrow"). Never quietly tune the test until it passes.

> ☕ **In Java terms.** `trainer = train_model` passes a function as an argument (like a `BiFunction` parameter), so the test can pass a spy instead. `seen[[...]] <<- ...` changes a variable **outside** the function (R normally copies; `<<-` reaches out, like a lambda writing into an `AtomicReference` it captured). `replicate(B, {...})` runs a block B times and collects the results, like `IntStream.range(0, B).mapToDouble(i -> ...)`.

**Task description:**

```text
Build lopo_predict(), trial_predictions() (highest mean probability over the trial window,
ignoring its first 0.5 s; Unknown under half the expected windows; each state's mean probability
returned too), accuracy_table() and
cluster_boot_ci() in r/blinkstats/R/accuracy.R for ACCURACY and EXPERIMENT (TEST-ACCURACY-1 to -3),
per docs/statistics.md section 5. Tests: metrics on a hand-made confusion matrix; LOPO never trains
on the tested person; bootstrap coverage about 95% in simulation (slow, BLINK_SLOW_TESTS=1).
```

- [ ] Step 2 merged

---

## Phase 3 — Set-up fit, trial orders, sample size

### Phase 3 · Step 1 — Each person's set-up, and the script the app runs

**Branch:** `task/stats-setup-fit` · **Builds:** CALIBRATION · **About:** 2–3 days

`fit_ear_mixture()` exists since Phase 1. Now wrap it for one person: eye-openness cut-off, normal head position from "look forward", and the **quality** rule of [statistics.md §3](../statistics.md#3-the-personal-set-up-calibration) (at least 100 valid frames, at least 10 closed, the two means clearly apart, and a usable head position from "look forward").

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
  head_ok <- all(is.finite(unlist(out[c("yaw_mu", "yaw_sd", "pitch_mu", "pitch_sd")]))) &&
    out$yaw_sd > 0 && out$pitch_sd > 0
  if (enough_closed && apart && head_ok) out$quality <- "accepted"
  out
}

#' This session's accepted set-up values, or the population values when it has none.
#' Used by make_params_v1.R, make_results.R and H2, so all three use the same values.
setup_values <- function(calibrations, session_id, pop) {
  row <- calibrations[calibrations$session_id == session_id &
                        calibrations$quality == "accepted", ]
  if (nrow(row) == 0) pop else as.list(row[nrow(row), names(pop)])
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

test_that("CALIBRATION: a set-up without usable look-forward frames is insufficient", {
  s <- fake_setup()
  s$yaw_deg[s$setup_step == "forward"] <- NA
  fit <- fit_setup(s)
  expect_equal(fit$quality, "insufficient")
})

test_that("CALIBRATION: a session uses its accepted set-up, otherwise the population values", {
  pop <- list(ear_threshold = 0.2, ear_open_mu = 0.3)
  cal <- data.frame(session_id = c("S1", "S2"), quality = c("accepted", "insufficient"),
                    ear_threshold = c(0.15, 0.1), ear_open_mu = c(0.28, 0.25))
  expect_equal(setup_values(cal, "S1", pop), list(ear_threshold = 0.15, ear_open_mu = 0.28))
  expect_equal(setup_values(cal, "S2", pop), pop)      # insufficient: population values
  expect_equal(setup_values(cal, "S3", pop), pop)      # no set-up at all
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
section 3, including usable head position from "look forward"), setup_values() (a session's
accepted set-up, else population) and inst/scripts/calibrate.R (docs/design.md section 6) in
r/blinkstats for CALIBRATION
(TEST-CALIBRATION-1 to -3) as in Phase 3 Step 1 of docs/guide/model-lead.md. Tests: recovers
known open/closed values within 10% with the cut-off between them. Too few closed frames or
unusable look-forward frames give insufficient quality. The script exits 0, 2 and 1 as promised
on a temporary database.
```

- [ ] Step 1 merged

### Phase 3 · Step 2 — Trial order files

**Branch:** `task/stats-trial-orders` · **Builds:** EXPERIMENT · **About:** half a day

> 💡 **New idea: randomising the order.** If everyone did "drink" right after "eat", practice or tiredness could be mistaken for a behaviour effect. A random order per person spreads such effects out. Half the volunteers start in dim light, half in bright light (counterbalancing, [D-021](../decisions.md)).

> 💡 **New idea: the Normal block.** H1 counts false alarms per hour of Normal time, so we need enough Normal time. Each lighting block starts with a 2-minute "just watch the road" block. It is saved as a `trials` row with `instructed = "Normal"` and `note = "normal block"`: it counts as Normal time for false alarms and gives Normal training windows, but it is **not** one of the 24 acted trials scored for accuracy.

```r
# r/blinkstats/R/orders.R
#' One participant's order: in each light, a 2-minute Normal block, then each behaviour
#' `reps` times in random order. Odd numbers start in bright light, even numbers in dim light.
make_order <- function(participant_number, settings, seed) {
  set.seed(seed)
  tr <- settings$trials
  block <- function(light) {
    acted <- data.frame(instructed = sample(rep(BLINK_STATES, each = tr$reps)), lighting = light,
                        duration_ms = tr$duration_ms, note = NA_character_)
    normal <- data.frame(instructed = "Normal", lighting = light,
                         duration_ms = tr$normal_block_ms, note = "normal block")
    rbind(normal, acted)
  }
  lights <- if (participant_number %% 2 == 1) c("bright", "dim") else c("dim", "bright")
  d <- rbind(block(lights[1]), block(lights[2]))
  d$order_index <- seq_len(nrow(d))
  d$rest_ms <- tr$rest_ms
  d[c("order_index", "instructed", "lighting", "duration_ms", "rest_ms", "note")]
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
                   file.path("data/orders", paste0(code, ".csv")), row.names = FALSE,
                   na = "")                          # an empty note, not the text "NA"
}
cat("wrote data/orders/P01.csv ... P14.csv\n")
```

```r
# r/blinkstats/tests/testthat/test-orders.R
settings <- list(trials = list(reps = 2, duration_ms = 10000, rest_ms = 5000,
                               normal_block_ms = 120000))

test_that("EXPERIMENT: a Normal block opens each light; behaviours twice per light; reproducible", {
  a <- make_order(1, settings, seed = 1001)
  expect_equal(nrow(a), 26)                           # 24 acted trials + 2 Normal blocks
  acted <- a[is.na(a$note), ]
  expect_true(all(table(acted$instructed, acted$lighting) == 2))
  expect_equal(a$note[c(1, 14)], c("normal block", "normal block"))
  expect_equal(a$duration_ms[c(1, 14)], c(120000, 120000))
  expect_equal(a$lighting[1:13], rep("bright", 13))   # odd numbers start in bright light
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

Run `ci_width_by_n()` and write the table into [statistics.md §9](../statistics.md#9-simulator-and-sample-size-simulator) (it replaces `[TO FILL ...]`). When Phase 2 Step 2 works on simulated studies, you can replace the inner `width()` with the real pipeline.

- [ ] Step 3 merged; table in statistics.md

### Phase 3 · Step 4 — Outside data: DMD for training, UTA-RLDD as the outside test

**Branch:** `task/model-outside-data` · **Builds:** STAT-MODELS, EXPERIMENT · **About:** 1–2 weeks, mostly waiting and processing · Decision: [D-019](../decisions.md)

The main model trains on our volunteers **plus DMD**, and UTA-RLDD is the planned outside test ([statistics.md §4 and §11](../statistics.md#11-the-outside-test-uta-rldd)). **The `prereg-v1.0` tag waits for this step.** You do all of it (D-019).

> 💡 **New idea: outside data.** Recordings made by another research group, of other people, in other places. Adding DMD gives more examples of the rare states (phone, drinking). UTA-RLDD is never trained on: it is a test on people filmed by someone else, with real tiredness. ☕ Like a public test fixture another team recorded: you may use it, not republish it.

1. **This week: request access.** Fill in DMD's download form ([dmd.vicomtech.org](https://dmd.vicomtech.org/)) and read UTA-RLDD's download page ([UTA-RLDD](https://sites.google.com/view/utarldd/home)). Read each licence before downloading (DMD: CC BY-NC-ND 4.0; UTA-RLDD: licence not stated, cite the paper). Write the request date in the pull request. **If Vicomtech refuses:** UTA-RLDD's people are split 40 train / 20 outside test instead (step 5).
2. **Keep everything outside the repository.** Download to a folder outside the project (for example `~/blink-outside/`). The rows measured from the videos stay there too: never in `data/`, never committed.
3. **Measure with the same Python code** (D-002: Python measures). A batch script `python_app/outside_measure.py` reads a video file, runs the Vision lead's `Vision` on **every** frame, as the live app does, and keeps a row every `1000 / timing.observation_hz` ms (10 per second), as the live app saves rows. Run it once per video: `python -m python_app.outside_measure --video <file> --participant DMD-01 --label <the dataset's class name> --out ~/blink-outside/dmd_rows.csv`. Each CSV row has the `FrameFeatures` fields plus `participant_code` (`DMD-01`, `UTA-01`…) and `video_id`. DMD: only the RGB face-camera clips of the classes below. It needs a test on a short generated video (never a real one in the repository).
4. **Map the labels in R** (`r/blinkstats/R/outside.R`, `read_outside(path, source)`): DMD safe driving → Normal, texting or phone call → Using Phone, drinking → Drinking, its drowsiness labels (eyes closed, yawning) → Drowsy; every other class is dropped. UTA-RLDD alert → Normal, drowsy → Drowsy; low vigilance is dropped. **Check this against the real label lists after downloading**; if a class does not exist or means something else, stop and tell the team. Test the mapping on hand-made rows.
   The CSV has one `label` column with the source's own class name; `read_outside()` maps it (see specs/016-model-outside-data/spec.md for the table).
5. **The fallback split, only if DMD is refused:** `r/blinkstats/inst/scripts/split_outside.R` splits UTA-RLDD's people at random, with a fixed seed, into 40 for training and 20 for the outside test, and writes the list to `models/outside_split.csv` (codes only, no video). Run it once, before the tag, and never again.
6. **Outside people have no set-up**, so their windows always use the population values (refit in each fold, Phase 6).

✅ Done when: the outside rows load with `read_outside()`, the label counts per state are printed for the pull request, and the Phase 6 scripts run on simulated data with a small fake outside set.

- [ ] Step 4 merged (TEST-ACCURACY-5); DMD request sent on: ______

---

## Phase 4 — Freeze the analysis plan

### Phase 4 · Step 1 — Tag `prereg-v1.0` (with the Analysis lead)

Fill in the open parts of [statistics.md](../statistics.md), write and test the analysis code for §5–7 and §11 on simulated data, finish Phase 3 Step 4 (the outside data: the tag waits for DMD, [D-019](../decisions.md)), merge, and tag `prereg-v1.0` **before the first volunteer** ([Analysis guide, Phase 4](analysis-lead.md#phase-4--freeze-the-analysis-plan)). Nothing may be left to fill (this must print nothing):

```bash
grep -n "TO FILL" docs/statistics.md
```

> 💡 **New idea: pre-registration.** Writing down how we will analyse the data before seeing it, so nobody (even honestly) picks the analysis that looks best. Later ideas are labelled exploratory.

- [ ] Plan frozen

---

## Phase 6 — The final model and fair results

### Phase 6 · Step 1 — The final model, `params_v1.json`

**Branch:** `task/stats-params-v1` · **Builds:** STAT-MODELS · **About:** 2 days

On the study data (flagged trials excluded) plus the outside training rows (Phase 3 Step 4): run leave-one-person-out where **everything learned from people is refit in each fold without the tested person** (the population values, the fill values, the model), and choose the event settings by **nested** leave-one-person-out (small grid, best event F1, at most one false event per Normal hour; [statistics.md §4–5](../statistics.md#4-the-six-state-model-stat-models), [D-020](../decisions.md)). Then train the deployed model on everyone and export `models/params_v1.json` with `"calibrated": true`.

> 💡 **New idea: refitting inside each fold.** Leave-one-person-out is only fair if *nothing* the model uses was learned from the tested person. The population values are an average over people's set-ups, so they must be recomputed without that person in every fold; the same for the fill values and the event settings. ☕ Like a test fixture that must be rebuilt for every test: reusing one built from all the data lets the answer leak in.

> 💡 **New idea: nested leave-one-person-out.** To choose the event settings fairly, each tested person gets settings chosen **only from the others**: inside the outer fold, run a smaller leave-one-person-out on the remaining people and pick the best settings there. That is about 12 × 11 small model fits, a short loop.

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

#' Event-level F1, recall and false events per Normal hour for one choice of event settings.
#' Normal time = the Normal blocks and Normal trials (statistics.md section 5); rests are left out.
event_scores <- function(window_probs, trials, states, enter_prob, exit_prob, min_event_ms) {
  overlaps <- function(start, end, b) any(start < b$end_t_ms & end > b$start_t_ms)
  hits <- function(a, b) sum(vapply(seq_len(nrow(a)), function(i)
    overlaps(a$start_t_ms[i], a$end_t_ms[i], b), logical(1)))
  tp <- 0; n_pred <- 0; found <- 0; n_true <- 0; false_normal <- 0
  ok <- trials[trials$excluded == 0 & trials$session_id %in% window_probs$session_id, ]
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
  c(f1 = if (tp == 0) 0 else 2 * precision * recall / (precision + recall), recall = recall,
    false_per_normal_hour = false_normal / normal_hours)
}
```

Then the fold helpers. `build(train, test)` is a function **you** pass in: it gets two lists of participant codes and returns the windows, with every value fitted on `train` only. Passing it as an argument lets the test check that the tested person never reaches it.

```r
# r/blinkstats/R/folds.R
# Fair testing with refitting (statistics.md sections 4 and 5).

#' Leave-one-person-out where EVERYTHING learned from people is refit without the tested
#' person. build(train, test) gets two vectors of participant codes and returns
#' list(train = windows, test = windows): it fits the population and fill values on `train`
#' only, and adds the outside rows (DMD) to the training windows.
lopo_refit <- function(people, build, states, feature_names, trainer = train_model) {
  do.call(rbind, lapply(people, function(p) {
    fold <- build(setdiff(people, p), p)
    if (any(is_outside(fold$test$participant_code))) {
      stop("outside people may only be training data", call. = FALSE)
    }
    model <- trainer(fold$train, states, feature_names)
    cbind(fold$test[c("participant_code", "session_id", "t_end_ms", "state")],
          predict_probs(model, fold$test))
  }))
}

#' The event settings with the best event F1, with at most `max_false` false events per Normal hour
choose_events <- function(window_probs, trials, states, grid, max_false = 1) {
  scores <- t(mapply(function(e, x, m) event_scores(window_probs, trials, states, e, x, m),
                     grid$enter_prob, grid$exit_prob, grid$min_event_ms))
  allowed <- which(scores[, "false_per_normal_hour"] <= max_false)
  if (length(allowed) == 0) allowed <- which.min(scores[, "false_per_normal_hour"])
  as.list(grid[allowed[which.max(scores[allowed, "f1"])], ])
}

#' Nested LOPO: for each tested person, an inner LOPO over the others chooses the event
#' settings, so the tested person never helps choose them.
nested_events <- function(people, build, trials, states, feature_names, grid,
                          trainer = train_model) {
  stats::setNames(lapply(people, function(p) {
    inner <- lopo_refit(setdiff(people, p), build, states, feature_names, trainer)
    choose_events(inner, trials, states, grid)
  }), people)
}
```

```r
# r/blinkstats/tests/testthat/test-folds.R
test_that("ACCURACY: refit LOPO never lets the tested person into any fitted value", {
  people <- c("P1", "P2", "P3", "P4")
  states <- c("Normal", "Drowsy")
  seen <- list()
  build <- function(train, test) {                    # a spy: records who each fit saw
    seen[[length(seen) + 1]] <<- list(train = train, test = test)
    mk <- function(ps) data.frame(participant_code = rep(ps, each = 5),
                                  session_id = rep(ps, each = 5),
                                  t_end_ms = rep(1:5, length(ps)) * 500,
                                  state = rep(c("Normal", "Normal", "Drowsy", "Drowsy", "Drowsy"),
                                              length(ps)),
                                  a = rep(1:5, length(ps)))
    list(train = mk(train), test = mk(test))
  }
  out <- lopo_refit(people, build, states, "a")
  expect_equal(nrow(out), 20)
  for (s in seen) expect_false(s$test %in% s$train)

  seen <- list()                                      # nested: the outer person is in no inner fold
  trials <- data.frame(session_id = rep(people, each = 2), instructed = states,
                       start_t_ms = c(0, 1000), end_t_ms = c(1000, 3000), excluded = 0)
  grid <- data.frame(enter_prob = 0.6, exit_prob = 0.4, min_event_ms = 1000)
  ev <- nested_events(people, build, trials, states, "a", grid)
  expect_equal(names(ev), people)
  expect_length(seen, 4 * 3)
  for (k in 1:4) for (s in seen[(k - 1) * 3 + 1:3]) {
    expect_false(people[k] %in% c(s$train, s$test))
  }
})
```

> ☕ **In Java terms.** `build` is a strategy object (a `BiFunction<List<String>, List<String>, Fold>`) the script injects. The test injects a spy, like a Mockito `ArgumentCaptor`, and runs the model and event scoring on hand-made windows and trials.

```r
# r/blinkstats/tests/testthat/test-events.R
test_that("STAT-MODELS: R's event rule gives the same events as Python's EventTracker", {
  replay <- function(prob) events_from_probs((seq_along(prob) - 1) * 500, prob, 0.6, 0.4, 1000)

  expect_equal(replay(c(0.1, 0.9, 0.9, 0.9)),
               data.frame(start_t_ms = 500, end_t_ms = 1500))
  expect_equal(nrow(replay(c(0.1, 0.9, 0.1, 0.1))), 0)
  expect_equal(replay(c(0.9, 0.9, 0.9, 0.5, 0.65, 0.45, 0.55, 0.3)),
               data.frame(start_t_ms = 0, end_t_ms = 3500))
  expect_equal(replay(c(0.9, 0.9, 0.9, NA, NA)),
               data.frame(start_t_ms = 0, end_t_ms = 2000))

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

test_that("EXPERIMENT: event F1 is 0, not NaN, when no predicted event is correct", {
  window_probs <- data.frame(session_id = "S1", t_end_ms = seq(0, 3000, by = 500),
                             Normal = 0.9, Drowsy = 0.1)
  trials <- data.frame(session_id = "S1", instructed = c("Drowsy", "Normal"),
                       start_t_ms = c(0, 1500), end_t_ms = c(1500, 3000), excluded = 0)
  scores <- event_scores(window_probs, trials, c("Normal", "Drowsy"), 0.6, 0.4, 1000)
  expect_equal(scores[["f1"]], 0)
  expect_equal(scores[["false_per_normal_hour"]], 0)
})

test_that("ACCURACY: event scores use only the scored sessions' Normal time", {
  window_probs <- data.frame(session_id = "S1", t_end_ms = seq(0, 1500, by = 500),
                             Normal = c(0.1, 0.1, 0.1, 0.9), Drowsy = c(0.9, 0.9, 0.9, 0.1))
  trials <- data.frame(session_id = c("S1", "S2"), instructed = "Normal",
                       start_t_ms = 0, end_t_ms = 30 * 60 * 1000, excluded = 0)
  scores <- event_scores(window_probs, trials, c("Normal", "Drowsy"), 0.6, 0.4, 1000)
  expect_equal(scores[["false_per_normal_hour"]], 2)
})
```

Before the study, try both scripts on a simulated study: `BLINK_SLOW_TESTS=1 Rscript r/blinkstats/tests/run_tests.R` (test-scripts.R).

```r
# r/blinkstats/inst/scripts/make_params_v1.R
# After the study: Rscript r/blinkstats/inst/scripts/make_params_v1.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
args <- script_args(list(db = "data/blink.sqlite", outside = "~/blink-outside/dmd_rows.csv",
                         `outside-source` = "DMD", `out-dir` = "data",
                         `params-out` = "models/params_v1.json"))
settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
d <- load_blink(args$db)
study <- d$sessions[d$sessions$session_type == "study", ]
obs <- d$observations[d$observations$session_id %in% study$session_id, ]
trials <- d$trials[d$trials$session_id %in% study$session_id, ]
code_of <- function(session) study$participant_code[match(session, study$session_id)]
obs$participant_code <- code_of(obs$session_id)
trials$participant_code <- code_of(trials$session_id)
outside_source <- args$`outside-source`
outside <- read_outside(args$outside, outside_source)
cat(outside_source, "outside label counts (before filtering):\n")
print(attr(outside, "label_counts"))
if (outside_source == "UTA") {
  split_path <- "models/outside_split.csv"
  if (!file.exists(split_path)) stop("UTA training requires ", split_path, call. = FALSE)
  partition <- utils::read.csv(split_path, colClasses = "character")
  if (anyDuplicated(partition$participant_code)) stop("duplicate people in ", split_path, call. = FALSE)
  outside <- outside[outside$participant_code %in% partition$participant_code[partition$role == "train"], ]
}

# Population and fill values, fitted on fit_people only.
fitted_values <- function(fit_people) {
  fit <- obs[obs$participant_code %in% fit_people, ]
  setup_rows <- fit[!is.na(fit$setup_step), ]
  list(pop = population_values(setup_rows$ear_avg, setup_rows[setup_rows$setup_step == "forward", ]),
       fill = list(hand_mouth_min = unname(stats::quantile(fit$hand_mouth_d, 0.95, na.rm = TRUE)),
                   hand_ear_min = unname(stats::quantile(fit$hand_ear_d, 0.95, na.rm = TRUE))))
}

# Labelled study windows. The population arm and the outside rows use the pooled set-up.
make_windows <- function(people, values, personal) {
  mine <- obs[obs$participant_code %in% people & is.na(obs$setup_step), ]
  w <- do.call(rbind, lapply(split(mine, mine$session_id), function(s) {
    me <- if (personal) setup_values(d$calibrations, s$session_id[1], values$pop) else values$pop
    window_features(s, me, values$fill, settings$timing)
  }))
  w <- label_windows(w, trials)
  w$participant_code <- code_of(w$session_id)
  w
}

build_for <- function(personal) function(train, test) {
  v <- fitted_values(train)
  list(train = rbind(make_windows(train, v, personal),
                     outside_windows(outside, v$pop, v$fill, settings$timing)),
       test = make_windows(test, v, personal))
}

people <- unique(study$participant_code)
grid <- expand.grid(enter_prob = c(0.5, 0.6, 0.7), exit_prob = c(0.3, 0.4),
                    min_event_ms = c(500, 1000, 1500))
grid <- grid[grid$exit_prob < grid$enter_prob, ]
dir.create(args$`out-dir`, recursive = TRUE, showWarnings = FALSE)

# Fair results, for both H1 versions, with a separate nested event choice in each outer fold.
for (version in c("personal", "population")) {
  build <- build_for(personal = version == "personal")
  lopo <- lopo_refit(people, build, BLINK_STATES, FEATURE_NAMES)
  fold_events <- nested_events(people, build, trials, BLINK_STATES, FEATURE_NAMES, grid)
  saveRDS(list(lopo = lopo, fold_events = fold_events),
          file.path(args$`out-dir`, sprintf("lopo_%s.rds", version)))
}

# The deployed model uses everyone plus the outside training rows.
v <- fitted_values(people)
outside_train <- outside_windows(outside, v$pop, v$fill, settings$timing)
if (is.null(outside_train)) stop("no usable outside training windows", call. = FALSE)
windows <- rbind(make_windows(people, v, personal = TRUE), outside_train)
lopo <- readRDS(file.path(args$`out-dir`, "lopo_personal.rds"))$lopo
best <- choose_events(lopo, trials, BLINK_STATES, grid)
model <- train_model(windows, BLINK_STATES, FEATURE_NAMES)
n_study <- length(unique(windows$participant_code[windows$participant_code %in% people]))
n_outside <- length(unique(outside_train$participant_code))
params <- c(list(
  params_version = "v1", created_utc = format(Sys.time(), "%Y-%m-%dT%H:%M:%SZ", tz = "UTC"),
  trained_on = sprintf("study sessions, %d participants, plus %s", n_study, outside_source),
  calibrated = TRUE, states = BLINK_STATES, population = v$pop,
  features = list(names = FEATURE_NAMES, center = unname(model$center),
                  scale = unname(model$scale), fill = v$fill),
  model = model_numbers(model), events = best),
  settings[c("alerts", "timing", "head_pose_z")])
dir.create(dirname(args$`params-out`), recursive = TRUE, showWarnings = FALSE)
export_params(params, args$`params-out`)
cat(sprintf("Used %d study and %d %s training people.\n", n_study, n_outside, outside_source))
```

✅ The app loads it and shows "CALIBRATED (v1)". 🤝 Tell the App lead to change `PARAMS_FILE` in `main.py`.

- [ ] Step 1 merged (TEST-ACCURACY-4)

### Phase 6 · Step 2 — Accuracy and the confidence check

**Builds:** ACCURACY, CONFIDENCE · The LOPO confusion matrix and metrics with cluster-bootstrap intervals; the reliability chart and Brier score ([statistics.md §6](../statistics.md#6-checking-the-confidence-confidence)).

> 💡 **New idea: the reliability chart and Brier score.** Group predictions by their probability (all the "about 80%" ones together) and plot how often they were right; points on the diagonal mean "80% means 80%". The Brier score is the squared gap between the probabilities and what happened (1 for the true state, 0 for the others), added over the states and averaged over predictions: lower is better.

> ⚠️ **The unit is the trial.** One prediction per acted trial (the mean probability over its windows, from `trial_predictions()`), never one per half-second window: neighbouring windows overlap and are nearly copies of each other, so counting them as separate predictions would make the chart look far more certain than it is. The interval of each group resamples **people**, like every other interval in Blink.

```r
# r/blinkstats/R/confidence.R
#' Reliability table: trial predictions grouped by probability, with how often they were right.
#' Each group's 95% interval resamples people (cluster bootstrap), never trials or windows.
reliability_table <- function(prob, correct, person, bins = 5, B = 2000) {
  bin <- cut(prob, breaks = seq(0, 1, length.out = bins + 1), include.lowest = TRUE)
  groups <- split(data.frame(prob, correct, participant_code = person), bin, drop = TRUE)
  do.call(rbind, lapply(groups, function(g) {
    ci <- cluster_boot_ci(g, function(x) mean(x$correct), B = B)
    data.frame(mean_prob = mean(g$prob), share_right = mean(g$correct),
               lower = ci[[1]], upper = ci[[2]], n = nrow(g),
               people = length(unique(g$participant_code)))
  }))
}

#' Brier score: squared gaps summed over the states, averaged over predictions (lower is better)
brier_score <- function(probs, truth, states) {
  outcome <- outer(truth, states, "==") * 1             # 1 in the true state's column, else 0
  mean(rowSums((as.matrix(probs[, states]) - outcome)^2))
}

#' Brier score of a no-skill model that always predicts each state's overall share
brier_no_skill <- function(truth, states) {
  share <- as.vector(table(factor(truth, levels = states))) / length(truth)
  probs <- as.data.frame(matrix(share, nrow = length(truth), ncol = length(states),
                                byrow = TRUE, dimnames = list(NULL, states)))
  brier_score(probs, truth, states)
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

test_that("CONFIDENCE: the no-skill Brier score uses each state's overall share", {
  states <- c("Normal", "Drowsy")
  expect_equal(brier_no_skill(c("Normal", "Drowsy"), states), 0.5)
  # shares 0.75 / 0.25: Normal rows (0.25^2 + 0.25^2), Drowsy row (0.75^2 + 0.75^2)
  expect_equal(brier_no_skill(c("Normal", "Normal", "Normal", "Drowsy"), states),
               (3 * (0.25^2 + 0.25^2) + (0.75^2 + 0.75^2)) / 4)
})

test_that("CONFIDENCE: honest probabilities sit on the diagonal", {
  set.seed(5)
  p <- runif(2400)                                     # e.g. 10 people x 24 trials, x 10
  person <- rep(sprintf("P%02d", 1:10), each = 240)
  rel <- reliability_table(p, rbinom(2400, 1, p) == 1, person, B = 200)
  expect_equal(rel$share_right, rel$mean_prob, tolerance = 0.05)
  expect_true(all(rel$lower <= rel$share_right & rel$share_right <= rel$upper))
  expect_equal(sum(rel$n), 2400)
})
```

The **results script** runs everything once and saves it, so the dashboard and paper only read the answers (they compute nothing themselves). It includes H1 (Step 3) and the UTA-RLDD outside test. The Analysis lead adds H2 and the conditions analysis.

```r
# r/blinkstats/inst/scripts/make_results.R
# After params_v1: Rscript r/blinkstats/inst/scripts/make_results.R
pkgload::load_all("r/blinkstats", quiet = TRUE)
args <- script_args(list(db = "data/blink.sqlite", params = "models/params_v1.json",
                         uta = "~/blink-outside/uta_rows.csv", `out-dir` = "data"))
params <- jsonlite::fromJSON(args$params)
pop <- params$population
d <- load_blink(args$db)
study <- d$sessions[d$sessions$session_type == "study", ]
obs <- d$observations[d$observations$session_id %in% study$session_id, ]
all_trials <- d$trials[d$trials$session_id %in% study$session_id, ]
all_trials$participant_code <- study$participant_code[match(all_trials$session_id, study$session_id)]
trials <- all_trials[all_trials$excluded == 0 & is.na(all_trials$note), ]
runs <- lapply(c(personal = "personal", population = "population"), function(version) {
  readRDS(file.path(args$`out-dir`, sprintf("lopo_%s.rds", version)))
})

pred <- trial_predictions(runs$personal$lopo, trials, BLINK_STATES, params$timing$step_ms)
pred$participant_code <- study$participant_code[match(pred$session_id, study$session_id)]
pred$lighting <- trials$lighting[match(pred$trial_id, trials$trial_id)]
acc <- accuracy_table(pred, BLINK_STATES)
acc_ci <- cluster_boot_ci(pred, function(x) mean(x$instructed == x$predicted))

known <- pred[pred$predicted != "Unknown", ]
rel <- reliability_table(apply(as.matrix(known[BLINK_STATES]), 1, max),
                         known$predicted == known$instructed, known$participant_code)

# H1 keeps the Normal blocks as exposure, with event settings from the relevant outer fold.
scores <- lapply(runs, function(r) per_person_scores(r$lopo, all_trials, r$fold_events, BLINK_STATES))
if (all(scores$personal$false_per_normal_hour == scores$population$false_per_normal_hour)) {
  # The signed-rank test has no observations when every paired difference is zero.
  differences <- data.frame(participant_code = scores$personal$participant_code, false_diff = 0,
                            recall_diff = scores$personal$recall - scores$population$recall)
  h1 <- list(per_person = differences, n_people = nrow(differences), n_zero = nrow(differences),
             test = NULL, p_exact = NA, mean_false_diff = 0,
             false_diff_ci = cluster_boot_ci(differences, function(x) mean(x$false_diff)),
             recall_diff_ci = cluster_boot_ci(differences, function(x) mean(x$recall_diff)))
} else {
  h1 <- h1_per_person(scores$personal, scores$population)
}

# Outside test (statistics.md section 11), using exactly the exported model and event settings.
outside <- NULL
outside_reason <- "not measured yet"
if (file.exists(args$uta)) {
  rows <- read_outside(args$uta, "UTA")
  cat("UTA outside label counts (before filtering):\n")
  print(attr(rows, "label_counts"))
  split_path <- "models/outside_split.csv"
  if (file.exists(split_path)) {
    partition <- utils::read.csv(split_path, colClasses = "character")
    if (anyDuplicated(partition$participant_code)) stop("duplicate people in ", split_path, call. = FALSE)
    rows <- rows[rows$participant_code %in% partition$participant_code[partition$role == "test"], ]
  } else if (endsWith(params$trained_on, ", plus UTA")) {
    stop("UTA-trained params require ", split_path, call. = FALSE)
  }
  windows <- outside_windows(rows, pop, params$features$fill, params$timing)
  keys <- c("participant_code", "session_id", "t_end_ms", "state")
  window_probs <- data.frame(participant_code = character(), session_id = character(),
                             t_end_ms = numeric(), state = character())
  if (!is.null(windows)) window_probs <- windows[keys]
  # Keep videos with no valid windows in the counts, with no score or event.
  missing <- rows[!duplicated(rows$video_id) & !rows$video_id %in% window_probs$session_id, ]
  window_probs <- rbind(window_probs, data.frame(participant_code = missing$participant_code,
                                                session_id = missing$video_id, state = missing$state,
                                                t_end_ms = missing$t_ms))
  probs <- matrix(NA_real_, nrow(window_probs), length(params$states),
                  dimnames = list(NULL, params$states))
  if (!is.null(windows)) {
    probs[seq_len(nrow(windows)), ] <- t(apply(as.matrix(windows[params$features$names]), 1, function(x) {
      softmax_probs(x, params$features$center, params$features$scale,
                    params$model$intercept, params$model$coefficients)
    }))
  }
  outside <- outside_test(cbind(window_probs, as.data.frame(probs)), params$events)
  outside_reason <- NULL
  cat(sprintf("Used %d UTA outside test people.\n", outside$n_people))
} else {
  cat("UTA outside test: not measured yet (0 people).\n")
}

n_people <- length(unique(pred$participant_code))
saveRDS(list(accuracy = acc, accuracy_ci = acc_ci, reliability = rel,
             brier = brier_score(known, known$instructed, BLINK_STATES),
             brier_no_skill = brier_no_skill(known$instructed, BLINK_STATES),
             n_trials = nrow(pred), n_unknown = nrow(pred) - nrow(known), n_people = n_people,
             h1 = h1, outside = outside, outside_reason = outside_reason),
        file.path(args$`out-dir`, "results.rds"))
cat(sprintf("Used %d study people.\n", n_people))

# --- Analysis lead: H2 and the conditions analysis are added below (they use study, obs, pop, pred). ---
```

`study`, `obs`, `pop` and `pred` (with its `lighting` column) are defined here because the Analysis lead adds the H2 and conditions code to the end of this script, and it uses them. `data/` is git-ignored (the whole folder), so results never enter Git; the paper and dashboard rebuild from them.

- [ ] Step 2 merged (TEST-CONFIDENCE-1)

### Phase 6 · Step 3 — H1: personal versus population set-up

**Builds:** CALIBRATION, EXPERIMENT · Compare the two LOPO runs saved by `make_params_v1.R` (`data/lopo_personal.rds` and `data/lopo_population.rds`), **one number per person** ([statistics.md §7](../statistics.md#7-hypotheses), [D-020](../decisions.md)).

> 💡 **New idea: one number per person, then the Wilcoxon signed-rank test.** For each volunteer: false alarms per Normal hour with their own set-up, minus the same with the population values. That gives about 12 differences, one per person. The Wilcoxon signed-rank test asks whether those differences are mostly below zero, using their signs and sizes (ranks), without assuming a bell curve. One person counts once, because one person's trials are related (same face, same glasses). A person with 0 false alarms both ways has a difference of 0 and says nothing either way: the test leaves them out, and we report how many.

```r
# r/blinkstats/R/hypotheses.R
#' H1 (statistics.md section 7): one row per person with false alarms per Normal hour and
#' recall, for each version. Wilcoxon signed-rank on personal minus population.
h1_per_person <- function(personal, population) {
  both <- merge(personal, population, by = "participant_code",
                suffixes = c("_personal", "_population"))
  d <- data.frame(participant_code = both$participant_code,
                  false_diff = both$false_per_normal_hour_personal -
                    both$false_per_normal_hour_population,
                  recall_diff = both$recall_personal - both$recall_population)
  nonzero <- d$false_diff[d$false_diff != 0]           # a person with 0 - 0 says nothing
  ties <- anyDuplicated(abs(nonzero)) > 0
  test <- stats::wilcox.test(nonzero, alternative = "less", exact = !ties, correct = TRUE)
  list(per_person = d, n_people = nrow(d), n_zero = sum(d$false_diff == 0),
       test = test, p_exact = !ties,
       mean_false_diff = mean(d$false_diff),
       false_diff_ci = cluster_boot_ci(d, function(x) mean(x$false_diff)),
       recall_diff_ci = cluster_boot_ci(d, function(x) mean(x$recall_diff)))
}

#' Each person's event scores, with the event settings chosen without them (nested LOPO)
per_person_scores <- function(window_probs, trials, fold_events, states) {
  do.call(rbind, lapply(names(fold_events), function(p) {
    e <- fold_events[[p]]
    s <- event_scores(window_probs[window_probs$participant_code == p, ],
                      trials[trials$participant_code == p, ], states,
                      e$enter_prob, e$exit_prob, e$min_event_ms)
    data.frame(participant_code = p, false_per_normal_hour = s[["false_per_normal_hour"]],
               recall = s[["recall"]])
  }))
}
```

```r
# r/blinkstats/tests/testthat/test-hypotheses.R
test_that("CALIBRATION: H1 tests one difference per person and drops 0 - 0", {
  personal <- data.frame(participant_code = sprintf("P%02d", 1:8),
                         false_per_normal_hour = c(0, 0, 1, 0, 2, 0, 1, 0), recall = 0.8)
  population <- data.frame(participant_code = sprintf("P%02d", 1:8),
                           false_per_normal_hour = c(3, 2, 4, 0, 5, 2, 3, 2), recall = 0.75)
  h <- h1_per_person(personal, population)
  expect_equal(h$n_people, 8)
  expect_equal(h$n_zero, 1)                           # P04: 0 both ways
  expect_equal(h$test$statistic[[1]], 0)              # every other difference is below 0
  expect_lt(h$test$p.value, 0.05)
  expect_false(h$p_exact)   # tied differences: normal approximation
  expect_equal(h$mean_false_diff, -17 / 8)
  expect_equal(unname(h$recall_diff_ci), c(0.05, 0.05))   # the same recall drop for everyone
})

test_that("CALIBRATION: H1 reports an exact p-value when there are no ties", {
  personal <- data.frame(participant_code = sprintf("P%02d", 1:6),
                         false_per_normal_hour = 0, recall = 0.8)
  population <- data.frame(participant_code = personal$participant_code,
                           false_per_normal_hour = 1:6, recall = 0.8)
  h <- h1_per_person(personal, population)
  expect_true(h$p_exact)
  expect_equal(h$n_zero, 0)
  expect_equal(h$test$statistic[[1]], 0)
  expect_equal(h$test$p.value, 1 / 64)
})
```

This H1 analysis is now part of `make_results.R`. It adds `participant_code` to the study trials and keeps the Normal blocks for the false-alarm exposure. If all paired differences are zero, the script reports their count and leaves the p-value unset. With the default paths, the calculation is:

```r
all_trials <- d$trials[d$trials$session_id %in% study$session_id, ]
all_trials$participant_code <- study$participant_code[match(all_trials$session_id, study$session_id)]
runs <- lapply(c(personal = "personal", population = "population"),
               function(v) readRDS(sprintf("data/lopo_%s.rds", v)))
scores <- lapply(runs, function(r) per_person_scores(r$lopo, all_trials, r$fold_events, BLINK_STATES))
h1 <- h1_per_person(scores$personal, scores$population)
h1$test
h1$n_zero
h1$false_diff_ci
```

Write in the paper: the number of people, how many had 0 − 0, the Wilcoxon p-value, the mean difference in false alarms per Normal hour with its interval, the recall difference with its interval, and the Normal minutes per person.

> ☕ **In Java terms.** `merge(a, b, by = "participant_code")` is an SQL `JOIN ... USING (participant_code)`; `suffixes` names the two copies of each column, like `AS false_personal` and `AS false_population`.

- [ ] Step 3 merged (TEST-CALIBRATION-4)

Sources: [R Packages (2e)](https://r-pkgs.org/), [mclust](https://cran.r-project.org/package=mclust), [nnet](https://cran.r-project.org/package=nnet), [jsonlite](https://cran.r-project.org/package=jsonlite), [DBI](https://dbi.r-dbi.org/), [Field & Welsh 2007](https://doi.org/10.1111/j.1467-9868.2007.00593.x).
