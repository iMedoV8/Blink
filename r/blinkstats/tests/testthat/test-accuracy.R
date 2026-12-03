# r/blinkstats/tests/testthat/test-accuracy.R
test_that("ACCURACY: metrics from a hand-made confusion matrix", {
  pred <- data.frame(instructed = c("Normal", "Normal", "Drowsy", "Drowsy"),
                     predicted = c("Normal", "Drowsy", "Drowsy", "Unknown"))
  a <- accuracy_table(pred, c("Normal", "Drowsy"))
  expect_equal(a$accuracy, 0.5)
  expect_equal(a$accuracy_known, 2 / 3)   # without the Unknown trial: 2 right of 3
  expect_equal(a$n_unknown, 1)
  expect_equal(a$by_state$precision, c(1, 0.5))       # Normal: 1 of 1; Drowsy: 1 of 2
  expect_equal(a$by_state$recall, c(0.5, 0.5))
})

test_that("ACCURACY: leave-one-person-out never trains on the person it tests", {
  set.seed(2)
  people <- c("P1", "P2", "P3")
  w <- data.frame(participant_code = rep(people, each = 60), session_id = rep(people, each = 60),
                  t_end_ms = rep(1:60, 3) * 500, a = rnorm(180),
                  state = sample(c("Normal", "Drowsy"), 180, replace = TRUE))
  seen <- list()
  spy <- function(train, ...) {                     # records who each model was trained on
    seen[[length(seen) + 1]] <<- unique(train$participant_code)
    train_model(train, ...)
  }
  out <- lopo_predict(w, c("Normal", "Drowsy"), "a", trainer = spy)
  expect_equal(nrow(out), 180)
  for (k in 1:3) expect_false(people[k] %in% seen[[k]])
})

test_that("ACCURACY: trial prediction uses the highest mean probability", {
  wp <- data.frame(session_id = "S1", t_end_ms = seq(500, 10000, by = 500),
                   Normal = 0.3, Drowsy = 0.7)
  trials <- data.frame(trial_id = "T1", session_id = "S1", instructed = "Drowsy",
                       start_t_ms = 0, end_t_ms = 10000)
  p <- trial_predictions(wp, trials, c("Normal", "Drowsy"), 500)
  expect_equal(p$predicted, "Drowsy")
  expect_equal(p$Drowsy, 0.7)                         # the trial's mean probability
  expect_equal(trial_predictions(wp[1:3, ], trials, c("Normal", "Drowsy"), 500)$predicted,
               "Unknown")
})

test_that("ACCURACY: the cluster bootstrap covers close to 95% (slow)", {
  skip_if_not(Sys.getenv("BLINK_SLOW_TESTS") == "1")
  set.seed(7)
  covered <- replicate(200, {
    acc_p <- stats::rbeta(10, 16, 4)                  # true mean accuracy 0.8
    trials <- data.frame(participant_code = rep(sprintf("P%02d", 1:10), each = 24),
                         correct = stats::rbinom(240, 1, rep(acc_p, each = 24)))
    ci <- cluster_boot_ci(trials, function(d) mean(d$correct), B = 500, seed = sample.int(1e6, 1))
    ci[1] <= 0.8 && 0.8 <= ci[2]
  })
  expect_gt(mean(covered), 0.85)     # with 10 people it is below 95%: report the measured value
})
