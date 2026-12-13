test_that("ANALYSIS: episodes are counted once with correct durations", {
  st <- c("Normal", "Drowsy", "Drowsy", "Normal", "Distracted", "Distracted", "Distracted", "Normal")
  t <- seq(0L, by = 100L, length.out = length(st))
  ev <- episodes_from_states(st, t, "S1")
  expect_equal(ev$behavior, c("Drowsy", "Distracted"))
  expect_equal(ev$duration_ms, c(200L, 300L))
  expect_equal(ev$start_t_ms, c(100L, 400L))
})

test_that("SIMULATOR: simulated session matches the observations schema and is reproducible", {
  a <- simulate_session(120, seed = 42)
  b <- simulate_session(120, seed = 42)
  expect_identical(a$observations, b$observations)
  expect_equal(nrow(a$observations), 1200)
  expect_true(all(c("ear_avg", "yaw_deg", "pitch_deg", "mar", "t_ms") %in% names(a$observations)))
  expect_true(all(is.na(a$observations$ear_avg[a$observations$true_state == "Unknown"])))
})

test_that("SIMULATOR: drowsy frames have lower EAR than normal frames (known-truth check)", {
  s <- simulate_session(1800, seed = 7)
  o <- s$observations
  expect_lt(mean(o$ear_avg[o$true_state == "Drowsy"], na.rm = TRUE),
            mean(o$ear_avg[o$true_state == "Normal"], na.rm = TRUE))
})

test_that("SIMULATOR: a given state timeline is followed", {
  states <- rep(c("Normal", "Drowsy", "Unknown", "Using Phone", "Normal"), each = 20)
  sim <- simulate_session(seed = 42, states = states)
  expect_identical(sim$observations$true_state, states)
  expect_identical(sim$truth, states)
  missing <- states == "Unknown"
  expect_true(all(sim$observations$visibility[missing] == 0))
  expect_true(all(is.na(sim$observations$ear_avg[missing])))
  expect_true(all(is.na(sim$observations$hand_mouth_d[missing])))
  expect_true(all(is.na(sim$observations$hand_ear_d[missing])))
})

test_that("SIMULATOR: the simulated study database has study sessions, set-up rows, calibrations and trials", {
  root <- normalizePath("../../../..")
  withr::local_dir(root)
  path <- tempfile(fileext = ".sqlite")
  withr::defer(unlink(path))
  settings <- yaml::read_yaml("r/blinkstats/inst/config/settings.yml")
  settings$trials$duration_ms <- 4000
  settings$trials$rest_ms <- 2000
  settings$trials$normal_block_ms <- 10000
  scale <- 0.5
  seed <- 42

  write_sim_study_db(path, n_people = 2, seed = seed, settings = settings, trial_scale = scale)
  d <- load_blink(path)
  expect_identical(d$sessions$session_type, rep("study", 2))
  expect_identical(d$sessions$participant_code, c("P01", "P02"))
  expect_identical(d$sessions$session_id, c("S-P01", "S-P02"))
  expect_identical(d$calibrations$session_id, d$sessions$session_id)
  expect_identical(d$calibrations$quality, rep("accepted", 2))

  step_ms <- 1000 / settings$timing$observation_hz
  setup_ms <- unlist(settings$timing$setup_ms) * scale
  for (k in seq_len(nrow(d$sessions))) {
    session <- d$sessions$session_id[k]
    obs <- d$observations[d$observations$session_id == session, ]
    order <- make_order(k, settings, seed)
    trials <- d$trials[d$trials$session_id == session, ]
    expect_identical(obs$setup_step[!is.na(obs$setup_step)], rep(names(setup_ms), setup_ms / step_ms))
    expect_equal(obs$t_ms, seq(0, by = step_ms, length.out = nrow(obs)))
    expect_identical(trials$instructed, order$instructed)
    expect_identical(trials$lighting, order$lighting)
    expect_identical(trials$note, order$note)
    expect_identical(d$sessions$lighting[k], order$lighting[1])
    expect_equal(trials$start_t_ms[1], sum(setup_ms))
    expect_equal(trials$end_t_ms - trials$start_t_ms, order$duration_ms * scale)
    expect_equal(trials$start_t_ms[-1] - head(trials$end_t_ms, -1), head(order$rest_ms, -1) * scale)
    expect_true(all(trials$excluded == 0))
  }
})

test_that("DROWSINESS: simulated Drowsy has more and longer closures than Normal", {
  obs <- simulate_session(seed = 12, states = rep(c("Normal", "Drowsy"), each = 6000))$observations
  closed <- lapply(split(obs, obs$true_state), function(d) {
    runs <- rle(d$ear_avg < .20)
    runs$lengths[which(runs$values)]
  })
  expect_gt(length(closed$Drowsy), length(closed$Normal))
  expect_gt(mean(closed$Drowsy), mean(closed$Normal))
})

test_that("SIMULATOR: webcam cues, winning object and missing measurements agree", {
  states <- rep(c("Normal", "Using Phone", "Eating", "Drinking", "Unknown"), each = 1000)
  o <- simulate_session(states = states, seed = 42)$observations
  normal <- o[o$true_state == "Normal" & o$visibility > 0, ]
  expect_true(abs(mean(!is.na(normal$hand_mouth_d)) - .13) < .05)
  expect_true(abs(median(normal$mar) - .006) < .003)
  expect_true(abs(mean(normal$gaze_down) - .12) < .04)
  fields <- c("gaze_down", "gaze_side", "jaw_open", "mouth_pucker", "phone_score",
              "phone_face_d", "phone_hand_d", "cup_score", "cup_mouth_d", "food_score",
              "food_mouth_d", "obj_score", "obj_class")
  expect_true(all(is.na(o[o$visibility == 0, fields])))
  expect_equal(o$obj_score, pmax(o$phone_score, o$cup_score, o$food_score, na.rm = TRUE))
  expect_true(any(normal$phone_face_d >= 2.5, na.rm = TRUE))
  expect_true(any(normal$cup_mouth_d >= 2.5, na.rm = TRUE))
})
