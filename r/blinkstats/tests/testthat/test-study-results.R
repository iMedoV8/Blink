test_that("CONDITIONS: held-out lighting results keep their denominators and Unknown misses", {
  pred <- data.frame(participant_code = rep(c("P01", "P02"), each = 4),
                     trial_id = 1:8, session_id = rep(c("A", "B"), each = 4),
                     lighting = rep(c("bright", "bright", "dim", "dim"), 2),
                     instructed = rep(c("Eating", "Drinking"), 4),
                     predicted = rep(c("Eating", "Drinking", "Unknown", "Normal"), 2))
  out <- condition_results(pred, B = 10)
  expect_equal(out$by_light$accuracy, c(1, 0))
  expect_equal(out$by_light$n_trials, c(4, 4))
  expect_equal(out$by_light$n_people, c(2, 2))
  expect_equal(out$misses$trial_id, c(3, 4, 7, 8))
})

test_that("FATIGUE-STUDY: within-person H2 reports an estimate and handles absent ratings", {
  ratings <- do.call(rbind, lapply(1:5, function(p) {
    data.frame(participant_code = sprintf("P%02d", p), t_min = c(20, 25, 30, 35),
               score = c(2, 3, 5, 6) + p %% 2,
               eye_closure = c(NA, .15, .4, .55) + p / 50 + c(0, 0, 0, p / 100))
  }))
  h2 <- h2_fatigue(ratings)
  expect_gt(h2$r, .9)
  expect_length(h2$ci, 2)
  expect_equal(h2$n_people, 5L)
  expect_equal(h2$n_ratings, 15L)
  expect_equal(h2$n_dropped, 5L)
  expect_true(is.na(h2_fatigue(ratings[FALSE, ])$r))
})

test_that("ACCURACY: trial precision and recall intervals include held-out people", {
  pred <- data.frame(
    participant_code = c("P01", "P01", "P02", "P02"),
    instructed = c("Normal", "Drowsy", "Normal", "Drowsy"),
    predicted = c("Normal", "Unknown", "Normal", "Drowsy"))
  ci <- accuracy_intervals_by_state(pred, c("Normal", "Drowsy", "Eating"), B = 40)
  expect_equal(ci$recall_lower[1], 1)
  expect_equal(ci$recall_lower[2], 0)
  expect_equal(ci$recall_upper[2], 1)
  expect_true(is.na(ci$precision_lower[3]))
})
