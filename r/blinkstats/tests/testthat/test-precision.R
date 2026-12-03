# r/blinkstats/tests/testthat/test-precision.R
test_that("SIMULATOR: more people give a narrower interval", {
  w <- ci_width_by_n(c(8, 14), reps = 50, B = 400)
  expect_gt(w$mean_ci_width[1], w$mean_ci_width[2])
})
