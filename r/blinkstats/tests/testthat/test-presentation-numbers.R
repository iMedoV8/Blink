test_that("SIMULATOR: presentation numbers are stamped, reproducible and drawable", {
  withr::local_dir(normalizePath("../../../.."))
  source("presentation/tools/export_numbers.R", local = TRUE)
  dir <- withr::local_tempdir()
  db <- file.path(dir, "study.sqlite")
  settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
  settings$trials <- list(reps = 1, duration_ms = 3000, rest_ms = 1000, normal_block_ms = 6000)
  write_sim_study_db(db, n_people = 3, settings = settings, seed = 42)
  d <- load_blink(db)
  p <- jsonlite::fromJSON("models/params_v0.json")
  p$params_version <- "v1-simulated"
  p$trained_on <- "simulated data"
  export_params(p, file.path(dir, "params_v1_simulated.json"))
  w <- study_windows(d, p)
  prob <- lopo_predict(w, p$states, p$features$names)
  run <- list(lopo = prob, fold_events = setNames(rep(list(p$events), 3), unique(w$participant_code)))
  saveRDS(run, file.path(dir, "lopo_personal.rds"))
  trials <- subset(d$trials, is.na(note))
  pred <- trial_predictions(prob, trials, p$states, p$timing$step_ms)
  pred$participant_code <- d$sessions$participant_code[match(pred$session_id, d$sessions$session_id)]
  ci <- cluster_boot_ci(pred, function(x) mean(x$instructed == x$predicted))
  conf <- trial_confidence(pred, p$states)
  saveRDS(list(simulated = TRUE, n_people = 3, n_trials = nrow(pred), accuracy_ci = ci,
               accuracy = accuracy_table(pred, p$states), reliability = conf$reliability,
               brier = conf$brier, brier_no_skill = conf$no_skill), file.path(dir, "results.rds"))

  x <- build_numbers(dir)
  expect_named(x, c("meta", "problem", "setup", "model", "head", "params", "ear", "cutoffs", "escalation",
                    "event", "lopo", "bootstrap", "reliability", "hypotheses", "challenge",
                    "samplesize", "outside"))
  check_values <- function(v, noted) {
    if (is.list(v)) return(all(vapply(v, check_values, logical(1), noted = noted)))
    if (is.null(v)) return(noted)
    if (is.numeric(v)) return(all(is.finite(v) | (is.na(v) & !is.nan(v) & noted)))
    TRUE
  }
  for (s in x) {
    expect_true(isTRUE(s$simulated))
    expect_identical(s$label, "Simulated: shows the method, not a result")
    expect_true(is.character(s$about) && nzchar(s$about))
    expect_true(check_values(s, is.character(s$missing) && nzchar(s$missing)), info = s$about)
  }
  expect_length(x$setup$people, 2)
  expect_equal(nrow(x$setup$people[[1]]$density), 120)
  expect_equal(nrow(x$model$features), 11)
  expect_equal(sum(unlist(x$model$example$probabilities)), 1, tolerance = 1e-5)
  # the scores are softmax_probs() step 2: softmax of them gives the probabilities
  sc <- unlist(x$model$example$scores)
  expect_equal(unname(exp(sc) / sum(exp(sc))), unname(unlist(x$model$example$probabilities)),
               tolerance = 1e-5)
  pr <- x$problem
  expect_identical(pr$guessed_cutoff, 0.25)
  for (q in pr$people) {
    expect_equal(sum(q$counts), q$n_frames)
    expect_true(q$share_below_guess >= 0 && q$share_below_guess <= 1)
  }
  hd <- x$head
  expect_equal(hd$people$z, (hd$angle - hd$people$yaw_mu) / hd$people$yaw_sd)
  expect_equal(nrow(x$ear$trace), 20 * p$timing$observation_hz)
  runs <- rle(x$ear$trace$ear < x$ear$cutoff)
  closed <- runs$lengths[runs$values] / p$timing$observation_hz
  expect_true(any(closed >= 3) && any(closed < 1))
  expect_length(x$event$brief, 7)
  b <- x$bootstrap
  expect_length(b$replicates, 2000)
  expect_true(all(b$ci >= min(b$replicates) & b$ci <= max(b$replicates)))
  expect_equal(b$ci, unname(ci), tolerance = 1e-5)
  expect_lte(nrow(x$cutoffs$events), x$cutoffs$single_alarms)
  ch <- x$challenge
  expect_length(ch$tries, 8)
  last <- ch$tries[[8]]
  expect_equal(last$posterior$a, ch$prior_a + last$x)
  expect_equal(last$posterior$b, ch$prior_b + last$n - last$x)
  expect_equal(nrow(last$density), 101)
  a <- file.path(dir, "a.js")
  b <- file.path(dir, "b.js")
  write_numbers(x, a)
  write_numbers(build_numbers(dir), b)
  bytes <- function(path) readBin(path, "raw", file.size(path))
  expect_identical(bytes(a), bytes(b))
  script <- readLines(a)
  expect_match(script[2], "^window[.]BLINK_NUMBERS = ")
  json <- sub(";$", "", sub("^window[.]BLINK_NUMBERS = ", "", paste(script[-1], collapse = "\n")))
  parsed <- jsonlite::fromJSON(json, simplifyVector = FALSE)
  expect_named(parsed, names(x))
  expect_length(parsed$event$brief, 7)
  expect_null(parsed$event$row$ear_min)
  expect_true(nzchar(parsed$event$missing))
  p$trained_on <- "unverified"
  export_params(p, file.path(dir, "params_v1_simulated.json"))
  expect_error(build_numbers(dir), "wholly simulated")
})
