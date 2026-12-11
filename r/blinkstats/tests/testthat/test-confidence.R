# r/blinkstats/tests/testthat/test-confidence.R
test_that("CONFIDENCE: Brier score of perfect and coin-flip predictions", {
  states <- c("Normal", "Drowsy")
  sure <- data.frame(Normal = c(1, 0), Drowsy = c(0, 1))
  coin <- data.frame(Normal = c(0.5, 0.5), Drowsy = c(0.5, 0.5))
  expect_equal(brier_score(sure, c("Normal", "Drowsy"), states), 0)
  expect_equal(brier_score(coin, c("Normal", "Drowsy"), states), 0.5)
})

test_that("CONFIDENCE: the no-skill Brier score uses each state's overall share", {
  states <- c("Normal", "Drowsy")
  expect_equal(brier_no_skill(c("Normal", "Drowsy"), states), 0.5)
  # shares 0.75 / 0.25: Normal rows (0.25^2 + 0.25^2), Drowsy row (0.75^2 + 0.75^2)
  expect_equal(brier_no_skill(c("Normal", "Normal", "Normal", "Drowsy"), states),
               (3 * (0.25^2 + 0.25^2) + (0.75^2 + 0.75^2)) / 4)
})

test_that("CONFIDENCE: honest probabilities sit on the diagonal", {
  set.seed(5)
  p <- runif(2400)                                     # e.g. 10 people x 24 trials, x 10
  person <- rep(sprintf("P%02d", 1:10), each = 240)
  rel <- reliability_table(p, rbinom(2400, 1, p) == 1, person, B = 200)
  expect_equal(rel$share_right, rel$mean_prob, tolerance = 0.05)
  expect_true(all(rel$lower <= rel$share_right & rel$share_right <= rel$upper))
  expect_equal(sum(rel$n), 2400)
})

test_that("CONFIDENCE: calibration requires real training and valid held-out reliability", {
  rel <- data.frame(mean_prob = c(.75, .95), lower = c(.65, .70), upper = c(.85, .80),
                    n = c(5, 4))
  expect_true(calibration_passes(rel, .3, .6, simulated = FALSE))
  expect_false(calibration_passes(rel, .3, .6, simulated = TRUE))
  expect_false(calibration_passes(NULL, .3, .6, simulated = FALSE))
  expect_false(calibration_passes(rel["mean_prob"], .3, .6, simulated = FALSE))
  expect_false(calibration_passes(rel, .6, .6, simulated = FALSE))
  expect_false(calibration_passes(transform(rel, n = c(5, 5)), .3, .6, simulated = FALSE))
  expect_false(calibration_passes(transform(rel, upper = NA_real_), .3, .6, simulated = FALSE))
  expect_false(calibration_passes(transform(rel, n = c(4, 4)), .3, .6, simulated = FALSE))
})
