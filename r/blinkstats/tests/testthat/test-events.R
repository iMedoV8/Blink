test_that("STAT-MODELS: R's event rule gives the same events as Python's EventTracker", {
  replay <- function(prob) events_from_probs((seq_along(prob) - 1) * 500, prob, 0.6, 0.4, 1000)

  expect_equal(replay(c(0.1, 0.9, 0.9, 0.9)),
               data.frame(start_t_ms = 500, end_t_ms = 1500))
  expect_equal(nrow(replay(c(0.1, 0.9, 0.1, 0.1))), 0)
  expect_equal(replay(c(0.9, 0.9, 0.9, 0.5, 0.65, 0.45, 0.55, 0.3)),
               data.frame(start_t_ms = 0, end_t_ms = 3500))
  expect_equal(replay(c(0.9, 0.9, 0.9, NA, NA)),
               data.frame(start_t_ms = 0, end_t_ms = 2000))

  t <- seq(0, 3500, by = 500)
  ev <- events_from_probs(t, c(0.1, 0.9, 0.9, 0.9, 0.5, 0.65, 0.3, 0.1), 0.6, 0.4, 1000)
  expect_equal(ev$start_t_ms, 500)                    # same start as the Python test
  expect_equal(ev$end_t_ms, 3000)                     # closes when it drops below 0.4
  expect_equal(nrow(events_from_probs(t, c(0.1, 0.9, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1),
                                      0.6, 0.4, 1000)), 0)
})

test_that("EXPERIMENT: windows are labelled from trials and rests; excluded trials dropped", {
  windows <- data.frame(session_id = "S1", t_end_ms = c(800, 5000, 11000, 13000, 21000))
  trials <- data.frame(session_id = "S1", instructed = c("Drinking", "Eating"),
                       start_t_ms = c(0, 15000), end_t_ms = c(10000, 25000), excluded = c(0, 1))
  out <- label_windows(windows, trials)
  expect_equal(out$t_end_ms, c(800, 5000, 11000, 13000))
  expect_equal(out$state, c("Drinking", "Drinking", "Normal", "Normal"))
})

test_that("EXPERIMENT: event F1 is 0, not NaN, when no predicted event is correct", {
  window_probs <- data.frame(session_id = "S1", t_end_ms = seq(0, 3000, by = 500),
                             Normal = 0.9, Drowsy = 0.1)
  trials <- data.frame(session_id = "S1", instructed = c("Drowsy", "Normal"),
                       start_t_ms = c(0, 1500), end_t_ms = c(1500, 3000), excluded = 0)
  scores <- event_scores(window_probs, trials, c("Normal", "Drowsy"), 0.6, 0.4, 1000)
  expect_equal(scores[["f1"]], 0)
  expect_equal(scores[["false_per_normal_hour"]], 0)
})

test_that("ACCURACY: event scores use only the scored sessions' Normal time", {
  window_probs <- data.frame(session_id = "S1", t_end_ms = seq(0, 1500, by = 500),
                             Normal = c(0.1, 0.1, 0.1, 0.9), Drowsy = c(0.9, 0.9, 0.9, 0.1))
  trials <- data.frame(session_id = c("S1", "S2"), instructed = "Normal",
                       start_t_ms = 0, end_t_ms = 30 * 60 * 1000, excluded = 0)
  scores <- event_scores(window_probs, trials, c("Normal", "Drowsy"), 0.6, 0.4, 1000)
  expect_equal(scores[["false_per_normal_hour"]], 2)
})

test_that("ACCURACY: a matching event that runs into Normal time counts once", {
  wp <- data.frame(session_id = "S1", t_end_ms = seq(0, 4500, by = 500),
                   Drowsy = c(.9, .9, .9, .9, .1, .1, .9, .9, .9, .1))
  trials <- data.frame(session_id = "S1", instructed = c("Drowsy", "Normal"),
                       start_t_ms = c(0, 1500), end_t_ms = c(1500, 4500), excluded = 0)
  scores <- event_scores(wp, trials, c("Normal", "Drowsy"), .6, .4, 1000)
  expect_equal(scores[["f1"]], 2 / 3)  # One true positive and one false positive.
  expect_equal(scores[["false_per_normal_hour"]], 1 / (3000 / 3.6e6))
})

test_that("ACCURACY: a false alarm that starts in Normal and runs into a trial still counts", {
  wp <- data.frame(session_id = "S1", t_end_ms = seq(0, 4500, by = 500),
                   Drowsy = c(.1, .9, .9, .9, .9, .9, .9, .9, .1, .1))
  trials <- data.frame(session_id = "S1", instructed = c("Normal", "Drowsy"),
                       start_t_ms = c(0, 3000), end_t_ms = c(3000, 4500), excluded = 0)
  scores <- event_scores(wp, trials, c("Normal", "Drowsy"), .6, .4, 1000)
  expect_equal(scores[["false_per_normal_hour"]], 1 / (3000 / 3.6e6))
})
