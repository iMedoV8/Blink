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
  f <- features_of_window(case$frames, case$setup, case$fill, case$visibility_floor, case$window_ms,
                          case$memory_ms)
  expect_equal(f, unlist(case$expected), tolerance = 1e-9)
})

test_that("CALIBRATION: the mixture finds known open and closed eye values", {
  set.seed(3)
  ear <- c(rnorm(900, 0.30, 0.02), rnorm(100, 0.10, 0.02))
  e <- fit_ear_mixture(ear)
  expect_equal(e$ear_open_mu, 0.30, tolerance = 0.1)        # within 10%
  expect_equal(e$closed_mu, 0.10, tolerance = 0.1)
  expect_true(e$ear_threshold > 0.10 && e$ear_threshold < 0.30)
})

test_that("DROWSINESS: blink rate counts completed open-closed-open blinks as Python does", {
  case <- jsonlite::fromJSON("../../../../python_app/tests/fixtures/window_case.json")
  rows <- case$frames[rep(1, 7), ]
  rows$t_ms <- seq(0, 1500, by = 250)
  rows$ear_avg <- c(.1, .1, .24, NA, .12, .28, .12)
  case$setup$ear_threshold <- .24
  f <- features_of_window(rows[7:1, ], case$setup, case$fill, case$visibility_floor, 2000)
  expect_equal(unname(f[["blink_rate"]]), 30) # One completed blink; final closure never reopens.

  unfinished <- rows[1:4, ]
  unfinished$ear_avg <- c(.28, .12, .11, .10)
  f_open <- features_of_window(unfinished, case$setup, case$fill, case$visibility_floor, 2000)
  expect_equal(unname(f_open[["blink_rate"]]), 0)
})

test_that("CALIBRATION: population fit explains when the eye curves do not cross", {
  set.seed(1)
  ear <- c(rnorm(500, .25, .025), rnorm(20, .30, .024))      # no separate closed group
  expect_error(population_values(ear, data.frame(yaw_deg = 1:3, pitch_deg = 1:3)),
               "population.*do not cross")
})

test_that("DROWSINESS: params_v0 detects forward-facing closed eyes under both population and tight personal set-up", {
  params <- load_blink_params(normalizePath("../../../..", mustWork = FALSE))
  t_ms <- seq(0, 3000, by = 100)
  obs <- data.frame(
    session_id = "S-DROWSY", t_ms = t_ms, setup_step = NA_character_,
    ear_avg = rep(0.035, length(t_ms)), mar = rep(0.18, length(t_ms)),
    yaw_deg = rep(0.4, length(t_ms)), pitch_deg = rep(-6.0, length(t_ms)),
    hand_mouth_d = rep(NA_real_, length(t_ms)), hand_ear_d = rep(NA_real_, length(t_ms)),
    gaze_down = .12, phone_score = NA_real_, phone_face_d = NA_real_,
    phone_hand_d = NA_real_, cup_score = NA_real_, cup_mouth_d = NA_real_,
    food_score = NA_real_, food_mouth_d = NA_real_,
    obj_class = rep(NA_character_, length(t_ms)), obj_score = rep(NA_real_, length(t_ms)),
    visibility = rep(1.0, length(t_ms))
  )
  personal <- list(ear_threshold = 0.21, ear_open_mu = 0.274, ear_open_sd = 0.0166,
                   yaw_mu = 0.4, yaw_sd = 1.3, pitch_mu = -6.5, pitch_sd = 1.4)
  drowsy_idx <- match("Drowsy", params$states)
  ear_z_idx <- match("ear_z", params$features$names)
  expect_lte(params$model$coefficients[drowsy_idx, ear_z_idx], 0)
  for (me in list(params$population, personal)) {
    w <- window_features(obs, me, NO_HAND, params$timing)
    p <- predict_probs_from_params(w, params)
    expect_gt(mean(p[, "Drowsy"]), 0.70)
  }
})

test_that("STAT-MODELS: exported classes combine into the six replay states", {
  params <- list(states = BLINK_STATES, features = list(names = "x", center = 0, scale = 1),
                 model = list(classes = MODEL_CLASSES, class_state = unname(CLASS_STATE),
                              coefficients = matrix(0, length(MODEL_CLASSES), 1),
                              intercept = rep(0, length(MODEL_CLASSES))))
  p <- predict_probs_from_params(data.frame(x = 0), params)
  expect_identical(colnames(p), BLINK_STATES)
  expect_equal(p[1, "Drowsy"], 2 / 7, ignore_attr = TRUE)
  expect_equal(sum(p), 1)
})
