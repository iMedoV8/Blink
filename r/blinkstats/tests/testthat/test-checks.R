# r/blinkstats/tests/testthat/test-checks.R
test_that("EXPERIMENT: check_session counts one session's rows", {
  schema <- "../../../../python_app/storage/schema.sql"
  skip_if_not(file.exists(schema))
  path <- tempfile(fileext = ".sqlite")
  write_sim_db(simulate_study(2, duration_s = 30, seed = 2), path, schema)
  n <- check_session(path, "SIM01-S01")
  expect_equal(n[["observations"]], 300)              # 30 s at 10 rows per second
  expect_equal(n[["trials"]], 0)
})
