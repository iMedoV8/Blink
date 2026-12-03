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
