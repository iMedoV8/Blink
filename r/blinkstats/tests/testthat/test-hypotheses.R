# r/blinkstats/tests/testthat/test-hypotheses.R
test_that("CALIBRATION: H1 tests one difference per person and drops 0 - 0", {
  personal <- data.frame(participant_code = sprintf("P%02d", 1:8),
                         false_per_normal_hour = c(0, 0, 1, 0, 2, 0, 1, 0), recall = 0.8)
  population <- data.frame(participant_code = sprintf("P%02d", 1:8),
                           false_per_normal_hour = c(3, 2, 4, 0, 5, 2, 3, 2), recall = 0.75)
  h <- h1_per_person(personal, population)
  expect_equal(h$n_people, 8)
  expect_equal(h$n_zero, 1)                           # P04: 0 both ways
  expect_equal(h$test$statistic[[1]], 0)              # every other difference is below 0
  expect_lt(h$test$p.value, 0.05)
  expect_false(h$p_exact)   # tied differences: normal approximation
  expect_equal(h$mean_false_diff, -17 / 8)
  expect_equal(unname(h$recall_diff_ci), c(0.05, 0.05))   # the same recall drop for everyone
})

test_that("CALIBRATION: H1 reports an exact p-value when there are no ties", {
  personal <- data.frame(participant_code = sprintf("P%02d", 1:6),
                         false_per_normal_hour = 0, recall = 0.8)
  population <- data.frame(participant_code = personal$participant_code,
                           false_per_normal_hour = 1:6, recall = 0.8)
  h <- h1_per_person(personal, population)
  expect_true(h$p_exact)
  expect_equal(h$n_zero, 0)
  expect_equal(h$test$statistic[[1]], 0)
  expect_equal(h$test$p.value, 1 / 64)
})
