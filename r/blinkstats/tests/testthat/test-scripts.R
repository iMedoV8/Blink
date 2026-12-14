test_that("STAT-MODELS: script arguments override only named defaults", {
  defaults <- list(db = "data/blink.sqlite", `out-dir` = "data")
  expect_identical(script_args(defaults, character()), defaults)
  expect_identical(script_args(defaults, "--db=/tmp/study=a.sqlite"),
                   list(db = "/tmp/study=a.sqlite", `out-dir` = "data"))
  expect_error(script_args(defaults, "--typo=value"), "unknown argument: typo")
  expect_error(script_args(defaults, c("--db", "study.sqlite")), "--key=value", fixed = TRUE)
})

test_that("SIMULATOR: outside defaults can use local demo inputs", {
  dir <- tempfile("blink-outside-")
  dir.create(dir)
  withr::defer(unlink(dir, recursive = TRUE))
  fallback <- file.path(dir, "dmd.csv")
  missing <- file.path(dir, "external.csv")
  db <- file.path(dir, "study.sqlite")
  file.create(fallback)
  expect_output(path <- outside_input(NULL, missing, db, "dmd.csv", simulated = TRUE),
                "Using simulated outside rows")
  expect_identical(path, fallback)
  expect_identical(outside_input(missing, missing, db, "dmd.csv", simulated = TRUE), missing)
  expect_identical(outside_input(NULL, missing, db, "dmd.csv", simulated = FALSE), missing)
})

test_that("CONFIDENCE: simulated outside training rows carry their provenance", {
  path <- tempfile(fileext = ".csv")
  withr::defer(unlink(path))
  write_sim_outside(path, "DMD", c(Normal = "safe_drive"))
  rows <- read_outside(path, "DMD")
  expect_identical(rows$simulated, rep(TRUE, nrow(rows)))
})

test_that("SIMULATOR: simulated outside training and test clips use separate RNG streams", {
  dmd_path <- tempfile(fileext = ".csv")
  uta_path <- tempfile(fileext = ".csv")
  withr::defer(unlink(c(dmd_path, uta_path)))
  write_sim_outside(dmd_path, "DMD", c(Normal = "safe_drive", Drowsy = "eyes_closed"))
  write_sim_outside(uta_path, "UTA", c(Normal = "0", Drowsy = "10"))
  dmd <- utils::read.csv(dmd_path)
  uta <- utils::read.csv(uta_path)
  for (v1 in split(dmd$ear_avg, dmd$video_id)) {
    for (v2 in split(uta$ear_avg, uta$video_id)) {
      expect_false(isTRUE(all.equal(v1, v2)))
    }
  }
})

