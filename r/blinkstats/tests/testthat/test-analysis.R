# r/blinkstats/tests/testthat/test-analysis.R
events <- data.frame(session_id = c("S1", "S1", "S1", "S2"),
                     behavior = c("Drowsy", "Drowsy", "Using Phone", "Drowsy"),
                     start_t_ms = c(0, 10000, 20000, 0), end_t_ms = c(2000, 14000, 30000, 3000),
                     duration_ms = c(2000, 4000, 10000, 3000))

test_that("ANALYSIS: episodes are counted from events with their median duration", {
  s <- episode_summary(events)
  s1 <- s[s$session_id == "S1" & s$behavior == "Drowsy", ]
  expect_equal(s1$n, 2)
  expect_equal(s1$median_s, 3)
})

test_that("ANALYSIS: rate per valid hour with an exact Poisson interval", {
  r <- rate_per_hour(6, 2)
  expect_equal(r$rate, 3)
  expect_equal(c(r$lower, r$upper), poisson.test(6, 2)$conf.int[1:2])
})

test_that("ANALYSIS: dim light with twice the rate gives a rate ratio near 2", {
  set.seed(4)
  sessions <- data.frame(session_id = sprintf("S%02d", 1:40), valid_seconds = 3600,
                         lighting = rep(c("bright", "dim"), 20))
  n <- rpois(40, ifelse(sessions$lighting == "dim", 20, 10))
  ev <- data.frame(session_id = rep(sessions$session_id, n), behavior = "Using Phone")
  rr <- compare_sessions(ev, sessions, "Using Phone")$rate_ratios
  expect_equal(unname(rr["lightingdim", "ratio"]), 2, tolerance = 0.2)
})

test_that("BLACK-BOX: the event window covers 10 s either side", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 60000, by = 1000))
  w <- event_window(obs, events[2, ])                 # event from 10 s to 14 s
  expect_equal(range(w$t_ms), c(0, 24000))
})

test_that("ANALYSIS: rates use events and exposure only from sessions with valid time", {
  ss <- data.frame(session_id = c("S1", "S2"), valid_seconds = c(3600, NA_real_))
  rates <- rates_by_behaviour(events, ss)
  drowsy <- rates[rates$behavior == "Drowsy", ]
  expect_equal(drowsy$n, 2L)
  expect_equal(drowsy$rate, 2)
})
