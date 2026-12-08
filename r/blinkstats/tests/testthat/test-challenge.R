# r/blinkstats/tests/testthat/test-challenge.R
test_that("CHALLENGE: 8 right of 10 gives the exact interval and Beta(9, 3)", {
  s <- challenge_score(c(rep(TRUE, 8), rep(FALSE, 2)))
  expect_equal(s$accuracy, 0.8)
  expect_equal(unname(s$posterior), c(9, 3))
  expect_equal(s$exact_ci[1:2], binom.test(8, 10)$conf.int[1:2])
  expect_equal(s$credible, qbeta(c(0.025, 0.975), 9, 3))
})
