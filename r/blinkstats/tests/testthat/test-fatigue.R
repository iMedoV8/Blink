# r/blinkstats/tests/testthat/test-fatigue.R
test_that("FATIGUE-STUDY: eye closure is measured in the 5 minutes before each rating", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 600000, by = 1000),
                    ear_avg = c(rep(0.3, 301), rep(0.1, 300)))   # eyes closed after 5 minutes
  kss <- data.frame(session_id = "S1", t_min = c(5, 10), score = c(3, 7))
  out <- eye_closure_before(obs, kss, c(S1 = 0.2), c(S1 = 0))
  expect_equal(out$eye_closure, c(0, 1))
})

test_that("FATIGUE-STUDY: eye closure counts only the drive, never the acted trials before it", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 600000, by = 1000),
                    ear_avg = c(rep(0.1, 121), rep(0.3, 180), rep(0.1, 300)))  # trials: eyes shut
  kss <- data.frame(session_id = "S1", t_min = c(2, 5, 10), score = c(2, 3, 7))
  out <- eye_closure_before(obs, kss, c(S1 = 0.2), c(S1 = 120000))   # the drive starts at 2 min
  expect_equal(out$eye_closure, c(NA, 0, 1))         # the rating at the drive's start drops out
})

test_that("FATIGUE-STUDY: rmcorr finds a within-person rise hidden by people's differences", {
  set.seed(6)
  k <- do.call(rbind, lapply(1:8, function(p) {
    score <- 2:5 + p                                 # sleepier people rate higher overall...
    data.frame(participant_code = factor(p, levels = 1:8), score = score,
               eye_closure = 0.5 - 0.05 * p + 0.03 * (score - p) + rnorm(4, 0, 0.005))
  }))
  fit <- rmcorr::rmcorr(participant = participant_code, measure1 = eye_closure, measure2 = score,
                        dataset = k)
  expect_gt(fit$r, 0.8)                              # ...but within each person closure rises
})
