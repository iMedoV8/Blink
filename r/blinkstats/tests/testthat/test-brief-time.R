test_that("ANALYSIS: time and counts use their own records", {
  obs <- data.frame(session_id = "S01", t_ms = c(59800, 59900, 60000, 60100, 60200),
                    visibility = c(1, 1, 1, 1, 0),
                    primary_state = c("Normal", "Drowsy", "Drowsy", "Normal", "Unknown"))
  ev <- data.frame(session_id = "S01", behavior = "Drowsy", peak_prob = .9)
  sessions <- data.frame(session_id = "S01", participant_code = "P01")
  out <- brief_time_summary(obs, ev, sessions)
  expect_equal(out$shares$share[out$shares$behavior == "Drowsy"], .5)
  expect_equal(out$shares$left[out$shares$behavior == "Drowsy"], .5)
  expect_equal(out$risky_minutes$risky_seconds, c(.1, .1))
  expect_equal(out$confidence$peak_prob, .9)
})

test_that("ANALYSIS: study summaries exclude set-up and provide exact zero-event rates", {
  sessions <- data.frame(session_id = c("S", "D"), participant_code = c("P01", NA),
                         session_type = c("study", "demo"), valid_seconds = c(4, 4))
  obs <- data.frame(session_id = rep(c("S", "D"), each = 4), t_ms = rep(0:3 * 1000, 2),
                    setup_step = c("forward", "blink", rep(NA, 6)), visibility = 1,
                    primary_state = c("Eating", "Eating", "Drowsy", "Normal", rep("Eating", 4)))
  ev <- data.frame(session_id = c("S", "S", "D"), behavior = c("Eating", "Drowsy", "Eating"),
                   start_t_ms = c(0, 2000, 0), end_t_ms = c(1000, 3000, 1000),
                   duration_ms = 1000, peak_prob = .9)

  rates <- rates_by_behaviour(ev, sessions, obs = obs)
  expect_equal(rates$hours, rep(2 / 3600, 5))
  eating <- rates[rates$behavior == "Eating", ]
  expect_equal(eating$rate, 0)
  expect_equal(c(eating$lower, eating$upper), poisson.test(0, T = 2 / 3600)$conf.int[1:2])
  expect_identical(episode_summary(ev, sessions, obs = obs)$behavior, "Drowsy")
  study <- brief_time_summary(obs, ev, sessions)
  expect_equal(study$shares$share[study$shares$behavior == "Drowsy"], .5)
  expect_identical(study$confidence$behavior, "Drowsy")

  demo <- brief_time_summary(obs, ev, sessions, session_type = "demo")
  expect_equal(demo$shares$share[demo$shares$behavior == "Eating"], 1)
  expect_identical(episode_summary(ev, sessions, obs, session_type = "demo")$session_id, "D")
  rates_demo <- rates_by_behaviour(ev, sessions, obs, session_type = "demo")
  expect_equal(rates_demo$n[rates_demo$behavior == "Eating"], 1)
})
