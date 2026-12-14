test_that("CALIBRATION: calibration_summary recovers bimodal EAR mixture and head safe zone", {
  set.seed(42)
  n_fwd <- 100L; n_blink <- 100L; n_closed <- 35L
  setup_obs <- data.frame(
    session_id = "S-CAL",
    t_ms = seq(0, by = 100, length.out = n_fwd + n_blink + n_closed),
    setup_step = c(rep("forward", n_fwd), rep("blink", n_blink), rep("closed", n_closed)),
    ear_avg = c(stats::rnorm(n_fwd, 0.30, 0.02),
                ifelse(seq_len(n_blink) %% 10L == 0L, stats::rnorm(n_blink, 0.11, 0.015),
                       stats::rnorm(n_blink, 0.30, 0.02)),
                stats::rnorm(n_closed, 0.11, 0.015)),
    yaw_deg = c(stats::rnorm(n_fwd, 2.0, 3.0), rep(2.0, n_blink + n_closed)),
    pitch_deg = c(stats::rnorm(n_fwd, -1.5, 2.5), rep(-1.5, n_blink + n_closed))
  )
  params <- load_blink_params(normalizePath("../../../..", mustWork = FALSE))
  cal <- calibration_summary(setup_obs, cal_row = NULL, params = params)

  expect_equal(cal$quality, "accepted")
  expect_true(cal$ear_threshold > 0.15 && cal$ear_threshold < 0.24)
  expect_equal(cal$open_weight + cal$closed_weight, 1, tolerance = 1e-6)
  expect_true(nrow(cal$head_ellipse) >= 50L)
  expect_s3_class(plot_calibration_ear(cal), "ggplot")
  expect_s3_class(plot_calibration_head(cal), "ggplot")
})

test_that("CALIBRATION: calibration_summary handles sessions without set-up rows cleanly", {
  obs <- data.frame(
    session_id = "S-NOSETUP", t_ms = seq(0, 2000, by = 100),
    setup_step = NA_character_, ear_avg = rep(0.28, 21),
    yaw_deg = rep(0, 21), pitch_deg = rep(0, 21)
  )
  params <- load_blink_params(normalizePath("../../../..", mustWork = FALSE))
  cal <- calibration_summary(obs, cal_row = NULL, params = params)
  expect_equal(cal$quality, "not_run")
  expect_equal(cal$n_setup_frames, 0L)
  expect_s3_class(plot_calibration_ear(cal), "ggplot")
  expect_s3_class(plot_calibration_head(cal), "ggplot")
})

test_that("CALIBRATION: counterfactual replay shows personal set-up avoids false Drowsy events on narrow-eyed driver", {
  params <- load_blink_params(normalizePath("../../../..", mustWork = FALSE))
  # Build a 12-second Normal monitoring segment for a naturally narrow-eyed driver
  # whose open EAR is ~0.155 (just below population threshold ~0.160, well above personal 0.11).
  t_ms <- seq(0, 12000, by = 100)
  obs <- data.frame(
    session_id = "S-CF",
    t_ms = t_ms,
    setup_step = NA_character_,
    ear_avg = rep(0.152, length(t_ms)),
    mar = rep(0.20, length(t_ms)),
    yaw_deg = rep(params$population$yaw_mu, length(t_ms)),
    pitch_deg = rep(params$population$pitch_mu, length(t_ms)),
    hand_mouth_d = rep(NA_real_, length(t_ms)),
    hand_ear_d = rep(NA_real_, length(t_ms)),
    gaze_down = .12, phone_score = NA_real_, phone_face_d = NA_real_,
    phone_hand_d = NA_real_, cup_score = NA_real_, cup_mouth_d = NA_real_,
    food_score = NA_real_, food_mouth_d = NA_real_,
    obj_class = rep(NA_character_, length(t_ms)),
    obj_score = rep(NA_real_, length(t_ms)),
    visibility = rep(1.0, length(t_ms))
  )
  personal <- list(
    ear_threshold = 0.11,
    ear_open_mu = 0.155,
    ear_open_sd = 0.02,
    yaw_mu = params$population$yaw_mu,
    yaw_sd = params$population$yaw_sd,
    pitch_mu = params$population$pitch_mu,
    pitch_sd = params$population$pitch_sd
  )
  cf <- counterfactual_calibration_replay(obs, personal, params)
  expect_true(cf$has_monitoring)
  expect_gt(cf$population_total, cf$personal_total)
  expect_equal(cf$personal_total, 0L)
  expect_gt(cf$by_behaviour$population[cf$by_behaviour$behaviour == "Drowsy"], 0L)
})

test_that("CALIBRATION: a v0.2 session is replayed with the v0.2 model file", {
  root <- withr::local_tempdir()
  dir.create(file.path(root, "models"))
  for (v in c("v0", "v0.2")) {
    writeLines(sprintf('{"params_version": "%s", "model": {"coefficients": [[0, 1], [1, 0]]}}', v),
               file.path(root, "models", paste0("params_", gsub(".", "_", v, fixed = TRUE), ".json")))
  }
  expect_equal(load_blink_params(root, "v0.2")$params_version, "v0.2")
  expect_equal(load_blink_params(root, "v0")$params_version, "v0")
})

test_that("CALIBRATION: the replay opens each state at its own cut-off", {
  params <- load_blink_params(normalizePath("../../../..", mustWork = FALSE), "v0.2")
  # a model that always answers Eating 0.55 and Normal 0.45, whatever the features are
  params$model$coefficients[] <- 0
  params$model$intercept <- ifelse(params$model$classes == "Eating", log(0.55),
                                   ifelse(params$model$classes == "Normal", log(0.45), -50))
  params$events$enter_by_state <- list(Drowsy = 0.65, Eating = 0.5)
  n <- 80
  obs <- data.frame(session_id = "s", t_ms = (seq_len(n) - 1) * 100, visibility = 1, ear_avg = 0.3,
                    yaw_deg = 0, pitch_deg = 0, gaze_down = 0.1, mar = 0.01, hand_mouth_d = NA_real_,
                    hand_ear_d = NA_real_, phone_score = NA_real_, phone_face_d = NA_real_,
                    phone_hand_d = NA_real_, cup_score = NA_real_, cup_mouth_d = NA_real_,
                    food_score = NA_real_, food_mouth_d = NA_real_)
  counts <- replay_events_for_values(obs, params$population, params)
  expect_equal(counts[["Eating"]], 1L)          # with the Drowsy cut-off it would never open
  expect_equal(counts[["Drowsy"]], 0L)
})
