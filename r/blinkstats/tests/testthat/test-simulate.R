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
