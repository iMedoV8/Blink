# Tests for the brief's analyses (statistics.md section 8) and the Black Box window.
# Known answers only: hand-made rows, or simulated studies whose true episodes we know.

events <- data.frame(session_id = c("S1", "S1", "S1", "S2"),
                     behavior = c("Drowsy", "Drowsy", "Using Phone", "Drowsy"),
                     start_t_ms = c(0, 10000, 20000, 0), end_t_ms = c(2000, 14000, 30000, 3000),
                     duration_ms = c(2000, 4000, 10000, 3000),
                     peak_prob = c(0.7, 0.9, 0.8, NA))
sessions <- data.frame(session_id = c("S1", "S2"), participant_code = c("P01", "P02"),
                       lighting = c("bright", "dim"), valid_seconds = c(100, 50))

# A simulated study turned into the shape of the sessions table, with the true episodes.
sim_study_tables <- function(n = 6, seed = 1) {
  sim <- simulate_study(n, duration_s = 300, seed = seed)
  ids <- unique(sim$observations$session_id)
  valid <- tapply(!is.na(sim$observations$ear_avg), sim$observations$session_id, sum)[ids] / 10
  list(events = sim$events,
       sessions = data.frame(session_id = ids, participant_code = sub("-S01$", "", ids),
                             lighting = rep(c("bright", "dim"), length.out = length(ids)),
                             valid_seconds = as.vector(valid)))
}

test_that("ANALYSIS: episodes are counted from events with their median duration", {
  s <- episode_summary(events)
  s1 <- s[s$session_id == "S1" & s$behavior == "Drowsy", ]
  expect_equal(s1$n, 2)
  expect_equal(s1$median_s, 3)
  expect_equal(c(s1$q1_s, s1$q3_s), c(2.5, 3.5))
})

test_that("ANALYSIS: an open event is counted once but left out of the durations", {
  open <- rbind(events, data.frame(session_id = "S1", behavior = "Drowsy", start_t_ms = 40000,
                                   end_t_ms = NA, duration_ms = NA, peak_prob = 0.6))
  s1 <- episode_summary(open)
  s1 <- s1[s1$session_id == "S1" & s1$behavior == "Drowsy", ]
  expect_equal(s1$n, 3)
  expect_equal(s1$n_open, 1)
  expect_equal(s1$median_s, 3)
})

test_that("ANALYSIS: rate per valid hour with an exact Poisson interval", {
  r <- rate_per_hour(6, 2)
  expect_equal(r$rate, 3)
  expect_equal(c(r$lower, r$upper), poisson.test(6, 2)$conf.int[1:2])
})

test_that("ANALYSIS: a behaviour with no episodes is reported as 0 with its interval", {
  r <- rates_by_behaviour(events, sessions)
  expect_setequal(r$behavior, c("Drowsy", "Distracted", "Using Phone", "Eating", "Drinking"))
  hours <- 150 / 3600
  expect_equal(r$n[r$behavior == "Drowsy"], 3)
  expect_equal(r$rate[r$behavior == "Drowsy"], 3 / hours)
  eat <- r[r$behavior == "Eating", ]
  expect_equal(eat$n, 0)
  expect_equal(eat$lower, 0)
  expect_equal(eat$upper, poisson.test(0, hours)$conf.int[2])
})

test_that("ANALYSIS: share of valid time per session and across sessions", {
  sh <- behaviour_share(events, sessions, n_boot = 200, seed = 1)
  d1 <- sh$per_session[sh$per_session$session_id == "S1" & sh$per_session$behavior == "Drowsy", ]
  expect_equal(d1$n, 2)
  expect_equal(d1$share, 6 / 100)
  d2 <- sh$per_session[sh$per_session$session_id == "S2" & sh$per_session$behavior == "Drowsy", ]
  expect_equal(d2$share, 3 / 50)
  ph2 <- sh$per_session[sh$per_session$session_id == "S2" &
                          sh$per_session$behavior == "Using Phone", ]
  expect_equal(c(ph2$n, ph2$share), c(0, 0))                      # zeros are kept
  dr <- sh$overall[sh$overall$behavior == "Drowsy", ]
  expect_equal(dr$mean_share, 0.06)                               # both sessions are 6%
  expect_equal(c(dr$lower, dr$upper), c(0.06, 0.06))
  expect_equal(dr$people, 2)
})

test_that("ANALYSIS: risky time per minute comes from event start and end times", {
  ev <- data.frame(session_id = "S1", behavior = "Drowsy", start_t_ms = 50000, end_t_ms = 70000,
                   duration_ms = 20000)
  m <- risky_time_by_minute(ev)
  dr <- m[m$behavior == "Drowsy", ]
  expect_equal(dr$risky_s[dr$minute == 0], 10)
  expect_equal(dr$risky_s[dr$minute == 1], 10)
  expect_equal(sum(m$risky_s), 20)
})

test_that("ANALYSIS: confidence per behaviour counts the missing peak probabilities", {
  cf <- confidence_summary(events)
  dr <- cf[cf$behavior == "Drowsy", ]
  expect_equal(dr$n, 3)
  expect_equal(dr$n_missing, 1)
  expect_equal(dr$median, 0.8)
})

test_that("ANALYSIS: dim light with twice the rate gives a rate ratio near 2", {
  set.seed(4)
  ss <- data.frame(session_id = sprintf("S%02d", 1:40), valid_seconds = 3600,
                   lighting = rep(c("bright", "dim"), 20))
  n <- rpois(40, ifelse(ss$lighting == "dim", 20, 10))
  ev <- data.frame(session_id = rep(ss$session_id, n), behavior = "Using Phone")
  rr <- compare_sessions(ev, ss, "Using Phone")$rate_ratios
  expect_equal(unname(rr["lightingdim", "ratio"]), 2, tolerance = 0.2)
})

test_that("ANALYSIS: every brief analysis runs on a simulated study and returns the true counts", {
  st <- sim_study_tables()
  out <- brief_analyses(list(events = st$events, sessions = st$sessions))
  truth <- table(factor(st$events$behavior, levels = RISKY_BEHAVIORS))
  expect_equal(out$rates$n[match(names(truth), out$rates$behavior)], as.vector(truth))
  expect_equal(sum(out$episodes$n), nrow(st$events))
  expect_equal(sum(out$share$per_session$n), nrow(st$events))
  expect_equal(sum(out$risky_minutes$risky_s), sum(st$events$duration_ms) / 1000)
  expect_true(is.list(out$compare) && length(out$compare) > 0)
})

test_that("BLACK-BOX: the event window covers 10 s either side", {
  obs <- data.frame(session_id = "S1", t_ms = seq(0, 60000, by = 1000))
  w <- event_window(obs, events[2, ])                 # event from 10 s to 14 s
  expect_equal(range(w$t_ms), c(0, 24000))
})

test_that("BLACK-BOX: an open event's window ends at its own session's last row", {
  obs <- rbind(data.frame(session_id = "S1", t_ms = seq(0, 30000, by = 1000)),
               data.frame(session_id = "S2", t_ms = seq(0, 90000, by = 1000)))
  open <- data.frame(session_id = "S1", behavior = "Drowsy", start_t_ms = 25000, end_t_ms = NA)
  w <- event_window(obs, open)
  expect_equal(unique(w$session_id), "S1")
  expect_equal(range(w$t_ms), c(15000, 30000))
})

test_that("ANALYSIS: the heat map and the confidence box plot are drawn", {
  skip_if_not_installed("ggplot2")
  expect_s3_class(plot_risky_heatmap(risky_time_by_minute(events)), "ggplot")
  expect_s3_class(plot_confidence(events), "ggplot")
})