test_that("STAT-MODELS, CALIBRATION, ACCURACY and CONFIDENCE: both study scripts run end to end", {
  skip_if_not(Sys.getenv("BLINK_SLOW_TESTS") == "1")
  root <- normalizePath("../../../..")
  withr::local_dir(root)
  folder <- tempfile("blink-scripts-")
  dir.create(folder)
  withr::defer(unlink(folder, recursive = TRUE))
  db <- file.path(folder, "study.sqlite")
  dmd <- file.path(folder, "dmd.csv")
  uta <- file.path(folder, "uta.csv")
  params_file <- file.path(folder, "params_v1.json")
  out_dir <- file.path(folder, "results")
  results_file <- file.path(out_dir, "results.rds")
  settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
  settings$trials$duration_ms <- 4000
  settings$trials$rest_ms <- 2000
  settings$trials$normal_block_ms <- 10000
  write_sim_study_db(db, n_people = 6, seed = 42, settings = settings, trial_scale = 0.5)

  write_sim_outside(dmd, "DMD", c(Normal = "safe_drive", Drowsy = "eyes_closed",
                             `Using Phone` = "texting_right", Drinking = "drinking"))
  write_sim_outside(uta, "UTA", c(Normal = "0", Drowsy = "10", Normal = "0", Drowsy = "10"))

  run <- function(script, ...) {
    log <- file.path(folder, "script.log")
    args <- c(file.path("r/blinkstats/inst/scripts", script),
              paste0("--db=", db), paste0("--out-dir=", out_dir), ...)
    status <- system2(file.path(R.home("bin"), "Rscript"), shQuote(args), stdout = log, stderr = log)
    output <- readLines(log)
    expect_equal(status, 0L, info = paste(output, collapse = "\n"))
    output
  }
  train_log <- run("make_params_v1.R", paste0("--outside=", dmd), paste0("--params-out=", params_file))
  expect_true(any(grepl("safe_drive", train_log, fixed = TRUE)))
  params <- jsonlite::fromJSON(params_file)
  expect_false(params$calibrated)
  expect_identical(params$params_version, "v1-simulated")
  expect_identical(params$states, BLINK_STATES)
  expect_identical(dim(params$model$coefficients), c(6L, 13L)) # 6 states, 13 features (D-031)
  expect_true(all(c("enter_prob", "exit_prob", "min_event_ms") %in% names(params$events)))
  for (version in c("personal", "population")) {
    folds <- readRDS(file.path(out_dir, sprintf("lopo_%s.rds", version)))
    expect_setequal(folds$lopo$participant_code, sprintf("P%02d", 1:6))
  }

  results_log <- run("make_results.R", paste0("--params=", params_file), paste0("--uta=", uta))
  expect_true(any(grepl("UTA outside label counts", results_log, fixed = TRUE)))
  results <- readRDS(results_file)
  expect_true(all(c("accuracy", "accuracy_ci", "reliability", "brier", "brier_no_skill",
                    "n_trials", "n_unknown", "n_people", "h1", "outside") %in% names(results)))
  expect_true(results$simulated)
  expect_equal(results$n_trials, 6 * 24)
  expect_equal(results$n_people, 6)
  expect_true(all(c("p_exact", "n_zero") %in% names(results$h1)))
  expect_true(all(c("auc", "auc_ci", "recall_drowsy", "alert_event_share", "n_videos", "n_people") %in%
                    names(results$outside)))
  expect_equal(results$outside$n_videos, 4)
  expect_equal(results$outside$n_people, 4)
  expect_true(is.finite(results$outside$auc))

  unlink(uta)
  run("make_results.R", paste0("--params=", params_file), paste0("--uta=", uta))
  without_uta <- readRDS(results_file)
  expect_true("outside" %in% names(without_uta))
  expect_null(without_uta$outside)
  expect_identical(without_uta$outside_reason, "not measured yet")

  copy <- Sys.getenv("BLINK_TEST_PARAMS_COPY")
  if (nzchar(copy)) {
    expect_true(file.copy(params_file, copy, overwrite = TRUE))
    cat(sprintf("\nSimulated trial accuracy: %.6f (%d trials); outside AUC: %.6f (%d videos)\n",
                results$accuracy$accuracy, results$n_trials, results$outside$auc,
                results$outside$n_videos))
  }
})

test_that("SIMULATOR: default demo held-out accuracy includes realistic misses", {
  skip_if_not(Sys.getenv("BLINK_SLOW_TESTS") == "1")
  root <- normalizePath("../../../..")
  withr::local_dir(root)
  folder <- tempfile("blink-demo-")
  withr::defer(unlink(folder, recursive = TRUE))
  log <- tempfile(fileext = ".log")
  withr::defer(unlink(log))
  status <- system2("make", c("demo", paste0("DEMO_DIR=", shQuote(folder))), stdout = log, stderr = log)
  expect_equal(status, 0L, info = paste(readLines(log), collapse = "\n"))
  results <- readRDS(file.path(folder, "results.rds"))
  expect_gt(results$accuracy$accuracy, .5)
  expect_lt(results$accuracy$accuracy, .97)
  d <- load_blink(file.path(folder, "study.sqlite"))
  last_trial <- tapply(d$trials$end_t_ms, d$trials$session_id, max)
  drive <- d$observations[d$observations$t_ms > last_trial[d$observations$session_id], ]
  drive_yaw <- tapply(drive$yaw_deg, drive$session_id, mean, na.rm = TRUE)
  setup_yaw <- setNames(d$calibrations$yaw_mu, d$calibrations$session_id)
  expect_lt(max(abs(drive_yaw - setup_yaw[names(drive_yaw)])), 2)
  actual <- d$events
  truth <- d$trials[d$trials$instructed != "Normal", ]
  overlap <- outer(actual$session_id, truth$session_id, "==") &
    outer(actual$behavior, truth$instructed, "==") &
    outer(actual$start_t_ms, truth$end_t_ms, "<") &
    outer(actual$end_t_ms, truth$start_t_ms, ">")
  expect_true(any(rowSums(overlap) == 0L)) # Some false events.
  expect_true(any(colSums(overlap) == 0L)) # Some missed trials.
})
