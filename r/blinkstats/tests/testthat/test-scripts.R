test_that("STAT-MODELS: script arguments override only named defaults", {
  defaults <- list(db = "data/blink.sqlite", `out-dir` = "data")
  expect_identical(script_args(defaults, character()), defaults)
  expect_identical(script_args(defaults, "--db=/tmp/study=a.sqlite"),
                   list(db = "/tmp/study=a.sqlite", `out-dir` = "data"))
  expect_error(script_args(defaults, "--typo=value"), "unknown argument: typo")
  expect_error(script_args(defaults, c("--db", "study.sqlite")), "--key=value", fixed = TRUE)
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

  write_outside <- function(path, source, labels) {
    fields <- c("t_ms", "face_visible", "visibility", "ear_l", "ear_r", "ear_avg", "mar",
                "yaw_deg", "pitch_deg", "roll_deg", "hand_mouth_d", "hand_ear_d",
                "obj_class", "obj_score", "participant_code", "video_id", "label")
    videos <- lapply(seq_along(labels), function(i) {
      code <- sprintf("%s-%02d", source, i)
      sim <- simulate_session(participant = code, states = rep(names(labels)[i], 60), seed = 50 + i)
      rows <- transform(sim$observations, face_visible = visibility > 0, roll_deg = NA_real_,
                        participant_code = code, video_id = paste0(code, "-V1"),
                        label = unname(labels[true_state]))
      rows[fields]
    })
    utils::write.csv(do.call(rbind, videos), path, row.names = FALSE, na = "")
  }
  write_outside(dmd, "DMD", c(Normal = "safe_drive", Drowsy = "eyes_closed",
                             `Using Phone` = "texting_right", Drinking = "drinking"))
  write_outside(uta, "UTA", c(Normal = "0", Drowsy = "10", Normal = "0", Drowsy = "10"))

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
  expect_true(params$calibrated)
  expect_identical(params$states, BLINK_STATES)
  expect_identical(dim(params$model$coefficients), c(6L, 10L))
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
