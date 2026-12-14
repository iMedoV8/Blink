schema <- "../../../../python_app/storage/schema.sql"

test_that("SIMULATOR: a simulated study goes into a real database and back", {
  skip_if_not(file.exists(schema))
  # Plant weak cues explicitly. The new hand and object features can reveal both
  # random bouts even when the original eye and pose cues are ambiguous.
  params <- sim_params()
  params$overlap <- 1
  params$mimic_rate <- 0
  sim <- simulate_study(2, duration_s = 60, params = params, seed = 1)
  path <- tempfile(fileext = ".sqlite")
  write_sim_db(sim, path, schema)
  d <- load_blink(path)
  expect_equal(nrow(d$sessions), 2)
  expect_equal(d$observations$ear_avg, sim$observations$ear_avg)
  expect_equal(d$observations$gaze_down, sim$observations$gaze_down)
  expect_equal(d$observations$phone_face_d, sim$observations$phone_face_d)
  expect_lt(nrow(d$events), nrow(sim$events))   # Weak scripted cues can be missed by the model.
  hidden <- d$observations$visibility == 0
  expect_true(any(hidden) && all(is.na(d$observations$ear_avg[hidden])))   # NA, never 0
})

test_that("ANALYSIS: valid hours come from valid_seconds", {
  s <- data.frame(session_id = c("S1", "S2"), valid_seconds = c(3600, 1800))
  expect_equal(valid_hours(s), c(S1 = 1, S2 = 0.5))
})

test_that("SIMULATOR: SQLite predictions and peak probabilities come from model replay", {
  params <- sim_params()
  params$overlap <- 0
  params$distracted_yaw <- 65
  params$pose_between_sd <- 0
  truth <- rep(c("Normal", "Distracted", "Normal"), c(20, 80, 20))
  sim <- simulate_session(states = truth, params = params, seed = 1)
  path <- tempfile(fileext = ".sqlite")
  withr::defer(unlink(path))
  write_sim_db(sim, path, schema)
  d <- load_blink(path)
  expect_true(any(d$observations$primary_state != sim$observations$true_state))
  expect_true(all(d$observations$primary_state[d$observations$visibility == 0] == "Unknown"))
  expect_gt(nrow(d$events), 0L)
  for (i in seq_len(nrow(d$events))) {
    ev <- d$events[i, ]
    obs <- d$observations[d$observations$session_id == ev$session_id &
                            d$observations$t_ms >= ev$start_t_ms &
                            d$observations$t_ms <= ev$end_t_ms, ]
    column <- c(Drowsy = "p_drowsy", Distracted = "p_distracted", `Using Phone` = "p_phone",
                Eating = "p_eating", Drinking = "p_drinking")[[ev$behavior]]
    expect_equal(ev$peak_prob, max(obs[[column]], na.rm = TRUE), tolerance = 1e-10)
  }
})
